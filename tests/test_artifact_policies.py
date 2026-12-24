"""Authorities state policies for their artifacts, and SHACL checks them."""

import re
import unittest

from pyshacl import validate
from rdflib import BNode, Graph, Literal, Namespace, OWL, RDF, RDFS, URIRef
from rdflib.namespace import DCAT, DCTERMS, SKOS, XSD

from test_governance_registry import EX, ROOT, turtle


ARTGOV = Namespace("https://ekgf.org/ontology/artifact-governance#")
USE_CASE = Namespace("https://ekgf.org/ontology/use-case#")
DPROD = Namespace("https://www.omg.org/spec/DPROD/dprod/")
SH = Namespace("http://www.w3.org/ns/shacl#")
KINDS = {
    ARTGOV.OntologyPolicy: OWL.Ontology, ARTGOV.ShapesPolicy: SH.ShapesGraph,
    ARTGOV.TaxonomyPolicy: SKOS.ConceptScheme, ARTGOV.DatasetPolicy: DCAT.Dataset,
    ARTGOV.DistributionPolicy: DCAT.Distribution, ARTGOV.DataProductPolicy: DPROD.DataProduct,
}
LOAN = URIRef("https://example.test/ontology/loan#")
MIT = URIRef("https://opensource.org/licenses/MIT")
# Fixing these would change published IRIs.
KNOWN_EXCEPTIONS = {
    "https://ekgf.org/ontology/raw#25pct", "https://ekgf.org/ontology/raw#50pct",
    "https://ekgf.org/ontology/raw#75pct", "https://ekgf.org/ontology/ekgf-maturity-model",
}


class ArtifactPolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ontology = turtle("ekgf-artifact-governance.ttl")
        cls.query = (ROOT / "scripts/applicable-policies.rq").read_text()
        cls.guide = (ROOT / "docs/policies.md").read_text()

    def findings(self, data, severity=None):
        _, report, _ = validate(data + self.ontology, shacl_graph=self.ontology,
                                inference="none", do_owl_imports=False)
        return [(str(report.value(node, SH.focusNode)), str(report.value(node, SH.resultMessage)),
                 str(report.value(node, SH.value)))
                for node in report.subjects(RDF.type, SH.ValidationResult)
                if severity in (None, report.value(node, SH.resultSeverity))]

    def assert_one(self, data, message, severity=SH.Warning):
        found = self.findings(data)
        self.assertEqual(len(found), 1, found)
        self.assertRegex(found[0][1], message)
        self.assertEqual(found, self.findings(data, severity))

    def applicable(self, data):
        return set((data + self.ontology).query(self.query).graph.subject_objects(
            ARTGOV.conformsToPolicy))

    def loan(self, *rules, artifact=LOAN):
        """One valid ontology that names a policy with these rules."""
        data = Graph()
        data.add((EX.policy, RDF.type, ARTGOV.OntologyPolicy))
        for predicate, value in rules:
            data.add((EX.policy, ARTGOV[predicate], value))
        data.add((artifact, RDF.type, OWL.Ontology))
        data.add((artifact, ARTGOV.conformsToPolicy, EX.policy))
        return data

    def base(self, value="https://example.test/ontology/"):
        return "namespaceBaseIri", Literal(value, datatype=XSD.anyURI)

    def declare(self, data, prefix, namespace, artifact=LOAN):
        node = BNode()
        data.add((artifact, SH.declare, node))
        data.add((node, SH.prefix, Literal(prefix)))
        data.add((node, SH.namespace, Literal(namespace, datatype=XSD.anyURI)))
        return data

    def term(self, data, iri, kind=OWL.Class, artifact=LOAN):
        data.add((URIRef(iri), RDF.type, kind))
        data.add((URIRef(iri), RDFS.isDefinedBy, artifact))
        return data

    # Vocabulary

    def test_each_kind_of_policy_is_for_one_kind_of_artifact(self):
        self.assertEqual({kind: self.ontology.value(kind, ARTGOV.appliesToType)
                          for kind in self.ontology.subjects(RDFS.subClassOf, ARTGOV.SemanticArtifactPolicy)},
                         KINDS)

    def test_built_in_terms_are_only_values_of_annotations(self):
        for name in ("appliesToType", "requiredAnnotation", "requiredTermAnnotation"):
            self.assertIn((ARTGOV[name], RDF.type, OWL.AnnotationProperty), self.ontology)
            self.assertNotIn((ARTGOV[name], RDF.type, OWL.ObjectProperty), self.ontology)

    def test_the_links_specialize_existing_ones(self):
        self.assertIn((ARTGOV.conformsToPolicy, RDFS.subPropertyOf, DCTERMS.conformsTo), self.ontology)
        self.assertIn((ARTGOV.partOfUseCase, RDFS.subPropertyOf, USE_CASE.attachedTo), self.ontology)

    # The policy itself

    def test_every_kind_of_artifact_can_name_its_policy(self):
        for policy, artifact in KINDS.items():
            with self.subTest(artifact=artifact):
                data = Graph()
                data.add((EX.policy, RDF.type, policy))
                data.add((EX.artifact, RDF.type, artifact))
                data.add((EX.artifact, ARTGOV.conformsToPolicy, EX.policy))
                self.assertEqual(self.findings(data), [])
                data.set((EX.policy, RDF.type, next(kind for kind in KINDS if kind != policy)))
                self.assert_one(data, "not for this kind", SH.Violation)

    def test_a_policy_says_what_it_is_for(self):
        data = Graph()
        data.add((EX.policy, RDF.type, ARTGOV.SemanticArtifactPolicy))
        self.assert_one(data, "which kind of artifact", SH.Violation)

    def test_a_new_kind_of_policy_needs_only_a_subclass(self):
        data = Graph()
        data.add((EX.ReportPolicy, RDFS.subClassOf, ARTGOV.SemanticArtifactPolicy))
        data.add((EX.ReportPolicy, ARTGOV.appliesToType, EX.Report))
        data.add((EX.policy, RDF.type, EX.ReportPolicy))
        data.add((EX.report, RDF.type, EX.Report))
        data.add((EX.report, ARTGOV.conformsToPolicy, EX.policy))
        data.add((EX.policy, ARTGOV.requiredAnnotation, RDFS.label))
        self.assert_one(data, "needs .*label")

    def test_unusable_rule_values_are_rejected(self):
        for predicate, values in {
            "namespaceSeparator": [Literal("?")],
            "namespaceBaseIri": [Literal("https://example.test/")],
            "requiredLanguage": [Literal("en")],
            "nameStyle": [EX.unknownStyle],
            "owlProfile": [EX.profile],
            "requiredAnnotation": [Literal("label")],
        }.items():
            for value in values:
                with self.subTest(predicate=predicate):
                    data = Graph()
                    data.add((EX.policy, RDF.type, ARTGOV.OntologyPolicy))
                    data.add((EX.policy, ARTGOV[predicate], value))
                    self.assertEqual(len(self.findings(data, SH.Violation)), 1)
        data = Graph()
        data.add((EX.policy, RDF.type, ARTGOV.OntologyPolicy))
        for value in "#/":
            data.add((EX.policy, ARTGOV.namespaceSeparator, Literal(value)))
        self.assert_one(data, "at most one namespace separator", SH.Violation)

    def test_an_authority_has_one_policy_for_each_kind(self):
        data = Graph()
        for policy, kind in ((EX.one, ARTGOV.OntologyPolicy), (EX.two, ARTGOV.ShapesPolicy)):
            data.add((policy, RDF.type, kind))
            data.add((EX.authority, ARTGOV.statesPolicy, policy))
        self.assertEqual(self.findings(data), [])
        data.add((EX.two, RDF.type, ARTGOV.OntologyPolicy))
        self.assert_one(data, "both for", SH.Violation)

    def test_an_artifact_names_one_policy_for_its_kind(self):
        data = self.loan()
        data.add((EX.other, RDF.type, ARTGOV.OntologyPolicy))
        data.add((LOAN, ARTGOV.conformsToPolicy, EX.other))
        self.assert_one(data, "two policies", SH.Violation)

    # The rules

    def test_namespace_base(self):
        self.assertEqual(self.findings(self.loan(self.base())), [])
        self.assert_one(self.loan(self.base("https://example.test/shapes/")), "should start with")

    def test_name_style(self):
        rules = (self.base(), ("nameStyle", ARTGOV.KebabCase), ("namespaceSeparator", Literal("#")))
        for name, valid in (("loan#", True), ("loan-approval", True), ("LoanApproval#", False),
                            ("finance/loan#", False), ("loan/", False), ("", False)):
            with self.subTest(name=name):
                data = self.loan(*rules, artifact=URIRef("https://example.test/ontology/" + name))
                if valid:
                    self.assertEqual(self.findings(data), [])
                else:
                    self.assert_one(data, "should be written in the style kebab-case")

    def test_built_in_styles(self):
        examples = {"KebabCase": "use-case", "PascalCase": "UseCase", "CamelCase": "useCase",
                    "SnakeCase": "use_case"}
        for style in examples:
            pattern = str(self.ontology.value(ARTGOV[style], ARTGOV.namePattern))
            self.assertEqual({name for name, text in examples.items() if re.search(pattern, text)}, {style})

    def test_whether_the_artifact_iri_includes_the_separator(self):
        bare = URIRef(str(LOAN).rstrip("#"))
        for includes, valid, invalid in ((True, LOAN, bare), (False, bare, LOAN)):
            rules = (("namespaceSeparator", Literal("#")),
                     ("artifactIriIncludesSeparator", Literal(includes)))
            with self.subTest(includes=includes):
                self.assertEqual(self.findings(self.loan(*rules, artifact=valid)), [])
                self.assert_one(self.loan(*rules, artifact=invalid), "end with #")

    def test_declared_namespace_and_prefix(self):
        separator = ("namespaceSeparator", Literal("#"))
        start = ("prefixStart", Literal("ex-"))
        self.assertEqual(self.findings(self.declare(self.loan(separator, start), "ex-loan", LOAN)), [])
        self.assert_one(self.declare(self.loan(separator, start), "loan", LOAN), "starts with ex-")
        self.assert_one(self.loan(separator, start), "starts with ex-")
        self.assert_one(self.declare(self.loan(separator), "loan", str(LOAN).replace("#", "/")),
                        "none for its own namespace")

    def test_terms_are_in_the_namespace(self):
        rule = ("namespaceSeparator", Literal("#"))
        self.assertEqual(self.findings(self.term(self.loan(rule), str(LOAN) + "Loan")), [])
        for iri in ("https://example.test/ontology/loan/Loan", str(LOAN) + "a/b", str(EX.Loan)):
            with self.subTest(iri=iri):
                self.assert_one(self.term(self.loan(rule), iri), "followed by a local name")

    def test_term_name_styles(self):
        rules = (("namespaceSeparator", Literal("#")), ("classNameStyle", ARTGOV.PascalCase),
                 ("propertyNameStyle", ARTGOV.CamelCase))
        data = self.term(self.loan(*rules), str(LOAN) + "LoanRequest")
        self.term(data, str(LOAN) + "hasAmount", OWL.DatatypeProperty)
        self.assertEqual(self.findings(data), [])
        self.assert_one(self.term(self.loan(*rules), str(LOAN) + "loanRequest"), "class .* PascalCase")
        self.assert_one(self.term(self.loan(*rules), str(LOAN) + "HasAmount", OWL.ObjectProperty),
                        "property .* camelCase")

    def test_required_annotations_and_languages(self):
        rules = (("requiredAnnotation", RDFS.label), ("requiredTermAnnotation", RDFS.comment),
                 ("requiredLanguage", Literal("en", datatype=XSD.language)))
        def data(label, comment):
            graph = self.term(self.loan(*rules), str(LOAN) + "Loan")
            for subject, predicate, value in ((LOAN, RDFS.label, label),
                                              (URIRef(str(LOAN) + "Loan"), RDFS.comment, comment)):
                if value is not None:
                    graph.add((subject, predicate, value))
            return graph
        english, british, dutch = (Literal("text", lang=tag) for tag in ("en", "en-GB", "nl"))
        self.assertEqual(self.findings(data(english, british)), [])
        self.assert_one(data(None, english), "This artifact needs")
        self.assert_one(data(english, None), "The term .* needs")
        self.assert_one(data(dutch, english), "available in language en")
        self.assert_one(data(english, dutch), "on term .* available in language en")
        self.assert_one(data(Literal("text"), english), "available in language en")

    def test_a_required_language_does_not_concern_links(self):
        data = self.loan(("requiredAnnotation", DCTERMS.license),
                         ("requiredLanguage", Literal("en", datatype=XSD.language)))
        data.add((LOAN, DCTERMS.license, MIT))
        self.assertEqual(self.findings(data), [])

    def test_allowed_licenses(self):
        data = self.loan(("allowedLicense", MIT), ("allowedLicense", EX.license))
        self.assertEqual(self.findings(data), [])
        data.add((LOAN, DCTERMS.license, MIT))
        self.assertEqual(self.findings(data), [])
        data.set((LOAN, DCTERMS.license, EX.other))
        self.assert_one(data, "not one that policy")

    # Which policy applies

    def tree(self):
        """root > branch > leaf; the root and the branch have an authority."""
        data = Graph()
        for child, parent in ((EX.branch, EX.root), (EX.leaf, EX.branch)):
            data.add((child, USE_CASE.partOf, parent))
        for node in (EX.root, EX.branch, EX.leaf):
            data.add((node, RDF.type, USE_CASE.UseCase))
        for node, policy in ((EX.root, EX.rootPolicy), (EX.branch, EX.branchPolicy), (EX.family, EX.familyPolicy)):
            data.add((node, ARTGOV.governedBy, URIRef(str(policy) + "Authority")))
            data.add((URIRef(str(policy) + "Authority"), ARTGOV.statesPolicy, policy))
            data.add((policy, RDF.type, ARTGOV.OntologyPolicy))
        data.add((LOAN, RDF.type, OWL.Ontology))
        return data

    def test_the_nearest_authority_in_the_tree_decides(self):
        for use_case, policy in ((EX.leaf, EX.branchPolicy), (EX.branch, EX.branchPolicy),
                                 (EX.root, EX.rootPolicy)):
            with self.subTest(use_case=use_case):
                data = self.tree()
                data.add((LOAN, ARTGOV.partOfUseCase, use_case))
                self.assertEqual(self.applicable(data), {(LOAN, policy)})

    def test_an_authority_without_a_policy_for_the_kind_is_passed_over(self):
        data = self.tree()
        data.add((LOAN, ARTGOV.partOfUseCase, EX.leaf))
        data.set((EX.branchPolicy, RDF.type, ARTGOV.DatasetPolicy))
        self.assertEqual(self.applicable(data), {(LOAN, EX.rootPolicy)})

    def test_order_of_precedence(self):
        data = self.tree()
        self.assertEqual(self.applicable(data), set())
        data.add((LOAN, ARTGOV.inFamily, EX.family))
        self.assertEqual(self.applicable(data), {(LOAN, EX.familyPolicy)})
        data.add((LOAN, ARTGOV.partOfUseCase, EX.leaf))
        self.assertEqual(self.applicable(data), {(LOAN, EX.branchPolicy)})
        data.add((EX.reference, ARTGOV.refersTo, LOAN))
        data.add((EX.reference, ARTGOV.governedBy, EX.rootPolicyAuthority))
        self.assertEqual(self.applicable(data), {(LOAN, EX.rootPolicy)})
        data.add((LOAN, ARTGOV.conformsToPolicy, EX.familyPolicy))
        self.assertEqual(self.applicable(data), set())

    def test_an_artifact_is_part_of_one_use_case(self):
        data = self.tree()
        data.add((LOAN, ARTGOV.partOfUseCase, EX.leaf))
        self.assertEqual(self.findings(data), [])
        data.add((LOAN, ARTGOV.partOfUseCase, EX.root))
        self.assert_one(data, "at most one use case", SH.Violation)

    # The guide and the EKGF policy

    def test_the_example_of_the_guide_is_valid(self):
        example, = re.findall(r"```turtle\n(.*?)```", self.guide, re.DOTALL)
        data = Graph().parse(data=example, format="turtle")
        links = self.applicable(data)
        self.assertEqual(links, {(URIRef("https://example.test/ontology/loan-approval"),
                                  URIRef("https://example.test/id/ontologyPolicy"))})
        for artifact, policy in links:
            data.add((artifact, ARTGOV.conformsToPolicy, policy))
        self.assertEqual(self.findings(data), [])

    def test_the_guide_lists_every_kind_and_every_rule(self):
        for kind in KINDS:
            self.assertIn(f"`artgov:{str(kind).partition('#')[2]}`", self.guide)
        rules = {str(term).partition("#")[2] for domain in (ARTGOV.SemanticArtifactPolicy, ARTGOV.OntologyPolicy)
                 for term in self.ontology.subjects(RDFS.domain, domain)}
        for rule in rules:
            self.assertIn(f"`{rule}`", self.guide)

    def test_ekgf_ontologies_follow_the_ekgf_policy(self):
        data = Graph()
        for path in [*ROOT.glob("ekgf-*.ttl"), *(ROOT / "dataset").glob("*.ttl")]:
            data.parse(path)
        links = self.applicable(data)
        self.assertEqual({artifact for artifact, _ in links}, set(data.subjects(RDF.type, OWL.Ontology)))
        self.assertEqual(len({policy for _, policy in links}), 1)
        for artifact, policy in links:
            data.add((artifact, ARTGOV.conformsToPolicy, policy))
        _, report, _ = validate(data, shacl_graph=self.ontology, inference="none", do_owl_imports=False)
        found = {}
        for node in report.subjects(RDF.type, SH.ValidationResult):
            self.assertEqual(report.value(node, SH.resultSeverity), SH.Warning,
                             report.value(node, SH.resultMessage))
            message = str(report.value(node, SH.resultMessage))
            term = next((term for term in KNOWN_EXCEPTIONS if term in message
                         or term == str(report.value(node, SH.focusNode))), message)
            found[term] = message
        self.assertEqual(set(found), KNOWN_EXCEPTIONS, found)


if __name__ == "__main__":
    unittest.main()
