"""Personas take part in use cases by playing stories."""

import re
import unittest

from owlrl import DeductiveClosure, OWLRL_Semantics
from pyshacl import validate
from rdflib import Graph, Namespace, RDF
from rdflib.namespace import OWL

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
        return {(report.value(result, SH.focusNode), report.value(result, SH.sourceShape))
                for result in report.subjects(RDF.type, SH.ValidationResult)}

    def reason(self, data):
        graph = self.ontology + data
        DeductiveClosure(OWLRL_Semantics).expand(graph)
        return graph

    def test_plays_is_the_inverse_of_played_by(self):
        self.assertIn((STORY.plays, OWL.inverseOf, STORY.playedBy), self.story)
        for triple, inverse in (
            ((EX.story, STORY.playedBy, EX.persona), (EX.persona, STORY.plays, EX.story)),
            ((EX.persona, STORY.plays, EX.story), (EX.story, STORY.playedBy, EX.persona)),
        ):
            with self.subTest(triple=triple):
                data = Graph()
                data.add(triple)
                self.assertIn(inverse, self.reason(data))

    def test_playing_a_story_is_involvement_in_its_use_case(self):
        data = Graph()
        data.add((EX.story, STORY.playedBy, EX.persona))
        data.add((EX.story, STORY.partOfUseCase, EX.useCase))
        graph = self.reason(data)
        self.assertIn((EX.persona, PERSONA.involvedInUseCase, EX.useCase), graph)
        self.assertIn((EX.useCase, PERSONA.involvesPersona, EX.persona), graph)
        self.assertNotIn((EX.persona, PERSONA.partOfUseCase, EX.useCase), graph)
        self.assertEqual(list(graph.subjects(RDF.type, PERSONA.UseCaseInvolvement)), [])
        self.assertFalse(list(graph.objects(None, ERROR)))

    def test_involvement_invents_no_story(self):
        data = Graph()
        data.add((EX.persona, PERSONA.involvedInUseCase, EX.useCase))
        self.assertEqual(list(self.reason(data).objects(EX.persona, STORY.plays)), [])

    def test_a_story_uses_an_owned_or_inherited_persona(self):
        self.assertEqual(self.failures(self.example), set())
        for persona, expected in (
            (EX.seniorReviewer, set()), (EX.reviewer, set()), (EX.employee, set()),
            (EX.trader, {(EX.approveLoan, STORY.StoryAvailablePersonaShape)}),
        ):
            with self.subTest(persona=persona):
                data = Graph()
                data += self.example
                data.add((EX.trader, PERSONA.partOfUseCase, EX.trading))
                data.set((EX.approveLoan, STORY.playedBy, persona))
                self.assertEqual(self.failures(data), expected)

    def test_a_persona_from_a_use_case_below_is_not_available(self):
        data = Graph()
        data += self.example
        data.set((EX.reviewApplication, STORY.playedBy, EX.seniorReviewer))
        self.assertEqual(self.failures(data),
                         {(EX.reviewApplication, STORY.StoryAvailablePersonaShape)})

    def test_either_direction_is_checked_and_found(self):
        data = Graph()
        data += self.example
        data.remove((EX.reviewApplication, STORY.playedBy, None))
        data.add((EX.reviewer, STORY.plays, EX.reviewApplication))
        self.assertEqual(self.failures(data), set())
        rows = data.query(self.query, initBindings={"persona": EX.reviewer})
        self.assertIn(EX.reviewApplication, {row.story for row in rows})
        data.remove((EX.reviewer, STORY.plays, None))
        data.add((EX.seniorReviewer, STORY.plays, EX.reviewApplication))
        self.assertEqual(self.failures(data),
                         {(EX.reviewApplication, STORY.StoryAvailablePersonaShape)})

    def test_a_persona_without_an_owner_is_not_checked(self):
        data = Graph()
        data += self.example
        data.set((EX.approveLoan, STORY.playedBy, EX.auditor))
        self.assertEqual(self.failures(data), set())

    def test_documented_query_finds_stories_of_more_general_personas_too(self):
        for persona, expected in (
            (EX.employee, {EX.reportConflict}),
            (EX.reviewer, {EX.reportConflict, EX.reviewApplication}),
            (EX.seniorReviewer, {EX.reportConflict, EX.reviewApplication, EX.approveLoan}),
        ):
            with self.subTest(persona=persona):
                rows = self.example.query(self.query, initBindings={"persona": persona})
                self.assertEqual({row.story for row in rows}, expected)


if __name__ == "__main__":
    unittest.main()
