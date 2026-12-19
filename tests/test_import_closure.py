"""Every ontology is usable with nothing but the ontologies it imports."""

import unittest

from rdflib import Graph, Namespace, RDF, RDFS, URIRef
from rdflib.namespace import OWL

from test_governance_registry import ROOT


EKGF = "https://ekgf.org/ontology/"
ANNOTATION = URIRef(EKGF + "annotation#")
SH = Namespace("http://www.w3.org/ns/shacl#")
BUILT_IN = (str(RDF), str(RDFS), str(OWL))
PROPERTY_TYPES = {OWL.AnnotationProperty, OWL.DatatypeProperty, OWL.ObjectProperty}
DECLARING_TYPES = PROPERTY_TYPES | {OWL.Class, RDFS.Datatype, OWL.NamedIndividual}


class ImportClosureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graphs = {}
        for path in sorted(ROOT.glob("ekgf-*.ttl")):
            graph = Graph().parse(path, format="turtle")
            ontology, = graph.subjects(RDF.type, OWL.Ontology)
            cls.graphs[ontology] = graph

    def closure(self, ontology):
        pending, reached = [ontology], set()
        while pending:
            current = pending.pop()
            if current in reached or current not in self.graphs:
                continue
            reached.add(current)
            pending.extend(self.graphs[current].objects(current, OWL.imports))
        return reached

    def declared(self, ontology, types):
        return {subject for member in self.closure(ontology)
                for kind in types
                for subject in self.graphs[member].subjects(RDF.type, kind)}

    def test_ekgf_imports_name_an_existing_ontology_exactly(self):
        for ontology, graph in self.graphs.items():
            for target in graph.objects(ontology, OWL.imports):
                if str(target).startswith(EKGF):
                    with self.subTest(ontology=ontology, target=target):
                        self.assertIn(target, self.graphs)

    def test_every_ontology_reaches_the_annotation_ontology(self):
        for ontology in self.graphs:
            with self.subTest(ontology=ontology):
                self.assertIn(ANNOTATION, self.closure(ontology))

    def test_every_ekgf_term_in_an_axiom_is_declared_in_the_closure(self):
        for ontology, graph in self.graphs.items():
            declared = self.declared(ontology, DECLARING_TYPES)
            used = {term for subject, predicate, value in graph
                    if not str(predicate).startswith(str(SH))
                    for term in (predicate, value)
                    if isinstance(term, URIRef) and str(term).startswith(EKGF)
                    and term not in self.graphs}
            with self.subTest(ontology=ontology):
                self.assertEqual(sorted(used - declared), [])

    def test_header_and_dublin_core_properties_are_declared_in_the_closure(self):
        for ontology, graph in self.graphs.items():
            declared = self.declared(ontology, PROPERTY_TYPES)
            used = set(graph.predicates(ontology))
            for declaration in graph.objects(ontology, SH.declare):
                used |= set(graph.predicates(declaration))
            used |= {predicate for predicate in graph.predicates()
                     if str(predicate).startswith("http://purl.org/dc/")}
            used = {term for term in used if not str(term).startswith(BUILT_IN)}
            with self.subTest(ontology=ontology):
                self.assertEqual(sorted(used - declared), [])


if __name__ == "__main__":
    unittest.main()
