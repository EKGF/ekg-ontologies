"""A story contributes to an outcome, optionally in its own words."""

import re
import unittest

from owlrl import DeductiveClosure, OWLRL_Semantics
from pyshacl import validate
from rdflib import BNode, Graph, Literal, Namespace, RDF, RDFS, URIRef
from rdflib.namespace import OWL

from ekgid import ID
from test_governance_registry import ERROR, EX, ROOT, turtle


OUTCOME = Namespace("https://ekgf.org/ontology/outcome#")
STORY = Namespace("https://ekgf.org/ontology/story#")
USE_CASE = Namespace("https://ekgf.org/ontology/use-case#")
ANNOTATION = Namespace("https://ekgf.org/ontology/annotation#")
SH = Namespace("http://www.w3.org/ns/shacl#")
RELATIONSHIP = URIRef("urn:uuid:fa48a552-6f45-4f01-872e-0146622295d6")
CONTRIBUTION = STORY.StoryOutcomeContributionShape
AVAILABLE = STORY.StoryAvailableOutcomeShape
WORDING = OUTCOME.OutcomeContributionWordingShape


class OutcomeContributionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.outcome = turtle("ekgf-outcome.ttl")
        cls.story = turtle("ekgf-story.ttl")
        cls.shapes = cls.outcome + cls.story
        cls.ontology = cls.shapes + turtle("ekgf-use-case.ttl")
        cls.guide = (ROOT / "docs/outcome-contributions.md").read_text()

    def data(self, statements=""):
        """A story in a use case, and two outcomes, completed with these statements."""
        text = f"""
            @prefix outcome: <{OUTCOME}> .
            @prefix story: <{STORY}> .
            @prefix use-case: <{USE_CASE}> .
            @prefix rdfs: <{RDFS}> .
            @prefix ex: <{EX}> .
            ex:useCase a use-case:UseCase .
            ex:efficiency a outcome:Outcome .
            ex:trust a outcome:Outcome .
            ex:story a story:Story ; story:partOfUseCase ex:useCase .
            {statements}
        """
        text = re.sub(r"\bex:(useCase|efficiency|trust|story|other|parent|root|sibling)\b",
                      lambda name: f"<{ID[name[1]]}>", text)
        return Graph().parse(format="turtle", data=text)

    def results(self, data, inference="rdfs"):
        """The severity and the shape of each result, and the whole report as text."""
        _, report, text = validate(data, shacl_graph=self.shapes, ont_graph=self.ontology,
                                   inference=inference, do_owl_imports=False)
        found = list(report.subjects(RDF.type, SH.ValidationResult))
        return [report.value(result, SH.resultSeverity) for result in found], text

    def assert_valid(self, statements):
        for inference in ("none", "rdfs"):
            with self.subTest(inference=inference):
                data = self.data(statements)
                if inference == "none":
                    for node in set(data.objects(None, STORY.outcomeContribution)):
                        data.add((node, RDF.type, OUTCOME.OutcomeContribution))
                severities, text = self.results(data, inference)
                self.assertEqual(severities, [], text)

    def assert_reported(self, statements, message, severity=SH.Violation):
        severities, text = self.results(self.data(statements))
        self.assertIn(severity, severities, text)
        self.assertIn(message, " ".join(text.split()))
        if severity == SH.Warning:
            self.assertNotIn(SH.Violation, severities, text)

    def reason(self, data):
        graph = self.ontology + data
        DeductiveClosure(OWLRL_Semantics).expand(graph)
        return graph

    # Valid data

    def test_the_short_form_is_valid(self):
        self.assert_valid("ex:story story:contributesTo ex:efficiency , ex:trust .")

    def test_a_contribution_needs_no_phrase(self):
        self.assert_valid("""ex:story story:outcomeContribution [
            outcome:targetOutcome ex:efficiency ] .""")

    def test_a_phrase_can_be_in_several_languages(self):
        self.assert_valid("""ex:story story:outcomeContribution [
            outcome:targetOutcome ex:efficiency ;
            outcome:contributionDescription "One view replaces several systems."@en ;
            outcome:soThat "we spend less time on manual reviews"@en ,
                "we minder tijd kwijt zijn aan handmatige controles"@nl ] .""")

    def test_a_phrase_can_be_plain_text(self):
        self.assert_valid("""ex:story story:outcomeContribution [
            outcome:targetOutcome ex:efficiency ; outcome:soThat "we save time" ] .""")

    def test_a_story_can_have_several_contributions_as_blank_nodes_and_iris(self):
        self.assert_valid("""
            ex:story story:outcomeContribution [ outcome:targetOutcome ex:efficiency ] ,
                [ outcome:targetOutcome ex:efficiency ; outcome:soThat "we save time"@en ] ,
                ex:contribution .
            ex:contribution outcome:targetOutcome ex:trust ;
                outcome:soThat "customers trust us"@en .""")

    def test_both_forms_can_be_combined(self):
        self.assert_valid("""ex:story story:contributesTo ex:efficiency , ex:trust ;
            story:outcomeContribution [ outcome:targetOutcome ex:trust ] .""")

    # Invalid data

    def test_a_contribution_has_exactly_one_outcome(self):
        message = "exactly one target Outcome"
        self.assert_reported("""ex:story story:outcomeContribution [
            outcome:soThat "we save time"@en ] .""", message)
        self.assert_reported("""ex:story story:outcomeContribution [
            outcome:targetOutcome ex:efficiency , ex:trust ] .""", message)

    def test_an_empty_contribution_is_reported(self):
        self.assert_reported("ex:story story:outcomeContribution [] .",
                             "exactly one target Outcome")

    def test_a_phrase_is_nonblank_text(self):
        for phrase in ('""@en', '" \\n\\t"@en', '""', "7", "ex:phrase"):
            with self.subTest(phrase=phrase):
                self.assert_reported(f"""ex:story story:outcomeContribution [
                    outcome:targetOutcome ex:efficiency ; outcome:soThat {phrase} ] .""",
                    "must be nonblank plain or language-tagged text")

    def test_a_phrase_occurs_once_per_language(self):
        for first, second in (('"we save time"@en', '"we work faster"@en'),
                              ('"we save time"', '"we work faster"')):
            with self.subTest(first=first):
                self.assert_reported(f"""ex:story story:outcomeContribution [
                    outcome:targetOutcome ex:efficiency ; outcome:soThat {first} , {second} ] .""",
                    "at most one phrase per language")

    def test_a_contribution_is_not_shared_by_stories(self):
        shared = """
            ex:other a story:Story ; story:partOfUseCase ex:useCase ;
                story:outcomeContribution ex:contribution .
            ex:story story:outcomeContribution ex:contribution .
            ex:contribution outcome:targetOutcome ex:efficiency ."""
        self.assert_reported(shared, "must belong to exactly one story")
        self.assertNotEqual(self.results(self.data(shared), "none")[0], [])

    def test_a_contribution_without_an_owner_is_reported(self):
        self.assert_reported("""ex:contribution a outcome:OutcomeContribution ;
            outcome:targetOutcome ex:efficiency .""", "must belong to exactly one story")

    def test_a_contribution_does_not_belong_to_both_a_story_and_a_use_case(self):
        self.assert_reported(f"""ex:story story:outcomeContribution <{RELATIONSHIP}> .
            <{RELATIONSHIP}> outcome:useCase ex:useCase ;
                outcome:targetOutcome ex:efficiency .""", "must belong to exactly one story")

    def test_a_contribution_is_a_resource_of_its_own(self):
        for value in ("ex:efficiency", "ex:useCase", "ex:story", '"efficiency"'):
            with self.subTest(value=value):
                severities, _ = self.results(
                    self.data(f"ex:story story:outcomeContribution {value} ."))
                self.assertIn(SH.Violation, severities)

    def test_the_wording_of_a_phrase_is_a_warning(self):
        for phrase in ("so that we save time", " So That we save time", "so that",
                       "we save time.", "we save time. "):
            with self.subTest(phrase=phrase):
                self.assert_reported(f"""ex:story story:outcomeContribution [
                    outcome:targetOutcome ex:efficiency ; outcome:soThat "{phrase}"@en ] .""",
                    "without", SH.Warning)
        self.assert_valid("""ex:story story:outcomeContribution [
            outcome:targetOutcome ex:efficiency ;
            outcome:soThat "so thatched roofs last longer, by 2.5 years"@en ] .""")

    # The contribution of a use case

    def test_a_use_case_contribution_keeps_its_own_rules(self):
        relationship = """<{node}> a outcome:OutcomeRelationship ; {link}
            outcome:targetOutcome ex:efficiency ; outcome:soThat "we save time"@en ."""
        link = "outcome:useCase ex:useCase ;"
        self.assert_valid(relationship.format(node=RELATIONSHIP, link=link))
        self.assert_reported(relationship.format(node=RELATIONSHIP, link=""),
                             "exactly one UseCase IRI")
        self.assert_reported(relationship.format(node=EX.relationship, link=link),
                             "Outcome Relationship Shape".replace(" ", ""))

    # Reasoning

    def test_reasoning_derives_the_short_form_and_no_relationship(self):
        graph = self.reason(self.data("""
            ex:story story:outcomeContribution [ outcome:targetOutcome ex:efficiency ] ,
                ex:contribution .
            ex:contribution outcome:targetOutcome ex:trust ."""))
        self.assertEqual(set(graph.objects(ID.story, STORY.contributesTo)),
                         {ID.efficiency, ID.trust})
        self.assertIn((EX.contribution, RDF.type, OUTCOME.OutcomeContribution), graph)
        self.assertEqual(list(graph.subjects(RDF.type, OUTCOME.OutcomeRelationship)), [])
        self.assertNotIn((ID.efficiency, OWL.sameAs, ID.trust), graph)
        self.assertFalse(list(graph.objects(None, ERROR)))

    def test_reasoning_invents_no_contribution_for_the_short_form(self):
        graph = self.reason(self.data("ex:story story:contributesTo ex:efficiency ."))
        self.assertEqual(list(graph.subjects(RDF.type, OUTCOME.OutcomeContribution)), [])
        self.assertEqual(list(graph.objects(ID.story, STORY.outcomeContribution)), [])

    def test_a_use_case_contribution_is_an_outcome_contribution(self):
        graph = self.reason(self.data(f"""<{RELATIONSHIP}> outcome:useCase ex:useCase ;
            outcome:targetOutcome ex:efficiency ."""))
        for kind in (OUTCOME.OutcomeRelationship, OUTCOME.OutcomeContribution):
            self.assertIn((RELATIONSHIP, RDF.type, kind), graph)
        self.assertIn((ID.useCase, OUTCOME.hasOutcome, ID.efficiency), graph)

    def test_owl_reports_a_contribution_shared_by_distinct_stories(self):
        graph = self.reason(self.data("""ex:story story:outcomeContribution ex:contribution ;
            owl:differentFrom ex:other .
            ex:other story:outcomeContribution ex:contribution ."""
            .replace("owl:differentFrom", f"<{OWL.differentFrom}>")))
        self.assertTrue(list(graph.objects(None, ERROR)))

    def test_derived_properties_are_in_no_cardinality_or_functional_axiom(self):
        """OWL 2 DL allows only simple properties there; a chain makes one non-simple."""
        composite = set(self.ontology.subjects(OWL.propertyChainAxiom))
        self.assertIn(STORY.contributesTo, composite)
        pending = list(composite)
        while pending:
            for broader in self.ontology.objects(pending.pop(), RDFS.subPropertyOf):
                if broader not in composite:
                    composite.add(broader)
                    pending.append(broader)
        restricting = {OWL.FunctionalProperty, OWL.InverseFunctionalProperty,
                       OWL.IrreflexiveProperty, OWL.AsymmetricProperty}
        counting = {OWL.cardinality, OWL.minCardinality, OWL.maxCardinality,
                    OWL.qualifiedCardinality, OWL.minQualifiedCardinality,
                    OWL.maxQualifiedCardinality, OWL.hasSelf}
        for prop in composite:
            with self.subTest(prop=prop):
                self.assertFalse(restricting & set(self.ontology.objects(prop, RDF.type)))
                self.assertEqual(list(self.ontology.objects(prop, OWL.propertyDisjointWith)), [])
                expressions = {prop} | set(self.ontology.subjects(OWL.inverseOf, prop))
                for expression in expressions:
                    for node in self.ontology.subjects(OWL.onProperty, expression):
                        self.assertFalse(counting & set(self.ontology.predicates(node)))

    # The outcomes of the use case

    TREE = """
        ex:useCase rdfs:label "Use case"@en ; use-case:partOf ex:parent .
        ex:parent a use-case:UseCase ; rdfs:label "Parent"@en ; use-case:partOf ex:root .
        ex:root a use-case:UseCase ; rdfs:label "Root"@en .
        ex:story story:outcomeContribution [ outcome:targetOutcome ex:efficiency ] .
    """
    ELSEWHERE = """
        ex:sibling a use-case:UseCase ; rdfs:label "Sibling"@en ; use-case:partOf ex:root ;
            outcome:hasOutcome ex:efficiency .
    """

    def test_the_outcome_can_be_stated_by_the_use_case_or_any_above_it(self):
        for owner in ("useCase", "parent", "root"):
            for form in (f"ex:{owner} outcome:hasOutcome ex:efficiency .",
                         f"""<{RELATIONSHIP}> a outcome:OutcomeRelationship ;
                             outcome:useCase ex:{owner} ; outcome:targetOutcome ex:efficiency ."""):
                with self.subTest(owner=owner, form=form):
                    self.assert_valid(self.TREE + form + "ex:useCase outcome:hasOutcome ex:trust .")

    def test_an_outcome_from_elsewhere_is_a_warning(self):
        self.assert_reported(self.TREE + self.ELSEWHERE + """
            ex:root outcome:hasOutcome ex:trust .""",
            f"contributes to {ID.efficiency}", SH.Warning)

    def test_outcomes_are_not_checked_without_the_data_of_the_use_cases(self):
        stated = "ex:useCase outcome:hasOutcome ex:trust ."
        for reason, statements in {
            "no outcomes are stated": self.TREE + self.ELSEWHERE,
            "the root is not described": self.TREE.replace('rdfs:label "Root"@en', "") + stated,
            "the use case is not described":
                self.TREE.replace('ex:useCase rdfs:label "Use case"@en ;', "ex:useCase") + stated,
        }.items():
            with self.subTest(reason):
                self.assert_valid(statements)

    def test_the_short_form_is_not_checked_against_the_use_case(self):
        self.assert_valid("""ex:useCase rdfs:label "Use case"@en ; outcome:hasOutcome ex:trust .
            ex:story story:contributesTo ex:efficiency .""")

    # Documentation and shapes

    def test_shapes_are_documented_and_pass_meta_validation(self):
        for shape in (OUTCOME.OutcomeContributionShape, WORDING, CONTRIBUTION, AVAILABLE):
            for predicate in (RDFS.label, RDFS.comment):
                self.assertTrue(list(self.shapes.objects(shape, predicate)), shape)
        conforms, _, text = validate(self.data(), shacl_graph=self.shapes, meta_shacl=True,
                                     do_owl_imports=False)
        self.assertTrue(conforms, text)

    def test_new_terms_have_markdown_explanations(self):
        for term in (OUTCOME.OutcomeContribution, OUTCOME.soThat, STORY.outcomeContribution,
                     STORY.contributesTo):
            with self.subTest(term=term):
                self.assertGreater(
                    len(self.shapes.value(term, ANNOTATION.markdownDescription, default="")), 100)

    def test_the_documented_example_is_valid_and_reads_as_sentences(self):
        example, = re.findall(r"```turtle\n(.*?)```", self.guide, re.DOTALL)
        query, = re.findall(r"```sparql\n(.*?)```", self.guide, re.DOTALL)
        data = Graph().parse(data=example, format="turtle")
        severities, text = self.results(data)
        self.assertEqual(severities, [], text)
        expected = {
            (ID.seeCustomer, ID.operationalEfficiency, "we spend less time on manual reviews"),
            (ID.seeCustomer, ID.customerTrust, None),
            (ID.recordDecision, ID.operationalEfficiency, None),
        }
        for graph in (data, self.reason(data)):
            rows = [(row.story, row.outcome, row.soThat and str(row.soThat))
                    for row in graph.query(query)]
            self.assertCountEqual(rows, expected)


if __name__ == "__main__":
    unittest.main()
