"""How predicates are named, and that links have one direction."""

import re
import unittest

from rdflib import Graph, RDF, RDFS, URIRef
from rdflib.namespace import OWL, XSD

from test_governance_registry import ROOT


class PredicateNamingTests(unittest.TestCase):
    def predicates(self, start):
        """The predicates whose name starts with this word, with their ranges."""
        for path in ROOT.glob("ekgf-*.ttl"):
            graph = Graph().parse(path, format="turtle")
            ontology, = graph.subjects(RDF.type, OWL.Ontology)
            for kind in (OWL.ObjectProperty, OWL.DatatypeProperty, OWL.AnnotationProperty):
                for term in graph.subjects(RDF.type, kind):
                    name = str(term).rpartition("#")[2]
                    if str(term).startswith(str(ontology)) and re.match(start + "[A-Z]", name):
                        yield name, set(graph.objects(term, RDFS.range))

    def exceptions(self, section):
        guide = (ROOT / "docs/naming.md").read_text()
        text, = re.findall(rf"## {section}\n(.*?)\n## ", guide, re.DOTALL)
        listed, = re.findall(r"Do not add to this list:\n\n(.*?)\n\n", text, re.DOTALL)
        return sorted(re.findall(r"`(\w+)`", listed))

    def test_is_predicates_are_boolean_except_the_documented_ones(self):
        found = sorted(name for name, ranges in self.predicates("is") if ranges != {XSD.boolean})
        self.assertEqual(found, self.exceptions("`is` means yes or no"))

    def test_links_leave_out_has_except_the_documented_ones(self):
        found = sorted(name for name, _ in self.predicates("has"))
        self.assertEqual(found, self.exceptions("Leave out `has`"))

    def test_every_link_is_defined_in_one_direction(self):
        pairs = set()
        for path in ROOT.glob("ekgf-*.ttl"):
            graph = Graph().parse(path, format="turtle")
            pairs |= {pair for pair in graph.subject_objects(OWL.inverseOf)
                      if all(isinstance(term, URIRef) for term in pair)}
        self.assertEqual(pairs, set())


if __name__ == "__main__":
    unittest.main()
