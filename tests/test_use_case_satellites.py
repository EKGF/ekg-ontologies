"""The use case is the center; satellites attach to it without changing it."""

import re
import unittest

from owlrl import DeductiveClosure, OWLRL_Semantics, RDFS_Semantics
from rdflib import Graph, Namespace, RDF, RDFS, URIRef
from rdflib.namespace import OWL

from ekgid import ID
from test_governance_registry import ERROR, EX, ROOT, turtle
from turtle_sources import turtle_sources


EKGF = "https://ekgf.org/ontology/"
USE_CASE = Namespace(EKGF + "use-case#")
ANNOTATION = Namespace(EKGF + "annotation#")
CLAIM = Namespace(EKGF + "claim#")
OUTCOME = Namespace(EKGF + "outcome#")
PERSONA = Namespace(EKGF + "persona#")
DATA_ELEMENT = Namespace(EKGF + "data-element#")
STORY = Namespace(EKGF + "story#")
PROJECT = Namespace("https://example.test/ontology/project#")
RELATIONSHIP = URIRef("urn:uuid:fa48a552-6f45-4f01-872e-0146622295d6")
SATELLITES = {"outcome": OUTCOME, "persona": PERSONA, "data-element": DATA_ELEMENT, "story": STORY}
MOVED = {
    "hasOutcome": OUTCOME, "involvedInUseCase": PERSONA, "usedInUseCase": DATA_ELEMENT, "ownsDataElementSet": DATA_ELEMENT,
}


class UseCaseSatelliteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.use_case = turtle("ekgf-use-case.ttl")
        cls.satellites = {name: turtle(f"ekgf-{name}.ttl") for name in SATELLITES}
        guide = (ROOT / "docs/attaching-to-use-cases.md").read_text()
        ontology, data = re.findall(r"```turtle\n(.*?)```", guide, re.DOTALL)
        cls.project = Graph().parse(data=ontology, format="turtle")
        cls.data = Graph().parse(data=data, format="turtle")
        cls.query, = re.findall(r"```sparql\n(.*?)```", guide, re.DOTALL)

    def attached(self, graph):
        return {row.satellite for row in graph.query(self.query)}

    def test_use_case_imports_only_the_annotation_and_claim_ontologies(self):
        self.assertEqual(set(self.use_case.objects(URIRef(str(USE_CASE)), OWL.imports)),
                         {URIRef(str(ANNOTATION)), URIRef(str(CLAIM))})
        # The Claim Ontology is no satellite: it imports only the Annotation Ontology.
        claim = turtle("ekgf-claim.ttl")
        self.assertEqual(set(claim.objects(URIRef(str(CLAIM)), OWL.imports)),
                         {URIRef(str(ANNOTATION))})

    def test_use_case_axioms_mention_no_satellite(self):
        foreign = {term for triple in self.use_case for term in triple
                   if isinstance(term, URIRef) and str(term).startswith(EKGF)
                   and not str(term).startswith((str(USE_CASE), str(ANNOTATION), str(CLAIM)))}
        self.assertEqual(foreign, set())

    def test_satellites_import_the_use_case(self):
        for name, graph in self.satellites.items():
            with self.subTest(satellite=name):
                self.assertIn((URIRef(str(SATELLITES[name])), OWL.imports,
                               URIRef(str(USE_CASE))), graph)

    def test_ekgf_imports_have_no_cycle(self):
        imports = {}
        for path in ROOT.glob("ekgf-*.ttl"):
            graph = Graph().parse(path, format="turtle")
            ontology, = graph.subjects(RDF.type, OWL.Ontology)
            imports[ontology] = set(graph.objects(ontology, OWL.imports))
        while imports:
            ready = {name for name, targets in imports.items()
                     if not targets & set(imports)}
            self.assertTrue(ready, f"Import cycle among {sorted(imports)}")
            for name in ready:
                del imports[name]

    def test_each_satellite_owns_its_links(self):
        for name, owner in MOVED.items():
            with self.subTest(term=name):
                graph = self.satellites[str(owner).removeprefix(EKGF).rstrip("#")]
                self.assertIn((owner[name], RDF.type, OWL.ObjectProperty), graph)
                for path in set(turtle_sources(ROOT)) - {ROOT / "dataset/retired-iris.ttl"}:
                    self.assertNotIn(f"use-case:{name}", path.read_text(), path)
                    self.assertNotIn(f"{USE_CASE}{name}>", path.read_text(), path)

    def test_any_resource_can_have_an_outcome(self):
        self.assertEqual(
            list(self.satellites["outcome"].objects(OUTCOME.hasOutcome, RDFS.domain)), [])

    def test_a_project_attaches_with_only_the_use_case_ontology(self):
        graph = self.use_case + self.project + self.data
        self.assertEqual(self.attached(graph), {EX.portalRenewal})
        DeductiveClosure(RDFS_Semantics).expand(graph)
        self.assertIn((EX.portalRenewal, USE_CASE.attachedTo, ID.caseReview), graph)
        self.assertNotIn((EX.portalRenewal, USE_CASE.usedIn, ID.caseReview), graph)

    def test_an_undeclared_link_is_not_found(self):
        graph = self.use_case + self.data
        self.assertEqual(self.attached(graph), set())

    def test_every_kind_of_satellite_is_found(self):
        ontologies = self.use_case + self.project + self.data
        for satellite in self.satellites.values():
            ontologies += satellite
        data = Graph()
        data.add((ID.story, STORY.partOfUseCase, ID.caseReview))
        for node, link in ((ID.child, USE_CASE.partOf), (ID.shared, USE_CASE.usedIn)):
            data.add((node, RDF.type, USE_CASE.UseCase))
            data.add((node, link, ID.caseReview))
        data.add((RELATIONSHIP, OUTCOME.targetOutcome, ID.outcome))
        data.add((ID.reviewer, PERSONA.involvedInUseCase, ID.caseReview))
        data.add((ID.customer, DATA_ELEMENT.usedInUseCase, ID.caseReview))
        data.add((RELATIONSHIP, OUTCOME.useCase, ID.caseReview))
        expected = {EX.portalRenewal, ID.story, ID.reviewer, ID.customer,
                    RELATIONSHIP}
        graph = ontologies + data
        self.assertEqual(self.attached(graph), expected)
        DeductiveClosure(OWLRL_Semantics).expand(graph)
        self.assertEqual(set(graph.subjects(USE_CASE.attachedTo, ID.caseReview)),
                         expected | {ID.child, ID.shared})
        self.assertEqual(set(graph.subjects(USE_CASE.usedIn, ID.caseReview)),
                         {ID.customer, ID.shared})
        self.assertEqual(set(graph.subjects(USE_CASE.partOf, ID.caseReview)),
                         {ID.child})
        self.assertIn((ID.caseReview, OUTCOME.hasOutcome, ID.outcome), graph)
        self.assertFalse(list(graph.objects(None, ERROR)))


if __name__ == "__main__":
    unittest.main()
