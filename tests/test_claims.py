"""Anyone can claim a place in a tree; a correct claim passes and a wrong one is refused."""

import hashlib
import re
import unittest

from pyshacl import validate
from rdflib import BNode, Graph, Literal, Namespace, RDF, RDFS, URIRef
from rdflib.namespace import OWL, XSD

from ekgid import ID
from test_governance_registry import EX, ROOT, turtle


EKGF = "https://ekgf.org/ontology/"
CLAIM = Namespace(EKGF + "claim#")
USE_CASE = Namespace(EKGF + "use-case#")
PERSONA = Namespace(EKGF + "persona#")
OUTCOME = Namespace(EKGF + "outcome#")
ANNOTATION = Namespace(EKGF + "annotation#")
SH = Namespace("http://www.w3.org/ns/shacl#")
EKGID = re.compile(r"^urn:uuid:[0-9a-f]{8}-[0-9a-f]{4}-7[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$")
ACME, GLOBEX = URIRef("https://github.com/acme"), URIRef("https://github.com/globex")
THEME = URIRef("urn:uuid:01a2cd7b-97f8-726a-8b7c-5170ee9b6267")  # Manage Profitability
REPORT = URIRef("https://acme.example/stereotype/RegulatoryReport")
KEY_RESULT = URIRef("https://acme.example/stereotype/KeyResult")
USE_CASE_KIND, OBJECTIVE = USE_CASE.UseCaseStereoTypeUseCase, OUTCOME.OutcomeStereoTypeObjective
COMMIT = "83e845365ae2ca97b0643c9baa8b5c594746e1af"
CHECKSUM = "9f2b6c0e4d1a7b3c5e8f0a1b2c3d4e5f60718293a4b5c6d7e8f9a0b1c2d3e4f5"
THINGS = "The things that the claims are about"

# Each class of a tree: its class, the property it stands for, a correct child and parent,
# and the class of the things it is about.
TREES = {
    "use cases": (USE_CASE.PartOfClaim, USE_CASE.partOf, ID.acmeCrm, ID.client360,
                  USE_CASE.UseCase),
    "personas": (PERSONA.SubPersonaClaim, PERSONA.isSubPersonaOf, ID.acmeGroupCfo, ID.executive,
                 PERSONA.Persona),
    "outcomes": (OUTCOME.ContributionClaim, OUTCOME.contributesTo, ID.clientRetention, THEME,
                 OUTCOME.Outcome),
    "use case stereotypes": (USE_CASE.StereoTypeClaim, USE_CASE.subStereoTypeOf, REPORT,
                             USE_CASE_KIND, USE_CASE.UseCaseStereoType),
    "outcome stereotypes": (OUTCOME.StereoTypeClaim, OUTCOME.subStereoTypeOf, KEY_RESULT,
                            OBJECTIVE, OUTCOME.OutcomeStereoType),
}
SHAPES = {
    USE_CASE.PartOfClaim: USE_CASE.PartOfClaimShape,
    PERSONA.SubPersonaClaim: PERSONA.SubPersonaClaimShape,
    OUTCOME.ContributionClaim: OUTCOME.ContributionClaimShape,
    USE_CASE.StereoTypeClaim: USE_CASE.StereoTypeClaimShape,
    OUTCOME.StereoTypeClaim: OUTCOME.StereoTypeClaimShape,
}
# The file of every example in the guide, with the class of its claim.
DOCUMENTED = {
    "acme/use-cases: claims/crm-part-of-client-360.ttl": USE_CASE.PartOfClaim,
    "globex/use-cases: claims/crm-part-of-client-360.ttl": USE_CASE.PartOfClaim,
    "acme/use-cases: claims/crm-fills-the-need-crm.ttl": CLAIM.NeedClaim,
    "globex/use-cases: claims/crm-fills-the-need-crm.ttl": CLAIM.NeedClaim,
    "acme/use-cases: claims/group-cfo-is-an-executive.ttl": PERSONA.SubPersonaClaim,
    "acme/use-cases: claims/client-retention-for-profitability.ttl": OUTCOME.ContributionClaim,
    "acme/use-cases: claims/regulatory-report-is-a-use-case.ttl": USE_CASE.StereoTypeClaim,
    "acme/use-cases: claims/key-result-is-an-objective.ttl": OUTCOME.StereoTypeClaim,
    "globex/use-cases: claims/cfo-is-the-group-cfo-of-acme.ttl": CLAIM.SameAsClaim,
    "initech/endorsements: claims/acme-crm.ttl": CLAIM.Endorsement,
    "acme/use-cases: claims/crm-part-of-sales.ttl": USE_CASE.PartOfClaim,
}
ENDORSED = "acme/use-cases: claims/crm-part-of-client-360.ttl"


def address(name, commit=COMMIT):
    """The raw address of a claim file, with a commit in it."""
    repository, path = name.split(": ")
    return URIRef(f"https://raw.githubusercontent.com/{repository}/{commit}/{path}")


CLAIM_FILE = address("acme/use-cases: claims/example.ttl")
OTHER_FILE = address("acme/use-cases: claims/other.ttl")


class ClaimTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.names = ("claim", "use-case", "persona", "outcome")
        cls.ontologies = {name: turtle(f"ekgf-{name}.ttl") for name in cls.names}
        cls.ontology = Graph()
        for graph in cls.ontologies.values():
            cls.ontology += graph
        cls.claim = cls.ontologies["claim"]
        guide = (ROOT / "docs/claims.md").read_text()
        cls.blocks = re.findall(r"```turtle\n(.*?)```", guide, re.DOTALL)
        cls.queries = re.findall(r"```sparql\n(.*?)```", guide, re.DOTALL)
        cls.guide = guide

    # Reading the guide

    def block(self, start):
        """The one Turtle example in the guide whose first line starts like this."""
        found, = [text for text in self.blocks if text.startswith("# " + start)]
        return found

    def documented(self, name):
        """The claim in one file of the guide, and the address of that file."""
        text = self.block("github.com/" + name)
        commit = COMMIT
        if name == ENDORSED:
            endorsement = self.block("github.com/initech/endorsements")
            commit, = re.findall(r"raw\.githubusercontent\.com/acme/use-cases/([0-9a-f]{40})/",
                                 endorsement)
        file = address(name, commit)
        return file, Graph().parse(data=text, format="turtle", publicID=str(file))

    def things(self):
        return Graph().parse(data=self.block(THINGS), format="turtle")

    # Making claims

    def claim_of(self, kind, statements=(), claimant=ACME, file=CLAIM_FILE):
        data = Graph()
        data.add((file, RDF.type, kind))
        if claimant is not None:
            data.add((file, CLAIM.claimedBy, claimant))
        for predicate, value in statements:
            data.add((file, predicate, value))
        return data

    def parent_claim(self, tree, child=None, parent=None, **options):
        kind, _, correct_child, correct_parent, _ = TREES[tree]
        return self.claim_of(kind, [(CLAIM.child, child or correct_child),
                                    (CLAIM.parent, parent or correct_parent)], **options)

    def described(self, *things):
        """Things with the type that their own repository gives them."""
        data = Graph()
        for thing, kind in things:
            data.add((thing, RDF.type, kind))
        return data

    # Validating

    def results(self, data, inference="none", ontologies=True):
        _, report, text = validate(data, shacl_graph=self.ontology,
                                   ont_graph=self.ontology if ontologies else None,
                                   inference=inference, do_owl_imports=False)
        found = set()
        for result in report.subjects(RDF.type, SH.ValidationResult):
            self.assertTrue(report.value(result, SH.resultMessage), text)
            shape = report.value(result, SH.sourceShape)
            while isinstance(shape, BNode):
                shape = next(self.ontology.subjects(SH.property, shape))
            found.add((report.value(result, SH.focusNode), shape,
                       str(report.value(result, SH.resultMessage))))
        return found

    def failures(self, data, **options):
        return {(node, shape) for node, shape, _ in self.results(data, **options)}

    def assert_valid(self, data, inferences=("none", "rdfs")):
        for inference in inferences:
            with self.subTest(inference=inference):
                self.assertEqual(self.results(data, inference), set())

    def assert_refused(self, data, shape, file=CLAIM_FILE):
        """The claim is refused by this shape and by no other."""
        found = {(node, source) for node, source in self.failures(data) if node == file}
        self.assertEqual(found, {(file, shape)})

    # The ontologies

    def test_the_claim_ontology_defines_the_general_terms(self):
        ontology = CLAIM[""]
        for name in ("Claim", "ParentClaim", "SameAsClaim", "NeedClaim", "Endorsement", "Need"):
            with self.subTest(term=name):
                self.assertIn((CLAIM[name], RDF.type, OWL.Class), self.claim)
        for name in ("ParentClaim", "SameAsClaim", "NeedClaim", "Endorsement"):
            with self.subTest(term=name):
                self.assertIn((CLAIM[name], RDFS.subClassOf, CLAIM.Claim), self.claim)
        self.assertNotIn((CLAIM.Need, RDFS.subClassOf, CLAIM.Claim), self.claim)
        links = {"claimedBy": CLAIM.Claim, "child": CLAIM.ParentClaim, "parent": CLAIM.ParentClaim,
                 "same": CLAIM.SameAsClaim, "need": CLAIM.NeedClaim, "filledBy": CLAIM.NeedClaim,
                 "endorses": CLAIM.Endorsement}
        for name, domain in links.items():
            with self.subTest(term=name):
                self.assertIn((CLAIM[name], RDF.type, OWL.ObjectProperty), self.claim)
                self.assertEqual(self.claim.value(CLAIM[name], RDFS.domain), domain)
                # No range: a reasoner must not conclude what a claim is about.
                self.assertEqual(list(self.claim.objects(CLAIM[name], RDFS.range)), [])
        for name, domain, value in (("sha256", CLAIM.Endorsement, XSD.string),
                                    ("from", CLAIM.Claim, XSD.date)):
            with self.subTest(term=name):
                self.assertIn((CLAIM[name], RDF.type, OWL.DatatypeProperty), self.claim)
                self.assertEqual(self.claim.value(CLAIM[name], RDFS.domain), domain)
                self.assertEqual(self.claim.value(CLAIM[name], RDFS.range), value)
        self.assertIn((CLAIM.acceptedAs, RDF.type, OWL.AnnotationProperty), self.claim)
        self.assertIn((ontology, RDF.type, SH.ShapesGraph), self.claim)
        self.assertEqual(str(self.claim.value(ontology, RDFS.label)), "Claim Ontology")

    def test_the_claim_ontology_imports_as_little_as_possible(self):
        self.assertEqual(set(self.claim.objects(CLAIM[""], OWL.imports)), {ANNOTATION[""]})
        foreign = {term for triple in self.claim for term in triple
                   if isinstance(term, URIRef) and str(term).startswith(EKGF)
                   and not str(term).startswith((str(CLAIM), str(ANNOTATION)))}
        self.assertEqual(foreign, set())

    def test_each_tree_defines_its_class_and_names_its_property_once(self):
        for tree, (kind, link, _, _, about) in TREES.items():
            with self.subTest(tree=tree):
                name = str(kind).removeprefix(EKGF).partition("#")[0]
                ontology = self.ontologies[name]
                self.assertIn((kind, RDF.type, OWL.Class), ontology)
                self.assertIn((kind, RDFS.subClassOf, CLAIM.ParentClaim), ontology)
                self.assertEqual(list(ontology.objects(kind, CLAIM.acceptedAs)), [link])
                self.assertIn((link, RDF.type, OWL.ObjectProperty), ontology)
                self.assertEqual(ontology.value(link, RDFS.domain), about)
                self.assertEqual(ontology.value(link, RDFS.range), about)
                self.assertIn((URIRef(EKGF + name + "#"), OWL.imports, CLAIM[""]), ontology)
        self.assertEqual(len(set(self.ontology.subjects(CLAIM.acceptedAs, None))), len(TREES))

    def test_every_claim_class_has_a_shape_with_a_label_and_a_definition(self):
        shapes = {CLAIM.ClaimShape, CLAIM.ParentClaimShape, CLAIM.SameAsClaimShape,
                  CLAIM.NeedClaimShape, CLAIM.EndorsementShape, CLAIM.NeedEkgidShape,
                  USE_CASE.PartOfClaimSingleParentShape, USE_CASE.NeedClaimUseCaseShape,
                  *SHAPES.values()}
        for shape in shapes:
            with self.subTest(shape=shape):
                self.assertIn((shape, RDF.type, SH.NodeShape), self.ontology)
                self.assertTrue(self.ontology.value(shape, RDFS.label))
                self.assertTrue(self.ontology.value(shape, RDFS.comment))
        self.assertEqual({shape for shape in self.claim.subjects(RDF.type, SH.NodeShape)},
                         {shape for shape in shapes if str(shape).startswith(str(CLAIM))})

    # The guide

    def test_the_guide_has_a_correct_example_of_every_class(self):
        classes = set()
        for name, kind in DOCUMENTED.items():
            with self.subTest(file=name):
                file, data = self.documented(name)
                self.assertEqual(set(data.subjects()), {file}, "A file holds one claim only")
                self.assertEqual(list(data.objects(file, RDF.type)), [kind])
                self.assert_valid(data)
                self.assert_valid(data + self.things())
                classes.add(kind)
        self.assertEqual(classes, {CLAIM.NeedClaim, CLAIM.SameAsClaim, CLAIM.Endorsement,
                                   *SHAPES})
        self.assertEqual(len(self.blocks), len(DOCUMENTED) + 1)

    def test_the_documented_claims_are_valid_together(self):
        data = self.things()
        for name in DOCUMENTED:
            data += self.documented(name)[1]
        self.assert_valid(data)
        self.assertEqual(len(set(data.subjects(CLAIM.claimedBy, None))), len(DOCUMENTED))

    def test_two_crm_use_cases_name_the_same_need_under_the_same_parent(self):
        claims = Graph()
        for name in DOCUMENTED:
            claims += self.documented(name)[1]
        things = self.things()
        for use_case, claimant in ((ID.acmeCrm, ACME), (ID.globexCrm, GLOBEX)):
            with self.subTest(use_case=use_case):
                self.assertIn((use_case, RDF.type, USE_CASE.UseCase), things)
                need, = claims.subjects(CLAIM.filledBy, use_case)
                self.assertEqual(claims.value(need, CLAIM.need), ID.crmNeed)
                self.assertEqual(claims.value(need, CLAIM.claimedBy), claimant)
                places = {claim for claim in claims.subjects(CLAIM.child, use_case)
                          if (claim, CLAIM.parent, ID.client360) in claims}
                self.assertEqual(len(places), 1)
        self.assertIn((ID.crmNeed, RDF.type, CLAIM.Need), things)

    def test_documented_identifiers_are_ekgids(self):
        found = set(re.findall(r"urn:uuid:[0-9A-Za-z-]+", self.guide))
        self.assertGreater(len(found), 8)
        for identifier in found:
            with self.subTest(identifier=identifier):
                self.assertRegex(identifier, EKGID)
        things = self.things()
        for kind in (USE_CASE.UseCase, PERSONA.Persona, OUTCOME.Outcome, CLAIM.Need):
            for thing in things.subjects(RDF.type, kind):
                with self.subTest(thing=thing):
                    self.assertRegex(str(thing), EKGID)
        for stereotype in (REPORT, KEY_RESULT):
            self.assertNotRegex(str(stereotype), EKGID)

    def test_the_documented_endorsement_names_the_claim_and_its_checksum(self):
        file, endorsement = self.documented("initech/endorsements: claims/acme-crm.ttl")
        endorsed, claim = self.documented(ENDORSED)
        self.assertEqual(endorsement.value(file, CLAIM.endorses), endorsed)
        self.assertIn((endorsed, RDF.type, USE_CASE.PartOfClaim), claim)
        text = self.block("github.com/" + ENDORSED)
        self.assertEqual(str(endorsement.value(file, CLAIM.sha256)),
                         hashlib.sha256(text.encode()).hexdigest())
        self.assert_valid(endorsement + claim)

    def test_the_documented_query_gives_the_tree_of_a_viewer(self):
        accept, = [query for query in self.queries if "CONSTRUCT" in query]
        accepted = Graph()
        for name in DOCUMENTED:
            if name != "acme/use-cases: claims/crm-part-of-sales.ttl":
                accepted += self.documented(name)[1]
        tree = set((accepted + self.ontology).query(accept))
        self.assertEqual(tree, {
            (ID.acmeCrm, USE_CASE.partOf, ID.client360),
            (ID.globexCrm, USE_CASE.partOf, ID.client360),
            (ID.acmeGroupCfo, PERSONA.isSubPersonaOf, ID.executive),
            (ID.clientRetention, OUTCOME.contributesTo, THEME),
            (REPORT, USE_CASE.subStereoTypeOf, USE_CASE_KIND),
            (KEY_RESULT, OUTCOME.subStereoTypeOf, OBJECTIVE),
        })
        viewer = self.things()
        for triple in tree:
            viewer.add(triple)
        self.assert_valid(viewer)

    def test_the_guide_and_the_catalog_name_the_terms(self):
        catalog = (ROOT / "docs/ontologies.md").read_text()
        self.assertIn("(../ekgf-claim.ttl), `ekg-claim`", catalog)
        self.assertIn("(claims.md)", catalog)
        self.assertIn("(docs/claims.md)", (ROOT / "README.md").read_text())
        names = {str(term).rpartition("#")[2] for graph in self.ontologies.values()
                 for term in graph.subjects(RDFS.isDefinedBy, None)
                 if "Claim" in str(term) or str(term).startswith(str(CLAIM))}
        self.assertGreater(len(names), 25)
        for name in names:
            with self.subTest(name=name):
                self.assertRegex(self.guide, rf"[`:]{name}`")

    # Every claim

    def test_a_claim_has_exactly_one_claimant(self):
        for tree in TREES:
            with self.subTest(tree=tree):
                self.assert_valid(self.parent_claim(tree))
                self.assert_refused(self.parent_claim(tree, claimant=None), CLAIM.ClaimShape)
                two = self.parent_claim(tree)
                two.add((CLAIM_FILE, CLAIM.claimedBy, GLOBEX))
                self.assert_refused(two, CLAIM.ClaimShape)
        for claimant in (Literal("Acme"), BNode()):
            with self.subTest(claimant=claimant):
                self.assert_refused(self.parent_claim("use cases", claimant=claimant),
                                    CLAIM.ClaimShape)
        for kind, statements in (
            (CLAIM.SameAsClaim, [(CLAIM.same, ID.acmeGroupCfo), (CLAIM.same, ID.globexCfo)]),
            (CLAIM.NeedClaim, [(CLAIM.need, ID.crmNeed), (CLAIM.filledBy, ID.acmeCrm)]),
            (CLAIM.Endorsement, [(CLAIM.endorses, OTHER_FILE), (CLAIM.sha256, Literal(CHECKSUM))]),
        ):
            with self.subTest(kind=kind):
                self.assert_valid(self.claim_of(kind, statements))
                self.assert_refused(self.claim_of(kind, statements, claimant=None),
                                    CLAIM.ClaimShape)

    def test_the_claimant_is_missed_without_the_ontologies_too(self):
        # The class of a tree is unknown then, but the properties of a claim are not.
        data = self.parent_claim("use cases", claimant=None)
        self.assertIn((CLAIM_FILE, CLAIM.ClaimShape), self.failures(data, ontologies=False))
        self.assertEqual(self.failures(self.parent_claim("use cases"), ontologies=False), set())

    def test_a_claim_is_identified_by_any_iri_but_not_by_a_blank_node(self):
        for file in (CLAIM_FILE, URIRef("https://acme.example/claims/crm.ttl"),
                     URIRef("file:///work/claims/crm.ttl"), ID.someClaim,
                     URIRef("https://github.com/acme/use-cases/blob/main/claims/crm.ttl")):
            with self.subTest(file=file):
                self.assert_valid(self.parent_claim("use cases", file=file))
        blank = BNode()
        self.assertEqual(self.failures(self.parent_claim("use cases", file=blank)),
                         {(blank, CLAIM.ClaimShape)})

    def test_a_planned_change_has_one_date(self):
        planned = self.parent_claim("use cases")
        planned.add((CLAIM_FILE, CLAIM["from"], Literal("2027-01-01", datatype=XSD.date)))
        self.assert_valid(planned)
        with self.assertLogs("rdflib.term", level="WARNING"):
            no_date = Literal("1 January 2027", datatype=XSD.date)
        for values in ((Literal("2027-01-01"),), (no_date,),
                       (Literal("2027-01-01T00:00:00Z", datatype=XSD.dateTime),),
                       (Literal("2027-01-01", datatype=XSD.date),
                        Literal("2027-07-01", datatype=XSD.date))):
            with self.subTest(values=values):
                data = self.parent_claim("use cases")
                for value in values:
                    data.add((CLAIM_FILE, CLAIM["from"], value))
                self.assert_refused(data, CLAIM.ClaimShape)

    # A child under a parent

    def test_a_parent_claim_has_one_child_and_one_parent(self):
        for tree, (kind, _, child, parent, _) in TREES.items():
            for statements in ([(CLAIM.child, child)], [(CLAIM.parent, parent)], []):
                with self.subTest(tree=tree, statements=statements):
                    self.assert_refused(self.claim_of(kind, statements), CLAIM.ParentClaimShape)
        for predicate, second in ((CLAIM.child, ID.globexCrm), (CLAIM.parent, ID.sales)):
            with self.subTest(second=predicate):
                data = self.parent_claim("use cases")
                data.add((CLAIM_FILE, predicate, second))
                self.assert_refused(data, CLAIM.ParentClaimShape)
        for predicate in (CLAIM.child, CLAIM.parent):
            for value in (Literal("CRM"), BNode()):
                with self.subTest(predicate=predicate, value=value):
                    data = self.claim_of(CLAIM.ParentClaim, [
                        (CLAIM.child, REPORT), (CLAIM.parent, USE_CASE_KIND)])
                    data.set((CLAIM_FILE, predicate, value))
                    self.assert_refused(data, CLAIM.ParentClaimShape)

    def test_a_claim_states_its_class(self):
        # ParentClaim alone does not say what being a child means.
        places = [(CLAIM.child, ID.acmeCrm), (CLAIM.parent, ID.client360)]
        for kind in (CLAIM.ParentClaim, CLAIM.Claim, OWL.NamedIndividual):
            with self.subTest(kind=kind):
                self.assert_refused(self.claim_of(kind, places), CLAIM.ParentClaimShape)
        own = self.claim_of(EX.TeamClaim, places)
        own.add((EX.TeamClaim, RDFS.subClassOf, CLAIM.ParentClaim))
        self.assert_valid(own)
        for statements, shape in (
            ([(CLAIM.same, ID.acmeGroupCfo), (CLAIM.same, ID.globexCfo)], CLAIM.SameAsClaimShape),
            ([(CLAIM.need, ID.crmNeed), (CLAIM.filledBy, ID.acmeCrm)], CLAIM.NeedClaimShape),
            ([(CLAIM.endorses, OTHER_FILE), (CLAIM.sha256, Literal(CHECKSUM))],
             CLAIM.EndorsementShape),
        ):
            with self.subTest(shape=shape):
                self.assert_refused(self.claim_of(CLAIM.Claim, statements), shape)
                self.assert_refused(self.claim_of(USE_CASE.PartOfClaim, statements + places),
                                    shape)

    def test_a_claim_does_not_place_something_below_itself(self):
        for tree, (_, _, child, _, _) in TREES.items():
            with self.subTest(tree=tree):
                self.assertIn((CLAIM_FILE, CLAIM.ParentClaimShape),
                              self.failures(self.parent_claim(tree, parent=child)))

    def test_a_claim_does_not_place_something_below_its_own_descendant(self):
        for tree, (kind, link, child, parent, about) in TREES.items():
            with self.subTest(tree=tree):
                middle = ID.middle if about not in (USE_CASE.UseCaseStereoType,
                                                    OUTCOME.OutcomeStereoType) else EX.Middle
                known = self.described((child, about), (parent, about), (middle, about))
                known.add((parent, link, middle))
                known.add((middle, link, child))
                results = self.failures(self.parent_claim(tree) + known)
                self.assertIn((CLAIM_FILE, SHAPES[kind]), results)
                other_way = self.described((child, about), (parent, about), (middle, about))
                other_way.add((child, link, middle))
                self.assertNotIn((CLAIM_FILE, SHAPES[kind]),
                                 self.failures(self.parent_claim(tree) + other_way))

    def test_things_with_an_ekgid_are_named_by_it(self):
        for tree in ("use cases", "personas", "outcomes"):
            kind = TREES[tree][0]
            for wrong in (EX.crm, URIRef("urn:uuid:0b0e6c1e-5d3a-4f6b-9c1d-2e7a8b9c0d1e"),
                          URIRef("urn:uuid:01942B6E-7C1A-7E42-844A-89E67ECBA2BE")):
                for side in ("child", "parent"):
                    with self.subTest(tree=tree, wrong=wrong, side=side):
                        self.assert_refused(self.parent_claim(tree, **{side: wrong}),
                                            SHAPES[kind])
        for tree in ("use case stereotypes", "outcome stereotypes"):
            with self.subTest(tree=tree):
                # A stereotype keeps its own IRI and has no EKGID.
                self.assert_valid(self.parent_claim(tree, child=EX.OwnStereoType))

    def test_a_claim_about_things_of_the_wrong_class_is_refused(self):
        kinds = {tree: about for tree, (_, _, _, _, about) in TREES.items()}
        for tree, (kind, _, _, _, about) in TREES.items():
            # Things that no ontology describes: a stereotype has an IRI, the others an EKGID.
            stereotype = about in (USE_CASE.UseCaseStereoType, OUTCOME.OutcomeStereoType)
            child, parent = (EX.Child, EX.Parent) if stereotype else (ID.child, ID.parent)
            claim = self.parent_claim(tree, child=child, parent=parent)
            self.assert_valid(claim)
            for other, wrong in kinds.items():
                if other == tree:
                    continue
                for side, thing in (("child", child), ("parent", parent)):
                    with self.subTest(tree=tree, side=side, described_as=other):
                        self.assert_refused(claim + self.described((thing, wrong)), SHAPES[kind])

    def test_a_persona_under_an_outcome_is_refused(self):
        persona, outcome = ID.acmeGroupCfo, ID.clientRetention
        known = self.described((persona, PERSONA.Persona), (outcome, OUTCOME.Outcome))
        for tree, shape in (("outcomes", OUTCOME.ContributionClaimShape),
                            ("personas", PERSONA.SubPersonaClaimShape)):
            with self.subTest(claimed_as=tree):
                data = self.parent_claim(tree, child=persona, parent=outcome)
                (node, found, message), = self.results(data + known)
                self.assertEqual((node, found), (CLAIM_FILE, shape))
                self.assertIn(str(outcome if tree == "personas" else persona), message)
                # The claim file alone does not say what the two things are.
                self.assert_valid(data)

    def test_a_claim_about_things_of_the_right_class_passes(self):
        for tree, (_, _, child, parent, about) in TREES.items():
            with self.subTest(tree=tree):
                known = self.described((child, about), (parent, about))
                self.assert_valid(self.parent_claim(tree) + known)
                one = self.described((child, about))
                self.assert_valid(self.parent_claim(tree) + one)
                special = self.described((child, EX.Special))
                special.add((EX.Special, RDFS.subClassOf, about))
                self.assert_valid(self.parent_claim(tree) + special)
                # The types that OWL gives every individual say nothing.
                plain = self.described((child, OWL.NamedIndividual), (parent, OWL.Thing))
                self.assert_valid(self.parent_claim(tree) + plain)

    def test_a_stereotype_of_the_other_sort_is_refused(self):
        for tree, other in (("use case stereotypes", OBJECTIVE),
                            ("outcome stereotypes", USE_CASE_KIND)):
            kind = TREES[tree][0]
            for side in ("child", "parent"):
                with self.subTest(tree=tree, side=side):
                    # The ontologies describe the built-in stereotypes of both sorts.
                    self.assert_refused(self.parent_claim(tree, **{side: other}), SHAPES[kind])

    # One parent at a time

    def two_places(self, tree="use cases", second_parent=ID.sales, second_claimant=ACME,
                   dates=(None, None)):
        data = self.parent_claim(tree) + self.parent_claim(
            tree, parent=second_parent, claimant=second_claimant, file=OTHER_FILE)
        for file, date in zip((CLAIM_FILE, OTHER_FILE), dates):
            if date is not None:
                data.add((file, CLAIM["from"], Literal(date, datatype=XSD.date)))
        return data

    def test_a_claimant_gives_a_use_case_one_parent_at_a_time(self):
        shape = USE_CASE.PartOfClaimSingleParentShape
        both = {(CLAIM_FILE, shape), (OTHER_FILE, shape)}
        self.assertEqual(self.failures(self.two_places()), both)
        self.assertEqual(self.failures(self.two_places(dates=("2027-01-01", "2027-01-01"))), both)
        message = " ".join(text for _, _, text in self.results(self.two_places()))
        for term in (ID.client360, ID.sales, OTHER_FILE):
            self.assertIn(str(term), message)

    def test_two_claimants_can_give_a_use_case_different_parents(self):
        self.assert_valid(self.two_places(second_claimant=GLOBEX))

    def test_a_claimant_can_state_the_same_parent_twice(self):
        self.assert_valid(self.two_places(second_parent=ID.client360))

    def test_a_planned_change_names_the_next_parent(self):
        self.assert_valid(self.two_places(dates=(None, "2027-01-01")))
        self.assert_valid(self.two_places(dates=("2026-01-01", "2027-01-01")))

    def test_the_other_trees_allow_several_parents(self):
        seconds = {"personas": ID.other, "outcomes": ID.other,
                   "use case stereotypes": USE_CASE.UseCaseStereoTypeApplication,
                   "outcome stereotypes": OUTCOME.OutcomeStereoTypeGoal}
        for tree, second in seconds.items():
            with self.subTest(tree=tree):
                self.assert_valid(self.two_places(tree, second_parent=second))

    # The same thing

    def same(self, *things):
        return self.claim_of(CLAIM.SameAsClaim, [(CLAIM.same, thing) for thing in things])

    def test_a_same_as_claim_names_two_things(self):
        self.assert_valid(self.same(ID.acmeGroupCfo, ID.globexCfo))
        self.assert_valid(self.same(REPORT, EX.RegulatoryReport))
        for things in ((ID.acmeGroupCfo,), (ID.acmeGroupCfo, ID.globexCfo, ID.other), (),
                       (ID.acmeGroupCfo, Literal("CFO")), (ID.acmeGroupCfo, BNode())):
            with self.subTest(things=things):
                self.assert_refused(self.same(*things), CLAIM.SameAsClaimShape)

    def test_a_same_as_claim_is_about_two_things_of_the_same_class(self):
        claim = self.same(ID.acmeGroupCfo, ID.globexCfo)
        for first, second in ((PERSONA.Persona, OUTCOME.Outcome),
                              (PERSONA.Persona, USE_CASE.UseCase),
                              (USE_CASE.UseCaseStereoType, OUTCOME.OutcomeStereoType)):
            with self.subTest(first=first, second=second):
                known = self.described((ID.acmeGroupCfo, first), (ID.globexCfo, second))
                (node, shape, message), = self.results(claim + known)
                self.assertEqual((node, shape), (CLAIM_FILE, CLAIM.SameAsClaimShape))
                self.assertIn(str(ID.acmeGroupCfo), message)
                self.assertIn(str(ID.globexCfo), message)
        for kind in (PERSONA.Persona, USE_CASE.UseCase, OUTCOME.Outcome):
            with self.subTest(kind=kind):
                known = self.described((ID.acmeGroupCfo, kind), (ID.globexCfo, kind))
                self.assert_valid(claim + known)
        self.assert_valid(claim + self.described((ID.acmeGroupCfo, PERSONA.Persona)))
        special = self.described((ID.acmeGroupCfo, PERSONA.Persona), (ID.globexCfo, EX.Officer))
        special.add((EX.Officer, RDFS.subClassOf, PERSONA.Persona))
        self.assert_valid(claim + special)
        plain = self.described((ID.acmeGroupCfo, PERSONA.Persona), (ID.acmeGroupCfo, OWL.Thing),
                               (ID.globexCfo, OUTCOME.Outcome), (ID.globexCfo, OWL.Thing))
        self.assert_refused(claim + plain, CLAIM.SameAsClaimShape)

    # Needs

    def need(self, need=ID.crmNeed, use_case=ID.acmeCrm):
        statements = [(CLAIM.need, need)] if need is not None else []
        if use_case is not None:
            statements.append((CLAIM.filledBy, use_case))
        return self.claim_of(CLAIM.NeedClaim, statements)

    def test_a_need_claim_points_to_one_need_and_one_use_case(self):
        self.assert_valid(self.need())
        for wrong in (self.need(need=None), self.need(use_case=None),
                      self.need(need=EX.crm), self.need(need=Literal("CRM")),
                      self.need(need=URIRef("urn:uuid:0b0e6c1e-5d3a-4f6b-9c1d-2e7a8b9c0d1e"))):
            self.assert_refused(wrong, CLAIM.NeedClaimShape)
        two = self.need()
        two.add((CLAIM_FILE, CLAIM.need, ID.otherNeed))
        self.assert_refused(two, CLAIM.NeedClaimShape)
        both = self.need()
        both.add((CLAIM_FILE, CLAIM.filledBy, ID.globexCrm))
        self.assert_refused(both, CLAIM.NeedClaimShape)

    def test_a_need_is_filled_by_a_use_case(self):
        known = self.described((ID.crmNeed, CLAIM.Need), (ID.acmeCrm, USE_CASE.UseCase))
        self.assert_valid(self.need() + known)
        for wrong in (EX.crm, URIRef("urn:uuid:0b0e6c1e-5d3a-4f6b-9c1d-2e7a8b9c0d1e")):
            with self.subTest(wrong=wrong):
                self.assert_refused(self.need(use_case=wrong), USE_CASE.NeedClaimUseCaseShape)
        persona = self.described((ID.acmeCrm, PERSONA.Persona))
        self.assert_refused(self.need() + persona, USE_CASE.NeedClaimUseCaseShape)
        use_case = self.described((ID.crmNeed, USE_CASE.UseCase))
        self.assert_refused(self.need() + use_case, CLAIM.NeedClaimShape)

    def test_a_need_is_identified_by_an_ekgid(self):
        self.assert_valid(self.described((ID.crmNeed, CLAIM.Need)))
        for wrong in (EX.crm, BNode(), URIRef("urn:uuid:0b0e6c1e-5d3a-4f6b-9c1d-2e7a8b9c0d1e"),
                      URIRef("urn:uuid:01942B6E-7C1A-71D7-8EA4-8E8E97D20158")):
            with self.subTest(wrong=wrong):
                data = self.described((wrong, CLAIM.Need))
                self.assertEqual(self.failures(data), {(wrong, CLAIM.NeedEkgidShape)})
        pattern = str(self.claim.value(CLAIM.NeedEkgidShape, SH.pattern))
        self.assertEqual(pattern, str(self.ontologies["use-case"].value(
            USE_CASE.UseCaseEkgidShape, SH.pattern)))

    # Endorsements

    def endorsement(self, *checksums, endorsed=OTHER_FILE):
        statements = [(CLAIM.sha256, checksum) for checksum in checksums]
        if endorsed is not None:
            statements.append((CLAIM.endorses, endorsed))
        return self.claim_of(CLAIM.Endorsement, statements, claimant=GLOBEX)

    def test_an_endorsement_names_the_claim_and_its_checksum(self):
        self.assert_valid(self.endorsement(Literal(CHECKSUM)))
        for wrong in (
            self.endorsement(),
            self.endorsement(Literal(CHECKSUM), endorsed=None),
            self.endorsement(Literal(CHECKSUM), Literal(CHECKSUM.replace("9", "8"))),
            self.endorsement(Literal(CHECKSUM), endorsed=Literal(str(OTHER_FILE))),
            self.endorsement(Literal(CHECKSUM), endorsed=BNode()),
        ):
            self.assert_refused(wrong, CLAIM.EndorsementShape)
        two = self.endorsement(Literal(CHECKSUM))
        two.add((CLAIM_FILE, CLAIM.endorses, address("acme/use-cases: claims/third.ttl")))
        self.assert_refused(two, CLAIM.EndorsementShape)

    def test_a_bad_checksum_is_refused(self):
        for reason, checksum in {
            "capitals": Literal(CHECKSUM.upper()),
            "too short": Literal(CHECKSUM[:-1]),
            "too long": Literal(CHECKSUM + "0"),
            "not hexadecimal": Literal("g" + CHECKSUM[1:]),
            "SHA-1": Literal("da39a3ee5e6b4b0d3255bfef95601890afd80709"),
            "a prefix": Literal("sha256:" + CHECKSUM),
            "an IRI": URIRef("urn:sha256:" + CHECKSUM),
            "another datatype": Literal(CHECKSUM, datatype=XSD.hexBinary),
            "empty": Literal(""),
        }.items():
            with self.subTest(reason=reason):
                self.assert_refused(self.endorsement(checksum), CLAIM.EndorsementShape)

    def test_an_endorsement_recommends_a_claim_and_not_itself(self):
        self.assert_refused(self.endorsement(Literal(CHECKSUM), endorsed=CLAIM_FILE),
                            CLAIM.EndorsementShape)
        claim = self.parent_claim("use cases", file=OTHER_FILE)
        self.assert_valid(self.endorsement(Literal(CHECKSUM)) + claim)
        use_case = self.described((OTHER_FILE, USE_CASE.UseCase))
        self.assertIn((CLAIM_FILE, CLAIM.EndorsementShape),
                      self.failures(self.endorsement(Literal(CHECKSUM)) + use_case))


if __name__ == "__main__":
    unittest.main()
