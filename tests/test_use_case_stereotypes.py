"""A stereotype can limit which use cases go directly below and above it."""

import re
import unittest

from pyshacl import validate
from rdflib import BNode, Graph, Literal, Namespace, RDF, RDFS
from rdflib.namespace import XSD

from ekgid import ID
from test_governance_registry import EX, ROOT, turtle


USE_CASE = Namespace("https://ekgf.org/ontology/use-case#")
STORY = Namespace("https://ekgf.org/ontology/story#")
SH = Namespace("http://www.w3.org/ns/shacl#")
AREA, DOMAIN, OTHER = EX.CapabilityArea, EX.CapabilityDomain, EX.OtherStereoType


class UseCaseStereotypeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ontology = turtle("ekgf-use-case.ttl")
        guide = (ROOT / "docs/use-case-stereotypes.md").read_text()
        cls.story = turtle("ekgf-story.ttl")
        cls.example, cls.root_data, cls.stories, cls.builtin = (
            Graph().parse(data=example, format="turtle")
            for example in re.findall(r"```turtle\n(.*?)```", guide, re.DOTALL))

    def tree(self, parent=None, child=None, limits=()):
        data = Graph()
        for node, kind in ((ID.parent, parent), (ID.child, child)):
            data.add((node, RDF.type, USE_CASE.UseCase))
            if kind is not None:
                data.add((node, USE_CASE.hasStereoType, kind))
        data.add((ID.child, USE_CASE.partOf, ID.parent))
        for kind in (AREA, DOMAIN, OTHER):
            data.add((kind, RDF.type, USE_CASE.UseCaseStereoType))
        for limit in limits:
            data.add(limit)
        return data

    def failures(self, data, shapes=None, **options):
        _, report, _ = validate(data, shacl_graph=shapes or self.ontology, do_owl_imports=False,
                                **options)
        return {(report.value(result, SH.focusNode), report.value(result, SH.sourceShape))
                for result in report.subjects(RDF.type, SH.ValidationResult)}

    def test_without_limits_every_combination_is_valid(self):
        for parent in (None, AREA, OTHER):
            for child in (None, DOMAIN, OTHER):
                with self.subTest(parent=parent, child=child):
                    self.assertEqual(self.failures(self.tree(parent, child)), set())

    def test_children_are_limited_to_the_allowed_stereotypes(self):
        limit = (AREA, USE_CASE.allowedChildStereoType, DOMAIN)
        self.assertEqual(self.failures(self.tree(AREA, DOMAIN, [limit])), set())
        self.assertEqual(self.failures(self.tree(OTHER, AREA, [limit])), set())
        for child in (OTHER, AREA, None):
            with self.subTest(child=child):
                self.assertEqual(self.failures(self.tree(AREA, child, [limit])),
                                 {(ID.child, USE_CASE.UseCaseAllowedChildShape)})

    def test_parents_are_limited_to_the_allowed_stereotypes(self):
        limit = (DOMAIN, USE_CASE.allowedParentStereoType, AREA)
        self.assertEqual(self.failures(self.tree(AREA, DOMAIN, [limit])), set())
        self.assertEqual(self.failures(self.tree(OTHER, AREA, [limit])), set())
        for parent in (OTHER, DOMAIN, None):
            with self.subTest(parent=parent):
                self.assertEqual(self.failures(self.tree(parent, DOMAIN, [limit])),
                                 {(ID.child, USE_CASE.UseCaseAllowedParentShape)})

    def test_several_values_each_allow_more(self):
        limits = [(AREA, USE_CASE.allowedChildStereoType, kind) for kind in (DOMAIN, OTHER)]
        for child in (DOMAIN, OTHER):
            with self.subTest(child=child):
                self.assertEqual(self.failures(self.tree(AREA, child, limits)), set())

    def test_only_direct_children_are_limited(self):
        data = self.tree(AREA, DOMAIN, [(AREA, USE_CASE.allowedChildStereoType, DOMAIN)])
        data.add((ID.grandchild, RDF.type, USE_CASE.UseCase))
        data.add((ID.grandchild, USE_CASE.hasStereoType, OTHER))
        data.add((ID.grandchild, USE_CASE.partOf, ID.child))
        self.assertEqual(self.failures(data), set())

    def test_a_root_meets_a_parent_limit(self):
        data = self.tree(None, None, [(DOMAIN, USE_CASE.allowedParentStereoType, AREA)])
        data.add((ID.parent, USE_CASE.hasStereoType, DOMAIN))
        self.assertEqual(self.failures(data), set())

    def test_a_limit_names_a_stereotype_iri(self):
        for predicate in (USE_CASE.allowedChildStereoType, USE_CASE.allowedParentStereoType):
            for value in (Literal("domain"), BNode(), EX.misspelled):
                with self.subTest(predicate=predicate, value=value):
                    data = Graph()
                    data.add((AREA, predicate, value))
                    self.assertEqual(self.failures(data),
                                     {(AREA, USE_CASE.UseCaseStereoTypeValidLimitShape)})

    def test_built_in_stereotypes_have_no_limits(self):
        for predicate in (USE_CASE.allowedChildStereoType, USE_CASE.allowedParentStereoType,
                          USE_CASE.canBeRoot, STORY.canHaveStories):
            self.assertEqual(list((self.ontology + self.story).subject_objects(predicate)), [])

    def roots(self, *permissions):
        data = Graph()
        for node, kind in ((ID.area, AREA), (ID.other, OTHER), (ID.plain, None)):
            data.add((node, RDF.type, USE_CASE.UseCase))
            if kind is not None:
                data.add((kind, RDF.type, USE_CASE.UseCaseStereoType))
                data.add((node, USE_CASE.hasStereoType, kind))
        for kind, value in permissions:
            data.add((kind, USE_CASE.canBeRoot, value))
        return data

    def rejected_roots(self, data):
        results = self.failures(data)
        self.assertLessEqual({shape for _, shape in results}, {USE_CASE.UseCaseAllowedRootShape})
        return {node for node, _ in results}

    def test_any_use_case_can_be_a_root_by_default(self):
        self.assertEqual(self.rejected_roots(self.roots()), set())

    def test_one_permission_rejects_every_other_root(self):
        for value in (Literal(True), Literal("1", datatype=XSD.boolean)):
            with self.subTest(value=value):
                self.assertEqual(self.rejected_roots(self.roots((AREA, value))),
                                 {ID.other, ID.plain})
        both = self.roots((AREA, Literal(True)), (OTHER, Literal(True)))
        self.assertEqual(self.rejected_roots(both), {ID.plain})

    def test_a_refusal_rejects_only_that_stereotype(self):
        self.assertEqual(self.rejected_roots(self.roots((AREA, Literal(False)))), {ID.area})
        mixed = self.roots((AREA, Literal(True)), (OTHER, Literal(False)))
        self.assertEqual(self.rejected_roots(mixed), {ID.other, ID.plain})

    def test_a_parent_satisfies_the_root_rule(self):
        data = self.roots((AREA, Literal(True)))
        for node in (ID.other, ID.plain):
            data.add((node, USE_CASE.partOf, ID.area))
        self.assertEqual(self.rejected_roots(data), set())

    def story_in(self, kind, *values):
        data = Graph()
        data.add((ID.story, RDF.type, STORY.Story))
        data.add((ID.story, STORY.partOfUseCase, ID.useCase))
        data.add((ID.useCase, RDF.type, USE_CASE.UseCase))
        if kind is not None:
            data.add((ID.useCase, USE_CASE.hasStereoType, kind))
        data.add((AREA, RDF.type, USE_CASE.UseCaseStereoType))
        for value in values:
            data.add((AREA, STORY.canHaveStories, value))
        return data

    def test_stories_are_allowed_unless_the_stereotype_opts_out(self):
        rejected = {(ID.story, STORY.StoryAllowedUseCaseShape)}
        for kind, values, expected in (
            (AREA, (), set()), (None, (), set()), (OTHER, (Literal(False),), set()),
            (AREA, (Literal(True),), set()), (AREA, (Literal(False),), rejected),
            (AREA, (Literal("0", datatype=XSD.boolean),), rejected),
        ):
            with self.subTest(kind=kind, values=values):
                self.assertEqual(self.failures(self.story_in(kind, *values), self.story),
                                 expected)
        shape = STORY.UseCaseStereoTypeValidStorySupportShape
        self.assertEqual(self.story.value(shape, SH.defaultValue), Literal(True))

    def test_stereotype_options_are_a_single_boolean(self):
        for predicate, shapes, shape in (
            (USE_CASE.canBeRoot, self.ontology, USE_CASE.UseCaseStereoTypeValidRootShape),
            (STORY.canHaveStories, self.story, STORY.UseCaseStereoTypeValidStorySupportShape),
        ):
            for values in ((Literal("no"),), (EX.no,), (Literal(True), Literal(False))):
                with self.subTest(predicate=predicate, values=values):
                    data = Graph()
                    for value in values:
                        data.add((AREA, predicate, value))
                    self.assertEqual(self.failures(data, shapes), {(AREA, shape)})

    def test_documented_root_and_story_options(self):
        data = self.roots() + self.root_data
        data.add((ID.rootUseCase, RDF.type, USE_CASE.UseCase))
        data.add((ID.rootUseCase, USE_CASE.hasStereoType, USE_CASE.UseCaseStereoTypeEnterprise))
        self.assertEqual({node for node, _ in self.failures(data, ont_graph=self.ontology)},
                         {ID.area, ID.other, ID.plain})
        story = self.story_in(AREA) + self.stories
        self.assertEqual(self.failures(story, self.story),
                         {(ID.story, STORY.StoryAllowedUseCaseShape)})

    def test_the_use_case_ontology_does_not_know_stories(self):
        self.assertEqual(self.story.value(STORY.canHaveStories, RDFS.domain),
                         USE_CASE.UseCaseStereoType)
        self.assertNotIn((STORY.canHaveStories, None, None), self.ontology)

    def test_documented_examples(self):
        self.assertEqual(self.failures(self.example), set())
        misplaced = Graph()
        misplaced += self.example
        misplaced.set((ID.customerIdentity, USE_CASE.hasStereoType, EX.CapabilityArea))
        self.assertEqual(self.failures(misplaced),
                         {(ID.customerIdentity, USE_CASE.UseCaseAllowedChildShape)})
        self.assertEqual(self.failures(self.builtin, ont_graph=self.ontology), set())
        data = self.tree(USE_CASE.UseCaseStereoTypeBusinessCapabilityArea,
                         USE_CASE.UseCaseStereoTypeUseCase) + self.builtin
        self.assertEqual(self.failures(data, ont_graph=self.ontology),
                         {(ID.child, USE_CASE.UseCaseAllowedChildShape)})


if __name__ == "__main__":
    unittest.main()
