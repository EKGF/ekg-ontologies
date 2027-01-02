"""Data elements retain their identity across uses and manifestations."""

import unittest

from owlrl import DeductiveClosure, OWLRL_Semantics
from rdflib import Graph, Literal, Namespace, RDF, RDFS, URIRef
from rdflib.namespace import OWL, SKOS

from ekgid import ID
from test_governance_registry import ERROR, EX, ROOT, turtle
from turtle_sources import turtle_sources


DATA_ELEMENT = Namespace("https://ekgf.org/ontology/data-element#")
STORY = Namespace("https://ekgf.org/ontology/story#")
USE_CASE = Namespace("https://ekgf.org/ontology/use-case#")
LIFECYCLE = Namespace("https://ekgf.org/ontology/lifecycle#")
SH = Namespace("http://www.w3.org/ns/shacl#")


class DataElementTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ontologies = Graph()
        for name in ("data-element", "persona", "story", "use-case"):
            cls.ontologies += turtle(f"ekgf-{name}.ttl")

    def reason(self, data):
        graph = self.ontologies + data
        DeductiveClosure(OWLRL_Semantics).expand(graph)
        return graph

    def test_formal_class_has_one_shared_definition(self):
        self.assertIn((DATA_ELEMENT.DataElement, RDF.type, OWL.Class),
                      self.ontologies)
        self.assertEqual(
            set(self.ontologies.objects(DATA_ELEMENT.DataElement, RDFS.label)),
            {Literal("Data Element", lang="en")},
        )
        self.assertEqual(
            len(set(self.ontologies.objects(DATA_ELEMENT.DataElement, RDFS.comment))),
            1,
        )

    def test_retired_names_are_absent_from_all_rdf_sources(self):
        retired = {"DataElementConcept", "ConceptManifestation", "ConceptSet", "hasConcept", "hasManifestation",
                   "inConceptSet", "ownsConceptSet", "StoryConceptUsage", "hasConceptUsage", "hasInputConcept",
                   "hasOutputConcept", "hasDependentConcept", "ConceptValue", "conceptValue"}
        for path in sorted(set(turtle_sources(ROOT)) - {ROOT / "dataset/retired-iris.ttl"}):
            with self.subTest(path=path.relative_to(ROOT)):
                terms = {str(term) for triple in Graph().parse(path, format="turtle") for term in triple
                         if isinstance(term, URIRef) and str(term).startswith("https://ekgf.org/ontology/")}
                self.assertFalse({term for term in terms if term.partition("#")[2] in retired
                                  or term.startswith("https://ekgf.org/ontology/concept")})

    def test_story_use_case_and_manifestation_links_infer_the_new_class(self):
        data = Graph()
        usages = []
        for data_element, predicate in ((ID.input, STORY.input),
                                   (ID.output, STORY.output),
                                   (ID.dependency, STORY.dependent)):
            usage = URIRef(str(data_element) + "Usage")
            usages.append(usage)
            data.add((ID.story, predicate, usage))
            data.add((usage, DATA_ELEMENT.dataElement, data_element))
        links = (
            (ID.input, (usages[0], DATA_ELEMENT.dataElement, ID.input)),
            (ID.output, (usages[1], DATA_ELEMENT.dataElement, ID.output)),
            (ID.dependency, (usages[2], DATA_ELEMENT.dataElement, ID.dependency)),
            (ID.parameterDataElement, (EX.parameter, DATA_ELEMENT.dataElement, ID.parameterDataElement)),
            (ID.used, (ID.used, DATA_ELEMENT.usedInUseCase, ID.useCase)),
            (ID.member, (ID.member, DATA_ELEMENT.inDataElementSet, EX.dataElementSet)),
            (ID.manifested, (ID.manifested, DATA_ELEMENT.manifestation, EX.manifestation)),
        )
        for _, triple in links:
            data.add(triple)
        graph = self.reason(data)
        for data_element, _ in links:
            with self.subTest(data_element=data_element):
                self.assertIn((data_element, RDF.type, DATA_ELEMENT.DataElement), graph)
        self.assertIn((EX.dataElementSet, RDF.type, DATA_ELEMENT.DataElementSet), graph)
        self.assertIn((EX.manifestation, RDF.type, DATA_ELEMENT.DataElementManifestation), graph)
        for usage in usages:
            self.assertNotIn((usage, RDF.type, DATA_ELEMENT.DataElement), graph)
        self.assertFalse(list(graph.objects(None, ERROR)))

    def test_reused_data_element_is_not_a_skos_concept_or_its_manifestations(self):
        data = Graph()
        data.add((ID.customer, DATA_ELEMENT.usedInUseCase, ID.firstUseCase))
        data.add((ID.customer, DATA_ELEMENT.usedInUseCase, ID.secondUseCase))
        data.add((ID.customer, DATA_ELEMENT.preferredBusinessTerm, EX.customerTerm))
        data.add((EX.customerTerm, RDF.type, DATA_ELEMENT.BusinessTerm))
        data.add((EX.customerTerm, RDFS.label, Literal("Customer", lang="en")))
        manifestations = (
            (EX.owlManifestation, DATA_ELEMENT.OWLClassManifestation, EX.Customer, OWL.Class),
            (EX.shapeManifestation, DATA_ELEMENT.SHACLShapeManifestation, EX.CustomerShape, SH.NodeShape),
            (EX.skosManifestation, DATA_ELEMENT.SKOSConceptManifestation, EX.customerSKOS, SKOS.Concept),
        )
        for manifestation, kind, resource, resource_type in manifestations:
            data.add((ID.customer, DATA_ELEMENT.manifestation, manifestation))
            data.add((manifestation, RDF.type, kind))
            data.add((manifestation, DATA_ELEMENT.manifestationResource, resource))
            data.add((resource, RDF.type, resource_type))
        graph = self.reason(data)
        self.assertNotIn((ID.customer, RDF.type, SKOS.Concept), graph)
        self.assertIn((ID.customer, RDF.type, DATA_ELEMENT.DataElement), graph)
        self.assertNotIn((ID.customer, RDF.type, DATA_ELEMENT.DataElementManifestation), graph)
        self.assertIn((ID.customer, DATA_ELEMENT.manifestation, EX.customerTerm), graph)
        for manifestation, _, resource, resource_type in manifestations:
            with self.subTest(manifestation=manifestation):
                self.assertIn((manifestation, RDF.type, DATA_ELEMENT.DataElementManifestation), graph)
                self.assertIn((resource, RDF.type, resource_type), graph)
                self.assertNotIn((ID.customer, RDF.type, resource_type), graph)
                self.assertNotIn((resource, RDF.type, DATA_ELEMENT.DataElement), graph)
                self.assertNotIn((ID.customer, OWL.sameAs, resource), graph)
        self.assertFalse(list(graph.objects(None, ERROR)))

    def test_new_class_keeps_the_continuous_improvement_lifecycle(self):
        bindings = turtle("dataset/lifecycle-bindings.ttl")
        self.assertIn((
            URIRef("https://ekgf.org/lifecycle/continuous-improvement"),
            LIFECYCLE.appliesTo,
            DATA_ELEMENT.DataElement,
        ), bindings)

    def test_new_class_remains_disjoint_from_stories_and_use_cases(self):
        for other_class in (STORY.Story, USE_CASE.UseCase):
            with self.subTest(other_class=other_class):
                data = Graph()
                data.add((ID.conflict, RDF.type, DATA_ELEMENT.DataElement))
                data.add((ID.conflict, RDF.type, other_class))
                self.assertTrue(list(self.reason(data).objects(None, ERROR)),
                                "Expected the existing class disjointness to apply")


if __name__ == "__main__":
    unittest.main()
