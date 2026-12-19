# Personas in use cases

[Documentation index](../README.md#documentation)

A persona can be related to a use case in three ways:

| Relationship | Stated as | Use it when |
| --- | --- | --- |
| [Through a story](persona-stories.md) | `story:playedBy` and `story:partOfUseCase` | the persona plays a story of the use case; this is the usual way |
| Direct link | `persona:involvedInUseCase` or its inverse `persona:involvesPersona` | the persona is involved but plays no story |
| Identified involvement | `persona:UseCaseInvolvement` | something must be said about this persona in this use case |

## Identify the involvement

A `persona:UseCaseInvolvement` is a resource with its own IRI. It connects one
persona to one use case:

```turtle
@prefix persona: <https://ekgf.org/ontology/persona#> .
@prefix use-case: <https://ekgf.org/ontology/use-case#> .
@prefix ex: <https://example.test/> .

ex:reviewer a persona:Persona .
ex:caseReview a use-case:UseCase .

ex:reviewerInCaseReview a persona:UseCaseInvolvement ;
    persona:involvedPersona ex:reviewer ;
    persona:useCase ex:caseReview .
```

`persona:hasInvolvement` is the inverse of `persona:useCase`; state either one.
A reasoner that supports OWL property chains also derives the direct link
`ex:caseReview persona:involvesPersona ex:reviewer`.

The involvement must have an IRI, not a blank node, because other datasets refer
to it. A persona can have several involvements in the same use case.

## Attach deployment details

A security role depends on where and how a use case is deployed. It belongs in
neither the Use Case Ontology nor the Persona Ontology, and not in the data
above. Keep it in a dataset of its own, with your own property, and refer to the
IRI of the involvement:

```turtle
@prefix deployment: <https://example.test/ontology/deployment#> .
@prefix ex: <https://example.test/> .

ex:reviewerInCaseReview deployment:securityRole ex:caseReviewApproverRole .
```

The same persona can then have a different role in another use case. Two
environments can each have their own dataset about the same involvement.

## Find what has no involvement yet

This query lists every persona and use case that are related, directly or through
a story, but have no identified involvement. Those are the pairs that have no
place to attach a role:

```sparql
PREFIX persona: <https://ekgf.org/ontology/persona#>
PREFIX story: <https://ekgf.org/ontology/story#>

SELECT DISTINCT ?persona ?useCase WHERE {
    {
        ?persona persona:involvedInUseCase|^persona:involvesPersona ?useCase .
    } UNION {
        ?story story:playedBy|^story:plays ?persona ;
            story:partOfUseCase ?useCase .
    }
    FILTER NOT EXISTS {
        ?involvement persona:involvedPersona ?persona ;
            persona:useCase|^persona:hasInvolvement ?useCase .
    }
}
```

No ontology rule requires an involvement for each pair: whether you need one
depends on your deployment.

## Validation

| Shape | Rule |
| --- | --- |
| `UseCaseInvolvementIriShape` | An involvement must have an IRI. |
| `UseCaseInvolvementSinglePersonaShape` | It must have a single persona. |
| `UseCaseInvolvementSingleUseCaseShape` | It must have a single use case, counted in both directions. |

`tests/test_persona_involvement.py` runs the examples on this page.
