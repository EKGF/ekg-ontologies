"""A use case owns personas and inherits those of the use cases above it."""

import re
import unittest

from owlrl import DeductiveClosure, OWLRL_Semantics
from pyshacl import validate
from rdflib import BNode, Graph, Literal, Namespace, RDF
from rdflib.namespace import OWL

from ekgid import ID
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
        data.add((ID.persona, RDF.type, PERSONA.Persona))
        for owner in owners:
            data.add((owner, RDF.type, USE_CASE.UseCase))
            data.add((ID.persona, PERSONA.partOfUseCase, owner))
        return data

    def results(self, data):
        _, report, _ = validate(data, shacl_graph=self.persona, do_owl_imports=False)
        return [(report.value(result, SH.sourceShape), str(report.value(result, SH.resultMessage)))
                for result in report.subjects(RDF.type, SH.ValidationResult)]

    def shapes(self, data):
        return {shape for shape, _ in self.results(data)}

    def test_an_owner_is_optional(self):
        self.assertEqual(self.results(self.owned()), [])
        self.assertEqual(self.results(self.owned(ID.useCase)), [])

    def test_a_persona_has_a_single_owner(self):
        (shape, message), = self.results(self.owned(ID.first, ID.second))
        self.assertEqual(shape, PERSONA.PersonaSingleUseCaseShape)
        self.assertIn(str(ID.first), message)
        self.assertIn(str(ID.second), message)

    def test_the_owner_is_a_use_case_with_an_iri(self):
        for owner in (Literal("use case"), EX.unknown, BNode()):
            with self.subTest(owner=owner):
                data = self.owned()
                data.add((ID.persona, PERSONA.partOfUseCase, owner))
                self.assertEqual(self.shapes(data), {PERSONA.PersonaValidUseCaseShape})

    def test_ownership_is_not_involvement_and_merges_no_owners(self):
        graph = self.ontology + self.owned(ID.first, ID.second)
        DeductiveClosure(OWLRL_Semantics).expand(graph)
        self.assertIn((ID.persona, USE_CASE.attachedTo, ID.first), graph)
        self.assertNotIn((ID.persona, PERSONA.involvedInUseCase, ID.first), graph)
        self.assertNotIn((ID.persona, RDF.type, USE_CASE.UseCase), graph)
        self.assertNotIn((ID.first, OWL.sameAs, ID.second), graph)
        self.assertFalse(list(graph.objects(None, ERROR)))

    def personas(self, use_case):
        return {(row.persona, row.owner) for row in
                self.example.query(self.available, initBindings={"useCase": use_case})}

    def test_documented_personas_are_inherited_down_the_tree_only(self):
        self.assertEqual(self.results(self.example), [])
        employee = (ID.employee, ID.banking)
        reviewer = (ID.reviewer, ID.lending)
        system = (ID.system, ID.banking)
        own = {(ID.seniorReviewer, ID.loanApproval), (ID.scoringModel, ID.loanApproval)}
        trader = (ID.trader, ID.trading)
        for use_case, expected in (
            (ID.banking, {employee, system}), (ID.lending, {employee, system, reviewer}),
            (ID.loanApproval, {employee, system, reviewer} | own),
            (ID.trading, {employee, system, trader}),
        ):
            with self.subTest(use_case=use_case):
                self.assertEqual(self.personas(use_case), expected)

    def test_documented_hierarchy_merges_owned_and_inherited_personas(self):
        rows = {(row.persona, row.broader) for row in
                self.example.query(self.hierarchy, initBindings={"useCase": ID.loanApproval})}
        self.assertEqual(rows, {(ID.employee, None), (ID.system, None),
                                (ID.reviewer, ID.employee),
                                (ID.seniorReviewer, ID.reviewer), (ID.scoringModel, ID.system)})

    def plugged(self, persona, broader):
        data = Graph()
        data += self.example
        data.add((persona, PERSONA.isSubPersonaOf, broader))
        return self.shapes(data)

    def test_a_persona_plugs_in_only_where_it_is_owned_or_inherited(self):
        rejected = {PERSONA.PersonaAvailableBroaderShape}
        for persona, broader, expected in (
            (ID.seniorReviewer, ID.scoringModel, set()), (ID.seniorReviewer, ID.system, set()),
            (ID.seniorReviewer, ID.trader, rejected), (ID.employee, ID.reviewer, rejected),
        ):
            with self.subTest(persona=persona, broader=broader):
                self.assertEqual(self.plugged(persona, broader), expected)

    def test_personas_without_an_owner_can_be_related_freely(self):
        data = self.owned(ID.useCase)
        data.add((ID.other, RDF.type, PERSONA.Persona))
        data.add((ID.persona, PERSONA.isSubPersonaOf, ID.other))
        data.add((ID.other, PERSONA.isSubPersonaOf, ID.another))
        self.assertEqual(self.results(data), [])


if __name__ == "__main__":
    unittest.main()
