"""A released IRI disappears only with a record of its new name or a note."""

from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

from pyshacl import validate
from rdflib import Graph, Namespace, OWL, RDF, URIRef

from test_governance_registry import ROOT, turtle

sys.path.insert(0, str(ROOT / "scripts"))
from check_released_iris import CheckError, defined, problems, protected_bases, retired  # noqa: E402


ARTGOV = Namespace("https://ekgf.org/ontology/artifact-governance#")
SH = Namespace("http://www.w3.org/ns/shacl#")
LOAN = Namespace("https://example.test/ontology/loan#")
POLICY = """
@prefix artgov: <https://ekgf.org/ontology/artifact-governance#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
<urn:policy> a artgov:OntologyPolicy ; artgov:keepsReleasedIris %s ;
    artgov:namespaceBaseIri "https://example.test/ontology/"^^xsd:anyURI .
"""


def classes(*names, extra="", keeps="true"):
    text = POLICY % keeps + "@prefix : <https://example.test/ontology/loan#> .\n"
    text += "@prefix owl: <http://www.w3.org/2002/07/owl#> .\n"
    text += "".join(f":{name} a owl:Class .\n" for name in names)
    return text + extra


def graph(*names, **options):
    return Graph().parse(data=classes(*names, **options), format="turtle")


class ReleasedIriTests(unittest.TestCase):
    def assert_problem(self, released, current, name, text):
        found = problems(released, current)
        self.assertEqual([problem.iri for problem in found], [LOAN[name]], found)
        self.assertRegex(found[0].text, text)

    def test_adding_an_iri_is_fine(self):
        self.assertEqual(problems(graph("Loan"), graph("Loan", "Fee")), [])

    def test_a_missing_iri_needs_a_record(self):
        self.assert_problem(graph("Loan", "Fee"), graph("Loan"), "Fee", "not recorded")
        for record in (":Fee artgov:renamedTo :Loan .", ':Fee artgov:retirementNote "Gone."@en .'):
            with self.subTest(record=record):
                self.assertEqual(problems(graph("Loan", "Fee"), graph("Loan", extra=record)), [])

    def test_a_record_stays_while_its_iri_is_gone(self):
        released = graph("Loan", extra=":Fee artgov:renamedTo :Loan .")
        self.assert_problem(released, graph("Loan"), "Fee", "not recorded")
        self.assertEqual(problems(released, graph("Loan", "Fee")), [])

    def test_a_retired_iri_is_not_defined(self):
        current = graph("Loan", "Fee", extra=":Fee artgov:renamedTo :Loan .")
        self.assert_problem(graph("Loan"), current, "Fee", "still defined")

    def test_the_new_name_exists(self):
        current = graph("Loan", extra=":Fee artgov:renamedTo :Charge .")
        self.assert_problem(graph("Loan", "Fee"), current, "Fee", "not defined")
        elsewhere = graph("Loan", extra=":Fee artgov:renamedTo <https://other.test/Fee> .")
        self.assertEqual(problems(graph("Loan", "Fee"), elsewhere), [])

    def test_only_iris_of_the_policy_are_checked(self):
        released = graph("Loan")
        released.add((URIRef("https://other.test/Fee"), RDF.type, OWL.Class))
        self.assertEqual(problems(released, graph("Loan")), [])

    def test_the_policy_decides(self):
        self.assertEqual(problems(graph("Loan"), graph(keeps="false")), [])
        current = graph("Loan")
        current.remove((None, ARTGOV.namespaceBaseIri, None))
        with self.assertRaises(CheckError):
            problems(graph("Loan"), current)

    def test_the_script_compares_with_the_latest_release(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)

            def git(*arguments):
                subprocess.run(["git", "-C", directory, "-c", "user.name=Test", "-c", "user.email=test@example.test",
                                "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false",
                                "-c", "core.hooksPath=/dev/null", *arguments], check=True, capture_output=True)

            def check(*arguments):
                return subprocess.run([sys.executable, "-B", str(ROOT / "scripts/check_released_iris.py"),
                                       "--repository", directory, *arguments], capture_output=True, text=True)

            def release(tag, *names, **options):
                (root / "loan.ttl").write_text(classes(*names, **options))
                git("add", "-A")
                git("commit", "-m", tag)
                git("tag", tag)

            git("init")
            release("v0.1.9", "Loan", "Fee")
            release("v0.1.10", "Loan", extra=':Fee artgov:retirementNote "Gone."@en .')
            self.assertEqual(check().returncode, 0)
            (root / "loan.ttl").write_text(classes("Credit"))
            result = check()
            self.assertEqual(result.returncode, 1)
            self.assertIn(f"{LOAN.Loan}: in the release", result.stdout)
            self.assertIn("compared with v0.1.10", result.stdout)
            (root / "renamed.ttl").write_text(classes(
                extra=':Loan artgov:renamedTo :Credit . :Fee artgov:retirementNote "Gone."@en .'))
            self.assertEqual(check().returncode, 0, check().stdout)
            self.assertEqual(check("--release", "v0.1.9").returncode, 0)
            self.assertEqual(check("--release", "v9.9.9").returncode, 2)

    # The shape

    def findings(self, data):
        ontology = turtle("ekgf-artifact-governance.ttl")
        _, report, _ = validate(data, shacl_graph=ontology, inference="none", do_owl_imports=False)
        return [str(message) for message in report.objects(None, SH.resultMessage)]

    def test_the_shape_checks_the_records(self):
        prefix = ("@prefix : <https://example.test/ontology/loan#> .\n"
                  "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .\n"
                  "@prefix artgov: <https://ekgf.org/ontology/artifact-governance#> .\n")
        for text, message in (
            (":Fee artgov:renamedTo :Charge .", None),
            (':Fee artgov:retirementNote "Gone."@en .', None),
            (":Fee artgov:renamedTo :Charge , :Loan .", "at most one"),
            (':Fee artgov:retirementNote "Gone." .', "with a language"),
            (":Fee artgov:renamedTo :Charge ; rdfs:isDefinedBy : .", "still defines it"),
            (":Fee artgov:renamedTo :Charge . :Charge artgov:renamedTo :Cost .", "retired too"),
        ):
            with self.subTest(text=text):
                found = self.findings(Graph().parse(data=prefix + text, format="turtle"))
                self.assertEqual(len(found), 0 if message is None else 1, found)
                if message:
                    self.assertIn(message, found[0])

    # The EKGF records

    def test_the_ekgf_records_are_consistent(self):
        current = Graph()
        for path in [*ROOT.glob("ekgf-*.ttl"), *(ROOT / "dataset").glob("*.ttl")]:
            current.parse(path, format="turtle")
        self.assertEqual(protected_bases(current), ("https://ekgf.org/ontology/",))
        self.assertEqual([str(problem) for problem in problems(Graph(), current)], [])
        records = turtle("dataset/retired-iris.ttl")
        self.assertEqual(self.findings(records), [])
        bases = protected_bases(current)
        for note in records.objects(None, ARTGOV.retirementNote):
            for iri in re.findall(r"https://ekgf\.org/ontology/[\w#-]+", note):
                self.assertIn(URIRef(iri), defined(current, bases))
        self.assertIn(URIRef("https://ekgf.org/ontology/raw#25pct"), retired(current, bases))

    def test_the_examples_of_the_guide_are_real(self):
        guide = (ROOT / "docs/iri-stability.md").read_text()
        records = turtle("dataset/retired-iris.ttl")
        examples = Graph()
        for block in re.findall(r"```turtle\n(.*?)```", guide, re.DOTALL):
            examples.parse(data=block, format="turtle")
        self.assertEqual(len(examples), 2)
        self.assertEqual(set(examples) - set(records), set())
        query, = re.findall(r"```sparql\n(.*?)```", guide, re.DOTALL)
        self.assertEqual(len(records.query(query)), len(list(records.triples((None, ARTGOV.renamedTo, None)))))

    def test_every_pull_request_is_checked(self):
        workflow = (ROOT / ".github/workflows/grapharch.yml").read_text()
        self.assertIn("scripts/check_released_iris.py", workflow)
        self.assertIn("fetch-depth: 0", workflow)


if __name__ == "__main__":
    unittest.main()
