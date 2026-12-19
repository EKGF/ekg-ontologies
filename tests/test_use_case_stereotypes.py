"""A stereotype can limit which use cases go directly below and above it."""

import re
import unittest

from pyshacl import validate
from rdflib import BNode, Graph, Literal, Namespace, RDF

from test_governance_registry import EX, ROOT, turtle


USE_CASE = Namespace("https://ekgf.org/ontology/use-case#")
SH = Namespace("http://www.w3.org/ns/shacl#")
AREA, DOMAIN, OTHER = EX.CapabilityArea, EX.CapabilityDomain, EX.OtherStereoType


class UseCaseStereotypeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ontology = turtle("ekgf-use-case.ttl")
        guide = (ROOT / "docs/use-case-stereotypes.md").read_text()
        cls.example, cls.builtin = (
            Graph().parse(data=example, format="turtle")
            for example in re.findall(r"```turtle\n(.*?)```", guide, re.DOTALL))

    def tree(self, parent=None, child=None, limits=()):
        data = Graph()
        for node, kind in ((EX.parent, parent), (EX.child, child)):
            data.add((node, RDF.type, USE_CASE.UseCase))
            if kind is not None:
                data.add((node, USE_CASE.hasStereoType, kind))
        data.add((EX.child, USE_CASE.partOf, EX.parent))
        for kind in (AREA, DOMAIN, OTHER):
            data.add((kind, RDF.type, USE_CASE.UseCaseStereoType))
        for limit in limits:
            data.add(limit)
        return data

    def failures(self, data, **options):
        _, report, _ = validate(data, shacl_graph=self.ontology, do_owl_imports=False, **options)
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
                                 {(EX.child, USE_CASE.UseCaseAllowedChildShape)})

    def test_parents_are_limited_to_the_allowed_stereotypes(self):
        limit = (DOMAIN, USE_CASE.allowedParentStereoType, AREA)
        self.assertEqual(self.failures(self.tree(AREA, DOMAIN, [limit])), set())
        self.assertEqual(self.failures(self.tree(OTHER, AREA, [limit])), set())
        for parent in (OTHER, DOMAIN, None):
            with self.subTest(parent=parent):
                self.assertEqual(self.failures(self.tree(parent, DOMAIN, [limit])),
                                 {(EX.child, USE_CASE.UseCaseAllowedParentShape)})

    def test_several_values_each_allow_more(self):
        limits = [(AREA, USE_CASE.allowedChildStereoType, kind) for kind in (DOMAIN, OTHER)]
        for child in (DOMAIN, OTHER):
            with self.subTest(child=child):
                self.assertEqual(self.failures(self.tree(AREA, child, limits)), set())

    def test_only_direct_children_are_limited(self):
        data = self.tree(AREA, DOMAIN, [(AREA, USE_CASE.allowedChildStereoType, DOMAIN)])
        data.add((EX.grandchild, RDF.type, USE_CASE.UseCase))
        data.add((EX.grandchild, USE_CASE.hasStereoType, OTHER))
        data.add((EX.grandchild, USE_CASE.partOf, EX.child))
        self.assertEqual(self.failures(data), set())

    def test_a_root_meets_a_parent_limit(self):
        data = self.tree(None, None, [(DOMAIN, USE_CASE.allowedParentStereoType, AREA)])
        data.add((EX.parent, USE_CASE.hasStereoType, DOMAIN))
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
        for predicate in (USE_CASE.allowedChildStereoType, USE_CASE.allowedParentStereoType):
            self.assertEqual(list(self.ontology.subject_objects(predicate)), [])

    def test_documented_examples(self):
        self.assertEqual(self.failures(self.example), set())
        misplaced = Graph()
        misplaced += self.example
        misplaced.set((EX.customerIdentity, USE_CASE.hasStereoType, EX.CapabilityArea))
        self.assertEqual(self.failures(misplaced),
                         {(EX.customerIdentity, USE_CASE.UseCaseAllowedChildShape)})
        self.assertEqual(self.failures(self.builtin, ont_graph=self.ontology), set())
        data = self.tree(USE_CASE.UseCaseStereoTypeBusinessCapabilityArea,
                         USE_CASE.UseCaseStereoTypeUseCase) + self.builtin
        self.assertEqual(self.failures(data, ont_graph=self.ontology),
                         {(EX.child, USE_CASE.UseCaseAllowedChildShape)})


if __name__ == "__main__":
    unittest.main()
