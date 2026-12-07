"""Raw suggested values: typed conveniences beside captured literals."""

from pathlib import Path
import unittest

from pyshacl import validate
from rdflib import Graph, Literal, Namespace, OWL, RDF, RDFS, XSD


ROOT = Path(__file__).resolve().parents[1]
RAW = Namespace("https://ekgf.org/ontology/raw#")
SH = Namespace("http://www.w3.org/ns/shacl#")
EX = Namespace("https://example.test/")

TERMS = {
    RAW.suggestedDatatype: OWL.ObjectProperty,
    RAW.suggestedTrueText: OWL.DatatypeProperty,
    RAW.suggestedFalseText: OWL.DatatypeProperty,
    RAW.suggestedValue: OWL.DatatypeProperty,
}
SHAPES = [RAW.SuggestedBooleanShape, RAW.SuggestedValueShape]


class SuggestedValueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ontology = Graph().parse(ROOT / "ekgf-raw.ttl", format="turtle")

    def assert_valid(self, data, expected=True):
        conforms, _, report = validate(
            data, shacl_graph=self.ontology, ont_graph=self.ontology,
            inference="rdfs", do_owl_imports=False, use_shapes=SHAPES,
        )
        self.assertEqual(conforms, expected, report)

    def column(self, true="Y", false="N", datatype=XSD.boolean):
        g = Graph()
        if datatype is not None:
            g.add((EX.col, RAW.suggestedDatatype, datatype))
        if true is not None:
            g.add((EX.col, RAW.suggestedTrueText, Literal(true)))
        if false is not None:
            g.add((EX.col, RAW.suggestedFalseText, Literal(false)))
        return g

    def test_terms_are_declared_functional_labelled_defined_and_owned(self):
        for term, kind in TERMS.items():
            with self.subTest(term=term):
                self.assertIn((term, RDF.type, kind), self.ontology)
                self.assertIn((term, RDF.type, OWL.FunctionalProperty), self.ontology)
                self.assertIn((term, RDFS.isDefinedBy, RAW[""]), self.ontology)
                self.assertTrue(list(self.ontology.objects(term, RDFS.label)))
                self.assertTrue(list(self.ontology.objects(term, RDFS.comment)))
        for shape in SHAPES:
            self.assertIn((shape, RDF.type, SH.NodeShape), self.ontology)

    def test_boolean_suggestion_needs_both_different_texts_and_boolean(self):
        self.assert_valid(self.column())
        self.assert_valid(self.column(false=None), False)
        self.assert_valid(self.column(true="Y", false="Y"), False)
        self.assert_valid(self.column(datatype=XSD.integer), False)
        self.assert_valid(self.column(datatype=None), False)

    def test_suggested_value_sits_beside_its_literal(self):
        g = Graph()
        g.add((EX.v, RAW.literalValue, Literal("Y")))
        g.add((EX.v, RAW.suggestedValue, Literal(True)))
        self.assert_valid(g)
        g.remove((EX.v, RAW.literalValue, None))
        self.assert_valid(g, False)
        g.add((EX.v, RAW.literalValue, Literal("Y")))
        g.add((EX.v, RAW.suggestedValue, EX.notALiteral))
        self.assert_valid(g, False)


if __name__ == "__main__":
    unittest.main()
