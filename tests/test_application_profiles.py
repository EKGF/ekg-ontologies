"""An application profile applies to a use case and to every use case beneath it."""

import re
import unittest

from owlrl import DeductiveClosure, OWLRL_Semantics
from pyshacl import validate
from rdflib import Graph, Namespace, RDF, RDFS
from rdflib.namespace import DCTERMS, OWL, PROF

from ekgid import ID
from test_governance_registry import ARTGOV, ERROR, EX, ROOT, turtle


USE_CASE = Namespace("https://ekgf.org/ontology/use-case#")
SH = Namespace("http://www.w3.org/ns/shacl#")
SHAPE = ARTGOV.UseCaseApplicationProfileShape
LINK = ARTGOV.applicationProfile


class ApplicationProfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.governance = turtle("ekgf-artifact-governance.ttl")
        cls.ontology = cls.governance + turtle("ekgf-use-case.ttl")
        cls.guide = (ROOT / "docs/application-profiles.md").read_text()
        example, = re.findall(r"```turtle\n(.*?)```", cls.guide, re.DOTALL)
        cls.example = Graph().parse(data=example, format="turtle")
        cls.query, = re.findall(r"```sparql\n(.*?)```", cls.guide, re.DOTALL)

    def data(self, statements=""):
        """Two profiles, and four use cases below each other: root, area, child and leaf."""
        text = f"""
            @prefix artgov: <{ARTGOV}> .
            @prefix dcterms: <{DCTERMS}> .
            @prefix prof: <{PROF}> .
            @prefix use-case: <{USE_CASE}> .
            @prefix ex: <{EX}> .
            ex:catalog a prof:Profile .
            ex:privacy a prof:Profile .
            ex:root a use-case:UseCase .
            ex:area a use-case:UseCase ; use-case:partOf ex:root .
            ex:child a use-case:UseCase ; use-case:partOf ex:area .
            ex:leaf a use-case:UseCase ; use-case:partOf ex:child .
            ex:other a use-case:UseCase ; use-case:partOf ex:root .
            {statements}
        """
        text = re.sub(r"\bex:(root|area|child|leaf|other|second)\b", lambda name: f"<{ID[name[1]]}>", text)
        return Graph().parse(format="turtle", data=text)

    def failures(self, data, inference="none"):
        """The focus node and the shape of each result."""
        _, report, _ = validate(data, shacl_graph=self.ontology, ont_graph=self.ontology,
                                inference=inference, do_owl_imports=False)
        return {(report.value(result, SH.focusNode), report.value(result, SH.sourceShape))
                for result in report.subjects(RDF.type, SH.ValidationResult)}

    def assert_valid(self, data):
        for inference in ("none", "rdfs"):
            with self.subTest(inference=inference):
                self.assertEqual(self.failures(data, inference), set())

    def assert_reported(self, statements, node=ID.area):
        found = self.failures(self.data(statements))
        self.assertEqual({focus for focus, _ in found}, {node}, found)
        self.assertEqual(len(found), 1, found)

    def reason(self, data):
        graph = self.ontology + data
        DeductiveClosure(OWLRL_Semantics).expand(graph)
        return graph

    def applicable(self, data):
        """Each use case with a profile, and the use case that states the profile."""
        return {(row.useCase, row.profile, row.statedBy) for row in data.query(self.query)}

    # Vocabulary

    def test_a_profile_is_a_w3c_profile_and_not_a_class_of_our_own(self):
        self.assertIn((LINK, RDFS.range, PROF.Profile), self.governance)
        self.assertIn((LINK, RDFS.domain, USE_CASE.UseCase), self.governance)
        self.assertIn((PROF.Profile, RDF.type, OWL.Class), self.governance)
        self.assertEqual(list(self.governance.objects(PROF.Profile, RDFS.isDefinedBy)), [])

    def test_the_link_does_not_claim_that_the_use_case_conforms(self):
        graph = self.reason(self.data("ex:area artgov:applicationProfile ex:catalog ."))
        self.assertEqual(list(graph.objects(ID.area, DCTERMS.conformsTo)), [])
        self.assertEqual(list(graph.objects(EX.catalog, USE_CASE.attachedTo)), [])

    # Valid data

    def test_use_cases_can_have_none_one_or_several_profiles(self):
        for statements in ("", "ex:area artgov:applicationProfile ex:catalog .",
                           "ex:area artgov:applicationProfile ex:catalog , ex:privacy ."):
            with self.subTest(statements=statements):
                self.assert_valid(self.data(statements))

    def test_use_cases_can_share_a_profile(self):
        self.assert_valid(self.data("""ex:child artgov:applicationProfile ex:privacy .
            ex:other artgov:applicationProfile ex:privacy ."""))

    def test_a_profile_can_be_repeated_below_the_use_case_that_states_it(self):
        self.assert_valid(self.data("""ex:root artgov:applicationProfile ex:catalog .
            ex:child artgov:applicationProfile ex:catalog ."""))

    def test_conforms_to_on_a_use_case_stays_valid(self):
        self.assert_valid(self.data("ex:area dcterms:conformsTo ex:catalog , ex:anything ."))

    # Invalid data

    def test_the_value_is_a_profile_with_an_iri(self):
        for value in ("ex:unknown", '"catalog"', "ex:root", "ex:policy", "[ a prof:Profile ]"):
            with self.subTest(value=value):
                self.assert_reported(f"""ex:area artgov:applicationProfile {value} .
                    ex:policy a artgov:DatasetPolicy .
                    artgov:DatasetPolicy artgov:appliesToType ex:Dataset .""")

    def test_the_subject_is_a_use_case(self):
        self.assert_reported("ex:dataset artgov:applicationProfile ex:catalog .", EX.dataset)

    # Inheritance

    def test_a_profile_applies_to_every_level_beneath_and_nowhere_else(self):
        data = self.data("""ex:area artgov:applicationProfile ex:catalog .
            ex:child artgov:applicationProfile ex:privacy .""")
        self.assertEqual(self.applicable(data), {
            (ID.area, EX.catalog, ID.area),
            (ID.child, EX.catalog, ID.area),
            (ID.leaf, EX.catalog, ID.area),
            (ID.child, EX.privacy, ID.child),
            (ID.leaf, EX.privacy, ID.child),
        })

    def test_a_repeated_profile_names_every_use_case_that_states_it(self):
        data = self.data("""ex:root artgov:applicationProfile ex:catalog .
            ex:child artgov:applicationProfile ex:catalog .""")
        self.assertEqual({source for case, _, source in self.applicable(data) if case == ID.leaf},
                         {ID.root, ID.child})

    def test_being_used_in_a_use_case_does_not_pass_on_its_profiles(self):
        data = self.data("""ex:other artgov:applicationProfile ex:catalog .
            ex:leaf use-case:usedIn ex:other .""")
        for graph in (data, self.reason(data)):
            self.assertEqual(self.applicable(graph), {(ID.other, EX.catalog, ID.other)})

    def test_reasoning_adds_no_statement_that_hides_the_source(self):
        data = self.data("""ex:root artgov:applicationProfile ex:catalog .
            ex:child artgov:applicationProfile ex:privacy .""")
        graph = self.reason(data)
        self.assertEqual(set(graph.subject_objects(LINK)), set(data.subject_objects(LINK)))
        self.assertEqual(self.applicable(graph), self.applicable(data))
        self.assertFalse(list(graph.objects(None, ERROR)))

    def test_two_parents_are_reported_and_pass_on_the_profiles_of_both(self):
        data = self.data("""ex:second a use-case:UseCase ; artgov:applicationProfile ex:privacy .
            ex:child use-case:partOf ex:second .
            ex:area artgov:applicationProfile ex:catalog .""")
        self.assertEqual(self.failures(data), {(ID.child, USE_CASE.UseCaseSingleParentShape)})
        for graph in (data, self.reason(data)):
            for case in (ID.child, ID.leaf):
                self.assertEqual({row[1:] for row in self.applicable(graph) if row[0] == case},
                                 {(EX.catalog, ID.area), (EX.privacy, ID.second)})

    def test_a_cycle_is_reported_and_the_query_still_ends(self):
        data = self.data("""ex:root use-case:partOf ex:child .
            ex:area artgov:applicationProfile ex:catalog .""")
        cycle = {ID.root, ID.area, ID.child}
        self.assertEqual(self.failures(data),
                         {(case, USE_CASE.UseCaseAcyclicShape) for case in cycle})
        for graph in (data, self.reason(data)):
            self.assertEqual(self.applicable(graph), {
                (case, EX.catalog, ID.area) for case in cycle | {ID.leaf, ID.other}})

    # Documentation

    def test_the_documented_example_gives_the_documented_table(self):
        self.assert_valid(self.example)
        rows = re.findall(r"^\| (\w[\w ]*) \| (\w[\w ]*) \| (\w[\w ]*) \|$", self.guide, re.MULTILINE)
        self.assertEqual(rows.pop(0), ("Use case", "Profile", "Stated by"))
        for graph in (self.example, self.reason(self.example)):
            self.assertCountEqual(rows, [
                tuple(str(graph.value(node, RDFS.label)) for node in row)
                for row in self.applicable(graph)])

    def test_the_shape_is_documented_and_passes_meta_validation(self):
        for predicate in (RDFS.label, RDFS.comment, RDFS.isDefinedBy):
            self.assertTrue(list(self.governance.objects(SHAPE, predicate)))
        conforms, _, text = validate(self.data(), shacl_graph=self.ontology, meta_shacl=True,
                                     do_owl_imports=False)
        self.assertTrue(conforms, text)


if __name__ == "__main__":
    unittest.main()
