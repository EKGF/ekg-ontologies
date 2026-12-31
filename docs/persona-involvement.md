# Personas in use cases

[Documentation index](../README.md#documentation)

A `persona:UseCaseInvolvement` says that a persona is involved in a use case. It is
the main link between the two. There are two reasons for one:

- **The persona plays stories there.** This is the normal reason. See
  [Personas play stories](persona-stories.md).
- **The persona has a role in the background.** Some stakeholders play no story and
  do not use the system, such as someone who is asked for an approval in a
  workflow, or an accountable director. Record and document them too.

Ownership is a different matter. `persona:partOfUseCase` only says which use case
[owns the persona](persona-ownership.md). A persona can be involved in use cases that
do not own it, and need not be involved in the one that does.

## Example

Reviewer plays a story of Loan Approval, and has an involvement in it:

```turtle
@prefix persona: <https://ekgf.org/ontology/persona#> .
@prefix story: <https://ekgf.org/ontology/story#> .
@prefix use-case: <https://ekgf.org/ontology/use-case#> .
@prefix ex: <https://example.test/> .

<urn:uuid:01942b6e-7c1a-768b-8a9b-33ad38d5d458> a use-case:UseCase .  # Banking
<urn:uuid:01942b6e-7c1a-733e-8c8d-9d589c9ec5ec> a use-case:UseCase ;  # Lending
    use-case:partOf <urn:uuid:01942b6e-7c1a-768b-8a9b-33ad38d5d458> .  # Banking
<urn:uuid:01942b6e-7c1a-740d-8508-b33bd0a9425b> a use-case:UseCase ;  # Loan approval
    use-case:partOf <urn:uuid:01942b6e-7c1a-733e-8c8d-9d589c9ec5ec> .  # Lending

<urn:uuid:01942b6e-7c1a-72d7-8099-9ae1805e4bce> a persona:Persona ;  # Reviewer
    persona:partOfUseCase <urn:uuid:01942b6e-7c1a-733e-8c8d-9d589c9ec5ec> .  # Lending

<urn:uuid:01942b6e-7c1a-75f6-8ccd-be30d19b16d8> a story:Story ;  # Review application
    story:partOfUseCase <urn:uuid:01942b6e-7c1a-740d-8508-b33bd0a9425b> ;  # Loan approval
    story:playedBy <urn:uuid:01942b6e-7c1a-72d7-8099-9ae1805e4bce> .  # Reviewer

ex:reviewerInLoanApproval a persona:UseCaseInvolvement ;
    persona:involvedPersona <urn:uuid:01942b6e-7c1a-72d7-8099-9ae1805e4bce> ;  # Reviewer
    persona:useCase <urn:uuid:01942b6e-7c1a-740d-8508-b33bd0a9425b> .  # Loan approval
```

The involvement must have an IRI, not a blank node, because other datasets refer
to it. A persona can have several involvements in the same use case.

## Stakeholders in the background

Credit Director plays no story of Loan Approval. The workflow asks for an approval
when a loan is above the limit. Say so in an `rdfs:comment` on the involvement,
because no story explains it:

```turtle
@prefix persona: <https://ekgf.org/ontology/persona#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix ex: <https://example.test/> .

<urn:uuid:01942b6e-7c1a-7710-8aac-6a56ea011afb> a persona:Persona ;  # Credit director
    persona:partOfUseCase <urn:uuid:01942b6e-7c1a-733e-8c8d-9d589c9ec5ec> .  # Lending

ex:creditDirectorInLoanApproval a persona:UseCaseInvolvement ;
    persona:involvedPersona <urn:uuid:01942b6e-7c1a-7710-8aac-6a56ea011afb> ;  # Credit director
    persona:useCase <urn:uuid:01942b6e-7c1a-740d-8508-b33bd0a9425b> ;  # Loan approval
    rdfs:comment "Approves loans above the limit when the workflow asks for it."@en .
```

The comment is about this persona in this use case. What the persona is in general
belongs on the persona itself.

## Attach deployment details

A security role depends on where and how a use case is deployed. It belongs in
neither the Use Case Ontology nor the Persona Ontology, and not in the data
above. Keep it in a dataset of its own, with your own property, and refer to the
IRI of the involvement:

```turtle
@prefix deployment: <https://example.test/ontology/deployment#> .
@prefix ex: <https://example.test/> .

ex:reviewerInLoanApproval deployment:securityRole ex:loanReviewerRole .
```

The same persona can then have a different role in another use case. Each
environment can have its own dataset about the same involvement.

## What a reasoner derives

`persona:involvedInUseCase` is the short form: a direct link from the persona to the
use case, with no place for details. A reasoner that supports OWL property chains
derives it from:

- an involvement (Persona Ontology)
- a story that the persona plays (Story Ontology)

It is derived only for the persona that the story names. A more specific persona
**can** play that story too, but that does not mean that it does, so nothing is
derived for it. If it really takes part, record an involvement for it.

A reasoner does not create involvements. OWL has no way to give a new resource an
IRI.

## Create the missing involvements

This query creates an involvement for every persona and use case that are related by
a story or by the short form and do not have one yet:

```sparql
PREFIX persona: <https://ekgf.org/ontology/persona#>
PREFIX story: <https://ekgf.org/ontology/story#>

CONSTRUCT {
    ?involvement a persona:UseCaseInvolvement ;
        persona:involvedPersona ?persona ;
        persona:useCase ?useCase .
} WHERE {
    {
        ?persona persona:involvedInUseCase ?useCase .
    } UNION {
        ?story story:playedBy ?persona ;
            story:partOfUseCase ?useCase .
    }
    FILTER (isIRI(?persona) && isIRI(?useCase))
    FILTER NOT EXISTS {
        ?existing persona:involvedPersona ?persona ;
            persona:useCase ?useCase .
    }
    BIND (IRI(CONCAT("https://example.test/involvement/",
        SHA256(CONCAT(STR(?persona), " ", STR(?useCase))))) AS ?involvement)
}
```

Replace `https://example.test/involvement/` with a namespace of your own. The rest of
the IRI follows from the persona and the use case, so the same pair always gets the
same IRI. Add the result to your data. Running the query again then adds nothing. To
write directly into a store, replace `CONSTRUCT` with `INSERT`.

Keep the involvements that you have created, because roles refer to their IRIs.

## Exceptions are accepted and reported

The data will have gaps and inconsistencies, especially in the first stages of the
life cycle of a story or use case. The data is accepted. A data quality check reports
the exceptions, and each organization decides when they must be resolved, for example
before a use case moves to a later stage of its life cycle.

The SHACL shapes in the [Persona Ontology](../ekgf-persona.ttl) and the
[Story Ontology](../ekgf-story.ttl) find them:

| Shape | Severity | What it finds |
| --- | --- | --- |
| `MissingUseCaseInvolvementShape` | Warning | A persona plays a story of the use case, or has the short form, but there is no involvement. |
| `StoryAvailablePersonaShape` | Warning | A story is played by a persona that belongs to a use case that is not at or above the use case of the story. |
| `UseCaseInvolvementMissingPersonaShape` | Warning | An involvement does not say which persona it is about. |
| `UseCaseInvolvementMissingUseCaseShape` | Warning | An involvement does not say which use case it is about. |
| `UnexplainedUseCaseInvolvementShape` | Info | An involvement has neither a story nor an `rdfs:comment`. It is legitimate, and only an explanation is asked for. |
| `UseCaseInvolvementIriShape` | Violation | An involvement is a blank node. |
| `UseCaseInvolvementSinglePersonaShape` | Violation | An involvement has several personas, or something that is not a persona. |
| `UseCaseInvolvementSingleUseCaseShape` | Violation | An involvement has several use cases, or something that is not a use case. |

An involvement with a story or a comment and no other problem is not reported. The
Violations are mistakes at any stage, because it is then unclear what the involvement
is about.

The result is an ordinary SHACL validation report, so it can be kept and queried as
described in [data quality issues](data-quality.md). `sh:sourceShape` names the shape
from the table. In SHACL, `sh:conforms` is `false` for any result, also for an Info.
Use `sh:resultSeverity` to decide what must be resolved, not `sh:conforms`.

`tests/test_persona_involvement.py` runs the examples and the query on this page.
