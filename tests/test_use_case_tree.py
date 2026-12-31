"""A use case has one parent; sharing a use case is recorded separately."""

import unittest

from pyshacl import validate
from rdflib import BNode, Dataset, Graph, Literal, Namespace, RDF, RDFS, URIRef
from rdflib.namespace import OWL

from ekgid import ID
from test_governance_registry import EX, turtle


USE_CASE = Namespace("https://ekgf.org/ontology/use-case#")
SH = Namespace("http://www.w3.org/ns/shacl#")


class UseCaseTreeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ontology = turtle("ekgf-use-case.ttl")

    def tree(self, *links, predicate=USE_CASE.partOf):
        data = Graph()
        for child, parent in links:
            data.add((child, predicate, parent))
            for node in (child, parent):
                data.add((node, RDF.type, USE_CASE.UseCase))
        return data

    def results(self, data, inference="none"):
        _, report, _ = validate(data, shacl_graph=self.ontology, inference=inference,
                                do_owl_imports=False)
        return {(report.value(result, SH.focusNode), report.value(result, SH.sourceShape),
                 str(report.value(result, SH.resultMessage)))
                for result in report.subjects(RDF.type, SH.ValidationResult)}

    def failures(self, data, **options):
        return {(node, shape) for node, shape, _ in self.results(data, **options)}

    def test_a_tree_and_its_root_are_valid(self):
        data = self.tree((ID.child, ID.parent), (ID.sibling, ID.parent), (ID.parent, ID.root))
        self.assertEqual(self.results(data), set())

    def test_a_second_parent_is_reported_once_and_names_both(self):
        data = self.tree((ID.child, ID.parent), (ID.child, ID.other))
        (node, shape, message), = self.results(data)
        self.assertEqual((node, shape), (ID.child, USE_CASE.UseCaseSingleParentShape))
        self.assertIn(str(ID.parent), message)
        self.assertIn(str(ID.other), message)

    def test_conflicting_datasets_are_found_when_validated_together(self):
        dataset, merged = Dataset(), Graph()
        for name, parent in ((EX.first, ID.parent), (EX.second, ID.other)):
            graph = dataset.graph(name)
            graph += self.tree((ID.child, parent))
            self.assertEqual(self.results(graph), set())
            merged += graph
        self.assertEqual(self.failures(merged),
                         {(ID.child, USE_CASE.UseCaseSingleParentShape)})

    def test_datasets_agreeing_on_the_parent_do_not_conflict(self):
        merged = self.tree((ID.child, ID.parent)) + self.tree((ID.child, ID.parent))
        self.assertEqual(self.results(merged), set())

    def test_cycles_are_reported_on_every_member(self):
        for links, members in (
            (((ID.a, ID.a),), {ID.a}),
            (((ID.a, ID.b), (ID.b, ID.c), (ID.c, ID.a)), {ID.a, ID.b, ID.c}),
        ):
            with self.subTest(members=members):
                self.assertEqual(self.failures(self.tree(*links)),
                                 {(member, USE_CASE.UseCaseAcyclicShape) for member in members})

    def test_the_parent_is_a_use_case_iri(self):
        for parent in (Literal("parent"), BNode(), EX.unknown):
            with self.subTest(parent=parent):
                data = Graph()
                data.add((ID.child, RDF.type, USE_CASE.UseCase))
                data.add((ID.child, USE_CASE.partOf, parent))
                self.assertEqual(self.failures(data),
                                 {(ID.child, USE_CASE.UseCaseValidParentShape)})

    def test_an_untyped_child_is_still_checked(self):
        data = self.tree((ID.child, ID.parent), (ID.child, ID.other))
        data.remove((ID.child, RDF.type, None))
        self.assertEqual(self.failures(data),
                         {(ID.child, USE_CASE.UseCaseSingleParentShape)})

    def test_a_shared_component_has_one_parent_and_many_uses(self):
        data = self.tree((ID.component, ID.home))
        data += self.tree((ID.component, ID.first), (ID.component, ID.second),
                          predicate=USE_CASE.usedIn)
        for inference in ("none", "rdfs"):
            with self.subTest(inference=inference):
                self.assertEqual(self.results(data, inference=inference), set())

    def test_use_within_the_own_branch_is_not_horizontal(self):
        branch = self.tree((ID.child, ID.parent), (ID.parent, ID.root), (ID.other, ID.root))
        for user, target in ((ID.child, ID.parent), (ID.child, ID.root),
                             (ID.root, ID.child), (ID.child, ID.child)):
            with self.subTest(user=user, target=target):
                data = branch + self.tree((user, target), predicate=USE_CASE.usedIn)
                self.assertEqual(self.failures(data),
                                 {(user, USE_CASE.UseCaseHorizontalUseShape)})
        across = branch + self.tree((ID.child, ID.other), predicate=USE_CASE.usedIn)
        self.assertEqual(self.results(across), set())

    def test_part_and_use_are_siblings(self):
        parents = {link: set(self.ontology.objects(link, RDFS.subPropertyOf))
                   for link in (USE_CASE.partOf, USE_CASE.usedIn)}
        self.assertEqual(set(map(frozenset, parents.values())),
                         {frozenset({USE_CASE.attachedTo})})

    def test_conflicting_parents_are_not_merged_by_reasoning(self):
        self.assertNotIn((USE_CASE.partOf, RDF.type, OWL.FunctionalProperty), self.ontology)

    def test_each_quality_has_its_own_documented_shape(self):
        shapes = {shape for kind in (SH.NodeShape, SH.PropertyShape)
                  for shape in self.ontology.subjects(RDF.type, kind)}
        self.assertEqual(shapes, {USE_CASE.UseCaseSingleParentShape,
                                  USE_CASE.UseCaseAcyclicShape,
                                  USE_CASE.UseCaseIncludedPartShape,
                                  USE_CASE.UseCaseValidPackagingShape,
                                  USE_CASE.UseCaseStereoTypeValidDefaultPackagingShape,
                                  USE_CASE.UseCaseStereoTypeValidPartInclusionShape,
                                  USE_CASE.UseCaseHorizontalUseShape,
                                  USE_CASE.UseCaseValidParentShape,
                                  USE_CASE.UseCaseAllowedChildShape,
                                  USE_CASE.UseCaseAllowedParentShape,
                                  USE_CASE.UseCaseStereoTypeValidLimitShape,
                                  USE_CASE.UseCaseAllowedRootShape,
                                  USE_CASE.UseCaseStereoTypeValidRootShape,
                                  USE_CASE.UseCaseStereoTypeAcyclicShape,
                                  USE_CASE.UseCaseStereoTypeValidParentShape,
                                  USE_CASE.UseCaseStereoTypeAgreeingParentsShape,
                                  USE_CASE.PartOfClaimShape,
                                  USE_CASE.PartOfClaimSingleParentShape,
                                  USE_CASE.StereoTypeClaimShape,
                                  USE_CASE.NeedClaimUseCaseShape,
                                  USE_CASE.UseCaseEkgidShape})
        for shape in shapes:
            for predicate in (RDFS.label, RDFS.comment):
                with self.subTest(shape=shape, predicate=predicate):
                    self.assertTrue(list(self.ontology.objects(shape, predicate)))
        self.assertIn((URIRef(str(USE_CASE)), RDF.type, SH.ShapesGraph), self.ontology)


if __name__ == "__main__":
    unittest.main()
