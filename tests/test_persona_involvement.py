"""A persona's involvement in a use case has an identity others can refer to."""

import re
import unittest

from owlrl import DeductiveClosure, OWLRL_Semantics
from pyshacl import validate
from rdflib import BNode, Graph, Literal, Namespace, RDF, RDFS, URIRef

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
        cls.story = turtle("ekgf-story.ttl")
        cls.guide = (ROOT / "docs/persona-involvement.md").read_text()
        cls.business, cls.background, cls.deployment = (
            Graph().parse(data=example, format="turtle")
            for example in re.findall(r"```turtle\n(.*?)```", cls.guide, re.DOTALL))
        cls.create, = re.findall(r"```sparql\n(.*?)```", cls.guide, re.DOTALL)

    def fixture(self, node=EX.involvement):
        data = Graph()
        data.add((node, RDF.type, PERSONA.UseCaseInvolvement))
        data.add((node, PERSONA.involvedPersona, EX.persona))
        data.add((EX.persona, RDF.type, PERSONA.Persona))
        data.add((EX.useCase, RDF.type, USE_CASE.UseCase))
        data.add((node, PERSONA.useCase, EX.useCase))
        return data

    def failures(self, data, inference="none"):
        _, report, _ = validate(data, shacl_graph=self.persona, ont_graph=self.ontology,
                                inference=inference, do_owl_imports=False)
        return {report.value(result, SH.sourceShape)
                for result in report.subjects(RDF.type, SH.ValidationResult)}

    def findings(self, data):
        """Every result of the Persona and Story shapes: focus, shape, severity and value."""
        _, report, _ = validate(data, shacl_graph=self.persona + self.story,
                                ont_graph=self.ontology + self.story, do_owl_imports=False)
        return sorted(((report.value(result, SH.focusNode), report.value(result, SH.sourceShape),
                        report.value(result, SH.resultSeverity), report.value(result, SH.value))
                       for result in report.subjects(RDF.type, SH.ValidationResult)), key=str)

    def play(self, data, story, persona, use_case):
        data.add((story, RDF.type, STORY.Story))
        data.add((story, STORY.playedBy, persona))
        data.add((story, STORY.partOfUseCase, use_case))
        data.add((persona, RDF.type, PERSONA.Persona))
        data.add((use_case, RDF.type, USE_CASE.UseCase))
        return data

    def reason(self, data):
        graph = self.ontology + self.story + data
        DeductiveClosure(OWLRL_Semantics).expand(graph)
        return graph

    def test_a_complete_involvement_is_valid(self):
        self.assertEqual(self.failures(self.fixture()), set())

    def test_an_involvement_has_an_iri(self):
        self.assertEqual(self.failures(self.fixture(node=BNode())),
                         {PERSONA.UseCaseInvolvementIriShape})

    def test_an_involvement_has_a_single_persona(self):
        data = self.fixture()
        data.add((EX.other, RDF.type, PERSONA.Persona))
        data.add((EX.involvement, PERSONA.involvedPersona, EX.other))
        self.assertEqual(self.failures(data), {PERSONA.UseCaseInvolvementSinglePersonaShape})
        for node in (Literal("persona"), BNode(), EX.unknown):
            with self.subTest(node=node):
                data = self.fixture()
                data.set((EX.involvement, PERSONA.involvedPersona, node))
                self.assertEqual(self.failures(data),
                                 {PERSONA.UseCaseInvolvementSinglePersonaShape})

    def test_an_involvement_has_a_single_use_case(self):
        data = self.fixture()
        data.add((EX.other, RDF.type, USE_CASE.UseCase))
        data.add((EX.involvement, PERSONA.useCase, EX.other))
        self.assertEqual(self.failures(data), {PERSONA.UseCaseInvolvementSingleUseCaseShape})

    def test_an_incomplete_involvement_is_accepted_and_reported(self):
        for link, shape in (
            (PERSONA.involvedPersona, PERSONA.UseCaseInvolvementMissingPersonaShape),
            (PERSONA.useCase, PERSONA.UseCaseInvolvementMissingUseCaseShape),
        ):
            with self.subTest(link=link):
                data = self.fixture()
                data.remove((EX.involvement, link, None))
                self.assertEqual(self.failures(data), {shape})
                self.assertEqual(self.findings(data), [(EX.involvement, shape, SH.Warning, None)])

    def test_incomplete_untyped_involvements_are_checked(self):
        for triple, missing in (
            ((EX.involvement, PERSONA.involvedPersona, EX.persona),
             PERSONA.UseCaseInvolvementMissingUseCaseShape),
            ((EX.involvement, PERSONA.useCase, EX.useCase),
             PERSONA.UseCaseInvolvementMissingPersonaShape),
        ):
            with self.subTest(triple=triple):
                data = Graph()
                data.add(triple)
                self.assertIn(missing, self.failures(data, inference="rdfs"))

    def test_the_direct_link_is_derived_and_does_not_invent_an_involvement(self):
        graph = self.reason(self.fixture())
        for triple in ((EX.persona, PERSONA.involvedInUseCase, EX.useCase),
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
        self.assertEqual(list(self.business.objects(None, DEPLOYMENT.securityRole)), [])
        involvement, = self.deployment.subjects(DEPLOYMENT.securityRole, None)
        self.assertIn((involvement, RDF.type, PERSONA.UseCaseInvolvement), self.business)

    def test_documented_examples_have_no_exceptions(self):
        self.assertEqual(self.findings(self.business), [])
        self.assertEqual(self.findings(self.business + self.background), [])

    def test_a_played_story_without_an_involvement_is_reported_once(self):
        data = self.play(Graph(), EX.story, EX.persona, EX.useCase)
        self.play(data, EX.secondStory, EX.persona, EX.useCase)
        expected = [(EX.persona, STORY.MissingUseCaseInvolvementShape, SH.Warning, EX.useCase)]
        self.assertEqual(self.findings(data), expected)
        # Also when a reasoner has already derived the direct link.
        data.add((EX.persona, PERSONA.involvedInUseCase, EX.useCase))
        self.assertEqual(self.findings(data), expected)
        self.assertEqual(self.findings(data + self.fixture()), [])

    def test_a_direct_link_without_an_involvement_is_reported(self):
        data = Graph()
        data.add((EX.persona, PERSONA.involvedInUseCase, EX.useCase))
        self.assertEqual(self.findings(data), [
            (EX.persona, STORY.MissingUseCaseInvolvementShape, SH.Warning, EX.useCase)])

    def test_an_involvement_in_another_use_case_does_not_count(self):
        data = self.play(self.fixture(), EX.story, EX.persona, EX.other)
        found = [row for row in self.findings(data)
                 if row[1] == STORY.MissingUseCaseInvolvementShape]
        self.assertEqual([row[3] for row in found], [EX.other])

    def test_a_background_stakeholder_is_only_asked_for_an_explanation(self):
        data = self.fixture()
        self.assertEqual(self.findings(data), [
            (EX.involvement, STORY.UnexplainedUseCaseInvolvementShape, SH.Info,
             EX.involvement)])
        data.add((EX.involvement, RDFS.comment, Literal("Approves changes.", lang="en")))
        self.assertEqual(self.findings(data), [])

    def test_a_story_of_a_more_general_persona_explains_an_involvement(self):
        data = self.play(self.fixture(), EX.story, EX.general, EX.useCase)
        data.add((EX.persona, PERSONA.isSubPersonaOf, EX.general))
        self.assertEqual({row[1] for row in self.findings(data)},
                         {STORY.MissingUseCaseInvolvementShape})
        self.assertEqual({row[0] for row in self.findings(data)}, {EX.general})

    def test_a_sub_persona_is_not_involved_because_it_can_play_a_story(self):
        data = self.play(Graph(), EX.story, EX.general, EX.useCase)
        data.add((EX.persona, PERSONA.isSubPersonaOf, EX.general))
        data.add((EX.persona, RDF.type, PERSONA.Persona))
        graph = self.reason(data)
        self.assertIn((EX.general, PERSONA.involvedInUseCase, EX.useCase), graph)
        self.assertNotIn((EX.persona, PERSONA.involvedInUseCase, EX.useCase), graph)
        self.assertEqual({row[0] for row in self.findings(data)}, {EX.general})
        self.assertEqual({row.persona for row in self.missing(data)}, {EX.general})

    def test_ownership_alone_asks_for_no_involvement(self):
        data = Graph()
        data.add((EX.persona, RDF.type, PERSONA.Persona))
        data.add((EX.useCase, RDF.type, USE_CASE.UseCase))
        data.add((EX.persona, PERSONA.partOfUseCase, EX.useCase))
        self.assertEqual(self.findings(data), [])

    def test_early_data_without_links_is_not_reported_as_a_missing_involvement(self):
        data = Graph()
        data.add((EX.story, STORY.playedBy, EX.persona))
        data.add((EX.other, STORY.partOfUseCase, EX.useCase))
        data.add((EX.useCase, RDF.type, USE_CASE.UseCase))
        self.assertEqual(self.findings(data), [])
        self.assertEqual(len(data.query(self.create).graph), 0)

    def missing(self, data):
        """The involvements that the documented query creates."""
        return data.query(self.create).graph.query("""
            PREFIX persona: <https://ekgf.org/ontology/persona#>
            SELECT ?involvement ?persona ?useCase WHERE {
                ?involvement a persona:UseCaseInvolvement ;
                    persona:involvedPersona ?persona ; persona:useCase ?useCase .
            }""")

    def test_the_creation_query_adds_each_missing_involvement_once(self):
        data = self.play(self.fixture(), EX.covered, EX.persona, EX.useCase)
        self.play(data, EX.first, EX.reviewer, EX.useCase)
        self.play(data, EX.second, EX.reviewer, EX.useCase)
        self.play(data, EX.third, EX.reviewer, EX.other)
        data.add((EX.director, PERSONA.involvedInUseCase, EX.useCase))
        data.add((EX.director, RDF.type, PERSONA.Persona))
        rows = list(self.missing(data))
        self.assertEqual({(row.persona, row.useCase) for row in rows},
                         {(EX.reviewer, EX.useCase), (EX.reviewer, EX.other),
                          (EX.director, EX.useCase)})
        self.assertEqual(len(rows), 3)
        self.assertEqual(len({row.involvement for row in rows}), 3)
        self.assertEqual({row.involvement for row in rows},
                         {row.involvement for row in self.missing(data)})
        created = data.query(self.create).graph
        self.assertEqual(len(created), 9)
        self.assertEqual(len((data + created).query(self.create).graph), 0)
        # The direct link does not say why the director is involved.
        director, = (row.involvement for row in rows if row.persona == EX.director)
        self.assertEqual(self.findings(data + created), [
            (director, STORY.UnexplainedUseCaseInvolvementShape, SH.Info, director)])

    def test_the_guide_lists_every_exception_with_its_severity(self):
        shapes = self.persona + self.story
        listed = re.findall(r"^\| `(\w+)` \| (\w+) \|", self.guide, re.MULTILINE)
        self.assertEqual({name for name, _ in listed},
                         {"UseCaseInvolvementIriShape", "UseCaseInvolvementSinglePersonaShape",
                          "UseCaseInvolvementSingleUseCaseShape",
                          "UseCaseInvolvementMissingPersonaShape",
                          "UseCaseInvolvementMissingUseCaseShape",
                          "MissingUseCaseInvolvementShape", "UnexplainedUseCaseInvolvementShape",
                          "StoryAvailablePersonaShape"})
        for name, severity in listed:
            with self.subTest(name=name):
                shape, = {node for node in shapes.subjects(RDF.type, None)
                          if str(node).endswith("#" + name)}
                self.assertEqual(shapes.value(shape, SH.severity, default=SH.Violation),
                                 SH[severity])

    def test_persona_ontology_defines_no_security_role(self):
        for term in set(self.persona.subjects()):
            if isinstance(term, URIRef):
                self.assertNotIn("role", str(term).rpartition("#")[2].lower())


if __name__ == "__main__":
    unittest.main()
