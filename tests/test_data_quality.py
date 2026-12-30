"""Kinds of data quality issue are usable in ordinary SHACL validation reports."""

from pathlib import Path
import re
import unittest

from pyshacl import validate
from rdflib import Dataset, Graph, Literal, Namespace, OWL, RDF, RDFS, SKOS, URIRef


ROOT = Path(__file__).resolve().parents[1]
DQ = Namespace("https://ekgf.org/ontology/data-quality#")
DQV = Namespace("http://www.w3.org/ns/dqv#")
LDQD = Namespace("http://www.w3.org/2016/05/ldqd#")
SH = Namespace("http://www.w3.org/ns/shacl#")
EX = Namespace("https://example.test/")
OWL2_RL = "https://www.w3.org/TR/owl2-profiles/#"
# The rules of OWL 2 RL with the conclusion "false", from tables 4 to 8 of the
# specification.
INCONSISTENCY_RULES = {
    "eq-diff1", "eq-diff2", "eq-diff3", "prp-irp", "prp-asyp", "prp-pdw",
    "prp-adp", "prp-npa1", "prp-npa2", "cls-nothing2", "cls-com", "cls-maxc1",
    "cls-maxqc1", "cls-maxqc2", "cax-dw", "cax-adc", "dt-not-type",
}


class DataQualityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ontology = Graph().parse(ROOT / "ekgf-data-quality.ttl")
        cls.kinds = set(cls.ontology.subjects(RDF.type, DQ.IssueKind))
        cls.guide = (ROOT / "docs/data-quality.md").read_text()

    def conforms(self, data):
        return validate(data, shacl_graph=self.ontology, ont_graph=self.ontology,
                        inference="none", do_owl_imports=False, meta_shacl=True)[0]

    def test_every_inconsistency_rule_of_owl_2_rl_has_a_kind_of_issue(self):
        rules = {str(rule) for rule in self.ontology.objects(None, DQ.inconsistencyRule)}
        self.assertEqual(rules, {OWL2_RL + rule for rule in INCONSISTENCY_RULES})

    def test_contradictions_are_about_consistency(self):
        for kind in self.ontology.subjects(DQ.inconsistencyRule, None):
            with self.subTest(kind=kind):
                self.assertEqual(set(self.ontology.objects(kind, DQV.inDimension)),
                                 {LDQD.consistency})

    def test_a_malformed_list_is_a_syntax_problem(self):
        self.assertEqual(set(self.ontology.objects(DQ.MalformedList, DQV.inDimension)),
                         {LDQD.syntacticValidity})

    def test_a_problem_of_the_rules_is_in_a_group_of_its_own(self):
        self.assertEqual(set(self.ontology.objects(DQ.Rules, SKOS.member)),
                         {DQ.RuleOverturnedByLaterFacts, DQ.RulesMayNotEnd})

    def test_only_what_is_no_flaw_of_the_data_has_no_dimension(self):
        self.assertEqual({kind for kind in self.kinds
                          if not list(self.ontology.objects(kind, DQV.inDimension))},
                         {DQ.UncheckedLiteral, DQ.StatementWithoutEffect,
                          DQ.RuleOverturnedByLaterFacts, DQ.RulesMayNotEnd})

    def test_kinds_are_individuals_and_no_parameterized_shacl_constraints(self):
        self.assertTrue(self.kinds)
        for kind in self.kinds:
            with self.subTest(kind=kind):
                self.assertIn((kind, RDF.type, OWL.NamedIndividual), self.ontology)
                self.assertNotIn((kind, RDF.type, SH.ConstraintComponent), self.ontology)

    def test_a_kind_of_another_tool_needs_a_label_and_an_explanation(self):
        data = Graph()
        data.add((EX.kind, RDF.type, DQ.IssueKind))
        self.assertFalse(self.conforms(data))
        data.add((EX.kind, RDFS.label, Literal("Late delivery", lang="en")))
        self.assertFalse(self.conforms(data))
        data.add((EX.kind, RDFS.comment, Literal("The file arrived late.", lang="en")))
        self.assertFalse(self.conforms(data))
        data.add((DQ.CheckLimits, SKOS.member, EX.kind))
        data.add((DQ.CheckLimits, RDF.type, DQ.IssueGroup))
        self.assertTrue(self.conforms(data))
        data.add((EX.kind, DQV.inDimension, Literal("timeliness")))
        self.assertFalse(self.conforms(data))

    def test_every_kind_is_in_exactly_one_group(self):
        for kind in self.kinds:
            with self.subTest(kind=kind):
                groups = [group for group in self.ontology.subjects(SKOS.member, kind)
                          if (group, RDF.type, DQ.IssueGroup) in self.ontology]
                self.assertEqual(len(groups), 1)

    def test_the_ontology_conforms_to_its_own_shapes(self):
        self.assertTrue(self.conforms(self.ontology))

    def test_a_kind_in_two_groups_is_refused(self):
        data = Graph()
        data.add((EX.kind, RDF.type, DQ.IssueKind))
        data.add((EX.kind, RDFS.label, Literal("Late delivery", lang="en")))
        data.add((EX.kind, RDFS.comment, Literal("The file arrived late.", lang="en")))
        for group in (DQ.CheckLimits, DQ.PersonalData):
            data.add((group, RDF.type, DQ.IssueGroup))
            data.add((group, SKOS.member, EX.kind))
        self.assertFalse(self.conforms(data))

    def test_a_group_needs_a_label_an_explanation_and_kinds_as_members(self):
        data = Graph()
        data.add((EX.group, RDF.type, DQ.IssueGroup))
        self.assertFalse(self.conforms(data))
        data.add((EX.group, RDFS.label, Literal("Timeliness", lang="en")))
        data.add((EX.group, RDFS.comment, Literal("Data that arrives late.", lang="en")))
        data.add((EX.group, SKOS.member, EX.not_a_kind))
        self.assertFalse(self.conforms(data))
        data.add((EX.not_a_kind, RDF.type, DQ.IssueKind))
        data.add((EX.not_a_kind, RDFS.label, Literal("Late delivery", lang="en")))
        data.add((EX.not_a_kind, RDFS.comment, Literal("The file arrived late.", lang="en")))
        self.assertTrue(self.conforms(data))

    def test_the_groups_of_the_guide_match_the_ontology(self):
        named = set(re.findall(r"^Group `ekg-data-quality:(\w+)`\.$", self.guide, re.M))
        self.assertEqual({DQ[name] for name in named},
                         set(self.ontology.subjects(RDF.type, DQ.IssueGroup)))

    def test_the_web_page_shows_the_same_example_as_the_guide(self):
        description = str(self.ontology.value(DQ[""], URIRef(
            "https://ekgf.org/ontology/annotation#markdownDescription")))
        for block in re.findall(r"```(?:trig|turtle|sparql)\n.*?```", self.guide, re.S):
            self.assertIn(block, description)

    def test_a_note_is_no_validation_result(self):
        self.assertEqual(set(self.ontology.objects(DQ.Note, RDFS.subClassOf)), {SH.AbstractResult})
        self.assertIn((DQ.Note, OWL.disjointWith, SH.ValidationResult), self.ontology)
        self.assertEqual(self.ontology.value(DQ.note, RDFS.domain), SH.ValidationReport)
        self.assertEqual(self.ontology.value(DQ.note, RDFS.range), DQ.Note)

    def test_the_example_with_a_note_has_no_result(self):
        example, = re.findall(r"```turtle\n(.*?)```", self.guide, re.S)
        data = Graph()
        for prefix, namespace in (("ekg-data-quality", DQ), ("sh", SH), ("owl", OWL), ("ex", EX)):
            data.bind(prefix, namespace)
        prefixes = "".join(f"@prefix {prefix}: <{namespace}> .\n"
                           for prefix, namespace in data.namespaces())
        data.parse(data=prefixes + example, format="turtle")
        note, = data.objects(EX.report, DQ.note)
        self.assertEqual(data.value(note, RDF.type), DQ.Note)
        self.assertIn(data.value(note, SH.sourceConstraintComponent), self.kinds)
        self.assertFalse(list(data.triples((None, SH.result, None))))

    def test_the_guide_lists_every_kind(self):
        listed = set(re.findall(r"^\| `(\w+)` \|", self.guide, re.M))
        self.assertEqual({DQ[name] for name in listed}, self.kinds)

    def test_the_example_of_the_guide_is_found_by_its_query(self):
        example, = re.findall(r"```trig\n(.*?)```", self.guide, re.S)
        query, = re.findall(r"```sparql\n(.*?)```", self.guide, re.S)
        data = Dataset()
        data.parse(data=example, format="trig")
        for triple in self.ontology:
            data.add(triple)
        rows = [(str(row.group), int(row.problems)) for row in data.query(query)]
        self.assertEqual(rows, [("Equality and difference", 1), ("Values and datatypes", 1)])

if __name__ == "__main__":
    unittest.main()
