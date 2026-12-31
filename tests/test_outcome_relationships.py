"""Use-case contributions have identities independent of their shared outcomes."""

from pathlib import Path
import re
import unittest

from owlrl import DeductiveClosure, OWLRL_Semantics
from pyshacl import validate
from rdflib import BNode, Dataset, Graph, Literal, Namespace, OWL, RDF, RDFS, URIRef

from ekgid import ID


ROOT = Path(__file__).resolve().parents[1]
OUTCOME = Namespace("https://ekgf.org/ontology/outcome#")
USE_CASE = Namespace("https://ekgf.org/ontology/use-case#")
STORY = Namespace("https://ekgf.org/ontology/story#")
SH = Namespace("http://www.w3.org/ns/shacl#")
ANNOTATION = Namespace("https://ekgf.org/ontology/annotation#")
EX = Namespace("https://example.test/")
RELATIONSHIP = URIRef("urn:uuid:fa48a552-6f45-4f01-872e-0146622295d6")
OTHER_RELATIONSHIP = URIRef("urn:uuid:4fabf150-e1e0-4414-91a7-11b31f92d3ad")
ERROR = URIRef("http://www.daml.org/2002/03/agents/agent-ont#error")


class OutcomeRelationshipTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.outcome = Graph().parse(ROOT / "ekgf-outcome.ttl", format="turtle")
        cls.use_case = Graph().parse(ROOT / "ekgf-use-case.ttl", format="turtle")
        cls.ontology = cls.outcome + cls.use_case

    def fixture(self, relationship=RELATIONSHIP):
        data = Graph()
        data.add((relationship, RDF.type, OUTCOME.OutcomeRelationship))
        data.add((ID.useCase, RDF.type, USE_CASE.UseCase))
        data.add((ID.outcome, RDF.type, OUTCOME.Outcome))
        data.add((relationship, OUTCOME.useCase, ID.useCase))
        data.add((relationship, OUTCOME.targetOutcome, ID.outcome))
        return data

    def assert_valid(self, data, expected=True, inference="rdfs", **options):
        conforms, _, report = validate(
            data, shacl_graph=self.outcome, ont_graph=self.ontology,
            inference=inference, do_owl_imports=False, **options,
        )
        self.assertEqual(conforms, expected, report)

    def reason(self, data):
        graph = self.ontology + data
        DeductiveClosure(OWLRL_Semantics).expand(graph)
        return graph

    def test_relationship_class_and_endpoint_cardinalities_are_declared(self):
        self.assertIn((OUTCOME.OutcomeRelationship, RDF.type, OWL.Class), self.outcome)
        self.assertIn((OUTCOME.OutcomeRelationship, RDFS.subClassOf,
                       OUTCOME.OutcomeContribution), self.outcome)
        for kind, predicate in ((OUTCOME.OutcomeRelationship, OUTCOME.useCase),
                                (OUTCOME.OutcomeContribution, OUTCOME.targetOutcome)):
            restrictions = set(self.outcome.objects(kind, RDFS.subClassOf))
            with self.subTest(predicate=predicate):
                self.assertTrue(any(
                    (node, OWL.onProperty, predicate) in self.outcome
                    and any(int(value) == 1 for value in
                            self.outcome.objects(node, OWL.cardinality))
                    for node in restrictions
                ))

    def test_reasoning_infers_endpoint_types_and_summary(self):
        data = self.fixture()
        self.assert_valid(data, inference="none")
        data.remove((None, RDF.type, None))
        graph = self.reason(data)
        for triple in (
            (RELATIONSHIP, RDF.type, OUTCOME.OutcomeRelationship),
            (ID.useCase, RDF.type, USE_CASE.UseCase),
            (ID.outcome, RDF.type, OUTCOME.Outcome),
            (ID.useCase, OUTCOME.hasOutcome, ID.outcome),
        ):
            self.assertIn(triple, graph)
        self.assertFalse(list(graph.objects(None, ERROR)))
        self.assert_valid(data)

    def test_missing_endpoints_fail_for_instances_subclasses_and_predicate_targets(self):
        for kind in (OUTCOME.OutcomeRelationship, EX.SpecialContribution):
            for missing in (OUTCOME.useCase, OUTCOME.targetOutcome):
                with self.subTest(kind=kind, missing=missing):
                    data = self.fixture()
                    data.set((RELATIONSHIP, RDF.type, kind))
                    data.add((EX.SpecialContribution, RDFS.subClassOf,
                              OUTCOME.OutcomeRelationship))
                    data.remove((RELATIONSHIP, missing, None))
                    self.assert_valid(data, False)
        for predicate, obj in (
            (OUTCOME.useCase, ID.useCase),
            (OUTCOME.targetOutcome, ID.outcome),
            (OUTCOME.contributionDescription, Literal("A contribution")),
        ):
            with self.subTest(predicate=predicate):
                data = Graph()
                data.add((RELATIONSHIP, predicate, obj))
                self.assert_valid(data, False, inference="none")

    def test_multiple_source_terms_fail(self):
        data = self.fixture()
        data.add((ID.otherUseCase, RDF.type, USE_CASE.UseCase))
        data.add((RELATIONSHIP, OUTCOME.useCase, ID.otherUseCase))
        self.assert_valid(data, False, inference="none")

    def test_multiple_target_terms_fail_before_identity_reasoning(self):
        data = self.fixture()
        data.add((ID.otherOutcome, RDF.type, OUTCOME.Outcome))
        data.add((RELATIONSHIP, OUTCOME.targetOutcome, ID.otherOutcome))
        self.assert_valid(data, False, inference="none")

    def test_relationship_has_a_uuid_urn_identity(self):
        for node in (BNode(), Literal("relationship"), EX.relationship,
                     URIRef("urn:uuid:not-a-uuid")):
            with self.subTest(node=node):
                data = Graph()
                for subject, predicate, obj in self.fixture():
                    data.add((node if subject == RELATIONSHIP else subject,
                              predicate, obj))
                self.assert_valid(data, False)

    def test_endpoint_values_must_be_iris_of_the_expected_class(self):
        for predicate in (OUTCOME.useCase, OUTCOME.targetOutcome):
            for node in (BNode(), Literal("endpoint"), EX.untyped):
                with self.subTest(predicate=predicate, node=node):
                    data = self.fixture()
                    data.set((RELATIONSHIP, predicate, node))
                    self.assert_valid(data, False, inference="none")

    def test_relationship_is_disjoint_from_source_and_target_roles(self):
        for kind in (OUTCOME.Outcome, USE_CASE.UseCase):
            with self.subTest(kind=kind):
                # An EKGID, so that only the two roles are wrong.
                data = self.fixture(ID.relationship)
                data.add((ID.relationship, RDF.type, kind))
                self.assert_valid(data, False)
                self.assertTrue(list(self.reason(data).objects(None, ERROR)))

    def test_shared_endpoints_and_repeated_pairs_do_not_merge_relationships(self):
        for same_source, same_target in ((True, False), (False, True), (True, True)):
            with self.subTest(same_source=same_source, same_target=same_target):
                data = self.fixture()
                source = ID.useCase if same_source else ID.otherUseCase
                target = ID.outcome if same_target else ID.otherOutcome
                data.add((OTHER_RELATIONSHIP, RDF.type, OUTCOME.OutcomeRelationship))
                data.add((OTHER_RELATIONSHIP, OUTCOME.useCase, source))
                data.add((OTHER_RELATIONSHIP, OUTCOME.targetOutcome, target))
                data.add((source, RDF.type, USE_CASE.UseCase))
                data.add((target, RDF.type, OUTCOME.Outcome))
                data.add((RELATIONSHIP, OUTCOME.contributionDescription,
                          Literal("A first contribution", lang="en")))
                data.add((OTHER_RELATIONSHIP, OUTCOME.contributionDescription,
                          Literal("A separate contribution", lang="en")))
                data.add((RELATIONSHIP, OWL.differentFrom, OTHER_RELATIONSHIP))
                self.assert_valid(data)
                graph = self.reason(data)
                for first, second in ((RELATIONSHIP, OTHER_RELATIONSHIP),
                                      (ID.useCase, ID.otherUseCase),
                                      (ID.outcome, ID.otherOutcome)):
                    self.assertNotIn((first, OWL.sameAs, second), graph)
                self.assertFalse(list(graph.objects(None, ERROR)))

    def test_owl_reports_explicitly_distinct_conflicting_endpoints(self):
        for predicate, other in ((OUTCOME.useCase, ID.otherUseCase),
                                 (OUTCOME.targetOutcome, ID.otherOutcome)):
            with self.subTest(predicate=predicate):
                data = self.fixture()
                original = data.value(RELATIONSHIP, predicate)
                data.add((RELATIONSHIP, predicate, other))
                data.add((original, OWL.differentFrom, other))
                self.assertTrue(list(self.reason(data).objects(None, ERROR)))

    def test_description_is_optional_multilingual_and_nonblank_text(self):
        data = self.fixture()
        self.assert_valid(data)
        for description in (Literal("Cuts handling time", lang="en"),
                            Literal("Verkort de verwerkingstijd", lang="nl")):
            data.add((RELATIONSHIP, OUTCOME.contributionDescription, description))
        self.assert_valid(data)
        for invalid in (Literal(""), Literal(" \n\t"), Literal(7), EX.description):
            with self.subTest(invalid=invalid):
                data = self.fixture()
                data.add((RELATIONSHIP, OUTCOME.contributionDescription, invalid))
                self.assert_valid(data, False)

    def test_outcome_priority_stays_on_the_outcome(self):
        data = self.fixture()
        data.add((ID.outcome, OUTCOME.priority, Literal(1)))
        self.assert_valid(data)
        data.add((RELATIONSHIP, OUTCOME.priority, Literal(2)))
        self.assert_valid(data, False)
        self.assertTrue(list(self.reason(data).objects(None, ERROR)))

    def test_parentage_and_reuse_do_not_inherit_outcomes_or_assert_ownership(self):
        data = self.fixture()
        data.add((ID.child, USE_CASE.partOf, ID.useCase))
        data.add((ID.reused, USE_CASE.usedIn, ID.useCase))
        graph = self.reason(data)
        for node in (ID.child, ID.reused):
            self.assertEqual(list(graph.subjects(OUTCOME.useCase, node)), [])
            self.assertEqual(list(graph.objects(node, OUTCOME.hasOutcome)), [])
        self.assertEqual(set(graph.subject_objects(USE_CASE.attachedTo)),
                         {(RELATIONSHIP, ID.useCase), (ID.child, ID.useCase),
                          (ID.reused, ID.useCase)})
        for predicate in (USE_CASE.ownsOutcome, OUTCOME.isOutcomeOwnedBy):
            self.assertEqual(list(graph.triples((None, predicate, None))), [])

    def test_direct_summaries_and_story_contributions_do_not_invent_relationships(self):
        data = Graph()
        data.add((ID.useCase, OUTCOME.hasOutcome, ID.outcome))
        data.add((EX.resource, OUTCOME.hasOutcome, ID.outcome))
        data.add((ID.story, STORY.contributesTo, ID.outcome))
        graph = self.reason(data)
        self.assertEqual(list(graph.subjects(RDF.type, OUTCOME.OutcomeRelationship)), [])
        self.assert_valid(data)

    def test_snapshot_context_counts_distinct_endpoint_terms(self):
        dataset = Dataset()
        merged = Graph()
        for name, source in ((EX.firstSnapshot, ID.firstVersion),
                             (EX.secondSnapshot, ID.secondVersion)):
            snapshot = dataset.graph(name)
            snapshot += self.fixture()
            snapshot.set((RELATIONSHIP, OUTCOME.useCase, source))
            snapshot.add((source, RDF.type, USE_CASE.UseCase))
            self.assert_valid(snapshot)
            merged += snapshot
        self.assert_valid(merged, False)

    def test_validators_are_registered_bound_and_pass_shacl_meta_validation(self):
        self.assertIn((OUTCOME.OutcomeRelationshipShape, RDF.type, SH.NodeShape), self.outcome)
        self.assertIn((URIRef(str(OUTCOME)), RDF.type, SH.ShapesGraph), self.outcome)
        self.assert_valid(self.fixture(), meta_shacl=True)

    def test_new_terms_have_english_markdown_explanations(self):
        for term in (URIRef(str(OUTCOME)), OUTCOME.OutcomeRelationship,
                     OUTCOME.useCase, OUTCOME.targetOutcome,
                     OUTCOME.contributionDescription, OUTCOME.OutcomeRelationshipShape,
                     OUTCOME.hasOutcome):
            with self.subTest(term=term):
                self.assertTrue(any(
                    isinstance(value, Literal) and value.language == "en"
                    and len(str(value)) > 100
                    for value in self.ontology.objects(term, ANNOTATION.markdownDescription)
                ))

    def test_documented_examples_validate_and_query_contributions(self):
        text = (ROOT / "docs/outcome-relationships.md").read_text()
        example, = re.findall(r"```turtle\n(.*?)```", text, re.DOTALL)
        data = Graph().parse(data=example, format="turtle")
        self.assert_valid(data)
        query, = re.findall(r"```sparql\n(.*?)```", text, re.DOTALL)
        rows = list(data.query(query))
        self.assertEqual(len(rows), 2)
        self.assertEqual({row.useCase for row in rows}, {ID.caseReview, ID.caseIntake})
        self.assertEqual({row.outcome for row in rows}, {ID.shorterHandlingTime})
        self.assertTrue(all(str(row.contribution).strip() for row in rows))
        graph = self.reason(data)
        for row in rows:
            self.assertIn((row.useCase, OUTCOME.hasOutcome, row.outcome), graph)


if __name__ == "__main__":
    unittest.main()
