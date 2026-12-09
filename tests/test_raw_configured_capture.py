"""Raw normalized values and row keys: opt-in, configured capture extras."""

from pathlib import Path
import unittest

from pyshacl import validate
from rdflib import Graph, Literal, Namespace, OWL, RDF, RDFS, XSD


ROOT = Path(__file__).resolve().parents[1]
RAW = Namespace("https://ekgf.org/ontology/raw#")
SH = Namespace("http://www.w3.org/ns/shacl#")
EX = Namespace("https://example.test/")

TERMS = {
    RAW.normalizedValue: (RAW.Value, XSD.string),
    RAW.rowKey: (RAW.Row, XSD.string),
}
SHAPES = [RAW.NormalizedValueShape, RAW.RowKeyShape]


class ConfiguredCaptureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ontology = Graph().parse(ROOT / "ekgf-raw.ttl", format="turtle")

    def assert_valid(self, data, expected=True):
        conforms, _, report = validate(
            data, shacl_graph=self.ontology, ont_graph=self.ontology,
            inference="rdfs", do_owl_imports=False, use_shapes=SHAPES,
        )
        self.assertEqual(conforms, expected, report)

    def test_terms_are_declared_functional_labelled_defined_and_owned(self):
        for term, (domain, range_) in TERMS.items():
            with self.subTest(term=term):
                self.assertIn((term, RDF.type, OWL.DatatypeProperty), self.ontology)
                self.assertIn((term, RDF.type, OWL.FunctionalProperty), self.ontology)
                self.assertIn((term, RDFS.domain, domain), self.ontology)
                self.assertIn((term, RDFS.range, range_), self.ontology)
                self.assertIn((term, RDFS.isDefinedBy, RAW[""]), self.ontology)
                self.assertTrue(list(self.ontology.objects(term, RDFS.label)))
                self.assertTrue(list(self.ontology.objects(term, RDFS.comment)))
        for shape in SHAPES:
            self.assertIn((shape, RDF.type, SH.NodeShape), self.ontology)

    def test_normalized_value_is_one_string_beside_captured_text(self):
        g = Graph()
        g.add((EX.v, RAW.literalValue, Literal("Company/Europe/Sales")))
        g.add((EX.v, RAW.normalizedValue, Literal("Sales")))
        self.assert_valid(g)
        g.add((EX.v, RAW.normalizedValue, Literal("Europe/Sales")))
        self.assert_valid(g, False)

    def test_normalized_value_needs_a_text_literal(self):
        g = Graph()
        g.add((EX.v, RAW.normalizedValue, Literal("7")))
        self.assert_valid(g, False)
        g.add((EX.v, RAW.literalValue, Literal(7)))
        self.assert_valid(g, False)
        g = Graph()
        g.add((EX.v, RAW.literalValue, Literal("x")))
        g.add((EX.v, RAW.normalizedValue, Literal(7)))
        self.assert_valid(g, False)

    def test_row_key_is_one_non_empty_string_beside_the_position(self):
        g = Graph()
        g.add((EX.r, RAW.viewRowNumber, Literal(3)))
        g.add((EX.r, RAW.rowKey, Literal("00123")))
        self.assert_valid(g)
        g.add((EX.r, RAW.rowKey, Literal("00124")))
        self.assert_valid(g, False)
        g = Graph()
        g.add((EX.r, RAW.viewRowNumber, Literal(3)))
        g.add((EX.r, RAW.rowKey, Literal("")))
        self.assert_valid(g, False)
        g = Graph()
        g.add((EX.r, RAW.rowKey, Literal("00123")))
        self.assert_valid(g, False)


if __name__ == "__main__":
    unittest.main()
