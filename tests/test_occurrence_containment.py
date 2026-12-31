"""Containment describes source occurrences independently of shared meanings."""

from pathlib import Path
import re
import unittest

from owlrl import DeductiveClosure, OWLRL_Semantics
from pyshacl import validate
from rdflib import BNode, Graph, Literal, Namespace, OWL, RDF, RDFS, URIRef

from ekgid import ID


ROOT = Path(__file__).resolve().parents[1]
DATA_ELEMENT = Namespace("https://ekgf.org/ontology/data-element#")
STORY = Namespace("https://ekgf.org/ontology/story#")
SH = Namespace("http://www.w3.org/ns/shacl#")
ANNOTATION = Namespace("https://ekgf.org/ontology/annotation#")
EX = Namespace("https://example.test/")
ERROR = URIRef("http://www.daml.org/2002/03/agents/agent-ont#error")


class OccurrenceContainmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ontology = Graph().parse(ROOT / "ekgf-data-element.ttl", format="turtle")

    def fixture(self, child=EX.child, parent=EX.parent):
        data = Graph()
        for occurrence, manifestation in ((child, EX.field), (parent, EX.record)):
            data.add((occurrence, RDF.type, DATA_ELEMENT.ManifestationOccurrence))
            data.add((occurrence, DATA_ELEMENT.occurrenceOf, manifestation))
            data.add((manifestation, RDF.type, DATA_ELEMENT.TechnicalManifestation))
        data.add((child, DATA_ELEMENT.occursWithin, parent))
        return data

    def reason(self, data):
        graph = self.ontology + data
        DeductiveClosure(OWLRL_Semantics).expand(graph)
        return graph

    def assert_valid(self, data, expected=True, inference="rdfs", **options):
        conforms, _, report = validate(
            data, shacl_graph=self.ontology, ont_graph=self.ontology,
            inference=inference, do_owl_imports=False, **options,
        )
        self.assertEqual(conforms, expected, report)

    def test_property_infers_occurrence_endpoints(self):
        data = Graph()
        data.add((EX.child, DATA_ELEMENT.occursWithin, EX.parent))
        graph = self.reason(data)
        for node in (EX.child, EX.parent):
            self.assertIn((node, RDF.type, DATA_ELEMENT.ManifestationOccurrence), graph)
            self.assertNotIn((node, RDF.type, DATA_ELEMENT.DataElement), graph)
            self.assertNotIn((node, RDF.type, DATA_ELEMENT.DataElementManifestation), graph)
        self.assertIn((DATA_ELEMENT.occursWithin, RDF.type, OWL.ObjectProperty), self.ontology)
        self.assert_valid(data)

    def test_direct_links_do_not_materialize_ancestor_links(self):
        data = self.fixture()
        data.add((EX.parent, DATA_ELEMENT.occursWithin, EX.root))
        self.assert_valid(data)
        graph = self.reason(data)
        self.assertNotIn((DATA_ELEMENT.occursWithin, RDF.type, OWL.TransitiveProperty),
                         self.ontology)
        self.assertNotIn((EX.child, DATA_ELEMENT.occursWithin, EX.root), graph)
        rows = data.query("""
            PREFIX data-element: <https://ekgf.org/ontology/data-element#>
            PREFIX ex: <https://example.test/>
            SELECT ?container WHERE { ex:child data-element:occursWithin+ ?container }
        """)
        self.assertEqual({row.container for row in rows}, {EX.parent, EX.root})

    def test_multiple_children_and_containers_keep_distinct_identities(self):
        data = self.fixture()
        data.add((EX.child, DATA_ELEMENT.occursWithin, EX.otherParent))
        data.add((EX.otherChild, DATA_ELEMENT.occursWithin, EX.parent))
        data.add((EX.parent, OWL.differentFrom, EX.otherParent))
        data.add((EX.child, OWL.differentFrom, EX.otherChild))
        self.assert_valid(data)
        graph = self.reason(data)
        for kind in (OWL.FunctionalProperty, OWL.InverseFunctionalProperty):
            self.assertNotIn((DATA_ELEMENT.occursWithin, RDF.type, kind), self.ontology)
        self.assertNotIn((EX.parent, OWL.sameAs, EX.otherParent), graph)
        self.assertNotIn((EX.child, OWL.sameAs, EX.otherChild), graph)
        self.assertFalse(list(graph.objects(None, ERROR)))

    def test_occurrences_without_a_container_remain_valid(self):
        data = self.fixture()
        data.remove((None, DATA_ELEMENT.occursWithin, None))
        self.assert_valid(data)

    def test_named_and_blank_occurrences_are_supported(self):
        for child, parent in ((EX.child, BNode()), (BNode(), EX.parent),
                              (BNode(), BNode())):
            with self.subTest(child=child, parent=parent):
                data = Graph()
                data.add((child, DATA_ELEMENT.occursWithin, parent))
                self.assert_valid(data)

    def test_literal_endpoints_are_rejected_even_without_explicit_types(self):
        for child, parent in ((Literal("child"), EX.parent),
                              (EX.child, Literal("parent"))):
            with self.subTest(child=child, parent=parent):
                data = Graph()
                data.add((child, DATA_ELEMENT.occursWithin, parent))
                self.assert_valid(data, False)

    def test_no_inference_validation_requires_supplied_occurrence_types(self):
        data = self.fixture()
        self.assert_valid(data, inference="none")
        for node in (EX.child, EX.parent):
            with self.subTest(node=node):
                incomplete = Graph()
                incomplete += data
                incomplete.remove((node, RDF.type, DATA_ELEMENT.ManifestationOccurrence))
                self.assert_valid(incomplete, False, inference="none")

    def test_occurrence_subclasses_are_accepted(self):
        data = self.fixture()
        data.add((EX.FieldOccurrence, RDFS.subClassOf, DATA_ELEMENT.ManifestationOccurrence))
        data.set((EX.child, RDF.type, EX.FieldOccurrence))
        self.assert_valid(data)

    def test_data_elements_and_manifestations_cannot_be_used_as_occurrences(self):
        for node in (ID.child, ID.parent):
            for kind in (DATA_ELEMENT.DataElement, DATA_ELEMENT.DataElementManifestation,
                         DATA_ELEMENT.OWLPropertyManifestation):
                with self.subTest(node=node, kind=kind):
                    data = self.fixture(ID.child, ID.parent)
                    data.add((node, RDF.type, kind))
                    self.assert_valid(data, False)
                    self.assertTrue(list(self.reason(data).objects(None, ERROR)))

    def test_cycles_are_rejected_without_materializing_transitive_links(self):
        for nodes in ((EX.child,), (EX.child, EX.parent),
                      (EX.child, EX.parent, EX.root)):
            with self.subTest(nodes=nodes):
                data = Graph()
                for index, node in enumerate(nodes):
                    data.add((node, RDF.type, DATA_ELEMENT.ManifestationOccurrence))
                    data.add((node, DATA_ELEMENT.occursWithin, nodes[(index + 1) % len(nodes)]))
                self.assert_valid(data, False, inference="none")
        self.assertIn((DATA_ELEMENT.occursWithin, RDF.type, OWL.IrreflexiveProperty),
                      self.ontology)

    def test_shared_manifestations_do_not_share_or_inherit_containers(self):
        data = self.fixture()
        data.add((EX.otherChild, DATA_ELEMENT.occurrenceOf, EX.field))
        data.add((EX.otherChild, DATA_ELEMENT.occursWithin, EX.otherParent))
        data.add((ID.fieldDataElement, DATA_ELEMENT.manifestation, EX.field))
        data.add((ID.recordDataElement, DATA_ELEMENT.manifestation, EX.record))
        self.assert_valid(data)
        graph = self.reason(data)
        for triple in (
            (EX.otherChild, DATA_ELEMENT.occursWithin, EX.parent),
            (EX.child, DATA_ELEMENT.occursWithin, EX.otherParent),
            (EX.field, DATA_ELEMENT.occursWithin, EX.record),
            (ID.fieldDataElement, DATA_ELEMENT.occursWithin, ID.recordDataElement),
        ):
            self.assertNotIn(triple, graph)
        self.assertNotIn((EX.child, OWL.sameAs, EX.otherChild), graph)

    def test_provenance_is_not_inherited_or_used_as_a_containment_key(self):
        data = self.fixture()
        data.add((EX.parent, DATA_ELEMENT.sourcePath, Literal("sources/records.xlsx")))
        data.add((EX.parent, DATA_ELEMENT.sourceSystem, EX.system))
        data.add((EX.otherChild, DATA_ELEMENT.sourcePath, Literal("sources/records.xlsx")))
        graph = self.reason(data)
        self.assertEqual(list(graph.objects(EX.child, DATA_ELEMENT.sourcePath)), [])
        self.assertEqual(list(graph.objects(EX.child, DATA_ELEMENT.sourceSystem)), [])
        self.assertEqual(list(graph.objects(EX.otherChild, DATA_ELEMENT.occursWithin)), [])
        self.assert_valid(data)

    def test_observations_do_not_create_story_data_element_declarations(self):
        data = self.fixture()
        data.add((ID.fieldDataElement, DATA_ELEMENT.manifestation, EX.field))
        graph = self.reason(data)
        for predicate in (STORY.input, STORY.output,
                          STORY.dependent, STORY.dataElementUsage):
            self.assertEqual(list(graph.triples((None, predicate, None))), [])

    def test_validator_is_registered_and_meta_valid(self):
        self.assertIn((DATA_ELEMENT.OccurrenceContainmentShape, RDF.type, SH.NodeShape), self.ontology)
        self.assertIn((URIRef(str(DATA_ELEMENT)), RDF.type, SH.ShapesGraph), self.ontology)
        self.assert_valid(self.fixture(), meta_shacl=True)

    def test_containment_terms_have_markdown_explanations(self):
        for term in (DATA_ELEMENT.occursWithin, DATA_ELEMENT.ManifestationOccurrence,
                     DATA_ELEMENT.OccurrenceContainmentShape):
            with self.subTest(term=term):
                self.assertTrue(any(
                    isinstance(value, Literal) and value.language == "en"
                    and len(str(value)) > 100
                    for value in self.ontology.objects(term, ANNOTATION.markdownDescription)
                ))

    def test_documented_observations_validate_and_link_attribute_to_compound_meaning(self):
        text = (ROOT / "docs/occurrence-containment.md").read_text()
        example, = re.findall(r"```turtle\n(.*?)```", text, re.DOTALL)
        data = Graph().parse(data=example, format="turtle")
        self.assert_valid(data)
        query, = re.findall(r"```sparql\n(.*?)```", text, re.DOTALL)
        rows = list(data.query(query))
        self.assertEqual([(row.attributeDataElement, row.compoundDataElement) for row in rows],
                         [(ID.recordIdentifierDataElement, ID.recordDataElement)])


if __name__ == "__main__":
    unittest.main()
