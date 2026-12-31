"""A package manifest says what is inside, and a release gives it a version and a checksum."""

import re
import unittest

from pyshacl import validate
from rdflib import BNode, Graph, Literal, Namespace, RDF, RDFS, URIRef
from rdflib.namespace import DCTERMS, OWL, XSD

from test_governance_registry import ARTGOV, ROOT, turtle


PACKAGE = Namespace("https://ekgf.org/ontology/package#")
ARTDEP = Namespace("https://ekgf.org/ontology/artifact-dependency#")
ARTPUB = Namespace("https://ekgf.org/ontology/artifact-publication#")
USE_CASE = Namespace("https://ekgf.org/ontology/use-case#")
SH = Namespace("http://www.w3.org/ns/shacl#")
BASE = "https://acme.example/packages/use-case-loan-approval/package.ttl"
MANIFEST = URIRef(BASE)
LOAN_APPROVAL = URIRef("urn:uuid:01a2cd6f-ae3f-7c79-b1e7-3473501e2bef")
AFFORDABILITY_RULES = URIRef("urn:uuid:01a2cd6f-b9b2-7323-94b5-ffe053097c0d")
EKGID = re.compile(r"^urn:uuid:[0-9a-f]{8}-[0-9a-f]{4}-7[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$")
LOAN_APPROVAL_MANIFEST = "package.ttl of acme/use-case-loan-approval"
CHECKSUM = "9f2b6c0e4d1a7b3c5e8f0a1b2c3d4e5f60718293a4b5c6d7e8f9a0b1c2d3e4f5"

# Every row of the table of links in the design: the name of the package that
# supplies it, and why the Loan Approval package needs it.
LINKS = {
    "acme/use-case-fraud-screening": {PACKAGE.SeparatePartDependency},
    "acme/use-case-identity-check": {PACKAGE.SharedUseCaseDependency},
    "acme/use-case-lending": {PACKAGE.InheritedPersonaDependency, PACKAGE.OutcomeDependency},
    "acme/business-capability-area-banking": {PACKAGE.InheritedDataElementDependency,
                                              PACKAGE.InheritedApplicationProfileDependency},
    "acme/ontology-loans": {ARTDEP.DeclaredImportDependency, ARTDEP.NamespaceReferenceDependency},
    "globex/dataset-credit-bureau": {PACKAGE.DataUseDependency},
}


class PackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.package = turtle("ekgf-package.ttl")
        cls.ontology = Graph()
        for name in ("package", "artifact-dependency", "artifact-publication",
                     "artifact-governance", "use-case"):
            cls.ontology += turtle(f"ekgf-{name}.ttl")
        guide = (ROOT / "docs/packages.md").read_text()
        cls.blocks = re.findall(r"```turtle\n(.*?)```", guide, re.DOTALL)

    def block(self, start):
        """The one Turtle example in the guide whose first line starts like this."""
        found, = [text for text in self.blocks if text.startswith("# " + start)]
        return found

    def manifest(self, extra=""):
        """The Loan Approval manifest of the guide, with its special dependencies."""
        data = Graph()
        for start in (LOAN_APPROVAL_MANIFEST, "More dependencies"):
            data.parse(data=self.block(start), format="turtle", publicID=BASE)
        if extra:
            prefixes = "".join(re.findall(r"(?m)^@prefix.*\n", self.block(LOAN_APPROVAL_MANIFEST)))
            data.parse(data=prefixes + extra, format="turtle", publicID=BASE)
        return data

    def release(self):
        return Graph().parse(data=self.block("Release 1.4.0"), format="turtle")

    def dependency(self, data, name=None, target=None):
        """The one dependency with this package name or this target."""
        if name is not None:
            found, = data.subjects(PACKAGE.packageName, Literal(name))
        else:
            found, = data.subjects(ARTDEP.dependencyTarget, target)
        return found

    def messages(self, data, inference="none"):
        _, report, text = validate(data, shacl_graph=self.ontology, ont_graph=self.ontology,
                                   inference=inference, do_owl_imports=False)
        found = {str(message) for message in report.objects(None, SH.resultMessage)}
        results = list(report.subjects(RDF.type, SH.ValidationResult))
        self.assertTrue(all(report.value(result, SH.resultMessage) for result in results), text)
        return found

    def assert_valid(self, data, inferences=("none",)):
        for inference in inferences:
            with self.subTest(inference=inference):
                self.assertEqual(self.messages(data, inference), set())

    def assert_reported(self, data, message):
        found = self.messages(data)
        self.assertTrue(any(re.search(message, text) for text in found),
                        f"No message like {message!r} in {sorted(found)}")

    # The ontology

    def test_new_terms_are_defined_and_existing_terms_are_reused(self):
        kinds = {
            OWL.Class: ("Package", "PackageRelease", "PackageDependency", "PrivateDependency",
                        "ArtifactKind"),
            OWL.ObjectProperty: ("artifact", "artifactKind", "includedPart"),
            OWL.DatatypeProperty: ("packageName", "versionRange", "targetVersion",
                                   "originalVersion", "contentChecksum", "evidenceFile"),
            OWL.AnnotationProperty: ("recognizedBy",),
            PACKAGE.ArtifactKind: ("UseCaseKind", "OntologyKind", "TaxonomyKind", "DatasetKind",
                                   "DataProductKind"),
            ARTDEP.DependencyKind: ("SeparatePartDependency", "SharedUseCaseDependency",
                                    "InheritedPersonaDependency", "InheritedDataElementDependency",
                                    "InheritedApplicationProfileDependency", "OutcomeDependency",
                                    "DataUseDependency"),
            ARTDEP.ResolutionStatus: ("WithoutPackage", "NotYetResolved"),
        }
        for kind, names in kinds.items():
            for name in names:
                with self.subTest(term=name):
                    self.assertIn((PACKAGE[name], RDF.type, kind), self.package)
        self.assertIn((PACKAGE.PackageRelease, RDFS.subClassOf, ARTPUB.StandardsRelease),
                      self.package)
        self.assertIn((PACKAGE.PackageDependency, RDFS.subClassOf, ARTDEP.Dependency), self.package)
        self.assertIn((PACKAGE.PrivateDependency, RDFS.subClassOf, PACKAGE.PackageDependency),
                      self.package)
        # What the dependency and publication ontologies already say is not defined again.
        own = {str(term).rpartition("#")[2].lower()
               for term in self.package.subjects(RDF.type, None) if str(term).startswith(str(PACKAGE))}
        for name in ("version", "releaseVersion", "dependency", "dependencyKind", "reason",
                     "dependencyTarget", "evidence", "approval"):
            with self.subTest(name=name):
                self.assertNotIn(name.lower(), own)
        paths = set(self.package.objects(None, SH.path))
        for reused in (ARTPUB.releaseVersion, ARTDEP.hasDependency, ARTDEP.dependencyTarget,
                       ARTDEP.dependencyKind, ARTDEP.dependencyEvidence):
            with self.subTest(reused=reused):
                self.assertIn(reused, paths)

    def test_the_kinds_are_the_five_of_the_design(self):
        recognised = {str(self.package.value(kind, URIRef("https://ekgf.org/ontology/annotation#slug"))):
                      self.package.value(kind, PACKAGE.recognizedBy)
                      for kind in self.package.subjects(RDF.type, PACKAGE.ArtifactKind)}
        self.assertEqual(recognised, {
            "use-case": USE_CASE.UseCase,
            "ontology": OWL.Ontology,
            "taxonomy": URIRef("http://www.w3.org/2004/02/skos/core#ConceptScheme"),
            "dataset": URIRef("http://www.w3.org/ns/dcat#Dataset"),
            "data-product": URIRef("https://ekgf.org/dprod/spec/develop/DataProduct"),
        })

    def test_every_reason_names_its_relationship_in_the_bill_of_materials(self):
        spdx = {"SeparatePartDependency": "hasOptionalComponent",
                "SharedUseCaseDependency": "dependsOn",
                "InheritedPersonaDependency": "hasProvidedDependency",
                "InheritedDataElementDependency": "hasProvidedDependency",
                "InheritedApplicationProfileDependency": "hasProvidedDependency",
                "OutcomeDependency": "dependsOn",
                "DataUseDependency": "dependsOn"}
        for name, relationship in spdx.items():
            with self.subTest(name=name):
                text = " ".join(str(value) for value in self.package.objects(PACKAGE[name], RDFS.comment))
                self.assertIn(f"`{relationship}`", text)
        self.assertIn("`contains`", str(self.package.value(PACKAGE.includedPart, RDFS.comment)))

    # The example of the guide

    def test_the_loan_approval_example_is_valid(self):
        self.assert_valid(self.manifest() + self.release(), inferences=("none", "rdfs"))
        self.assert_valid(self.manifest())
        self.assert_valid(self.release())

    def test_the_example_has_every_link_of_the_design(self):
        data = Graph().parse(data=self.block(LOAN_APPROVAL_MANIFEST), format="turtle", publicID=BASE)
        self.assertEqual(set(data.objects(MANIFEST, PACKAGE.includedPart)), {AFFORDABILITY_RULES})
        dependencies = set(data.objects(MANIFEST, ARTDEP.hasDependency))
        found = {}
        for dependency in dependencies:
            name = str(data.value(dependency, PACKAGE.packageName))
            found.setdefault(name, set()).update(data.objects(dependency, ARTDEP.dependencyKind))
        self.assertEqual(found, LINKS)
        self.assertEqual(len(dependencies), 8)
        titles = {str(data.value(target, RDFS.label))
                  for target in data.objects(None, ARTDEP.dependencyTarget)}
        self.assertEqual(titles, {"Fraud Screening", "Identity Check", "Loan Officer",
                                  "Customer Data", "Banking Data Profile",
                                  "Faster Loan Decisions", "Loans Ontology", "Credit Bureau Data"})
        self.assertEqual(str(data.value(AFFORDABILITY_RULES, RDFS.label)), "Affordability Rules")

    def test_the_example_uses_ekgids_of_version_7_in_lower_case(self):
        data = self.manifest() + self.release()
        urns = {term for triple in data for term in triple
                if isinstance(term, URIRef) and str(term).startswith("urn:")}
        self.assertGreater(len(urns), 8)
        for urn in urns:
            with self.subTest(urn=urn):
                self.assertRegex(str(urn), EKGID)

    def test_the_manifest_states_no_version_and_no_checksum(self):
        data = self.manifest()
        for predicate in (ARTPUB.releaseVersion, PACKAGE.contentChecksum, PACKAGE.originalVersion):
            with self.subTest(predicate=predicate):
                self.assertEqual(list(data.subject_objects(predicate)), [])
        for predicate, message in ((ARTPUB.releaseVersion, "states no version"),
                                   (PACKAGE.contentChecksum, "states no content checksum")):
            with self.subTest(predicate=predicate):
                data = self.manifest()
                data.add((MANIFEST, predicate, Literal("1.4.0")))
                self.assert_reported(data, message)

    # The package

    def changed(self, remove=(), add=()):
        data = self.manifest()
        for pattern in remove:
            self.assertTrue(list(data.triples(pattern)), pattern)
            data.remove(pattern)
        for triple in add:
            data.add(triple)
        return data

    def test_a_package_has_one_name_in_the_form_of_a_long_slug(self):
        name = (MANIFEST, PACKAGE.packageName, None)
        self.assert_reported(self.changed(remove=[name]), "exactly one name")
        for value in ("Acme/use-case-loan-approval", "use-case-loan-approval",
                      "acme/use case", "acme/use-case/loan-approval", "acme/-loans"):
            with self.subTest(value=value):
                data = self.changed(remove=[name], add=[(MANIFEST, PACKAGE.packageName, Literal(value))])
                self.assert_reported(data, "long slug")

    def test_a_package_has_one_kind(self):
        kind = (MANIFEST, PACKAGE.artifactKind, None)
        self.assert_reported(self.changed(remove=[kind]), "exactly one kind")
        self.assert_reported(self.changed(add=[(MANIFEST, PACKAGE.artifactKind, PACKAGE.DataProductKind)]),
                             "exactly one kind")
        self.assert_reported(self.changed(remove=[kind], add=[(MANIFEST, PACKAGE.artifactKind, USE_CASE.UseCase)]),
                             "exactly one kind")

    def test_a_package_names_what_is_inside(self):
        self.assert_reported(self.changed(remove=[(MANIFEST, PACKAGE.artifact, None)]),
                             "identifier of what is inside")
        self.assert_reported(self.changed(remove=[(LOAN_APPROVAL, RDFS.label, None)]), "title")
        self.assert_reported(self.changed(add=[(LOAN_APPROVAL, DCTERMS.license, Literal("MIT"))]),
                             "licen[cs]e")

    def test_a_use_case_is_identified_by_one_ekgid(self):
        for value in ("urn:uuid:4f0c8f0e-2d3a-4b7e-9a51-6c1d2e3f4a5b",  # version 4
                      "urn:uuid:6ba7b810-9dad-51d1-80b4-00c04fd430c8",  # version 5
                      "urn:uuid:01A2CD6F-AE3F-7C79-B1E7-3473501E2BEF",  # capitals
                      "https://acme.example/id/use-case/loan-approval"):
            with self.subTest(value=value):
                data = self.manifest()
                for subject, predicate, value_ in list(data.triples((LOAN_APPROVAL, None, None))):
                    data.remove((subject, predicate, value_))
                    data.add((URIRef(value), predicate, value_))
                data.remove((MANIFEST, PACKAGE.artifact, LOAN_APPROVAL))
                data.add((MANIFEST, PACKAGE.artifact, URIRef(value)))
                self.assert_reported(data, "EKGID")
        second = URIRef("urn:uuid:01a2cd6f-dc0b-792f-aaaf-4b703081b60a")
        data = self.changed(add=[(MANIFEST, PACKAGE.artifact, second),
                                 (second, RDF.type, USE_CASE.UseCase),
                                 (second, RDFS.label, Literal("Second", lang="en"))])
        self.assert_reported(data, "one use case")

    def test_the_kind_agrees_with_what_is_inside(self):
        kind = (MANIFEST, PACKAGE.artifactKind, None)
        # Both a use case and a data product: the kind is use case.
        product = URIRef("https://ekgf.org/dprod/spec/develop/DataProduct")
        self.assert_valid(self.changed(add=[(LOAN_APPROVAL, RDF.type, product)]))
        data = self.changed(remove=[kind], add=[(LOAN_APPROVAL, RDF.type, product),
                                                (MANIFEST, PACKAGE.artifactKind, PACKAGE.DataProductKind)])
        self.assert_reported(data, "is a use case, so its package is of the kind use case")
        data = self.changed(remove=[(LOAN_APPROVAL, RDF.type, USE_CASE.UseCase)])
        self.assert_reported(data, "must be a .*use-case#UseCase")

    def test_an_ontology_package_keeps_its_iri_and_has_no_included_parts(self):
        ontology = self.ontology_package()
        self.assert_valid(ontology)
        package, = ontology.subjects(RDF.type, PACKAGE.Package)
        ontology.add((package, PACKAGE.includedPart, AFFORDABILITY_RULES))
        self.assert_reported(ontology, "Only a package of a use case has included parts")

    def ontology_package(self):
        return Graph().parse(data=self.block("package.ttl of acme/ontology-loans"), format="turtle",
                             publicID="https://acme.example/packages/ontology-loans/package.ttl")

    def test_an_included_part_is_a_use_case_with_an_ekgid(self):
        for value in (URIRef("https://acme.example/affordability-rules"), Literal("Affordability Rules"),
                      URIRef("urn:uuid:4f0c8f0e-2d3a-4b7e-9a51-6c1d2e3f4a5b")):
            with self.subTest(value=value):
                self.assert_reported(self.changed(add=[(MANIFEST, PACKAGE.includedPart, value)]),
                                     "included part")

    def test_a_dependency_of_a_package_is_a_package_dependency(self):
        node = BNode()
        data = self.changed(add=[(MANIFEST, ARTDEP.hasDependency, node),
                                 (node, RDF.type, ARTDEP.Dependency)])
        self.assert_reported(data, "package dependency")

    # Dependencies

    def without(self, name, predicate, add=()):
        data = self.manifest()
        dependency = self.dependency(data, name)
        self.assertTrue(list(data.triples((dependency, predicate, None))))
        data.remove((dependency, predicate, None))
        for extra_predicate, value in add:
            data.add((dependency, extra_predicate, value))
        return data

    def test_a_dependency_has_a_reason(self):
        self.assert_reported(self.without("acme/use-case-identity-check", ARTDEP.dependencyKind),
                             "at least one reason")
        data = self.without("acme/use-case-identity-check", ARTDEP.dependencyKind,
                            add=[(ARTDEP.dependencyKind, PACKAGE.UseCaseKind)])
        self.assert_reported(data, "at least one reason")

    def test_a_dependency_says_which_file_or_thing_caused_it(self):
        self.assert_reported(self.without("acme/use-case-identity-check", ARTDEP.dependencyEvidence),
                             "which file or")
        data = self.manifest()
        dependency = self.dependency(data, "acme/use-case-identity-check")
        evidence, = data.objects(dependency, ARTDEP.dependencyEvidence)
        data.remove((evidence, PACKAGE.evidenceFile, None))
        data.remove((evidence, ARTDEP.evidenceSubject, None))
        self.assert_reported(data, "which file or")
        for path in ("/etc/passwd", "../other/file.ttl", "files/../../x.ttl", ""):
            with self.subTest(path=path):
                data = self.manifest()
                dependency = self.dependency(data, "globex/dataset-credit-bureau")
                evidence, = data.objects(dependency, ARTDEP.dependencyEvidence)
                data.set((evidence, PACKAGE.evidenceFile, Literal(path)))
                self.assert_reported(data, "relative to files/")

    def test_a_dependency_names_a_package_and_a_version_range(self):
        for predicate in (PACKAGE.versionRange, PACKAGE.packageName):
            with self.subTest(predicate=predicate):
                data = self.manifest()
                dependency = self.dependency(data, "acme/ontology-loans")
                data.remove((dependency, predicate, None))
                self.assert_reported(data, "names its package and a version range")
        data = self.without("acme/ontology-loans", PACKAGE.packageName,
                            add=[(PACKAGE.packageName, Literal("Loans Ontology"))])
        self.assert_reported(data, "long slug")

    def test_version_ranges_follow_the_dependency_file(self):
        for value in ("2.1", "=2026.4.0", "3", "^1.2.3", "~1.2", ">=1.2, <1.5", "1.*", "*",
                      "0.0.0-preview.07cffb3"):
            with self.subTest(value=value):
                self.assert_valid(self.without("acme/ontology-loans", PACKAGE.versionRange,
                                               add=[(PACKAGE.versionRange, Literal(value))]))
        for value in ("latest", "v2.1", "2.1+build.5", "2.1 or later", "", "2..1"):
            with self.subTest(value=value):
                data = self.without("acme/ontology-loans", PACKAGE.versionRange,
                                    add=[(PACKAGE.versionRange, Literal(value))])
                self.assert_reported(data, "version range")
        data = self.without("acme/ontology-loans", PACKAGE.versionRange,
                            add=[(PACKAGE.versionRange, Literal("2.1")),
                                 (PACKAGE.versionRange, Literal("3"))])
        self.assert_reported(data, "one version range")

    def test_a_dependency_gives_one_identifier(self):
        self.assert_reported(self.without("acme/ontology-loans", ARTDEP.dependencyTarget),
                             "identifier of its target")
        data = self.without("acme/ontology-loans", ARTDEP.dependencyTarget,
                            add=[(ARTDEP.dependencyTarget, Literal("Loans Ontology"))])
        self.assert_reported(data, "one IRI")
        data = self.manifest()
        data.add((self.dependency(data, "acme/ontology-loans"), ARTDEP.dependencyTarget,
                  URIRef("https://acme.example/ontology/other")))
        self.assert_reported(data, "one IRI")

    def test_a_dependency_without_a_package_has_no_package_name(self):
        data = self.manifest()
        external = self.dependency(data, target=URIRef("https://standards.example/taxonomy/countries"))
        self.assertEqual(data.value(data.value(external, ARTDEP.resolution), ARTDEP.resolutionStatus),
                         PACKAGE.WithoutPackage)
        self.assertEqual(str(data.value(external, PACKAGE.targetVersion)), "2026-10")
        self.assertIsNone(data.value(external, PACKAGE.packageName))
        data.add((external, PACKAGE.packageName, Literal("standards/taxonomy-countries")))
        data.add((external, PACKAGE.versionRange, Literal("1")))
        self.assert_reported(data, "no package supplies")
        data = self.manifest()
        external = self.dependency(data, target=URIRef("https://standards.example/taxonomy/countries"))
        data.remove((external, ARTDEP.resolution, None))
        self.assert_reported(data, "names its package and a version range")

    def test_a_dependency_that_is_not_yet_resolved_has_no_identifier_yet(self):
        data = self.manifest()
        unresolved = self.dependency(data, "globex/taxonomy-currencies")
        self.assertEqual(data.value(data.value(unresolved, ARTDEP.resolution), ARTDEP.resolutionStatus),
                         PACKAGE.NotYetResolved)
        self.assertIsNone(data.value(unresolved, ARTDEP.dependencyTarget))
        data.remove((unresolved, PACKAGE.packageName, None))
        self.assert_reported(data, "names its package and a version range")
        data = self.manifest()
        data.remove((self.dependency(data, "globex/taxonomy-currencies"), ARTDEP.resolution, None))
        self.assert_reported(data, "identifier of its target")

    def private(self, data):
        found, = data.subjects(RDF.type, PACKAGE.PrivateDependency)
        return found

    def test_a_private_dependency_is_named_by_its_identifier_only(self):
        data = self.manifest()
        target = data.value(self.private(data), ARTDEP.dependencyTarget)
        self.assertRegex(str(target), EKGID)
        self.assertEqual(set(data.predicates(target, None)), set())
        for predicate, value in ((PACKAGE.packageName, Literal("acme/use-case-merger-plans")),
                                 (PACKAGE.versionRange, Literal("1"))):
            with self.subTest(predicate=predicate):
                changed = self.manifest()
                changed.add((self.private(changed), predicate, value))
                self.assert_reported(changed, "identifier only")
        for predicate in (RDFS.label, RDFS.comment, DCTERMS.title, DCTERMS.description):
            with self.subTest(predicate=predicate):
                changed = self.manifest()
                changed.add((target, predicate, Literal("Merger Plans", lang="en")))
                self.assert_reported(changed, "identifier only")
        changed = self.manifest()
        changed.remove((self.private(changed), ARTDEP.dependencyTarget, None))
        self.assert_reported(changed, "identifier of its target")
        changed = self.manifest()
        changed.remove((self.private(changed), ARTDEP.dependencyKind, None))
        self.assert_reported(changed, "at least one reason")

    # Releases

    def release_with(self, predicate, *values):
        data = self.release()
        release, = data.subjects(RDF.type, PACKAGE.PackageRelease)
        data.remove((release, predicate, None))
        for value in values:
            data.add((release, predicate, Literal(value)))
        return data

    def test_the_release_of_the_example(self):
        data = self.release()
        release, = data.subjects(RDF.type, PACKAGE.PackageRelease)
        self.assertEqual(str(data.value(release, PACKAGE.packageName)), "acme/use-case-loan-approval")
        self.assertEqual(str(data.value(release, ARTPUB.releaseVersion)), "1.4.0")
        self.assertRegex(str(data.value(release, PACKAGE.contentChecksum)), r"^[0-9a-f]{64}$")
        reference = data.value(release, ARTPUB.releaseReference)
        self.assertEqual(data.value(reference, ARTGOV.refersTo), LOAN_APPROVAL)
        approval, = data.subjects(RDF.type, ARTPUB.ReleaseApproval)
        self.assertEqual(data.value(approval, ARTPUB.approvesRelease), release)

    def test_a_release_has_a_version(self):
        self.assert_reported(self.release_with(ARTPUB.releaseVersion), "exactly one version")
        self.assert_reported(self.release_with(ARTPUB.releaseVersion, "1.4.0", "1.4.1"),
                             "exactly one version")

    def test_the_version_is_a_semantic_version(self):
        for value in ("1.4.0", "0.0.0-preview.07cffb3", "2026.4.0", "10.20.30", "1.0.0-rc.1",
                      "1.0.0-alpha-2.x"):
            with self.subTest(value=value):
                self.assert_valid(self.release_with(ARTPUB.releaseVersion, value))
        for value in ("1.4", "v1.4.0", "2026-Q4", "2026-12-31", "01.4.0", "1.4.0.0", "1.4.0-",
                      "1.4.0-rc..1", "1.4.0-01", "latest", ""):
            with self.subTest(value=value):
                self.assert_reported(self.release_with(ARTPUB.releaseVersion, value),
                                     "semantic version")

    def test_the_version_has_no_build_suffix(self):
        for value in ("1.4.0+build.5", "1.4.0-rc.1+5", "0.0.0-preview.07cffb3+dirty"):
            with self.subTest(value=value):
                found = self.messages(self.release_with(ARTPUB.releaseVersion, value))
                self.assertEqual(len(found), 1, found)
                self.assertRegex(found.pop(), r"\+build")

    def test_a_translated_version_keeps_the_original(self):
        data = self.release_with(ARTPUB.releaseVersion, "2026.4.0")
        release, = data.subjects(RDF.type, PACKAGE.PackageRelease)
        data.add((release, PACKAGE.originalVersion, Literal("2026-Q4")))
        self.assert_valid(data)
        data.add((release, PACKAGE.originalVersion, Literal("2026Q4")))
        self.assert_reported(data, "one original version")
        currencies = Graph().parse(data=self.block("Release of globex/taxonomy-currencies"),
                                   format="turtle")
        self.assert_valid(currencies)
        self.assertEqual({str(value) for value in currencies.objects(None, PACKAGE.originalVersion)},
                         {"2026-Q4"})

    def test_a_release_has_one_content_checksum(self):
        self.assert_reported(self.release_with(PACKAGE.contentChecksum), "exactly one content checksum")
        self.assert_reported(self.release_with(PACKAGE.contentChecksum, CHECKSUM, CHECKSUM[::-1]),
                             "exactly one content checksum")
        for value in (CHECKSUM.upper(), CHECKSUM[:40], "sha256:" + CHECKSUM, CHECKSUM + " -"):
            with self.subTest(value=value):
                self.assert_reported(self.release_with(PACKAGE.contentChecksum, value),
                                     "64 hexadecimal digits")

    def test_a_release_names_its_package(self):
        self.assert_reported(self.release_with(PACKAGE.packageName), "exactly one name")
        self.assert_reported(self.release_with(PACKAGE.packageName, "Loan Approval"), "long slug")

    def test_a_release_is_not_the_package_itself(self):
        data = self.release()
        release, = data.subjects(RDF.type, PACKAGE.PackageRelease)
        data.add((release, RDF.type, PACKAGE.Package))
        self.assertTrue(self.messages(data))
        self.assertIn((PACKAGE.PackageRelease, OWL.disjointWith, PACKAGE.Package), self.package)

    def test_a_checksum_or_original_version_makes_a_release(self):
        for predicate, value in ((PACKAGE.contentChecksum, CHECKSUM), (PACKAGE.originalVersion, "2026-Q4")):
            with self.subTest(predicate=predicate):
                data = Graph()
                data.add((URIRef("https://acme.example/release"), predicate, Literal(value)))
                self.assert_reported(data, "exactly one version")

    # The guide

    def test_the_catalog_and_the_readme_name_the_ontology_and_its_guide(self):
        catalog = (ROOT / "docs/ontologies.md").read_text()
        self.assertIn("(../ekgf-package.ttl), `ekg-package`", catalog)
        self.assertIn("(packages.md)", catalog)
        self.assertIn("(docs/packages.md)", (ROOT / "README.md").read_text())
        guide = (ROOT / "docs/packages.md").read_text()
        for phrase in ("sha256sum", "bill of materials", "never in `package.ttl`",
                       "`ekg-artpub:releaseVersion`", "`ekg-artpub:ReleaseApproval`",
                       "`ekg-artpub:publishesReference`"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, guide)
        self.assertEqual(str(self.package.value(PACKAGE.contentChecksum, RDFS.range)), str(XSD.string))


if __name__ == "__main__":
    unittest.main()
