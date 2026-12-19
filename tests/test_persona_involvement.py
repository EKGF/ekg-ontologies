"""A persona's involvement in a use case has an identity others can refer to."""

import re
import unittest

from owlrl import DeductiveClosure, OWLRL_Semantics
from pyshacl import validate
from rdflib import BNode, Graph, Literal, Namespace, RDF, URIRef

from test_governance_registry import ERROR, EX, ROOT, turtle


PERSONA = Namespace("https://ekgf.org/ontology/persona#")
USE_CASE = Namespace("https://ekgf.org/ontology/use-case#")
STORY = Namespace("https://ekgf.org/ontology/story#")
DEPLOYMENT = Namespace("https://example.test/ontology/deployment#")
SH = Namespace("http://www.w3.org/ns/shacl#")


class PersonaInvolvementTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.persona = turtle("ekgf-persona.ttl")
        cls.ontology = cls.persona + turtle("ekgf-use-case.ttl")
        guide = (ROOT / "docs/persona-involvement.md").read_text()
        cls.business, cls.deployment = (
            Graph().parse(data=example, format="turtle")
            for example in re.findall(r"```turtle\n(.*?)```", guide, re.DOTALL))
        cls.query, = re.findall(r"```sparql\n(.*?)```", guide, re.DOTALL)

    def fixture(self, forward=False, node=EX.involvement):
        data = Graph()
        data.add((node, RDF.type, PERSONA.UseCaseInvolvement))
        data.add((node, PERSONA.involvedPersona, EX.persona))
        data.add((EX.persona, RDF.type, PERSONA.Persona))
        data.add((EX.useCase, RDF.type, USE_CASE.UseCase))
        data.add((EX.useCase, PERSONA.hasInvolvement, node) if forward
                 else (node, PERSONA.useCase, EX.useCase))
        return data

    def failures(self, data, inference="none"):
        _, report, _ = validate(data, shacl_graph=self.persona, ont_graph=self.ontology,
                                inference=inference, do_owl_imports=False)
        return {report.value(result, SH.sourceShape)
                for result in report.subjects(RDF.type, SH.ValidationResult)}

    def reason(self, data):
        graph = self.ontology + data
        DeductiveClosure(OWLRL_Semantics).expand(graph)
        return graph

    def test_either_direction_is_valid_and_both_count_once(self):
        for forward in (False, True):
            with self.subTest(forward=forward):
                self.assertEqual(self.failures(self.fixture(forward)), set())
        self.assertEqual(self.failures(self.fixture() + self.fixture(forward=True)), set())

    def test_an_involvement_has_an_iri(self):
        self.assertEqual(self.failures(self.fixture(node=BNode())),
                         {PERSONA.UseCaseInvolvementIriShape})

    def test_an_involvement_has_a_single_persona(self):
        data = self.fixture()
        data.add((EX.other, RDF.type, PERSONA.Persona))
        data.add((EX.involvement, PERSONA.involvedPersona, EX.other))
        self.assertEqual(self.failures(data), {PERSONA.UseCaseInvolvementSinglePersonaShape})
        for node in (None, Literal("persona"), BNode(), EX.unknown):
            with self.subTest(node=node):
                data = self.fixture()
                data.remove((EX.involvement, PERSONA.involvedPersona, None))
                if node is not None:
                    data.add((EX.involvement, PERSONA.involvedPersona, node))
                self.assertEqual(self.failures(data),
                                 {PERSONA.UseCaseInvolvementSinglePersonaShape})

    def test_an_involvement_has_a_single_use_case(self):
        for forward in (False, True):
            with self.subTest(forward=forward):
                data = self.fixture()
                data.add((EX.other, RDF.type, USE_CASE.UseCase))
                data.add((EX.other, PERSONA.hasInvolvement, EX.involvement) if forward
                         else (EX.involvement, PERSONA.useCase, EX.other))
                self.assertEqual(self.failures(data),
                                 {PERSONA.UseCaseInvolvementSingleUseCaseShape})
        data = self.fixture()
        data.remove((EX.involvement, PERSONA.useCase, None))
        self.assertEqual(self.failures(data), {PERSONA.UseCaseInvolvementSingleUseCaseShape})

    def test_incomplete_untyped_involvements_are_checked(self):
        for triple, missing in (
            ((EX.involvement, PERSONA.involvedPersona, EX.persona),
             PERSONA.UseCaseInvolvementSingleUseCaseShape),
            ((EX.useCase, PERSONA.hasInvolvement, EX.involvement),
             PERSONA.UseCaseInvolvementSinglePersonaShape),
        ):
            with self.subTest(triple=triple):
                data = Graph()
                data.add(triple)
                self.assertIn(missing, self.failures(data, inference="rdfs"))

    def test_the_direct_link_is_derived_and_does_not_invent_an_involvement(self):
        for forward in (False, True):
            with self.subTest(forward=forward):
                graph = self.reason(self.fixture(forward))
                for triple in ((EX.useCase, PERSONA.involvesPersona, EX.persona),
                               (EX.persona, PERSONA.involvedInUseCase, EX.useCase),
                               (EX.involvement, USE_CASE.attachedTo, EX.useCase)):
                    self.assertIn(triple, graph)
                self.assertFalse(list(graph.objects(None, ERROR)))
        data = Graph()
        data.add((EX.persona, PERSONA.involvedInUseCase, EX.useCase))
        self.assertEqual(list(self.reason(data).subjects(RDF.type, PERSONA.UseCaseInvolvement)), [])

    def test_an_involvement_is_neither_a_persona_nor_a_use_case(self):
        for kind in (PERSONA.Persona, USE_CASE.UseCase):
            with self.subTest(kind=kind):
                data = self.fixture()
                data.add((EX.involvement, RDF.type, kind))
                self.assertTrue(list(self.reason(data).objects(None, ERROR)))

    def test_documented_deployment_details_stay_outside_the_business_data(self):
        self.assertEqual(self.failures(self.business), set())
        self.assertEqual(self.failures(self.business + self.deployment), set())
        involvement, = self.business.subjects(RDF.type, PERSONA.UseCaseInvolvement)
        self.assertEqual(list(self.business.objects(involvement, DEPLOYMENT.securityRole)), [])
        self.assertEqual(list(self.deployment.objects(involvement, DEPLOYMENT.securityRole)),
                         [EX.caseReviewApproverRole])

    def test_documented_query_finds_pairs_without_an_involvement(self):
        data = Graph()
        data += self.business
        self.assertEqual(list(data.query(self.query)), [])
        for story, persona in ((EX.covered, EX.reviewer), (EX.uncovered, EX.auditor)):
            data.add((story, STORY.playedBy, persona))
            data.add((story, STORY.partOfUseCase, EX.caseReview))
        data.add((EX.manager, PERSONA.involvedInUseCase, EX.caseReview))
        data.add((EX.caseReview, PERSONA.involvesPersona, EX.clerk))
        self.assertEqual({(row.persona, row.useCase) for row in data.query(self.query)},
                         {(EX.auditor, EX.caseReview), (EX.manager, EX.caseReview),
                          (EX.clerk, EX.caseReview)})

    def test_persona_ontology_defines_no_security_role(self):
        for term in set(self.persona.subjects()):
            if isinstance(term, URIRef):
                self.assertNotIn("role", str(term).rpartition("#")[2].lower())


if __name__ == "__main__":
    unittest.main()
