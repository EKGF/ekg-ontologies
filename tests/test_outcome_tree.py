"""An outcome can contribute to other outcomes, such as a goal to a theme."""

import unittest

from pyshacl import validate
from rdflib import BNode, Graph, Literal, Namespace, RDF, RDFS
from rdflib.namespace import OWL

from ekgid import ID
from test_governance_registry import EX, ROOT, turtle


OUTCOME = Namespace("https://ekgf.org/ontology/outcome#")
PERSONA = Namespace("https://ekgf.org/ontology/persona#")
SH = Namespace("http://www.w3.org/ns/shacl#")
LINK = OUTCOME.contributesTo


class OutcomeTreeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ontology = turtle("ekgf-outcome.ttl")
        cls.shapes = cls.ontology + turtle("ekgf-use-case.ttl") + turtle("ekgf-claim.ttl")

    def tree(self, *links):
        data = Graph()
        for child, parent in links:
            data.add((child, LINK, parent))
            for node in (child, parent):
                data.add((node, RDF.type, OUTCOME.Outcome))
        return data

    def failures(self, data, inference="none"):
        _, report, text = validate(data, shacl_graph=self.shapes, ont_graph=self.shapes,
                                   inference=inference, do_owl_imports=False)
        for result in report.subjects(RDF.type, SH.ValidationResult):
            self.assertTrue(report.value(result, SH.resultMessage), text)
        return {(report.value(result, SH.focusNode), report.value(result, SH.sourceShape))
                for result in report.subjects(RDF.type, SH.ValidationResult)}

    def test_the_property_links_outcomes(self):
        self.assertIn((LINK, RDF.type, OWL.ObjectProperty), self.ontology)
        self.assertIn((LINK, RDF.type, OWL.IrreflexiveProperty), self.ontology)
        self.assertEqual(self.ontology.value(LINK, RDFS.domain), OUTCOME.Outcome)
        self.assertEqual(self.ontology.value(LINK, RDFS.range), OUTCOME.Outcome)
        # An outcome can contribute to several others.
        self.assertNotIn((LINK, RDF.type, OWL.FunctionalProperty), self.ontology)
        self.assertTrue(self.ontology.value(LINK, RDFS.label))
        self.assertTrue(self.ontology.value(LINK, RDFS.comment))
        self.assertIn((LINK, RDFS.isDefinedBy, OUTCOME[""]), self.ontology)

    def test_the_themes_of_the_ontology_are_the_tops(self):
        self.assertEqual(list(self.ontology.subject_objects(LINK)), [])

    def test_an_outcome_can_contribute_to_several_outcomes(self):
        data = self.tree((ID.goal, ID.theme), (ID.goal, ID.otherTheme), (ID.objective, ID.goal),
                         (ID.benefit, ID.objective))
        for inference in ("none", "rdfs"):
            with self.subTest(inference=inference):
                self.assertEqual(self.failures(data, inference), set())

    def test_cycles_are_reported_on_every_member(self):
        for links, members in (
            (((ID.a, ID.a),), {ID.a}),
            (((ID.a, ID.b), (ID.b, ID.c), (ID.c, ID.a)), {ID.a, ID.b, ID.c}),
        ):
            with self.subTest(members=members):
                self.assertEqual(self.failures(self.tree(*links)),
                                 {(member, OUTCOME.OutcomeAcyclicShape) for member in members})

    def test_an_outcome_contributes_to_an_outcome(self):
        for parent in (Literal("Resilience"), BNode(), ID.unknown):
            with self.subTest(parent=parent):
                data = Graph()
                data.add((ID.goal, RDF.type, OUTCOME.Outcome))
                data.add((ID.goal, LINK, parent))
                self.assertEqual(self.failures(data),
                                 {(ID.goal, OUTCOME.OutcomeValidParentShape)})
        persona = self.tree((ID.goal, ID.theme))
        persona.set((ID.theme, RDF.type, PERSONA.Persona))
        self.assertEqual(self.failures(persona), {(ID.goal, OUTCOME.OutcomeValidParentShape)})

    def test_the_new_shapes_are_documented(self):
        for name in ("OutcomeAcyclicShape", "OutcomeValidParentShape"):
            with self.subTest(shape=name):
                self.assertTrue(self.ontology.value(OUTCOME[name], RDFS.label))
                self.assertTrue(self.ontology.value(OUTCOME[name], RDFS.comment))
                self.assertIn(f"`{name}`", (ROOT / "docs/claims.md").read_text())
        self.assertIn("`outcome:contributesTo`", (ROOT / "docs/claims.md").read_text())
        self.assertIsNotNone(EX)


if __name__ == "__main__":
    unittest.main()
