"""Story-owned data element usages preserve reusable meanings and input defaults."""

from itertools import combinations, product
from pathlib import Path
import re
import unittest

from owlrl import DeductiveClosure, OWLRL_Semantics
from pyshacl import validate
from rdflib import BNode, Graph, Literal, Namespace, RDF, RDFS, URIRef
from rdflib.namespace import OWL

from ekgid import ID
from story_data import in_use_case


ROOT = Path(__file__).resolve().parents[1]
STORY = Namespace("https://ekgf.org/ontology/story#")
DATA_ELEMENT = Namespace("https://ekgf.org/ontology/data-element#")
SH = Namespace("http://www.w3.org/ns/shacl#")
EX = Namespace("https://example.test/")
ERROR = URIRef("http://www.daml.org/2002/03/agents/agent-ont#error")
ROLES = (
    (STORY.input, STORY.StoryInput),
    (STORY.output, STORY.StoryOutput),
    (STORY.dependent, STORY.StoryDependent),
)
FLAGS = (STORY.isMandatory, STORY.isServerProvided)


class StoryDataElementUsageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.story = Graph().parse(ROOT / "ekgf-story.ttl", format="turtle")
        cls.ontology = cls.story + Graph().parse(ROOT / "ekgf-data-element.ttl", format="turtle")

    def reason(self, data):
        graph = self.ontology + data
        DeductiveClosure(OWLRL_Semantics).expand(graph)
        return graph

    def assert_valid(self, data, expected=True, inference="rdfs", inplace=False):
        conforms, _, report = validate(
            data if inplace else in_use_case(data),
            shacl_graph=self.story, ont_graph=self.ontology,
            inference=inference, do_owl_imports=False, inplace=inplace,
        )
        self.assertEqual(conforms, expected, report)

    def fixture(self, predicate=STORY.input, kind=STORY.StoryInput,
                usage=EX.usage):
        data = Graph()
        data.add((ID.story, RDF.type, STORY.Story))
        data.add((ID.story, predicate, usage))
        data.add((usage, RDF.type, kind))
        data.add((usage, DATA_ELEMENT.dataElement, ID.data_element))
        data.add((ID.data_element, RDF.type, DATA_ELEMENT.DataElement))
        return data

    def test_specific_links_infer_usage_types_and_general_link(self):
        data = Graph()
        usages = []
        for predicate, kind in ROLES:
            usage = BNode()
            usages.append((usage, kind))
            data.add((ID.story, predicate, usage))
            data.add((usage, DATA_ELEMENT.dataElement, ID.data_element))
        graph = self.reason(data)
        self.assertIn((ID.story, RDF.type, STORY.Story), graph)
        self.assertIn((ID.data_element, RDF.type, DATA_ELEMENT.DataElement), graph)
        self.assertNotIn((ID.data_element, RDF.type, STORY.StoryDataElementUsage), graph)
        for usage, kind in usages:
            with self.subTest(kind=kind):
                self.assertIn((usage, RDF.type, kind), graph)
                self.assertIn((usage, RDF.type, STORY.StoryDataElementUsage), graph)
                self.assertIn((ID.story, STORY.dataElementUsage, usage), graph)
                self.assertNotIn((usage, RDF.type, DATA_ELEMENT.DataElement), graph)
        self.assertFalse(list(graph.objects(None, ERROR)))

    def test_named_and_blank_usages_validate_for_each_role(self):
        for predicate, kind in ROLES:
            for usage in (EX.usage, BNode()):
                with self.subTest(kind=kind, usage=usage):
                    self.assert_valid(self.fixture(predicate, kind, usage))

    def test_general_link_requires_one_resolved_role(self):
        for _, kind in ROLES:
            with self.subTest(kind=kind):
                self.assert_valid(self.fixture(STORY.dataElementUsage, kind))
        data = self.fixture(STORY.dataElementUsage, STORY.StoryDataElementUsage)
        self.assert_valid(data, False)

    def test_input_flags_infer_the_role_of_a_general_usage_link(self):
        for flag in FLAGS:
            with self.subTest(flag=flag):
                data = self.fixture(STORY.dataElementUsage, STORY.StoryDataElementUsage)
                data.add((EX.usage, flag, Literal(False)))
                self.assert_valid(data)
                graph = self.reason(data)
                self.assertIn((EX.usage, RDF.type, STORY.StoryInput), graph)
                self.assertFalse(list(graph.objects(None, ERROR)))

    def test_missing_owner_or_data_element_is_rejected_including_subclasses(self):
        for predicate, kind in ROLES:
            for missing in ("owner", "data element"):
                with self.subTest(kind=kind, missing=missing):
                    data = self.fixture(predicate, kind)
                    data.remove((EX.usage, RDF.type, kind))
                    data.add((EX.SpecializedUsage, RDFS.subClassOf, kind))
                    data.add((EX.usage, RDF.type, EX.SpecializedUsage))
                    if missing == "owner":
                        data.remove((ID.story, predicate, EX.usage))
                    else:
                        data.remove((EX.usage, DATA_ELEMENT.dataElement, ID.data_element))
                    self.assert_valid(data, False)

    def test_multiple_owners_are_rejected_across_specialized_and_general_links(self):
        for second_predicate in (STORY.input, STORY.dataElementUsage):
            with self.subTest(second_predicate=second_predicate):
                data = self.fixture()
                data.add((ID.otherStory, RDF.type, STORY.Story))
                data.add((ID.otherStory, second_predicate, EX.usage))
                self.assert_valid(data, False, inference="none")

    def test_repeated_links_from_one_owner_count_once(self):
        data = self.fixture()
        data.add((ID.story, STORY.dataElementUsage, EX.usage))
        self.assert_valid(data)

    def test_multiple_data_elements_are_rejected(self):
        data = self.fixture()
        data.add((EX.usage, DATA_ELEMENT.dataElement, ID.otherDataElement))
        data.add((ID.otherDataElement, RDF.type, DATA_ELEMENT.DataElement))
        self.assert_valid(data, False)

    def test_owl_rejects_explicitly_distinct_owners_or_data_elements(self):
        for conflict in ("owners", "data elements"):
            with self.subTest(conflict=conflict):
                data = self.fixture()
                if conflict == "owners":
                    data.add((ID.otherStory, STORY.dataElementUsage, EX.usage))
                    data.add((ID.story, OWL.differentFrom, ID.otherStory))
                else:
                    data.add((EX.usage, DATA_ELEMENT.dataElement, ID.otherDataElement))
                    data.add((ID.data_element, OWL.differentFrom, ID.otherDataElement))
                self.assertTrue(list(self.reason(data).objects(None, ERROR)))

    def test_shared_data_element_does_not_merge_stories_or_their_usages(self):
        data = self.fixture()
        data.add((ID.otherStory, STORY.input, EX.otherUsage))
        data.add((EX.otherUsage, DATA_ELEMENT.dataElement, ID.data_element))
        data.add((ID.story, OWL.differentFrom, ID.otherStory))
        data.add((EX.usage, OWL.differentFrom, EX.otherUsage))
        self.assert_valid(data)
        graph = self.reason(data)
        self.assertNotIn((ID.story, OWL.sameAs, ID.otherStory), graph)
        self.assertNotIn((EX.usage, OWL.sameAs, EX.otherUsage), graph)
        self.assertFalse(list(graph.objects(None, ERROR)))

    def test_usages_of_one_data_element_on_one_story_keep_distinct_flags(self):
        data = self.fixture()
        data.add((ID.story, STORY.input, EX.otherUsage))
        data.add((EX.otherUsage, DATA_ELEMENT.dataElement, ID.data_element))
        data.add((EX.usage, OWL.differentFrom, EX.otherUsage))
        for usage, mandatory, provided in ((EX.usage, True, False),
                                            (EX.otherUsage, False, True)):
            data.add((usage, STORY.isMandatory, Literal(mandatory)))
            data.add((usage, STORY.isServerProvided, Literal(provided)))
        self.assert_valid(data)
        graph = self.reason(data)
        self.assertNotIn((EX.usage, OWL.sameAs, EX.otherUsage), graph)
        self.assertFalse(list(graph.objects(None, ERROR)))
        for usage, mandatory, provided in ((EX.usage, True, False),
                                            (EX.otherUsage, False, True)):
            with self.subTest(usage=usage):
                self.assertEqual(set(graph.objects(usage, STORY.isMandatory)),
                                 {Literal(mandatory)})
                self.assertEqual(set(graph.objects(usage, STORY.isServerProvided)),
                                 {Literal(provided)})

    def test_a_data_element_cannot_double_as_its_usage(self):
        data = self.fixture(usage=ID.data_element)
        self.assert_valid(data, False)
        self.assertTrue(list(self.reason(data).objects(None, ERROR)))

    def test_different_roles_use_separate_usage_objects(self):
        for (first_predicate, first_kind), (second_predicate, second_kind) in combinations(ROLES, 2):
            with self.subTest(first_kind=first_kind, second_kind=second_kind):
                data = self.fixture(first_predicate, first_kind)
                data.add((ID.story, second_predicate, EX.usage))
                self.assert_valid(data, False)
                self.assertTrue(list(self.reason(data).objects(None, ERROR)))
                data.remove((ID.story, second_predicate, EX.usage))
                data.add((ID.story, second_predicate, EX.otherUsage))
                data.add((EX.otherUsage, DATA_ELEMENT.dataElement, ID.data_element))
                self.assert_valid(data)

    def test_input_flags_accept_independent_boolean_values(self):
        for mandatory, provided in product((False, True), repeat=2):
            with self.subTest(mandatory=mandatory, provided=provided):
                data = self.fixture()
                data.add((EX.usage, STORY.isMandatory, Literal(mandatory)))
                data.add((EX.usage, STORY.isServerProvided, Literal(provided)))
                self.assert_valid(data)

    def test_absent_flags_validate_without_materializing_defaults(self):
        data = in_use_case(self.fixture())
        self.assert_valid(data, inplace=True)
        graph = self.reason(data)
        for flag in FLAGS:
            with self.subTest(flag=flag):
                self.assertFalse(list(data.objects(EX.usage, flag)))
                self.assertFalse(list(graph.objects(EX.usage, flag)))
                shapes = [shape for shape in self.story.objects(STORY.StoryInputShape, SH.property)
                          if (shape, SH.path, flag) in self.story]
                self.assertEqual(len(shapes), 1)
                self.assertEqual(set(self.story.objects(shapes[0], SH.defaultValue)),
                                 {Literal(False)})

    def test_invalid_or_conflicting_flags_are_rejected(self):
        for flag in FLAGS:
            for values in ((Literal("true"),), (Literal(1),), (EX.value,),
                           (Literal(True), Literal(False))):
                with self.subTest(flag=flag, values=values):
                    data = self.fixture()
                    for value in values:
                        data.add((EX.usage, flag, value))
                    self.assert_valid(data, False)

    def test_flags_are_only_for_input_usages(self):
        for predicate, kind in ROLES[1:]:
            for flag in FLAGS:
                with self.subTest(kind=kind, flag=flag):
                    data = self.fixture(predicate, kind)
                    data.add((EX.usage, flag, Literal(False)))
                    self.assert_valid(data, False)

    def test_input_flags_cannot_bypass_owner_and_data_element_validation(self):
        for flag in FLAGS:
            with self.subTest(flag=flag):
                data = Graph()
                data.add((EX.usage, flag, Literal(True)))
                self.assert_valid(data, False)

    def test_literal_usage_and_data_element_links_are_rejected(self):
        for predicate, kind in ROLES:
            for endpoint in ("usage", "data element"):
                with self.subTest(kind=kind, endpoint=endpoint):
                    data = self.fixture(predicate, kind)
                    if endpoint == "usage":
                        data.add((ID.story, predicate, Literal("usage")))
                    else:
                        data.remove((EX.usage, DATA_ELEMENT.dataElement, ID.data_element))
                        data.add((EX.usage, DATA_ELEMENT.dataElement, Literal("data element")))
                    self.assert_valid(data, False)

    def test_retired_predicates_are_undeclared_and_rejected(self):
        for predicate, value in ((STORY.hasInput, EX.usage),
                                 (STORY.hasOutput, EX.usage),
                                 (STORY.serverProvidedIRI, Literal(True))):
            with self.subTest(predicate=predicate):
                self.assertFalse(list(self.story.objects(predicate, RDF.type)))
                data = self.fixture()
                data.add((ID.story, predicate, value))
                self.assert_valid(data, False)

    def test_retired_parameter_classes_are_undeclared_and_rejected(self):
        for kind in (STORY.MandatoryParameter, STORY.OptionalParameter,
                     STORY.OptionalStoryOutput):
            with self.subTest(kind=kind):
                self.assertNotIn((kind, RDF.type, OWL.Class), self.story)
                data = self.fixture()
                data.add((EX.usage, RDF.type, kind))
                self.assert_valid(data, False)

    def test_general_has_data_element_does_not_impose_story_usage_or_local_cardinality(self):
        self.assertFalse(list(self.ontology.objects(DATA_ELEMENT.dataElement, RDFS.domain)))
        data = Graph()
        data.add((EX.resource, DATA_ELEMENT.dataElement, ID.firstDataElement))
        data.add((EX.resource, DATA_ELEMENT.dataElement, ID.secondDataElement))
        data.add((ID.firstDataElement, OWL.differentFrom, ID.secondDataElement))
        self.assert_valid(data)
        graph = self.reason(data)
        self.assertNotIn((EX.resource, RDF.type, STORY.StoryDataElementUsage), graph)
        self.assertFalse(list(graph.objects(None, ERROR)))

    def test_documented_example_validates_and_reuses_one_template_manifestation(self):
        document = (ROOT / "docs/story-data-element-usages.md").read_text()
        examples = re.findall(r"```turtle\n(.*?)```", document, re.DOTALL)
        self.assertEqual(len(examples), 1)
        data = Graph().parse(data=examples[0], format="turtle")
        conforms, _, report = validate(
            data, shacl_graph=self.story, ont_graph=self.story,
            inference="rdfs", do_owl_imports=False,
        )
        self.assertTrue(conforms, report)
        manifestations = set(data.subjects(RDF.type, DATA_ELEMENT.TemplateParameterManifestation))
        self.assertEqual(len(manifestations), 1)
        manifestation, = manifestations
        self.assertEqual(set(data.objects(manifestation, RDFS.label)),
                         {Literal("$m")})
        self.assertEqual(set(data.objects(manifestation, DATA_ELEMENT.manifestationValue)),
                         {Literal("$m")})
        self.assertEqual(len(set(data.subjects(DATA_ELEMENT.occurrenceOf, manifestation))), 2)
        graph = self.reason(data)
        self.assertIn((manifestation, RDF.type, DATA_ELEMENT.TemplateParameterManifestation), graph)
        self.assertNotIn((manifestation, RDF.type, DATA_ELEMENT.SPARQLVariableManifestation), graph)
        self.assertFalse(list(graph.objects(None, ERROR)))


if __name__ == "__main__":
    unittest.main()
