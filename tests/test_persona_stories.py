"""Personas take part in use cases by playing stories."""

import re
import unittest

from owlrl import DeductiveClosure, OWLRL_Semantics
from pyshacl import validate
from rdflib import Graph, Namespace, RDF

from ekgid import ID
from test_governance_registry import ERROR, EX, ROOT, turtle


PERSONA = Namespace("https://ekgf.org/ontology/persona#")
STORY = Namespace("https://ekgf.org/ontology/story#")
USE_CASE = Namespace("https://ekgf.org/ontology/use-case#")
SH = Namespace("http://www.w3.org/ns/shacl#")


class PersonaStoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.story = turtle("ekgf-story.ttl")
        cls.ontology = cls.story + turtle("ekgf-persona.ttl") + turtle("ekgf-use-case.ttl")
        guide = (ROOT / "docs/persona-stories.md").read_text()
        example, = re.findall(r"```turtle\n(.*?)```", guide, re.DOTALL)
        cls.query, = re.findall(r"```sparql\n(.*?)```", guide, re.DOTALL)
        cls.example = Graph().parse(data=example, format="turtle")

    def failures(self, data):
        _, report, _ = validate(data, shacl_graph=self.story, do_owl_imports=False)
        # The involvements themselves are tested in test_persona_involvement.py.
        found = {(report.value(result, SH.focusNode), report.value(result, SH.sourceShape))
                 for result in report.subjects(RDF.type, SH.ValidationResult)}
        return {(focus, shape) for focus, shape in found
                if shape not in (STORY.MissingUseCaseInvolvementShape,
                                 STORY.UnexplainedUseCaseInvolvementShape)}

    def reason(self, data):
        graph = self.ontology + data
        DeductiveClosure(OWLRL_Semantics).expand(graph)
        return graph

    def test_playing_a_story_is_involvement_in_its_use_case(self):
        data = Graph()
        data.add((ID.story, STORY.playedBy, ID.persona))
        data.add((ID.story, STORY.partOfUseCase, ID.useCase))
        graph = self.reason(data)
        self.assertIn((ID.persona, PERSONA.involvedInUseCase, ID.useCase), graph)
        self.assertNotIn((ID.persona, PERSONA.partOfUseCase, ID.useCase), graph)
        self.assertEqual(list(graph.subjects(RDF.type, PERSONA.UseCaseInvolvement)), [])
        self.assertFalse(list(graph.objects(None, ERROR)))

    def test_involvement_invents_no_story(self):
        data = Graph()
        data.add((ID.persona, PERSONA.involvedInUseCase, ID.useCase))
        self.assertEqual(list(self.reason(data).subjects(STORY.playedBy, ID.persona)), [])

    def test_a_story_uses_an_owned_or_inherited_persona(self):
        self.assertTrue(validate(self.example, shacl_graph=self.story, do_owl_imports=False)[0])
        for persona, expected in (
            (ID.seniorReviewer, set()), (ID.reviewer, set()), (ID.employee, set()),
            (ID.trader, {(ID.approveLoan, STORY.StoryAvailablePersonaShape)}),
        ):
            with self.subTest(persona=persona):
                data = Graph()
                data += self.example
                data.add((ID.trader, PERSONA.partOfUseCase, ID.trading))
                data.set((ID.approveLoan, STORY.playedBy, persona))
                self.assertEqual(self.failures(data), expected)

    def test_a_persona_from_a_use_case_below_is_not_available(self):
        data = Graph()
        data += self.example
        data.set((ID.reviewApplication, STORY.playedBy, ID.seniorReviewer))
        self.assertEqual(self.failures(data),
                         {(ID.reviewApplication, STORY.StoryAvailablePersonaShape)})

    def test_an_unavailable_persona_is_accepted_and_reported(self):
        self.assertEqual(self.story.value(STORY.StoryAvailablePersonaShape, SH.severity),
                         SH.Warning)

    def test_a_persona_without_an_owner_is_not_checked(self):
        data = Graph()
        data += self.example
        data.set((ID.approveLoan, STORY.playedBy, ID.auditor))
        self.assertEqual(self.failures(data), set())

    def test_documented_query_finds_stories_of_more_general_personas_too(self):
        for persona, expected in (
            (ID.employee, {ID.reportConflict}),
            (ID.reviewer, {ID.reportConflict, ID.reviewApplication}),
            (ID.seniorReviewer, {ID.reportConflict, ID.reviewApplication, ID.approveLoan}),
        ):
            with self.subTest(persona=persona):
                rows = self.example.query(self.query, initBindings={"persona": persona})
                self.assertEqual({row.story for row in rows}, expected)


if __name__ == "__main__":
    unittest.main()
