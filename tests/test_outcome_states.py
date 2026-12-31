"""Every outcome that the Outcome Ontology defines has a recorded state."""

from pathlib import Path
import unittest
from uuid import UUID

from pyshacl import validate
from rdflib import Graph, Namespace, RDF, URIRef


ROOT = Path(__file__).resolve().parents[1]
ACHIEVEMENT = Namespace("https://ekgf.org/lifecycle/achievement#")
LIFECYCLE = Namespace("https://ekgf.org/ontology/lifecycle#")
OUTCOME = Namespace("https://ekgf.org/ontology/outcome#")


class OutcomeStateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.outcomes = Graph().parse(ROOT / "ekgf-outcome.ttl", format="turtle")
        cls.lifecycle = Graph().parse(ROOT / "ekgf-lifecycle.ttl", format="turtle")
        cls.states = Graph().parse(ROOT / "dataset/outcome-states.ttl", format="turtle")

    def current(self):
        return {outcome: self.states.value(occurrence, LIFECYCLE.currentState)
                for outcome, occurrence in self.states.subject_objects(LIFECYCLE.inState)}

    def test_themes_are_active_and_the_placeholder_is_a_draft(self):
        expected = {outcome: ACHIEVEMENT.Active
                    for outcome in self.outcomes.subjects(RDF.type, OUTCOME.Outcome)}
        expected[URIRef("urn:uuid:01a2cd7b-97f8-777b-9b02-449f48ca8805")] = ACHIEVEMENT.Draft
        self.assertEqual(self.current(), expected)

    def test_each_occurrence_has_its_own_uuid_urn(self):
        occurrences = list(self.states.objects(None, LIFECYCLE.inState))
        self.assertEqual(len(occurrences), len(set(occurrences)))
        for occurrence in occurrences:
            with self.subTest(occurrence=occurrence):
                self.assertEqual(UUID(str(occurrence)).urn, str(occurrence))

    def test_the_states_satisfy_the_lifecycle_shapes(self):
        data = self.outcomes + self.states
        for name in ("well-known-lifecycles", "lifecycle-bindings"):
            data.parse(ROOT / f"dataset/{name}.ttl", format="turtle")
        conforms, _, report = validate(data, shacl_graph=self.lifecycle)
        self.assertTrue(conforms, report)


if __name__ == "__main__":
    unittest.main()
