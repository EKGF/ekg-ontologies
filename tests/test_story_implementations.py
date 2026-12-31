"""Story implementations have one owner in each validated version context."""

from pathlib import Path
import unittest

from owlrl import DeductiveClosure, OWLRL_Semantics
from pyshacl import validate
from rdflib import Dataset, Graph, Literal, Namespace, RDF, URIRef
from rdflib.namespace import OWL

from ekgid import ID
from story_data import in_use_case


ROOT = Path(__file__).resolve().parents[1]
STORY = Namespace("https://ekgf.org/ontology/story#")
EX = Namespace("https://example.test/")
ERROR = URIRef("http://www.daml.org/2002/03/agents/agent-ont#error")


class StoryImplementationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ontology = Graph().parse(ROOT / "ekgf-story.ttl", format="turtle")

    def reason(self, data):
        graph = self.ontology + data
        DeductiveClosure(OWLRL_Semantics).expand(graph)
        return graph

    def assert_valid(self, data, expected=True, inference="rdfs"):
        conforms, _, report = validate(
            in_use_case(data), shacl_graph=self.ontology, ont_graph=self.ontology,
            inference=inference,
        )
        self.assertEqual(conforms, expected, report)

    def fixture(self):
        graph = Graph()
        graph.add((ID.story, RDF.type, STORY.Story))
        graph.add((EX.implementation, RDF.type, STORY.StoryImplementation))
        return graph

    def test_the_relationship_infers_its_endpoint_types(self):
        data = Graph()
        data.add((ID.story, STORY.implementedBy, EX.implementation))
        self.assert_valid(data)
        graph = self.reason(data)
        self.assertIn((ID.story, RDF.type, STORY.Story), graph)
        self.assertIn((EX.implementation, RDF.type, STORY.StoryImplementation), graph)
        self.assertFalse(list(graph.objects(None, ERROR)))

    def test_one_story_can_have_zero_or_several_distinct_implementations(self):
        data = Graph()
        data.add((ID.story, RDF.type, STORY.Story))
        self.assert_valid(data)
        for implementation in (EX.firstImplementation, EX.secondImplementation):
            data.add((ID.story, STORY.implementedBy, implementation))
        data.add((EX.firstImplementation, OWL.differentFrom,
                  EX.secondImplementation))
        self.assert_valid(data)
        graph = self.reason(data)
        self.assertNotIn((EX.firstImplementation, OWL.sameAs,
                          EX.secondImplementation), graph)
        self.assertFalse(list(graph.objects(None, ERROR)))

    def test_owl_rejects_two_explicitly_distinct_owners(self):
        data = Graph()
        data.add((ID.firstStory, STORY.implementedBy, EX.implementation))
        data.add((ID.secondStory, STORY.implementedBy, EX.implementation))
        data.add((ID.firstStory, OWL.differentFrom, ID.secondStory))
        self.assertTrue(list(self.reason(data).objects(None, ERROR)))

    def test_missing_owner_is_rejected_for_base_class_and_subclasses(self):
        for kind in (STORY.StoryImplementation, STORY.NamedStatementImplementation,
                     STORY.ApiProxyImplementation, STORY.WorkflowImplementation,
                     STORY.AgentJobImplementation):
            with self.subTest(kind=kind):
                data = Graph()
                data.add((EX.implementation, RDF.type, kind))
                self.assert_valid(data, False)

    def test_implementation_metadata_cannot_bypass_missing_owner_validation(self):
        data = Graph()
        data.add((EX.implementation, STORY.implementationType, Literal("NamedStatement")))
        self.assert_valid(data, False, inference="none")

    def test_multiple_owners_are_rejected(self):
        data = self.fixture()
        data.remove((EX.implementation, RDF.type, None))
        data.add((ID.otherStory, RDF.type, STORY.Story))
        data.add((ID.story, STORY.implementedBy, EX.implementation))
        self.assert_valid(data, inference="none")
        data.add((ID.otherStory, STORY.implementedBy, EX.implementation))
        # Predicate targets must enforce ownership before type inference.
        self.assert_valid(data, False, inference="none")

    def test_literal_implementation_is_rejected(self):
        data = self.fixture()
        data.add((ID.story, STORY.implementedBy, Literal("implementation")))
        self.assert_valid(data, False)

    def test_retired_has_implementation_is_rejected_even_with_a_canonical_link(self):
        self.assertNotIn((STORY.hasImplementation, RDF.type, OWL.ObjectProperty),
                         self.ontology)
        for with_canonical in (False, True):
            with self.subTest(with_canonical=with_canonical):
                data = self.fixture()
                data.add((ID.story, STORY.hasImplementation, EX.implementation))
                if with_canonical:
                    data.add((ID.story, STORY.implementedBy, EX.implementation))
                self.assert_valid(data, False)

    def test_snapshot_scope_and_repeated_story_identity(self):
        for same_story in (False, True):
            with self.subTest(same_story=same_story):
                dataset = Dataset()
                merged = Graph()
                for name, owner in ((EX.firstSnapshot, ID.firstStory),
                                    (EX.secondSnapshot,
                                     ID.firstStory if same_story else ID.secondStory)):
                    snapshot = dataset.graph(name)
                    snapshot.add((owner, RDF.type, STORY.Story))
                    snapshot.add((EX.implementation, RDF.type, STORY.StoryImplementation))
                    snapshot.add((owner, STORY.implementedBy, EX.implementation))
                    self.assert_valid(snapshot)
                    merged += snapshot
                self.assert_valid(merged, same_story)


if __name__ == "__main__":
    unittest.main()
