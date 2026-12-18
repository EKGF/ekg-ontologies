"""Raw composite values: lists, structs and maps with their members."""

from pathlib import Path
import unittest

from pyshacl import validate
from rdflib import Graph, Literal, Namespace, OWL, RDF, RDFS, XSD


ROOT = Path(__file__).resolve().parents[1]
RAW = Namespace("https://ekgf.org/ontology/raw#")
SH = Namespace("http://www.w3.org/ns/shacl#")
EX = Namespace("https://example.test/")

CLASSES = [RAW.CompositeValue, RAW.ListValue, RAW.StructValue, RAW.MapValue]
PROPERTIES = {RAW.isMemberOf: OWL.ObjectProperty, RAW.memberIndex: OWL.DatatypeProperty,
              RAW.memberKey: OWL.DatatypeProperty}
SHAPES = [RAW.ValueContentShape, RAW.ValueLocationShape, RAW.MemberShape]


class NestedValueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ontology = Graph().parse(ROOT / "ekgf-raw.ttl", format="turtle")

    def assert_valid(self, data, expected=True):
        conforms, _, report = validate(
            data, shacl_graph=self.ontology, ont_graph=self.ontology,
            inference="rdfs", do_owl_imports=False, use_shapes=SHAPES,
        )
        self.assertEqual(conforms, expected, report)

    def located(self, g, value, row=EX.row, column=EX.col):
        g.add((value, RAW.valueOf, row))
        g.add((value, RAW.forColumn, column))

    def base(self, kind):
        g = Graph()
        for s, cls in [(EX.row, RAW.Row), (EX.row2, RAW.Row), (EX.col, RAW.Column), (EX.col2, RAW.Column), (EX.view, RAW.View)]:
            g.add((s, RDF.type, cls))
        for row in (EX.row, EX.row2):
            g.add((row, RAW.isRowInView, EX.view))
        for col in (EX.col, EX.col2):
            g.add((col, RAW.isColumnInView, EX.view))
        g.add((EX.v, RDF.type, kind))
        self.located(g, EX.v)
        return g

    def member(self, g, node, key=None, index=None, value="x", row=EX.row):
        g.add((node, RAW.isMemberOf, EX.v))
        g.add((node, RAW.literalValue, Literal(value)))
        self.located(g, node, row=row)
        if index is not None:
            g.add((node, RAW.memberIndex, Literal(index, datatype=XSD.nonNegativeInteger)))
        if key is not None:
            g.add((node, RAW.memberKey, key))

    def test_terms_are_declared_labelled_defined_and_owned(self):
        for cls in CLASSES:
            self.assertIn((cls, RDF.type, OWL.Class), self.ontology)
            self.assertTrue(list(self.ontology.objects(cls, RDFS.comment)))
        for p, kind in PROPERTIES.items():
            self.assertIn((p, RDF.type, kind), self.ontology)
            self.assertIn((p, RDFS.isDefinedBy, RAW[""]), self.ontology)
        self.assertIn((RAW.MemberShape, RDF.type, SH.NodeShape), self.ontology)

    def test_a_list_with_indexed_members_and_an_empty_list_are_valid(self):
        g = self.base(RAW.ListValue)
        self.member(g, EX.m0, index=0, value="red")
        self.member(g, EX.m1, index=1, value="blue")
        self.assert_valid(g)
        self.assert_valid(self.base(RAW.ListValue))

    def test_a_composite_has_no_literal(self):
        g = self.base(RAW.ListValue)
        g.add((EX.v, RAW.literalValue, Literal("[red]")))
        self.assert_valid(g, False)

    def test_list_members_need_one_unique_index(self):
        g = self.base(RAW.ListValue)
        self.member(g, EX.m0)
        self.assert_valid(g, False)
        g = self.base(RAW.ListValue)
        self.member(g, EX.m0, index=0)
        self.member(g, EX.m1, index=0)
        self.assert_valid(g, False)

    def test_struct_keys_are_strings_and_map_keys_any_literal(self):
        g = self.base(RAW.StructValue)
        self.member(g, EX.m0, key=Literal("name"))
        self.assert_valid(g)
        g = self.base(RAW.StructValue)
        self.member(g, EX.m0, key=Literal(7))
        self.assert_valid(g, False)
        g = self.base(RAW.MapValue)
        self.member(g, EX.m0, key=Literal(7))
        self.assert_valid(g)

    def test_a_member_shares_its_composites_row_and_column(self):
        g = self.base(RAW.ListValue)
        self.member(g, EX.m0, index=0, row=EX.row2)
        self.assert_valid(g, False)


if __name__ == "__main__":
    unittest.main()
