"""A predicate starting with `is` promises a boolean, and links have one direction."""

import re
import unittest

from rdflib import Graph, RDF, RDFS, URIRef
from rdflib.namespace import OWL, XSD

from test_governance_registry import ROOT


class PredicateNamingTests(unittest.TestCase):
    def test_is_predicates_are_boolean_except_the_documented_ones(self):
        found = set()
        for path in ROOT.glob("ekgf-*.ttl"):
            graph = Graph().parse(path, format="turtle")
            ontology, = graph.subjects(RDF.type, OWL.Ontology)
            for kind in (OWL.ObjectProperty, OWL.DatatypeProperty, OWL.AnnotationProperty):
                for term in graph.subjects(RDF.type, kind):
                    name = str(term).rpartition("#")[2]
                    if (str(term).startswith(str(ontology)) and re.match("is[A-Z]", name)
                            and set(graph.objects(term, RDFS.range)) != {XSD.boolean}):
                        found.add(name)
        guide = (ROOT / "docs/naming.md").read_text()
        exceptions, = re.findall(r"Do not add to this list:\n\n(.*?)\n\n", guide, re.DOTALL)
        self.assertEqual(found, set(re.findall(r"`(is\w+)`", exceptions)))

    def test_no_inverse_pairs_except_the_documented_ones(self):
        found = []
        for path in ROOT.glob("ekgf-*.ttl"):
            graph = Graph().parse(path, format="turtle")
            for pair in graph.subject_objects(OWL.inverseOf):
                if all(isinstance(term, URIRef) for term in pair):
                    found.append(tuple(sorted(str(term).rpartition("#")[2] for term in pair)))
        guide = (ROOT / "docs/naming.md").read_text()
        table, = re.findall(r"Do not add to this table:\n\n(.*?)\n\n", guide, re.DOTALL)
        rows = re.findall(r"\| `(\w+)` \| `(\w+)` \|", table)
        self.assertEqual(sorted(found), sorted(tuple(sorted(row)) for row in rows))


if __name__ == "__main__":
    unittest.main()
