"""A story is an exclusive part of exactly one use case."""

import re
import unittest

from owlrl import DeductiveClosure, OWLRL_Semantics
from pyshacl import validate
from rdflib import BNode, Graph, Literal, Namespace, RDF, RDFS
from rdflib.namespace import OWL

from ekgid import ID
from test_governance_registry import ERROR, EX, turtle


STORY = Namespace("https://ekgf.org/ontology/story#")
USE_CASE = Namespace("https://ekgf.org/ontology/use-case#")
SH = Namespace("http://www.w3.org/ns/shacl#")
ANNOTATION = Namespace("https://ekgf.org/ontology/annotation#")
SHAPES = {STORY.StoryPartOfUseCaseShape, STORY.StorySingleUseCaseShape,
          STORY.StoryValidUseCaseShape}


class StoryUseCaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.story = turtle("ekgf-story.ttl")
        cls.use_case = turtle("ekgf-use-case.ttl")

    def data(self, *use_cases):
        data = Graph()
        data.add((ID.story, RDF.type, STORY.Story))
        for use_case in use_cases:
            data.add((use_case, RDF.type, USE_CASE.UseCase))
            data.add((ID.story, STORY.partOfUseCase, use_case))
        return data

    def results(self, data):
        _, report, _ = validate(data, shacl_graph=self.story, do_owl_imports=False)
        return [(report.value(result, SH.sourceShape), str(report.value(result, SH.resultMessage)))
                for result in report.subjects(RDF.type, SH.ValidationResult)
                if report.value(result, SH.sourceShape) in SHAPES]

    def test_one_use_case_is_valid(self):
        self.assertEqual(self.results(self.data(ID.useCase)), [])

    def test_a_story_needs_a_use_case(self):
        data = self.data()
        self.assertEqual([shape for shape, _ in self.results(data)],
                         [STORY.StoryPartOfUseCaseShape])
        data.add((ID.useCase, RDF.type, USE_CASE.UseCase))
        data.add((ID.story, USE_CASE.usedIn, ID.useCase))
        self.assertEqual([shape for shape, _ in self.results(data)],
                         [STORY.StoryPartOfUseCaseShape])

    def test_a_second_use_case_is_reported_once_and_names_both(self):
        (shape, message), = self.results(self.data(ID.first, ID.second))
        self.assertEqual(shape, STORY.StorySingleUseCaseShape)
        self.assertIn(str(ID.first), message)
        self.assertIn(str(ID.second), message)
        self.assertIn("a new use case", message)

    def test_the_use_case_is_a_use_case_iri(self):
        for node in (Literal("use case"), BNode(), EX.unknown):
            with self.subTest(node=node):
                data = self.data()
                data.add((ID.story, STORY.partOfUseCase, node))
                self.assertEqual({shape for shape, _ in self.results(data)},
                                 {STORY.StoryValidUseCaseShape})

    def test_a_story_is_attached_without_becoming_a_use_case(self):
        graph = self.story + self.use_case
        graph.add((ID.story, STORY.partOfUseCase, ID.useCase))
        DeductiveClosure(OWLRL_Semantics).expand(graph)
        for triple in ((ID.story, RDF.type, STORY.Story),
                       (ID.useCase, RDF.type, USE_CASE.UseCase),
                       (ID.story, USE_CASE.attachedTo, ID.useCase)):
            self.assertIn(triple, graph)
        for triple in ((ID.story, RDF.type, USE_CASE.UseCase),
                       (ID.story, USE_CASE.partOf, ID.useCase),
                       (ID.story, USE_CASE.usedIn, ID.useCase)):
            self.assertNotIn(triple, graph)
        self.assertFalse(list(graph.objects(None, ERROR)))

    def test_conflicting_use_cases_are_not_merged_by_reasoning(self):
        self.assertNotIn((STORY.partOfUseCase, RDF.type, OWL.FunctionalProperty), self.story)

    def test_documented_reuse_example_is_valid(self):
        text = str(self.story.value(STORY.partOfUseCase, ANNOTATION.markdownDescription))
        example, = re.findall(r"```turtle\n(.*?)```", text, re.DOTALL)
        data = Graph().parse(data=example, format="turtle")
        for shapes in (self.story, self.use_case):
            conforms, _, report = validate(data, shacl_graph=shapes, do_owl_imports=False)
            self.assertTrue(conforms, report)
        self.assertEqual(set(data.objects(ID.verifyIdentity, STORY.partOfUseCase)),
                         {ID.identityCheck})
        self.assertEqual(set(data.objects(ID.identityCheck, USE_CASE.usedIn)),
                         {ID.accountOpening, ID.loanApplication})

    def test_shapes_are_documented(self):
        for shape in SHAPES:
            for predicate in (RDFS.label, RDFS.comment):
                with self.subTest(shape=shape, predicate=predicate):
                    self.assertTrue(list(self.story.objects(shape, predicate)))


if __name__ == "__main__":
    unittest.main()
