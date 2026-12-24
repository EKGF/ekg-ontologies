"""Source-code identifiers and their system-specific occurrences."""

import unittest

from owlrl import DeductiveClosure, OWLRL_Semantics
from rdflib import Literal, RDF, RDFS
from rdflib.namespace import OWL

from test_data_elements import DATA_ELEMENT
from test_governance_registry import ERROR, EX, turtle


class SourceCodeManifestationTests(unittest.TestCase):
    def setUp(self):
        self.graph = turtle("ekgf-data-element.ttl")

    def expand(self):
        DeductiveClosure(OWLRL_Semantics).expand(self.graph)
        self.assertFalse(list(self.graph.objects(None, ERROR)))

    def test_language_identifiers_inherit_the_common_source_code_type(self):
        for kind in (DATA_ELEMENT.JavaScriptIdentifierManifestation,
                     DATA_ELEMENT.PythonIdentifierManifestation,
                     DATA_ELEMENT.JavaIdentifierManifestation):
            self.assertIn((kind, RDF.type, OWL.Class), self.graph)
            self.assertIn((kind, RDFS.subClassOf,
                           DATA_ELEMENT.SourceCodeIdentifierManifestation), self.graph)
            self.graph.add((EX[str(kind).split("#")[-1]], RDF.type, kind))
        self.expand()
        for kind in (DATA_ELEMENT.JavaScriptIdentifierManifestation,
                     DATA_ELEMENT.PythonIdentifierManifestation,
                     DATA_ELEMENT.JavaIdentifierManifestation):
            identifier = EX[str(kind).split("#")[-1]]
            for parent in (DATA_ELEMENT.SourceCodeIdentifierManifestation,
                           DATA_ELEMENT.TechnicalManifestation,
                           DATA_ELEMENT.DataElementManifestation):
                self.assertIn((identifier, RDF.type, parent), self.graph)

    def test_unlisted_language_can_use_the_common_class_directly(self):
        self.graph.add((EX.identifier, RDF.type,
                        DATA_ELEMENT.SourceCodeIdentifierManifestation))
        self.graph.add((EX.identifier, DATA_ELEMENT.manifestationValue,
                        Literal("customer_id")))
        self.expand()
        self.assertIn((EX.identifier, RDF.type,
                       DATA_ELEMENT.TechnicalManifestation), self.graph)
        self.assertNotIn((EX.identifier, RDF.type,
                          DATA_ELEMENT.PythonIdentifierManifestation), self.graph)
        self.assertNotIn((DATA_ELEMENT.CypherIdentifierManifestation, RDFS.subClassOf,
                          DATA_ELEMENT.SourceCodeIdentifierManifestation), self.graph)

    def test_occurrences_record_distinct_systems_without_a_repository(self):
        self.assertIn((DATA_ELEMENT.sourceSystem, RDF.type, OWL.ObjectProperty), self.graph)
        self.assertIn((DATA_ELEMENT.sourceSystem, RDFS.domain,
                       DATA_ELEMENT.ManifestationOccurrence), self.graph)
        self.assertIn((DATA_ELEMENT.sourceSystem, RDFS.range, RDFS.Resource), self.graph)
        for occurrence, system in ((EX.firstOccurrence, EX.legacySystem),
                                   (EX.secondOccurrence, EX.reportingSystem)):
            self.graph.add((occurrence, DATA_ELEMENT.occurrenceOf, EX.identifier))
            self.graph.add((occurrence, DATA_ELEMENT.sourceSystem, system))
        self.expand()
        for occurrence in (EX.firstOccurrence, EX.secondOccurrence):
            self.assertIn((occurrence, RDF.type,
                           DATA_ELEMENT.ManifestationOccurrence), self.graph)
            self.assertFalse(list(self.graph.objects(occurrence,
                                                     DATA_ELEMENT.sourceRepository)))
        self.assertNotIn((EX.legacySystem, OWL.sameAs, EX.reportingSystem), self.graph)
        self.assertNotIn((EX.identifier, DATA_ELEMENT.sourceSystem, EX.legacySystem),
                         self.graph)


if __name__ == "__main__":
    unittest.main()
