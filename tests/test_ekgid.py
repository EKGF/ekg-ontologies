"""Use cases, personas, stories, outcomes and data elements are identified by an EKGID."""

import re
import unittest

from pyshacl import validate
from rdflib import BNode, Graph, Namespace, RDF, RDFS, URIRef

from ekgid import ID, ekgid
from test_governance_registry import EX, ROOT, turtle


SH = Namespace("http://www.w3.org/ns/shacl#")
ONTOLOGY = "https://ekgf.org/ontology/"
KINDS = {
    "use-case": "UseCase",
    "persona": "Persona",
    "story": "Story",
    "outcome": "Outcome",
    "data-element": "DataElement",
}
VALID = (
    "urn:uuid:01942b6e-7c1a-7f3e-9b52-4d8e6a10c3f7",
    "urn:uuid:00000000-0000-7000-8000-000000000000",
    "urn:uuid:ffffffff-ffff-7fff-bfff-ffffffffffff",
    "urn:uuid:01942b6e-7c1a-7f3e-ab52-4d8e6a10c3f7",
)
REFUSED = {
    "version 1": "urn:uuid:c232ab00-9414-11ec-b3c8-9f6bdeced846",
    "version 3": "urn:uuid:5df41881-3aed-3515-88a7-2f4a814cf09e",
    "version 4": "urn:uuid:0b0e6c1e-5d3a-4f6b-9c1d-2e7a8b9c0d1e",
    "version 5": "urn:uuid:2ed6657d-e927-568b-95e1-2665a8aea6a2",
    "version 6": "urn:uuid:1ec9414c-232a-6b00-b3c8-9f6bdeced846",
    "version 8": "urn:uuid:01942b6e-7c1a-8f3e-9b52-4d8e6a10c3f7",
    "the nil UUID": "urn:uuid:00000000-0000-0000-0000-000000000000",
    "another variant": "urn:uuid:01942b6e-7c1a-7f3e-cb52-4d8e6a10c3f7",
    "capitals in the UUID": "urn:uuid:01942B6E-7C1A-7F3E-9B52-4D8E6A10C3F7",
    "one capital": "urn:uuid:01942b6e-7c1a-7f3e-9b52-4d8e6a10c3F7",
    "capitals in the scheme": "URN:UUID:01942b6e-7c1a-7f3e-9b52-4d8e6a10c3f7",
    "a web address": "https://ekgf.org/catalog/id/use-case/locations",
    "a web address with a UUID": "https://example.test/01942b6e-7c1a-7f3e-9b52-4d8e6a10c3f7",
    "a UUID without the URN": "uuid:01942b6e-7c1a-7f3e-9b52-4d8e6a10c3f7",
    "no hyphens": "urn:uuid:01942b6e7c1a7f3e9b524d8e6a10c3f7",
    "text after it": "urn:uuid:01942b6e-7c1a-7f3e-9b52-4d8e6a10c3f7#loan-approval",
    "a slug": "urn:uuid:loan-approval",
}


class EkgidTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ontologies = {name: turtle(f"ekgf-{name}.ttl") for name in KINDS}

    def kind(self, name):
        namespace = Namespace(f"{ONTOLOGY}{name}#")
        return namespace[KINDS[name]], namespace[f"{KINDS[name]}EkgidShape"]

    def results(self, name, node, kind=None):
        focus_class, shape = self.kind(name)
        data = Graph()
        data.add((node, RDF.type, kind or focus_class))
        _, report, _ = validate(data, shacl_graph=self.ontologies[name], do_owl_imports=False)
        found = [result for result in report.subjects(RDF.type, SH.ValidationResult)
                 if report.value(result, SH.sourceShape) == shape]
        for result in found:
            self.assertEqual(report.value(result, SH.focusNode), node)
        return report, found

    def test_version_7_is_accepted(self):
        for name in KINDS:
            for identifier in VALID:
                with self.subTest(kind=name, identifier=identifier):
                    self.assertEqual(self.results(name, URIRef(identifier))[1], [])

    def test_every_other_identifier_is_refused(self):
        for name in KINDS:
            for reason, identifier in REFUSED.items():
                with self.subTest(kind=name, reason=reason):
                    self.assertTrue(self.results(name, URIRef(identifier))[1])

    def test_a_blank_node_is_refused(self):
        for name in KINDS:
            with self.subTest(kind=name):
                self.assertTrue(self.results(name, BNode())[1])

    def test_the_rule_is_an_error_and_not_a_warning(self):
        for name in KINDS:
            with self.subTest(kind=name):
                _, shape = self.kind(name)
                self.assertIsNone(self.ontologies[name].value(shape, SH.severity))
                self.assertIsNone(self.ontologies[name].value(shape, SH.deactivated))
                report, found = self.results(name, EX.loanApproval)
                self.assertTrue(found)
                for result in found:
                    self.assertEqual(report.value(result, SH.resultSeverity), SH.Violation)
                    self.assertIn("EKGID", str(report.value(result, SH.resultMessage)))

    def test_all_five_kinds_have_the_same_rule(self):
        patterns = set()
        for name in KINDS:
            focus_class, shape = self.kind(name)
            ontology = self.ontologies[name]
            self.assertEqual(list(ontology.objects(shape, SH.targetClass)), [focus_class])
            self.assertEqual(ontology.value(shape, SH.nodeKind), SH.IRI)
            patterns.add(str(ontology.value(shape, SH.pattern)))
        pattern, = patterns
        self.assertTrue(pattern.startswith("^") and pattern.endswith("$"))
        for identifier in VALID:
            self.assertRegex(identifier, pattern)
        for identifier in REFUSED.values():
            self.assertNotRegex(identifier, pattern)

    def test_other_things_keep_their_own_identifier(self):
        use_case = Namespace(f"{ONTOLOGY}use-case#")
        data_element = Namespace(f"{ONTOLOGY}data-element#")
        outcome = Namespace(f"{ONTOLOGY}outcome#")
        for name, kind in (("use-case", use_case.UseCaseStereoType),
                           ("data-element", data_element.DataElementSet),
                           ("outcome", outcome.OutcomeStereoType)):
            with self.subTest(kind=kind):
                self.assertEqual(self.results(name, EX.something, kind)[1], [])

    def test_a_subclass_is_identified_in_the_same_way(self):
        focus_class, shape = self.kind("use-case")
        data = Graph()
        data.add((EX.RegulatoryReport, RDFS.subClassOf, focus_class))
        data.add((EX.report, RDF.type, EX.RegulatoryReport))
        data.add((ID.report, RDF.type, EX.RegulatoryReport))
        _, report, _ = validate(data, shacl_graph=self.ontologies["use-case"],
                                do_owl_imports=False)
        refused = {report.value(result, SH.focusNode)
                   for result in report.subjects(RDF.type, SH.ValidationResult)
                   if report.value(result, SH.sourceShape) == shape}
        self.assertEqual(refused, {EX.report})

    def test_the_test_identifiers_are_valid_and_repeatable(self):
        pattern = str(self.ontologies["use-case"].value(self.kind("use-case")[1], SH.pattern))
        self.assertRegex(str(ID.loanApproval), pattern)
        self.assertEqual(ID.loanApproval, ekgid("loanApproval"))
        self.assertNotEqual(ID.loanApproval, ID.lending)

    def test_documented_examples(self):
        guide = (ROOT / "docs/ekgid.md").read_text()
        valid, refused = (Graph().parse(data=example, format="turtle")
                          for example in re.findall(r"```turtle\n(.*?)```", guide, re.DOTALL))
        shapes = Graph()
        for ontology in self.ontologies.values():
            shapes += ontology
        conforms, _, text = validate(valid, shacl_graph=shapes, do_owl_imports=False)
        self.assertTrue(conforms, text)
        self.assertEqual({str(kind).rsplit("#", 1)[1] for kind in valid.objects(None, RDF.type)},
                         set(KINDS.values()))
        _, report, _ = validate(refused, shacl_graph=shapes, do_owl_imports=False)
        focus = {report.value(result, SH.focusNode)
                 for result in report.subjects(RDF.type, SH.ValidationResult)}
        self.assertEqual(focus, set(refused.subjects(RDF.type, None)))
        self.assertEqual(len(focus), 5)


if __name__ == "__main__":
    unittest.main()
