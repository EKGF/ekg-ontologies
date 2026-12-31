"""A stereotype can be a kind of another one, and then has the rules of that one."""

import re
import unittest

from pyshacl import validate
from rdflib import BNode, Graph, Literal, Namespace, RDF, RDFS
from rdflib.namespace import OWL, XSD

from ekgid import ID
from test_governance_registry import EX, ROOT, turtle


USE_CASE = Namespace("https://ekgf.org/ontology/use-case#")
OUTCOME = Namespace("https://ekgf.org/ontology/outcome#")
STORY = Namespace("https://ekgf.org/ontology/story#")
SH = Namespace("http://www.w3.org/ns/shacl#")
ONLY, BOTH, ALONE = (USE_CASE.PackagingWithParentOnly, USE_CASE.PackagingWithParentAndAlone,
                     USE_CASE.PackagingAlone)
USE_CASE_KIND = USE_CASE.UseCaseStereoTypeUseCase
CAPABILITY = USE_CASE.UseCaseStereoTypeBusinessCapability
APPLICATION = USE_CASE.UseCaseStereoTypeApplication
ENTERPRISE = USE_CASE.UseCaseStereoTypeEnterprise
REPORT, SERVICE, KEY_RESULT = EX.RegulatoryReport, EX.SharedService, EX.KeyResult
AGREEING = USE_CASE.UseCaseStereoTypeAgreeingParentsShape
SORTS = {
    # Two built-in stereotypes with the same rules, so that a kind of both is valid.
    "use case": (USE_CASE, USE_CASE.UseCaseStereoType, CAPABILITY, ENTERPRISE),
    "outcome": (OUTCOME, OUTCOME.OutcomeStereoType, OUTCOME.OutcomeStereoTypeObjective,
                OUTCOME.OutcomeStereoTypeGoal),
}
TRUE, FALSE = Literal(True), Literal(False)


class StereotypeKindTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.use_case = turtle("ekgf-use-case.ttl")
        cls.outcome = turtle("ekgf-outcome.ttl")
        cls.story = turtle("ekgf-story.ttl")
        cls.ontology = cls.use_case + cls.outcome + cls.story + turtle("ekgf-claim.ttl")
        guide = (ROOT / "docs/stereotype-kinds.md").read_text()
        cls.guide = guide
        cls.example, = (Graph().parse(data=example, format="turtle")
                        for example in re.findall(r"```turtle\n(.*?)```", guide, re.DOTALL))
        cls.rules, cls.fallback = re.findall(r"```sparql\n(.*?)```", guide, re.DOTALL)
        packaging = (ROOT / "docs/use-case-packaging.md").read_text()
        cls.packaging, = re.findall(r"```sparql\n(.*?)```", packaging, re.DOTALL)

    def kinds(self, *links, sort="use case", statements=()):
        """Stereotypes of one sort, each a kind of the next one in its pair."""
        namespace, kind, _, _ = SORTS[sort]
        data = Graph()
        for child, parent in links:
            data.add((child, namespace.subStereoTypeOf, parent))
            for node in (child, parent):
                data.add((node, RDF.type, kind))
        for statement in statements:
            data.add(statement)
        return data

    def failures(self, data, inference="none"):
        _, report, text = validate(data, shacl_graph=self.ontology, ont_graph=self.ontology,
                                   inference=inference, do_owl_imports=False)
        for result in report.subjects(RDF.type, SH.ValidationResult):
            self.assertTrue(report.value(result, SH.resultMessage), text)
        return {(report.value(result, SH.focusNode), report.value(result, SH.sourceShape))
                for result in report.subjects(RDF.type, SH.ValidationResult)}

    def effective(self, data):
        """The rules of every stereotype, as the query of the guide derives them."""
        found = {}
        for row in (data + self.ontology).query(self.rules):
            found.setdefault((row.stereoType, row.rule), set()).add(row.value)
        return found

    def use_cases(self, parent=None, child=None, packaging=None):
        data = Graph()
        for node, kind in ((ID.parent, parent), (ID.child, child)):
            data.add((node, RDF.type, USE_CASE.UseCase))
            if kind is not None:
                data.add((node, USE_CASE.hasStereoType, kind))
        data.add((ID.child, USE_CASE.partOf, ID.parent))
        if packaging is not None:
            data.add((ID.child, USE_CASE.packaging, packaging))
        return data

    # The property

    def test_both_sorts_have_the_property(self):
        for sort, (namespace, kind, _, _) in SORTS.items():
            with self.subTest(sort=sort):
                graph = self.use_case if namespace == USE_CASE else self.outcome
                link = namespace.subStereoTypeOf
                self.assertIn((link, RDF.type, OWL.ObjectProperty), graph)
                self.assertIn((link, RDF.type, OWL.IrreflexiveProperty), graph)
                self.assertEqual(graph.value(link, RDFS.domain), kind)
                self.assertEqual(graph.value(link, RDFS.range), kind)
                # A stereotype can have several parents.
                self.assertNotIn((link, RDF.type, OWL.FunctionalProperty), graph)
                self.assertTrue(graph.value(link, RDFS.label))
                self.assertTrue(graph.value(link, RDFS.comment))
                self.assertIn((link, RDFS.isDefinedBy, namespace[""]), graph)

    def test_the_built_in_stereotypes_are_the_tops(self):
        for namespace, _, _, _ in SORTS.values():
            self.assertEqual(list(self.ontology.subject_objects(namespace.subStereoTypeOf)), [])

    def test_a_stereotype_can_have_several_parents(self):
        for sort, (_, _, first, second) in SORTS.items():
            for inference in ("none", "rdfs"):
                with self.subTest(sort=sort, inference=inference):
                    data = self.kinds((EX.Own, first), (EX.Own, second), (EX.Deeper, EX.Own),
                                      sort=sort)
                    self.assertEqual(self.failures(data, inference), set())

    def test_cycles_are_reported_on_every_member(self):
        for sort, (namespace, _, _, _) in SORTS.items():
            shape = namespace[("UseCase" if namespace == USE_CASE else "Outcome")
                              + "StereoTypeAcyclicShape"]
            for links, members in (
                (((EX.A, EX.A),), {EX.A}),
                (((EX.A, EX.B), (EX.B, EX.C), (EX.C, EX.A)), {EX.A, EX.B, EX.C}),
            ):
                with self.subTest(sort=sort, members=members):
                    self.assertEqual(self.failures(self.kinds(*links, sort=sort)),
                                     {(member, shape) for member in members})

    def test_the_parent_is_a_stereotype_of_the_same_sort(self):
        other = {"use case": OUTCOME.OutcomeStereoTypeGoal, "outcome": USE_CASE_KIND}
        for sort, (namespace, kind, _, _) in SORTS.items():
            shape = namespace[("UseCase" if namespace == USE_CASE else "Outcome")
                              + "StereoTypeValidParentShape"]
            for parent in (Literal("Use Case"), BNode(), EX.unknown, other[sort]):
                with self.subTest(sort=sort, parent=parent):
                    data = Graph()
                    data.add((EX.Own, RDF.type, kind))
                    data.add((EX.Own, namespace.subStereoTypeOf, parent))
                    self.assertEqual(self.failures(data), {(EX.Own, shape)})

    # Inherited rules

    def test_a_stereotype_has_the_rules_of_its_parent(self):
        data = self.kinds((REPORT, USE_CASE_KIND), (EX.Deeper, REPORT))
        rules = self.effective(data)
        for stereotype in (USE_CASE_KIND, REPORT, EX.Deeper):
            with self.subTest(stereotype=stereotype):
                self.assertEqual(rules[stereotype, USE_CASE.canIncludeParts], {TRUE})
                self.assertEqual(rules[stereotype, USE_CASE.defaultPackaging], {ONLY})
        self.assertEqual(self.failures(data), set())

    def test_its_own_value_replaces_the_inherited_one(self):
        data = self.kinds((REPORT, USE_CASE_KIND), (EX.Deeper, REPORT), statements=[
            (REPORT, USE_CASE.defaultPackaging, BOTH), (REPORT, USE_CASE.canIncludeParts, FALSE)])
        rules = self.effective(data)
        self.assertEqual(rules[USE_CASE_KIND, USE_CASE.defaultPackaging], {ONLY})
        for stereotype in (REPORT, EX.Deeper):
            with self.subTest(stereotype=stereotype):
                self.assertEqual(rules[stereotype, USE_CASE.defaultPackaging], {BOTH})
                self.assertEqual(rules[stereotype, USE_CASE.canIncludeParts], {FALSE})
        self.assertEqual(self.failures(data), set())

    def test_a_stereotype_without_a_stated_rule_above_it_has_none(self):
        rules = self.effective(self.kinds((EX.Own, EX.Top)))
        for stereotype in (EX.Own, EX.Top):
            self.assertFalse([rule for found, rule in rules if found == stereotype])

    def test_every_rule_is_inherited(self):
        statements = [(EX.Top, USE_CASE.canIncludeParts, FALSE),
                      (EX.Top, USE_CASE.defaultPackaging, ALONE),
                      (EX.Top, USE_CASE.canBeRoot, TRUE),
                      (EX.Top, STORY.canHaveStories, FALSE),
                      (EX.Top, USE_CASE.allowedChildStereoType, EX.Below),
                      (EX.Top, USE_CASE.allowedChildStereoType, EX.AlsoBelow),
                      (EX.Top, USE_CASE.allowedParentStereoType, EX.Above)]
        rules = self.effective(self.kinds((EX.Own, EX.Top), statements=statements))
        for stereotype in (EX.Own, EX.Top):
            with self.subTest(stereotype=stereotype):
                self.assertEqual({rule: values for (found, rule), values in rules.items()
                                  if found == stereotype}, {
                    USE_CASE.canIncludeParts: {FALSE}, USE_CASE.defaultPackaging: {ALONE},
                    USE_CASE.canBeRoot: {TRUE}, STORY.canHaveStories: {FALSE},
                    USE_CASE.allowedChildStereoType: {EX.Below, EX.AlsoBelow},
                    USE_CASE.allowedParentStereoType: {EX.Above}})

    def test_identity_and_presentation_are_not_inherited(self):
        data = self.kinds((REPORT, USE_CASE_KIND))
        rules = {rule for stereotype, rule in self.effective(data) if stereotype == REPORT}
        self.assertEqual(rules, {USE_CASE.canIncludeParts, USE_CASE.defaultPackaging})

    # Two parents

    def two_parents(self, rule, first, second, own=None):
        statements = [(EX.First, rule, first)] if first is not None else []
        if second is not None:
            statements.append((EX.Second, rule, second))
        if own is not None:
            statements.append((EX.Own, rule, own))
        return self.kinds((EX.Own, EX.First), (EX.Own, EX.Second), statements=statements)

    def test_two_parents_that_disagree_need_an_own_value(self):
        for rule, first, second, shape in (
            (USE_CASE.canIncludeParts, TRUE, FALSE, AGREEING),
            (USE_CASE.defaultPackaging, ONLY, ALONE, AGREEING),
            (USE_CASE.canBeRoot, TRUE, FALSE, AGREEING),
            (STORY.canHaveStories, TRUE, FALSE, STORY.UseCaseStereoTypeAgreeingStorySupportShape),
        ):
            with self.subTest(rule=rule):
                self.assertEqual(self.failures(self.two_parents(rule, first, second)),
                                 {(EX.Own, shape)})
                for own in (first, second):
                    self.assertEqual(self.failures(self.two_parents(rule, first, second, own)),
                                     set())
                self.assertEqual(self.failures(self.two_parents(rule, first, first)), set())
                # A parent that states nothing does not disagree.
                self.assertEqual(self.failures(self.two_parents(rule, first, None)), set())
                self.assertEqual(self.failures(self.two_parents(rule, None, None)), set())

    def test_the_built_in_stereotypes_disagree_about_packaging(self):
        data = self.kinds((SERVICE, USE_CASE_KIND), (SERVICE, CAPABILITY))
        _, report, _ = validate(data, shacl_graph=self.ontology, ont_graph=self.ontology,
                                do_owl_imports=False)
        results = list(report.subjects(RDF.type, SH.ValidationResult))
        self.assertEqual({report.value(result, SH.focusNode) for result in results}, {SERVICE})
        self.assertEqual({report.value(result, SH.sourceShape) for result in results}, {AGREEING})
        messages = " ".join(str(report.value(result, SH.resultMessage)) for result in results)
        for term in (USE_CASE.canIncludeParts, USE_CASE.defaultPackaging, USE_CASE_KIND,
                     CAPABILITY):
            self.assertIn(str(term), messages)
        # Stating one of the two is not enough.
        data.add((SERVICE, USE_CASE.canIncludeParts, TRUE))
        self.assertEqual(self.failures(data), {(SERVICE, AGREEING)})
        data.add((SERVICE, USE_CASE.defaultPackaging, BOTH))
        self.assertEqual(self.failures(data), set())

    def test_values_that_mean_the_same_do_not_disagree(self):
        data = self.two_parents(USE_CASE.canIncludeParts, FALSE,
                                Literal("0", datatype=XSD.boolean))
        self.assertEqual(self.failures(data), set())

    def test_the_nearest_value_counts(self):
        # Own is a kind of Near and of Far; Near is a kind of Far and states its own value.
        data = self.kinds((EX.Own, EX.Near), (EX.Near, EX.Far), (EX.Own, EX.Far), statements=[
            (EX.Near, USE_CASE.canIncludeParts, TRUE), (EX.Far, USE_CASE.canIncludeParts, FALSE)])
        self.assertEqual(self.failures(data), set())
        self.assertEqual(self.effective(data)[EX.Own, USE_CASE.canIncludeParts], {TRUE})
        # Two parents with the same grandparent, and one of them states its own value.
        diamond = self.kinds((EX.Own, EX.Left), (EX.Own, EX.Right), (EX.Left, EX.Far),
                             (EX.Right, EX.Far), statements=[
            (EX.Left, USE_CASE.canIncludeParts, TRUE), (EX.Far, USE_CASE.canIncludeParts, FALSE)])
        self.assertEqual(self.failures(diamond), set())
        self.assertEqual(self.effective(diamond)[EX.Own, USE_CASE.canIncludeParts], {TRUE})
        self.assertEqual(self.effective(diamond)[EX.Right, USE_CASE.canIncludeParts], {FALSE})

    def test_a_disagreement_further_up_is_inherited(self):
        data = self.two_parents(USE_CASE.canBeRoot, TRUE, FALSE)
        data += self.kinds((EX.Deeper, EX.Own))
        self.assertEqual(self.failures(data), {(EX.Own, AGREEING), (EX.Deeper, AGREEING)})
        data.add((EX.Own, USE_CASE.canBeRoot, TRUE))
        self.assertEqual(self.failures(data), set())

    def test_lists_of_two_parents_add_up(self):
        data = self.kinds((EX.Own, EX.First), (EX.Own, EX.Second), statements=[
            (EX.First, USE_CASE.allowedChildStereoType, EX.Below),
            (EX.Second, USE_CASE.allowedChildStereoType, EX.AlsoBelow)])
        self.assertEqual(self.failures(data + self.typed(EX.Below, EX.AlsoBelow)), set())
        self.assertEqual(self.effective(data)[EX.Own, USE_CASE.allowedChildStereoType],
                         {EX.Below, EX.AlsoBelow})

    def typed(self, *stereotypes):
        data = Graph()
        for stereotype in stereotypes:
            data.add((stereotype, RDF.type, USE_CASE.UseCaseStereoType))
        return data

    # Where the rules are used

    def test_packaging_follows_the_inherited_rules(self):
        kinds = self.kinds((REPORT, USE_CASE_KIND), (EX.Division, CAPABILITY))

        def packaging(data):
            return {row.useCase: row.packaging
                    for row in (data + kinds + self.ontology).query(self.packaging)}

        # A regulatory report is packaged like a use case: with its parent only.
        data = self.use_cases(USE_CASE_KIND, REPORT)
        self.assertEqual(packaging(data), {ID.parent: ALONE, ID.child: ONLY})
        # A parent that is a kind of capability includes no parts.
        for way in (ONLY, BOTH):
            with self.subTest(way=way):
                included = self.use_cases(EX.Division, USE_CASE_KIND, way)
                self.assertEqual(self.failures(included + kinds),
                                 {(ID.child, USE_CASE.UseCaseIncludedPartShape)})
                self.assertEqual(packaging(included)[ID.child], ALONE)
        self.assertEqual(self.failures(self.use_cases(EX.Division, USE_CASE_KIND, ALONE) + kinds),
                         set())
        # A parent that is a kind of use case can.
        self.assertEqual(self.failures(self.use_cases(REPORT, USE_CASE_KIND, ONLY) + kinds), set())
        # Its own value replaces the inherited one.
        own = self.use_cases(EX.Division, USE_CASE_KIND, ONLY) + kinds
        own.add((EX.Division, USE_CASE.canIncludeParts, TRUE))
        self.assertEqual(self.failures(own), set())
        self.assertEqual(packaging(own)[ID.child], ONLY)

    def roots(self, data):
        return {node for node, shape in self.failures(data)
                if shape == USE_CASE.UseCaseAllowedRootShape}

    def test_a_kind_of_root_stereotype_can_be_a_root(self):
        kinds = self.kinds((EX.Holding, ENTERPRISE), (REPORT, USE_CASE_KIND),
                           statements=[(ENTERPRISE, USE_CASE.canBeRoot, TRUE)])
        data = Graph()
        for node, kind in ((ID.holding, EX.Holding), (ID.report, REPORT)):
            data.add((node, RDF.type, USE_CASE.UseCase))
            data.add((node, USE_CASE.hasStereoType, kind))
        self.assertEqual(self.roots(data + kinds), {ID.report})
        refused = data + kinds
        refused.add((EX.Holding, USE_CASE.canBeRoot, FALSE))
        self.assertEqual(self.roots(refused), {ID.holding, ID.report})
        # A refusal is inherited too.
        only = self.kinds((EX.Holding, ENTERPRISE),
                          statements=[(ENTERPRISE, USE_CASE.canBeRoot, FALSE)])
        self.assertEqual(self.roots(data + only), {ID.holding})

    def story_in(self, kind):
        data = Graph()
        data.add((ID.story, RDF.type, STORY.Story))
        data.add((ID.story, STORY.partOfUseCase, ID.useCase))
        data.add((ID.useCase, RDF.type, USE_CASE.UseCase))
        data.add((ID.useCase, USE_CASE.hasStereoType, kind))
        return data

    def test_a_kind_of_stereotype_without_stories_has_no_stories(self):
        rejected = {(ID.story, STORY.StoryAllowedUseCaseShape)}
        kinds = self.kinds((EX.Division, CAPABILITY),
                           statements=[(CAPABILITY, STORY.canHaveStories, FALSE)])

        def stories(data):
            return {found for found in self.failures(data) if found in rejected}

        self.assertEqual(stories(self.story_in(EX.Division) + kinds), rejected)
        self.assertEqual(stories(self.story_in(CAPABILITY) + kinds), rejected)
        own = self.story_in(EX.Division) + kinds
        own.add((EX.Division, STORY.canHaveStories, TRUE))
        self.assertEqual(stories(own), set())
        self.assertEqual(stories(self.story_in(USE_CASE_KIND) + kinds), set())

    def test_a_kind_of_an_allowed_stereotype_is_allowed(self):
        child_limit = (CAPABILITY, USE_CASE.allowedChildStereoType, USE_CASE_KIND)
        parent_limit = (USE_CASE_KIND, USE_CASE.allowedParentStereoType, CAPABILITY)
        kinds = self.kinds((REPORT, USE_CASE_KIND), (EX.Division, CAPABILITY))
        for limit, shape in ((child_limit, USE_CASE.UseCaseAllowedChildShape),
                             (parent_limit, USE_CASE.UseCaseAllowedParentShape)):
            for parent, child, allowed in (
                (CAPABILITY, USE_CASE_KIND, True), (CAPABILITY, REPORT, True),
                (EX.Division, USE_CASE_KIND, True), (EX.Division, REPORT, True),
                (CAPABILITY, APPLICATION, limit is parent_limit),
                (APPLICATION, REPORT, limit is child_limit),
                (EX.Division, EX.Division, limit is parent_limit),
            ):
                with self.subTest(limit=limit[1], parent=parent, child=child):
                    data = self.use_cases(parent, child) + kinds
                    data.add(limit)
                    self.assertEqual(self.failures(data),
                                     set() if allowed else {(ID.child, shape)})

    def test_an_own_list_replaces_the_inherited_one(self):
        kinds = self.kinds((EX.Division, CAPABILITY), statements=[
            (CAPABILITY, USE_CASE.allowedChildStereoType, USE_CASE_KIND),
            (EX.Division, USE_CASE.allowedChildStereoType, APPLICATION)])
        refused = {(ID.child, USE_CASE.UseCaseAllowedChildShape)}
        self.assertEqual(self.failures(self.use_cases(EX.Division, APPLICATION) + kinds), set())
        self.assertEqual(self.failures(self.use_cases(EX.Division, USE_CASE_KIND) + kinds), refused)
        self.assertEqual(self.failures(self.use_cases(CAPABILITY, APPLICATION) + kinds), refused)

    # A tool that does not know a stereotype

    def test_an_unknown_stereotype_falls_back_to_its_nearest_known_parent(self):
        data = self.kinds((REPORT, USE_CASE_KIND), (EX.Deeper, REPORT), (SERVICE, USE_CASE_KIND),
                          (SERVICE, CAPABILITY), (EX.Loose, EX.Top))
        found = {}
        for row in (data + self.ontology).query(self.fallback):
            found.setdefault(row.stereoType, set()).add(row.known)
        self.assertEqual(found, {REPORT: {USE_CASE_KIND}, EX.Deeper: {USE_CASE_KIND},
                                 SERVICE: {USE_CASE_KIND, CAPABILITY}})

    # The guide

    def test_documented_examples(self):
        for inference in ("none", "rdfs"):
            with self.subTest(inference=inference):
                self.assertEqual(self.failures(self.example, inference), set())
        self.assertIn((REPORT, USE_CASE.subStereoTypeOf, USE_CASE_KIND), self.example)
        self.assertEqual(set(self.example.objects(SERVICE, USE_CASE.subStereoTypeOf)),
                         {USE_CASE_KIND, CAPABILITY})
        self.assertIn((KEY_RESULT, OUTCOME.subStereoTypeOf, OUTCOME.OutcomeStereoTypeObjective),
                      self.example)
        rules = self.effective(self.example)
        self.assertEqual(rules[REPORT, USE_CASE.defaultPackaging], {ONLY})
        self.assertEqual(rules[REPORT, USE_CASE.canIncludeParts], {TRUE})
        self.assertEqual(rules[SERVICE, USE_CASE.defaultPackaging], {BOTH})
        self.assertEqual(rules[SERVICE, USE_CASE.canIncludeParts], {TRUE})
        # Without its own values the second stereotype is refused.
        silent = Graph()
        silent += self.example
        silent.remove((SERVICE, USE_CASE.canIncludeParts, None))
        silent.remove((SERVICE, USE_CASE.defaultPackaging, None))
        self.assertEqual(self.failures(silent), {(SERVICE, AGREEING)})

    def test_the_guides_name_the_terms(self):
        for path in ("README.md", "docs/ontologies.md", "docs/use-case-stereotypes.md",
                     "docs/use-case-packaging.md", "docs/claims.md"):
            with self.subTest(path=path):
                self.assertIn("stereotype-kinds.md", (ROOT / path).read_text())
        for name in ("subStereoTypeOf", "UseCaseStereoTypeAcyclicShape",
                     "UseCaseStereoTypeValidParentShape", "UseCaseStereoTypeAgreeingParentsShape",
                     "UseCaseStereoTypeAgreeingStorySupportShape", "OutcomeStereoTypeAcyclicShape",
                     "OutcomeStereoTypeValidParentShape", "canIncludeParts", "defaultPackaging",
                     "canBeRoot", "canHaveStories", "allowedChildStereoType",
                     "allowedParentStereoType"):
            with self.subTest(name=name):
                self.assertRegex(self.guide, rf"[`:]{name}`")


if __name__ == "__main__":
    unittest.main()
