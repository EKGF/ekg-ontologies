"""Row digests: a canonical SHA-256 of a row's captured content."""

import hashlib
from pathlib import Path
import re
import unittest

from pyshacl import validate
from rdflib import Dataset, Graph, Literal, Namespace, OWL, RDF, RDFS, URIRef, XSD


ROOT = Path(__file__).resolve().parents[1]
RAW = Namespace("https://ekgf.org/ontology/raw#")
EX = Namespace("https://example.test/")
DIGEST = "907bc0dfa2eca8072e675dadfb74f1bd208ae410d564dba2c5230678af793d77"


class RawRowDigestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ontology = Graph().parse(ROOT / "ekgf-raw.ttl", format="turtle")
        cls.docs = (ROOT / "docs/raw-data.md").read_text()

    def assert_valid(self, data, expected=True):
        conforms, _, report = validate(
            data, shacl_graph=self.ontology, ont_graph=self.ontology,
            inference="rdfs", do_owl_imports=False,
            use_shapes=[RAW.RowDigestShape],
        )
        self.assertEqual(conforms, expected, report)

    def row(self, *digests):
        data = Graph()
        data.add((EX.row, RDF.type, RAW.Row))
        for digest in digests:
            data.add((EX.row, RAW.rowDigest, digest))
        return data

    def test_row_digest_is_a_functional_owned_defined_row_property(self):
        term = RAW.rowDigest
        for triple in (
            (term, RDF.type, OWL.DatatypeProperty),
            (term, RDF.type, OWL.FunctionalProperty),
            (term, RDFS.domain, RAW.Row),
            (term, RDFS.range, XSD.string),
            (term, RDFS.isDefinedBy, RAW[""]),
        ):
            self.assertIn(triple, self.ontology)
        self.assertEqual(len(list(self.ontology.objects(term, RDFS.label))), 1)
        comment, = self.ontology.objects(term, RDFS.comment)
        for part in ("SHA-256", "canonical", "column number",
                     "N-Triples", "null", "NullValue", "line feed"):
            self.assertIn(part, comment)

    def test_shape_is_declared_and_owned(self):
        shape = RAW.RowDigestShape
        self.assertIn((shape, RDFS.isDefinedBy, RAW[""]), self.ontology)
        self.assertEqual(len(list(self.ontology.objects(shape, RDFS.label))), 1)
        self.assertEqual(len(list(self.ontology.objects(shape, RDFS.comment))), 1)

    def test_one_lowercase_sha256_conforms(self):
        self.assert_valid(self.row(Literal(DIGEST)))

    def test_invalid_digests_are_rejected(self):
        for digest in (
            Literal(DIGEST.upper()),
            Literal(DIGEST[:-1]),
            Literal(DIGEST + "0"),
            Literal("g" * 64),
            Literal(DIGEST, datatype=XSD.hexBinary),
        ):
            with self.subTest(digest=digest):
                self.assert_valid(self.row(digest), False)

    def test_two_digests_are_rejected(self):
        self.assert_valid(self.row(Literal(DIGEST), Literal("0" * 64)), False)

    def test_documented_example_digest_matches_canonical_form(self):
        canonical = (
            '1\t"Ada"^^<http://www.w3.org/2001/XMLSchema#string>\n'
            "3\tnull\n"
        ).encode("utf-8")
        self.assertEqual(hashlib.sha256(canonical).hexdigest(), DIGEST)
        self.assertIn(DIGEST, self.docs)

    def test_documented_change_query_finds_added_removed_and_changed_rows(self):
        section = self.docs.split("## Row digests", 1)[1].split("\n## ", 1)[0]
        query = next(
            block for block in re.findall(r"```text\n(.*?)```", section, re.DOTALL)
            if "SELECT" in block
        )
        store = Dataset()
        old = store.graph(URIRef("urn:capture:old"))
        new = store.graph(URIRef("urn:capture:new"))
        for graph, rows in (
            (old, {"a": "1", "b": "2", "c": "3"}),
            (new, {"a": "1", "b": "9", "d": "4"}),
        ):
            for key, digest in rows.items():
                graph.add((EX[key], RAW.rowKey, Literal(key)))
                graph.add((EX[key], RAW.rowDigest, Literal(digest * 64)))
        found = {(str(r.change), str(r.key)) for r in store.query(query)}
        self.assertEqual(found, {("changed", "b"), ("removed", "c"), ("added", "d")})


if __name__ == "__main__":
    unittest.main()
