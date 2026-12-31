"""A use case is packaged with its parent only, with its parent and alone, or alone."""

import re
import unittest

from pyshacl import validate
from rdflib import BNode, Graph, Literal, Namespace, RDF, RDFS
from rdflib.namespace import OWL, XSD

from ekgid import ID
from test_governance_registry import EX, ROOT, turtle


USE_CASE = Namespace("https://ekgf.org/ontology/use-case#")
SH = Namespace("http://www.w3.org/ns/shacl#")
ONTOLOGY = USE_CASE[""]
ONLY, BOTH, ALONE = (USE_CASE.PackagingWithParentOnly, USE_CASE.PackagingWithParentAndAlone,
                     USE_CASE.PackagingAlone)
WAYS = (ONLY, BOTH, ALONE)
INCLUDED = (ONLY, BOTH)
OWN = EX.RegulatoryReport
# Whether a parent with the stereotype can include parts, and the default of the stereotype.
BUILT_IN = {
    "Enterprise": (False, ALONE),
    "BusinessCapabilityArea": (False, ALONE),
    "BusinessCapability": (False, ALONE),
    "DataLandscape": (False, ALONE),
    "DataDomain": (False, ALONE),
    "DataSubdomain": (False, ALONE),
    "UseCase": (True, ONLY),
    "DataTransformation": (False, ALONE),
    "Application": (True, ALONE),
}


def built_in(name):
    return USE_CASE["UseCaseStereoType" + name]


class UseCasePackagingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ontology = turtle("ekgf-use-case.ttl")
        guide = (ROOT / "docs/use-case-packaging.md").read_text()
        cls.example, cls.own = (
            Graph().parse(data=example, format="turtle")
            for example in re.findall(r"```turtle\n(.*?)```", guide, re.DOTALL))
        cls.query, = re.findall(r"```sparql\n(.*?)```", guide, re.DOTALL)

    def tree(self, parent=None, child=None, packaging=None, statements=()):
        """A parent and a child, each with a stereotype or none, and the packaging of the child."""
        data = Graph()
        for node, kind in ((ID.parent, parent), (ID.child, child)):
            data.add((node, RDF.type, USE_CASE.UseCase))
            if kind is not None:
                data.add((node, USE_CASE.hasStereoType, kind))
        data.add((ID.child, USE_CASE.partOf, ID.parent))
        data.add((OWN, RDF.type, USE_CASE.UseCaseStereoType))
        if packaging is not None:
            data.add((ID.child, USE_CASE.packaging, packaging))
        for statement in statements:
            data.add(statement)
        return data

    def failures(self, data):
        _, report, _ = validate(data, shacl_graph=self.ontology, ont_graph=self.ontology,
                                do_owl_imports=False)
        return {(report.value(result, SH.focusNode), report.value(result, SH.sourceShape))
                for result in report.subjects(RDF.type, SH.ValidationResult)}

    def packaging(self, data):
        """The packaging of each use case, as the query of the guide derives it."""
        return {row.useCase: row.packaging for row in (data + self.ontology).query(self.query)}

    def test_there_are_three_ways_of_packaging(self):
        self.assertEqual(set(self.ontology.subjects(RDF.type, USE_CASE.Packaging)), set(WAYS))
        labels = {way: str(self.ontology.value(way, RDFS.label)) for way in WAYS}
        self.assertEqual(labels, {ONLY: "With its parent only", BOTH: "With its parent and alone",
                                  ALONE: "Alone"})
        for term in (USE_CASE.Packaging, *WAYS):
            with self.subTest(term=term):
                self.assertTrue(self.ontology.value(term, RDFS.comment))
                self.assertIn((term, RDFS.isDefinedBy, ONTOLOGY), self.ontology)

    def test_the_properties_say_where_they_apply(self):
        for name, kind, domain, value in (
            ("packaging", OWL.ObjectProperty, USE_CASE.UseCase, USE_CASE.Packaging),
            ("defaultPackaging", OWL.ObjectProperty, USE_CASE.UseCaseStereoType, USE_CASE.Packaging),
            ("canIncludeParts", OWL.DatatypeProperty, USE_CASE.UseCaseStereoType, XSD.boolean),
        ):
            with self.subTest(name=name):
                term = USE_CASE[name]
                self.assertIn((term, RDF.type, kind), self.ontology)
                self.assertEqual(self.ontology.value(term, RDFS.domain), domain)
                self.assertEqual(self.ontology.value(term, RDFS.range), value)
                # A functional property would make two different values the same individual.
                self.assertNotIn((term, RDF.type, OWL.FunctionalProperty), self.ontology)

    def test_all_nine_built_in_stereotypes_state_their_packaging(self):
        stereotypes = set(self.ontology.subjects(RDF.type, USE_CASE.UseCaseStereoType))
        self.assertEqual(stereotypes, {built_in(name) for name in BUILT_IN})
        self.assertEqual(len(BUILT_IN), 9)
        for name, (includes, default) in BUILT_IN.items():
            with self.subTest(name=name):
                self.assertEqual(list(self.ontology.objects(built_in(name), USE_CASE.canIncludeParts)),
                                 [Literal(includes)])
                self.assertEqual(list(self.ontology.objects(built_in(name), USE_CASE.defaultPackaging)),
                                 [default])

    def test_every_way_is_valid_under_a_parent_that_can_include_parts(self):
        for parent in ("UseCase", "Application"):
            for way in (*WAYS, None):
                with self.subTest(parent=parent, way=way):
                    data = self.tree(built_in(parent), built_in("UseCase"), way)
                    self.assertEqual(self.failures(data), set())

    def test_a_statement_that_contradicts_the_parent_is_reported(self):
        contradiction = {(ID.child, USE_CASE.UseCaseIncludedPartShape)}
        structural = [name for name, (includes, _) in BUILT_IN.items() if not includes]
        self.assertEqual(len(structural), 7)
        for name in structural:
            for way in WAYS:
                with self.subTest(parent=name, way=way):
                    data = self.tree(built_in(name), built_in("UseCase"), way)
                    self.assertEqual(self.failures(data), contradiction if way in INCLUDED else set())
        for refusal in (Literal(False), Literal("0", datatype=XSD.boolean)):
            for way in INCLUDED:
                with self.subTest(refusal=refusal, way=way):
                    data = self.tree(OWN, None, way, [(OWN, USE_CASE.canIncludeParts, refusal)])
                    self.assertEqual(self.failures(data), contradiction)

    def test_the_contradiction_names_the_parent_and_its_stereotype(self):
        data = self.tree(built_in("BusinessCapability"), built_in("UseCase"), ONLY)
        _, report, _ = validate(data, shacl_graph=self.ontology, ont_graph=self.ontology,
                                do_owl_imports=False)
        message, = report.objects(None, SH.resultMessage)
        self.assertIn(str(ID.parent), message)
        self.assertIn(str(built_in("BusinessCapability")), message)

    def test_only_the_direct_parent_decides(self):
        data = self.tree(built_in("UseCase"), built_in("UseCase"), ONLY)
        data.add((ID.parent, USE_CASE.partOf, ID.capability))
        data.add((ID.capability, RDF.type, USE_CASE.UseCase))
        data.add((ID.capability, USE_CASE.hasStereoType, built_in("BusinessCapability")))
        self.assertEqual(self.failures(data), set())

    def test_a_root_cannot_be_packaged_with_a_parent(self):
        for way in WAYS:
            with self.subTest(way=way):
                data = Graph()
                data.add((ID.root, RDF.type, USE_CASE.UseCase))
                data.add((ID.root, USE_CASE.hasStereoType, built_in("UseCase")))
                data.add((ID.root, USE_CASE.packaging, way))
                expected = {(ID.root, USE_CASE.UseCaseIncludedPartShape)} if way in INCLUDED else set()
                self.assertEqual(self.failures(data), expected)

    def test_a_default_never_contradicts(self):
        # Use Case defaults to "with its parent only", also where that is not possible.
        for parent in BUILT_IN:
            with self.subTest(parent=parent):
                data = self.tree(built_in(parent), built_in("UseCase"))
                self.assertEqual(self.failures(data), set())
        root = Graph()
        root.add((ID.root, RDF.type, USE_CASE.UseCase))
        root.add((ID.root, USE_CASE.hasStereoType, built_in("UseCase")))
        self.assertEqual(self.failures(root), set())

    def test_an_own_stereotype_that_sets_nothing_is_valid(self):
        for parent, child in ((OWN, OWN), (OWN, None), (None, OWN), (None, None),
                              (OWN, built_in("UseCase")), (built_in("UseCase"), OWN)):
            for way in (*WAYS, None):
                with self.subTest(parent=parent, child=child, way=way):
                    self.assertEqual(self.failures(self.tree(parent, child, way)), set())
        self.assertEqual(self.failures(self.tree(OWN, OWN)), set())
        # It states no rule of its own: parts can be included, and it has no default.
        derived = self.packaging(self.tree(OWN, built_in("UseCase")))
        self.assertEqual(derived[ID.child], ONLY)
        self.assertIsNone(self.packaging(self.tree(built_in("UseCase"), OWN))[ID.child])

    def test_an_own_stereotype_can_set_both(self):
        self.assertEqual(self.failures(self.own), set())
        self.assertIn((OWN, USE_CASE.canIncludeParts, Literal(True)), self.own)
        self.assertIn((OWN, USE_CASE.defaultPackaging, BOTH), self.own)
        data = self.tree(OWN, OWN) + self.own
        self.assertEqual(self.failures(data), set())
        self.assertEqual(self.packaging(data), {ID.parent: ALONE, ID.child: BOTH})
        refused = self.tree(OWN, OWN, statements=[(OWN, USE_CASE.canIncludeParts, Literal(False)),
                                                  (OWN, USE_CASE.defaultPackaging, BOTH)])
        self.assertEqual(self.packaging(refused), {ID.parent: ALONE, ID.child: ALONE})

    def test_the_packaging_follows_the_statement_then_the_default(self):
        for parent, (includes, _) in BUILT_IN.items():
            for child, (_, default) in BUILT_IN.items():
                for stated in (*WAYS, None):
                    with self.subTest(parent=parent, child=child, stated=stated):
                        data = self.tree(built_in(parent), built_in(child), stated)
                        expected = (stated or default) if includes else ALONE
                        self.assertEqual(self.packaging(data),
                                         {ID.parent: ALONE, ID.child: expected})

    def test_the_values_are_single_and_of_the_right_kind(self):
        for subject, predicate, shape, wrong in (
            (ID.child, USE_CASE.packaging, USE_CASE.UseCaseValidPackagingShape,
             ((Literal("alone"),), (BNode(),), (EX.Alone,), (USE_CASE.Packaging,), (ALONE, BOTH))),
            (OWN, USE_CASE.defaultPackaging, USE_CASE.UseCaseStereoTypeValidDefaultPackagingShape,
             ((Literal("alone"),), (BNode(),), (EX.Alone,), (USE_CASE.Packaging,), (ALONE, ONLY))),
            (OWN, USE_CASE.canIncludeParts, USE_CASE.UseCaseStereoTypeValidPartInclusionShape,
             ((Literal("no"),), (EX.no,), (Literal(True), Literal(False)))),
        ):
            for values in wrong:
                with self.subTest(predicate=predicate, values=values):
                    data = self.tree(built_in("UseCase"), OWN)
                    for value in values:
                        data.add((subject, predicate, value))
                    self.assertEqual(self.failures(data), {(subject, shape)})

    def test_a_second_value_on_a_built_in_stereotype_is_reported(self):
        data = Graph()
        data.add((built_in("DataTransformation"), USE_CASE.canIncludeParts, Literal(True)))
        data.add((built_in("Application"), USE_CASE.defaultPackaging, ONLY))
        self.assertEqual(self.failures(data), {
            (built_in("DataTransformation"), USE_CASE.UseCaseStereoTypeValidPartInclusionShape),
            (built_in("Application"), USE_CASE.UseCaseStereoTypeValidDefaultPackagingShape)})

    def test_no_shape_requires_a_stereotype_to_state_its_packaging(self):
        for shape in self.ontology.subjects(RDF.type, SH.PropertyShape):
            if self.ontology.value(shape, SH.path) in (USE_CASE.defaultPackaging,
                                                      USE_CASE.canIncludeParts, USE_CASE.packaging):
                with self.subTest(shape=shape):
                    self.assertIsNone(self.ontology.value(shape, SH.minCount))
                    self.assertIsNone(self.ontology.value(shape, SH.targetClass))

    def test_documented_tree(self):
        self.assertEqual(self.failures(self.example), set())
        self.assertEqual({self.example.value(node, USE_CASE.packaging) for node in (
            ID.creditCheck, ID.affordabilityRules, ID.fraudScreening)}, {ONLY, BOTH, ALONE})
        self.assertEqual(self.packaging(self.example), {
            ID.lending: ALONE, ID.loanApproval: ALONE, ID.creditCheck: ONLY,
            ID.affordabilityRules: BOTH, ID.fraudScreening: ALONE, ID.deviceCheck: ONLY})
        misplaced = Graph()
        misplaced += self.example
        misplaced.set((ID.creditCheck, USE_CASE.partOf, ID.lending))
        self.assertEqual(self.failures(misplaced),
                         {(ID.creditCheck, USE_CASE.UseCaseIncludedPartShape)})
        self.assertEqual(self.packaging(misplaced)[ID.creditCheck], ALONE)

    def test_the_guides_and_the_catalog_name_the_terms(self):
        for path in ("README.md", "docs/ontologies.md", "docs/use-case-stereotypes.md"):
            with self.subTest(path=path):
                self.assertIn("use-case-packaging.md", (ROOT / path).read_text())
        guide = (ROOT / "docs/use-case-packaging.md").read_text()
        for name in ("packaging", "defaultPackaging", "canIncludeParts", "UseCaseIncludedPartShape",
                     "UseCaseValidPackagingShape", "UseCaseStereoTypeValidDefaultPackagingShape",
                     "UseCaseStereoTypeValidPartInclusionShape",
                     *(str(way).rpartition("#")[2] for way in WAYS)):
            with self.subTest(name=name):
                self.assertIn(f"`{name}`", guide)


if __name__ == "__main__":
    unittest.main()
