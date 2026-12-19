"""A use case has one parent; sharing a use case is recorded separately."""

import unittest

from pyshacl import validate
from rdflib import BNode, Dataset, Graph, Literal, Namespace, RDF, RDFS, URIRef
from rdflib.namespace import OWL

from test_governance_registry import EX, turtle


USE_CASE = Namespace("https://ekgf.org/ontology/use-case#")
SH = Namespace("http://www.w3.org/ns/shacl#")


class UseCaseTreeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ontology = turtle("ekgf-use-case.ttl")

    def tree(self, *links, predicate=USE_CASE.isPartOf):
        data = Graph()
        for child, parent in links:
            data.add((child, predicate, parent))
            for node in (child, parent):
                data.add((node, RDF.type, USE_CASE.UseCase))
        return data

    def results(self, data, inference="none"):
        _, report, _ = validate(data, shacl_graph=self.ontology, inference=inference,
                                do_owl_imports=False)
        return {(report.value(result, SH.focusNode), str(report.value(result, SH.resultMessage)))
                for result in report.subjects(RDF.type, SH.ValidationResult)}

    def focus_nodes(self, data, **options):
        return {node for node, _ in self.results(data, **options)}

    def test_a_tree_and_its_root_are_valid(self):
        data = self.tree((EX.child, EX.parent), (EX.sibling, EX.parent), (EX.parent, EX.root))
        self.assertEqual(self.results(data), set())

    def test_a_second_parent_is_reported_once_and_names_both(self):
        data = self.tree((EX.child, EX.parent), (EX.child, EX.other))
        (node, message), = self.results(data)
        self.assertEqual(node, EX.child)
        self.assertIn(str(EX.parent), message)
        self.assertIn(str(EX.other), message)

    def test_conflicting_datasets_are_found_when_validated_together(self):
        dataset, merged = Dataset(), Graph()
        for name, parent in ((EX.first, EX.parent), (EX.second, EX.other)):
            graph = dataset.graph(name)
            graph += self.tree((EX.child, parent))
            self.assertEqual(self.results(graph), set())
            merged += graph
        self.assertEqual(self.focus_nodes(merged), {EX.child})

    def test_datasets_agreeing_on_the_parent_do_not_conflict(self):
        merged = self.tree((EX.child, EX.parent)) + self.tree((EX.child, EX.parent))
        self.assertEqual(self.results(merged), set())

    def test_cycles_are_reported_on_every_member(self):
        for links, members in (
            (((EX.a, EX.a),), {EX.a}),
            (((EX.a, EX.b), (EX.b, EX.c), (EX.c, EX.a)), {EX.a, EX.b, EX.c}),
        ):
            with self.subTest(members=members):
                self.assertEqual(self.focus_nodes(self.tree(*links)), members)

    def test_the_parent_is_a_use_case_iri(self):
        for parent in (Literal("parent"), BNode(), EX.unknown):
            with self.subTest(parent=parent):
                data = Graph()
                data.add((EX.child, RDF.type, USE_CASE.UseCase))
                data.add((EX.child, USE_CASE.isPartOf, parent))
                self.assertEqual(self.focus_nodes(data), {EX.child})

    def test_an_untyped_child_is_still_checked(self):
        data = self.tree((EX.child, EX.parent), (EX.child, EX.other))
        data.remove((EX.child, RDF.type, None))
        self.assertIn(EX.child, self.focus_nodes(data))

    def test_a_shared_component_has_one_parent_and_many_uses(self):
        data = self.tree((EX.component, EX.home))
        data += self.tree((EX.component, EX.first), (EX.component, EX.second),
                          predicate=USE_CASE.isUsedIn)
        for inference in ("none", "rdfs"):
            with self.subTest(inference=inference):
                self.assertEqual(self.results(data, inference=inference), set())

    def test_conflicting_parents_are_not_merged_by_reasoning(self):
        self.assertNotIn((USE_CASE.isPartOf, RDF.type, OWL.FunctionalProperty), self.ontology)

    def test_shape_is_documented(self):
        for predicate in (RDFS.label, RDFS.comment):
            self.assertTrue(list(self.ontology.objects(USE_CASE.UseCaseTreeShape, predicate)))
        self.assertIn((URIRef(str(USE_CASE)), RDF.type, SH.ShapesGraph), self.ontology)


if __name__ == "__main__":
    unittest.main()
