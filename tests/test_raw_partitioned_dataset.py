"""Partitioned datasets: part files, Hive partitions and row provenance."""

from pathlib import Path
import unittest

from pyshacl import validate
from rdflib import Graph, Literal, Namespace, OWL, RDF, RDFS, XSD


ROOT = Path(__file__).resolve().parents[1]
RAW = Namespace("https://ekgf.org/ontology/raw#")
SH = Namespace("http://www.w3.org/ns/shacl#")
EX = Namespace("https://example.test/")

TERMS = {
    RAW.PartitionedDataset: OWL.Class,
    RAW.HivePartition: OWL.Class,
    RAW.hasPart: OWL.ObjectProperty,
    RAW.fromPart: OWL.ObjectProperty,
    RAW.hivePartition: OWL.ObjectProperty,
    RAW.partNumber: OWL.DatatypeProperty,
    RAW.partPath: OWL.DatatypeProperty,
    RAW.partitionKey: OWL.DatatypeProperty,
    RAW.partitionValue: OWL.DatatypeProperty,
}
SHAPES = [
    RAW.PartitionedDatasetShape, RAW.PartShape,
    RAW.HivePartitionShape, RAW.FromPartShape,
]


class RawPartitionedDatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ontology = Graph().parse(ROOT / "ekgf-raw.ttl", format="turtle")

    def assert_valid(self, data, expected=True):
        conforms, _, report = validate(
            data, shacl_graph=self.ontology, ont_graph=self.ontology,
            inference="rdfs", do_owl_imports=False, use_shapes=SHAPES,
        )
        self.assertEqual(conforms, expected, report)

    def dataset(self):
        g = Graph()
        g.add((EX.ds, RDF.type, RAW.PartitionedDataset))
        for n, (part, path) in enumerate(
            [(EX.p1, "year=2025/part-0.parquet"),
             (EX.p2, "year=2026/part-0.parquet")], start=1):
            g.add((EX.ds, RAW.hasPart, part))
            g.add((part, RDF.type, RAW.ParquetFile))
            g.add((part, RAW.partNumber, Literal(n)))
            g.add((part, RAW.partPath, Literal(path)))
            hp = EX[f"hp{n}"]
            g.add((part, RAW.hivePartition, hp))
            g.add((hp, RDF.type, RAW.HivePartition))
            g.add((hp, RAW.partitionKey, Literal("year")))
            g.add((hp, RAW.partitionValue, Literal(path[5:9])))
        g.add((EX.ds, RAW.hasView, EX.view))
        g.add((EX.view, RDF.type, RAW.View))
        g.add((EX.view, RAW.isViewIn, EX.ds))
        g.add((EX.row, RDF.type, RAW.Row))
        g.add((EX.row, RAW.isRowInView, EX.view))
        g.add((EX.row, RAW.fromPart, EX.p2))
        return g

    def test_terms_are_declared_labelled_defined_and_owned(self):
        for term, kind in TERMS.items():
            with self.subTest(term=term):
                self.assertIn((term, RDF.type, kind), self.ontology)
                self.assertIn((term, RDFS.isDefinedBy, RAW[""]), self.ontology)
                self.assertEqual(len(list(self.ontology.objects(term, RDFS.label))), 1)
                self.assertEqual(len(list(self.ontology.objects(term, RDFS.comment))), 1)
        self.assertIn((RAW.PartitionedDataset, RDFS.subClassOf, RAW.Source), self.ontology)
        for shape in SHAPES:
            self.assertIn((shape, RDF.type, SH.NodeShape), self.ontology)

    def test_complete_dataset_is_valid(self):
        self.assert_valid(self.dataset())

    def test_dataset_needs_a_part(self):
        g = Graph()
        g.add((EX.ds, RDF.type, RAW.PartitionedDataset))
        self.assert_valid(g, False)

    def test_part_needs_one_number_and_path(self):
        g = self.dataset()
        g.remove((EX.p1, RAW.partNumber, None))
        self.assert_valid(g, False)
        g = self.dataset()
        g.add((EX.p1, RAW.partNumber, Literal(3)))
        self.assert_valid(g, False)
        g = self.dataset()
        g.set((EX.p1, RAW.partNumber, Literal(0)))
        self.assert_valid(g, False)
        g = self.dataset()
        g.set((EX.p1, RAW.partNumber, Literal("1")))
        self.assert_valid(g, False)
        g = self.dataset()
        g.set((EX.p1, RAW.partPath, Literal("/abs/part-0.parquet")))
        self.assert_valid(g, False)

    def test_part_numbers_and_paths_are_distinct(self):
        g = self.dataset()
        g.set((EX.p2, RAW.partNumber, Literal(1)))
        self.assert_valid(g, False)
        g = self.dataset()
        g.set((EX.p2, RAW.partPath, Literal("year=2025/part-0.parquet")))
        self.assert_valid(g, False)

    def test_part_belongs_to_one_dataset(self):
        g = self.dataset()
        g.add((EX.other, RDF.type, RAW.PartitionedDataset))
        g.add((EX.other, RAW.hasPart, EX.p1))
        self.assert_valid(g, False)

    def test_hive_partition_needs_key_and_value(self):
        g = self.dataset()
        g.remove((EX.hp1, RAW.partitionKey, None))
        self.assert_valid(g, False)
        g = self.dataset()
        g.set((EX.hp1, RAW.partitionKey, Literal("")))
        self.assert_valid(g, False)
        g = self.dataset()
        g.remove((EX.hp1, RAW.partitionValue, None))
        self.assert_valid(g, False)
        g = self.dataset()
        g.set((EX.hp1, RAW.partitionValue, Literal(2025)))
        self.assert_valid(g, False)
        g = self.dataset()
        g.set((EX.hp1, RAW.partitionValue, Literal("")))
        self.assert_valid(g)

    def test_row_part_must_belong_to_its_views_source(self):
        g = self.dataset()
        g.add((EX.stray, RDF.type, RAW.CsvFile))
        g.set((EX.row, RAW.fromPart, EX.stray))
        self.assert_valid(g, False)

    def test_row_has_at_most_one_part(self):
        g = self.dataset()
        g.add((EX.row, RAW.fromPart, EX.p1))
        self.assert_valid(g, False)


if __name__ == "__main__":
    unittest.main()
