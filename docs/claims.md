# Claims

[Documentation index](../README.md#documentation)

Anyone can claim that a use case belongs under a parent, also when that parent
belongs to somebody else. Nobody has to approve the claim. The same works for
personas, outcomes and stereotypes. Three roles stay apart:

| Role | Who | What they do |
| --- | --- | --- |
| Claim | Anyone, also about something that is not theirs | Says that a child belongs under a parent |
| Endorse | Anyone: the owner of the parent, an industry body, a customer | Recommends a claim |
| Choose | The viewer | Picks the claims for their own tree |

So there is no single true tree. There is one open set of claims, and each
viewer has a tree made from it. A claim proves who says something, not that it
is right.

The [Claim Ontology](../ekgf-claim.ttl) has the general terms, with the prefix
`claim:`. The class for each tree is in the ontology of that tree.

## One file for each claim

A claim is a file in the repository of the claimant. Acme publishes a use case
for customer relationship management, CRM, and places it under Client 360, which
somebody else publishes:

```turtle
# github.com/acme/use-cases: claims/crm-part-of-client-360.ttl
@prefix claim: <https://ekgf.org/ontology/claim#> .
@prefix use-case: <https://ekgf.org/ontology/use-case#> .

<> a use-case:PartOfClaim ;
    claim:child <urn:uuid:01942b6e-7c1a-7e42-844a-89e67ecba2be> ;    # CRM, from Acme
    claim:parent <urn:uuid:01942b6e-7c1a-75a9-8a0f-c7985ee834d3> ;   # Client 360, from somebody else
    claim:claimedBy <https://github.com/acme> .
```

- **A file contains one claim and nothing else.** `<>` means "this document",
  so a claim is identified by the address of its file.
- **That address has a commit in it**, such as GitHub's raw address
  `https://raw.githubusercontent.com/acme/use-cases/<commit>/claims/crm-part-of-client-360.ttl`.
  It always gives the same text.
- **A claim has exactly one claimant**, `claim:claimedBy`. It is an IRI that
  identifies the party, such as the address of its organization on GitHub. It
  need not be a registered `artgov:Authority`.
- **The things are named by their identifier.** A use case, persona, outcome or
  need has an [EKGID](ekgid.md). A stereotype keeps its own IRI.
- **Inside one repository nothing changes.** `use-case:partOf` stays in the
  source file. A claim file replaces it only when the parent is in another
  repository, so that each fact is stated once.

## Kinds of claims

| Class | Says | Names |
| --- | --- | --- |
| `claim:Claim` | Anything that a party claims | The claimant, `claim:claimedBy` |
| `claim:ParentClaim`, a kind of `Claim` | A child belongs under a parent | `claim:child` and `claim:parent` |
| `claim:SameAsClaim`, a kind of `Claim` | These two are the same thing | Two values of `claim:same` |
| `claim:NeedClaim`, a kind of `Claim` | This use case fills that need | `claim:need` and `claim:filledBy` |
| `claim:Endorsement`, a kind of `Claim` | We recommend this claim | `claim:endorses` and `claim:sha256` |

`claim:ParentClaim` is general. Each tree has its own kind of it, defined in the
ontology of that tree. That class also names, with `claim:acceptedAs`, the
ordinary property that it stands for:

| Tree | Class of the claim | "Child of" means | Ordinary property | Parents in one tree |
| --- | --- | --- | --- | --- |
| Use cases | `use-case:PartOfClaim` | Is part of | `use-case:partOf` | One |
| Personas | `persona:SubPersonaClaim` | Is a kind of | `persona:isSubPersonaOf` | Several |
| Outcomes | `outcome:ContributionClaim` | Contributes to | `outcome:contributesTo` | Several |
| Use case stereotypes | `use-case:StereoTypeClaim` | Is a kind of | `use-case:subStereoTypeOf` | Several |
| Outcome stereotypes | `outcome:StereoTypeClaim` | Is a kind of | `outcome:subStereoTypeOf` | Several |

A new tree adds a class in its own ontology, and the Claim Ontology stays the
same. The Claim Ontology imports only the Annotation Ontology.

`outcome:contributesTo` and the two `subStereoTypeOf` properties are new. Each
has a shape against cycles and a shape for its value: `OutcomeAcyclicShape` and
`OutcomeValidParentShape` for outcomes, and the shapes in
[kinds of stereotypes](stereotype-kinds.md) for stereotypes.

## Competing use cases

Globex also publishes a CRM use case, and also places it under Client 360:

```turtle
# github.com/globex/use-cases: claims/crm-part-of-client-360.ttl
@prefix claim: <https://ekgf.org/ontology/claim#> .
@prefix use-case: <https://ekgf.org/ontology/use-case#> .

<> a use-case:PartOfClaim ;
    claim:child <urn:uuid:01942b6e-7c1a-7de2-8d1a-bf86ecf1f70d> ;    # CRM, from Globex
    claim:parent <urn:uuid:01942b6e-7c1a-75a9-8a0f-c7985ee834d3> ;   # Client 360
    claim:claimedBy <https://github.com/globex> .
```

Two use cases with the same parent are neighbors. To show that they are
alternatives for each other, each party claims that its use case fills the same
need. A need is a `claim:Need` with an EKGID, so that everyone can name it:

```turtle
# github.com/acme/use-cases: claims/crm-fills-the-need-crm.ttl
@prefix claim: <https://ekgf.org/ontology/claim#> .

<> a claim:NeedClaim ;
    claim:need <urn:uuid:01942b6e-7c1a-71d7-8ea4-8e8e97d20158> ;       # the need CRM
    claim:filledBy <urn:uuid:01942b6e-7c1a-7e42-844a-89e67ecba2be> ;   # CRM, from Acme
    claim:claimedBy <https://github.com/acme> .
```

```turtle
# github.com/globex/use-cases: claims/crm-fills-the-need-crm.ttl
@prefix claim: <https://ekgf.org/ontology/claim#> .

<> a claim:NeedClaim ;
    claim:need <urn:uuid:01942b6e-7c1a-71d7-8ea4-8e8e97d20158> ;       # the need CRM
    claim:filledBy <urn:uuid:01942b6e-7c1a-7de2-8d1a-bf86ecf1f70d> ;   # CRM, from Globex
    claim:claimedBy <https://github.com/globex> .
```

## Personas, outcomes and stereotypes

Acme has a Group CFO, which is a kind of the general persona Executive:

```turtle
# github.com/acme/use-cases: claims/group-cfo-is-an-executive.ttl
@prefix claim: <https://ekgf.org/ontology/claim#> .
@prefix persona: <https://ekgf.org/ontology/persona#> .

<> a persona:SubPersonaClaim ;
    claim:child <urn:uuid:01942b6e-7c1a-789e-8606-3b445199bf9e> ;    # Group CFO, from Acme
    claim:parent <urn:uuid:01942b6e-7c1a-7180-8b98-8a36f655a375> ;   # Executive
    claim:claimedBy <https://github.com/acme> .
```

Its outcome Higher Client Retention contributes to the theme Manage
Profitability of the Outcome Ontology:

```turtle
# github.com/acme/use-cases: claims/client-retention-for-profitability.ttl
@prefix claim: <https://ekgf.org/ontology/claim#> .
@prefix outcome: <https://ekgf.org/ontology/outcome#> .

<> a outcome:ContributionClaim ;
    claim:child <urn:uuid:01942b6e-7c1a-7835-8eef-f1a4565eb92a> ;    # Higher Client Retention
    claim:parent <urn:uuid:01a2cd7b-97f8-726a-8b7c-5170ee9b6267> ;   # Manage Profitability
    claim:claimedBy <https://github.com/acme> .
```

Its use case stereotype Regulatory Report is a kind of Use Case:

```turtle
# github.com/acme/use-cases: claims/regulatory-report-is-a-use-case.ttl
@prefix claim: <https://ekgf.org/ontology/claim#> .
@prefix use-case: <https://ekgf.org/ontology/use-case#> .

<> a use-case:StereoTypeClaim ;
    claim:child <https://acme.example/stereotype/RegulatoryReport> ;
    claim:parent use-case:UseCaseStereoTypeUseCase ;
    claim:claimedBy <https://github.com/acme> .
```

Its outcome stereotype Key Result is a kind of Objective:

```turtle
# github.com/acme/use-cases: claims/key-result-is-an-objective.ttl
@prefix claim: <https://ekgf.org/ontology/claim#> .
@prefix outcome: <https://ekgf.org/ontology/outcome#> .

<> a outcome:StereoTypeClaim ;
    claim:child <https://acme.example/stereotype/KeyResult> ;
    claim:parent outcome:OutcomeStereoTypeObjective ;
    claim:claimedBy <https://github.com/acme> .
```

A stereotype has the rules of the stereotype it is a kind of, and a tool that
does not know it falls back to that one. See
[kinds of stereotypes](stereotype-kinds.md).

## The same thing

Duplicates are the main problem with personas, because every organization has
its own Chief Financial Officer. Globex says that its CFO is the same persona as
the Group CFO of Acme:

```turtle
# github.com/globex/use-cases: claims/cfo-is-the-group-cfo-of-acme.ttl
@prefix claim: <https://ekgf.org/ontology/claim#> .

<> a claim:SameAsClaim ;
    claim:same <urn:uuid:01942b6e-7c1a-7482-8a98-74b945fc4063> ,   # CFO, from Globex
        <urn:uuid:01942b6e-7c1a-789e-8606-3b445199bf9e> ;          # Group CFO, from Acme
    claim:claimedBy <https://github.com/globex> .
```

A same-as claim names two things, and their order has no meaning. A viewer who
accepts it sees one persona.

## Endorsements

Initech, a customer, recommends the claim of Acme about its CRM use case:

```turtle
# github.com/initech/endorsements: claims/acme-crm.ttl
@prefix claim: <https://ekgf.org/ontology/claim#> .

<> a claim:Endorsement ;
    claim:endorses <https://raw.githubusercontent.com/acme/use-cases/b0727ba2935b46904071752f7a1eb69424e9cb03/claims/crm-part-of-client-360.ttl> ;
    claim:sha256 "0c2f4cef1b6ee7391c8c4e990d0e6bec05e2a97fec9152bd39bbd983fd000bc6" ;
    claim:claimedBy <https://github.com/initech> .
```

- **`claim:endorses` is the address of the claim file**, with the commit that
  brought it onto the default branch.
- **`claim:sha256` is the SHA-256 checksum of that file**, as 64 hexadecimal
  digits in lower case. The checksum above is that of the first example on this
  page.
- **An endorsement is a claim**, so it has one claimant: the endorser.
- **An endorsement is about one exact text.** When the claim file changes, it is
  another claim, and the endorsement ends with the old one.

## A planned change

A claim counts from the moment it is on the default branch of the repository of
the claimant. An optional `claim:from` date is for a planned change. Acme moves
its CRM use case to Sales on 1 July 2027:

```turtle
# github.com/acme/use-cases: claims/crm-part-of-sales.ttl
@prefix claim: <https://ekgf.org/ontology/claim#> .
@prefix use-case: <https://ekgf.org/ontology/use-case#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

<> a use-case:PartOfClaim ;
    claim:child <urn:uuid:01942b6e-7c1a-7e42-844a-89e67ecba2be> ;    # CRM, from Acme
    claim:parent <urn:uuid:01942b6e-7c1a-7e04-8eb2-9020eaa961e9> ;   # Sales
    claim:from "2027-07-01"^^xsd:date ;
    claim:claimedBy <https://github.com/acme> .
```

A use case has one parent. One claimant therefore gives a use case one parent
at a time: the new claim ends the claim about Client 360 on that day. Two claims
of the same claimant that give a use case different parents from the same day,
or both without a date, are refused by `PartOfClaimSingleParentShape`.

Claims of different claimants can give a use case different parents. That is
not an error: the viewer chooses. The other four trees allow several parents.

## What the claims are about

A claim file does not describe the child and the parent. Their own repositories
do that. For the examples on this page:

```turtle
# The things that the claims are about
@prefix claim: <https://ekgf.org/ontology/claim#> .
@prefix outcome: <https://ekgf.org/ontology/outcome#> .
@prefix persona: <https://ekgf.org/ontology/persona#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix use-case: <https://ekgf.org/ontology/use-case#> .

<urn:uuid:01942b6e-7c1a-75a9-8a0f-c7985ee834d3> a use-case:UseCase ;
    rdfs:label "Client 360"@en .

<urn:uuid:01942b6e-7c1a-7e04-8eb2-9020eaa961e9> a use-case:UseCase ;
    rdfs:label "Sales"@en .

<urn:uuid:01942b6e-7c1a-7e42-844a-89e67ecba2be> a use-case:UseCase ;
    rdfs:label "CRM"@en ;
    rdfs:comment "Customer relationship management, from Acme."@en .

<urn:uuid:01942b6e-7c1a-7de2-8d1a-bf86ecf1f70d> a use-case:UseCase ;
    rdfs:label "CRM"@en ;
    rdfs:comment "Customer relationship management, from Globex."@en .

<urn:uuid:01942b6e-7c1a-71d7-8ea4-8e8e97d20158> a claim:Need ;
    rdfs:label "CRM"@en ;
    rdfs:comment "Keeping track of every contact with a customer."@en .

<urn:uuid:01942b6e-7c1a-7180-8b98-8a36f655a375> a persona:Persona ;
    rdfs:label "Executive"@en .

<urn:uuid:01942b6e-7c1a-789e-8606-3b445199bf9e> a persona:Persona ;
    rdfs:label "Group CFO"@en .

<urn:uuid:01942b6e-7c1a-7482-8a98-74b945fc4063> a persona:Persona ;
    rdfs:label "CFO"@en .

<urn:uuid:01942b6e-7c1a-7835-8eef-f1a4565eb92a> a outcome:Outcome ;
    rdfs:label "Higher Client Retention"@en .

<https://acme.example/stereotype/RegulatoryReport> a use-case:UseCaseStereoType ;
    rdfs:label "Regulatory Report"@en .

<https://acme.example/stereotype/KeyResult> a outcome:OutcomeStereoType ;
    rdfs:label "Key Result"@en .
```

The shapes therefore check a claim in two steps:

| Rule | Checked on the claim file alone | Checked when the things are described in the validated graph |
| --- | --- | --- |
| The claim has an IRI, one claimant and at most one `claim:from` date | Yes | |
| A parent claim has one child and one parent, and they differ | Yes | |
| The claim states its class, and a parent claim that of its tree | Yes | |
| A use case, persona, outcome or need is named by its EKGID | Yes | |
| A same-as claim names two things | Yes | |
| An endorsement names one claim and one well-formed checksum, and not itself | Yes | |
| Both things are use cases, personas, outcomes or stereotypes of the right sort | | Yes |
| Both things of a same-as claim have a class in common | | Yes |
| The need is a need, and a use case fills it | | Yes |
| The endorsed thing is a claim | | Yes |
| The parent is not already below the child | | Yes |
| One claimant gives a use case one parent at a time | | Yes, when both claims are in the graph |

A thing is "described" when the validated graph gives it a type of its own. The
types of RDF, RDFS and OWL, such as `owl:NamedIndividual`, do not count. A claim
about a thing that is not described passes the rules of the right column: the
shapes never refuse a claim because they cannot see what it is about.

A wrong claim is refused as soon as the things are known. A persona under an
outcome is the example: an `outcome:ContributionClaim` whose child is described
as a `persona:Persona` is refused by `ContributionClaimShape`.

The properties of a claim have no range. Otherwise RDFS inference would conclude
that the persona is an outcome, and hide the error.

## From claims to a tree

When a viewer accepts a claim, their own tree contains just the ordinary
property. This query makes those statements. Run it on the accepted claims
together with the ontologies:

```sparql
PREFIX claim: <https://ekgf.org/ontology/claim#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

CONSTRUCT { ?child ?property ?parent }
WHERE {
    ?accepted rdf:type/rdfs:subClassOf* ?class ;
        claim:child ?child ;
        claim:parent ?parent .
    ?class claim:acceptedAs ?property .
}
```

For the claims above, except the planned move to Sales, it gives six
statements, such as `use-case:partOf` from the CRM use case of Acme to Client
360.

The tree of the viewer is then ordinary data, and the ordinary shapes check it.
`UseCaseSingleParentShape` refuses a viewer who accepts two parents for one use
case, and the acyclic shapes refuse a cycle that only arises from accepting
several claims together.

## Validation

Validate a claim with the ontologies in the data graph too. The shapes need the
classes of the trees, and the built-in stereotypes and themes:

```sh
cat ekgf-claim.ttl ekgf-use-case.ttl ekgf-persona.ttl ekgf-outcome.ttl \
    ekgf-annotation.ttl > claim-ontologies.ttl
pyshacl -s claim-ontologies.ttl -e claim-ontologies.ttl -f human \
    claims/crm-part-of-client-360.ttl
```

| Shape | Ontology | Refuses |
| --- | --- | --- |
| `ClaimShape` | Claim | A claim without an IRI, without a claimant or with two, or with a `from` that is not one date |
| `ParentClaimShape` | Claim | A parent claim without one child and one parent, without the class of its tree, or that places something below itself |
| `SameAsClaimShape` | Claim | A same-as claim without two things, or about things of different classes |
| `NeedClaimShape` | Claim | A need claim without one need named by its EKGID and one use case, or whose need is something else |
| `EndorsementShape` | Claim | An endorsement without one claim and one checksum, with a bad checksum, of itself, or of something that is not a claim |
| `NeedEkgidShape` | Claim | A need without an EKGID |
| `PartOfClaimShape` | Use Case | A part-of claim without EKGIDs, about things that are not use cases, or with a parent that is part of the child |
| `PartOfClaimSingleParentShape` | Use Case | Two claims of one claimant that give a use case different parents at the same time |
| `StereoTypeClaimShape` | Use Case | A claim about things that are not use case stereotypes, or with a parent that is a kind of the child |
| `NeedClaimUseCaseShape` | Use Case | A need claim whose use case has no EKGID or is something else |
| `SubPersonaClaimShape` | Persona | A sub-persona claim without EKGIDs, about things that are not personas, or with a parent that is a kind of the child |
| `ContributionClaimShape` | Outcome | A contribution claim without EKGIDs, about things that are not outcomes, or with a parent that contributes to the child |
| `StereoTypeClaimShape` | Outcome | A claim about things that are not outcome stereotypes, or with a parent that is a kind of the child |

A claim is checked by `ClaimShape` as soon as it uses a property of a claim,
also when its class is not loaded.

## What the shapes cannot see

Validation of a graph cannot see everything that makes a claim count. A registry
checks the rest:

- that the file contains one claim and nothing else;
- that the commit is on the default branch of the repository;
- that the claimant owns that repository;
- that the checksum of an endorsement is that of the file it names;
- that an endorsed claim still counts.

`tests/test_claims.py` runs the examples and the query on this page, and refuses
a wrong claim of every class.
