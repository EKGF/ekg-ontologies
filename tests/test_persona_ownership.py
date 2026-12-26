"""A use case owns personas and inherits those of the use cases above it."""

import re
import unittest

from owlrl import DeductiveClosure, OWLRL_Semantics
from pyshacl import validate
from rdflib import BNode, Graph, Literal, Namespace, RDF
from rdflib.namespace import OWL

from test_governance_registry import ERROR, EX, ROOT, turtle


PERSONA = Namespace("https://ekgf.org/ontology/persona#")
USE_CASE = Namespace("https://ekgf.org/ontology/use-case#")
SH = Namespace("http://www.w3.org/ns/shacl#")


class PersonaOwnershipTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.persona = turtle("ekgf-persona.ttl")
        cls.ontology = cls.persona + turtle("ekgf-use-case.ttl")
        guide = (ROOT / "docs/persona-ownership.md").read_text()
        example, = re.findall(r"```turtle\n(.*?)```", guide, re.DOTALL)
        cls.example = Graph().parse(data=example, format="turtle")
        cls.available, cls.hierarchy = re.findall(r"```sparql\n(.*?)```", guide, re.DOTALL)

    def owned(self, *owners):
        data = Graph()
        data.add((EX.persona, RDF.type, PERSONA.Persona))
        for owner in owners:
            data.add((owner, RDF.type, USE_CASE.UseCase))
            data.add((EX.persona, PERSONA.partOfUseCase, owner))
        return data

    def results(self, data):
        _, report, _ = validate(data, shacl_graph=self.persona, do_owl_imports=False)
        return [(report.value(result, SH.sourceShape), str(report.value(result, SH.resultMessage)))
                for result in report.subjects(RDF.type, SH.ValidationResult)]

    def shapes(self, data):
        return {shape for shape, _ in self.results(data)}

    def test_an_owner_is_optional(self):
        self.assertEqual(self.results(self.owned()), [])
        self.assertEqual(self.results(self.owned(EX.useCase)), [])

    def test_a_persona_has_a_single_owner(self):
        (shape, message), = self.results(self.owned(EX.first, EX.second))
        self.assertEqual(shape, PERSONA.PersonaSingleUseCaseShape)
        self.assertIn(str(EX.first), message)
        self.assertIn(str(EX.second), message)

    def test_the_owner_is_a_use_case_with_an_iri(self):
        for owner in (Literal("use case"), EX.unknown, BNode()):
            with self.subTest(owner=owner):
                data = self.owned()
                data.add((EX.persona, PERSONA.partOfUseCase, owner))
                self.assertEqual(self.shapes(data), {PERSONA.PersonaValidUseCaseShape})

    def test_ownership_is_not_involvement_and_merges_no_owners(self):
        graph = self.ontology + self.owned(EX.first, EX.second)
        DeductiveClosure(OWLRL_Semantics).expand(graph)
        self.assertIn((EX.persona, USE_CASE.attachedTo, EX.first), graph)
        self.assertNotIn((EX.persona, PERSONA.involvedInUseCase, EX.first), graph)
        self.assertNotIn((EX.persona, RDF.type, USE_CASE.UseCase), graph)
        self.assertNotIn((EX.first, OWL.sameAs, EX.second), graph)
        self.assertFalse(list(graph.objects(None, ERROR)))

    def personas(self, use_case):
        return {(row.persona, row.owner) for row in
                self.example.query(self.available, initBindings={"useCase": use_case})}

    def test_documented_personas_are_inherited_down_the_tree_only(self):
        self.assertEqual(self.results(self.example), [])
        employee = (EX.employee, EX.banking)
        reviewer = (EX.reviewer, EX.lending)
        system = (EX.system, EX.banking)
        own = {(EX.seniorReviewer, EX.loanApproval), (EX.scoringModel, EX.loanApproval)}
        trader = (EX.trader, EX.trading)
        for use_case, expected in (
            (EX.banking, {employee, system}), (EX.lending, {employee, system, reviewer}),
            (EX.loanApproval, {employee, system, reviewer} | own),
            (EX.trading, {employee, system, trader}),
        ):
            with self.subTest(use_case=use_case):
                self.assertEqual(self.personas(use_case), expected)

    def test_documented_hierarchy_merges_owned_and_inherited_personas(self):
        rows = {(row.persona, row.broader) for row in
                self.example.query(self.hierarchy, initBindings={"useCase": EX.loanApproval})}
        self.assertEqual(rows, {(EX.employee, None), (EX.system, None),
                                (EX.reviewer, EX.employee),
                                (EX.seniorReviewer, EX.reviewer), (EX.scoringModel, EX.system)})

    def plugged(self, persona, broader):
        data = Graph()
        data += self.example
        data.add((persona, PERSONA.isSubPersonaOf, broader))
        return self.shapes(data)

    def test_a_persona_plugs_in_only_where_it_is_owned_or_inherited(self):
        rejected = {PERSONA.PersonaAvailableBroaderShape}
        for persona, broader, expected in (
            (EX.seniorReviewer, EX.scoringModel, set()), (EX.seniorReviewer, EX.system, set()),
            (EX.seniorReviewer, EX.trader, rejected), (EX.employee, EX.reviewer, rejected),
        ):
            with self.subTest(persona=persona, broader=broader):
                self.assertEqual(self.plugged(persona, broader), expected)

    def test_personas_without_an_owner_can_be_related_freely(self):
        data = self.owned(EX.useCase)
        data.add((EX.other, RDF.type, PERSONA.Persona))
        data.add((EX.persona, PERSONA.isSubPersonaOf, EX.other))
        data.add((EX.other, PERSONA.isSubPersonaOf, EX.another))
        self.assertEqual(self.results(data), [])


if __name__ == "__main__":
    unittest.main()
