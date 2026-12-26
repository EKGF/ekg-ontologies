# Own and inherit personas

[Documentation index](../README.md#documentation)

A use case can own personas. Its descendants in the use case tree inherit them:
every persona of a use case is also available in the use cases that are part of
it. The personas that a use case owns and those it inherits form one hierarchy,
which is put together when it is needed and is not stored.

| Predicate | Meaning |
| --- | --- |
| `persona:partOfUseCase` | The use case that owns the persona. At most one. |
| `persona:isSubPersonaOf` | A more general persona, which can belong to a use case higher up. |
| `story:playedBy` | The persona takes part in the use case of this story. Any number of stories. |
| `persona:UseCaseInvolvement` | The persona is involved in a use case. Any number of use cases. |

The owner is the place where a persona is defined, and the persona is deleted with
it. Where a persona is involved is a separate matter, recorded with an
[involvement](persona-involvement.md) and normally explained by the
[stories it plays](persona-stories.md). A container for the personas of a
use case is not needed, because the owner already groups them.

## Example

```turtle
@prefix persona: <https://ekgf.org/ontology/persona#> .
@prefix use-case: <https://ekgf.org/ontology/use-case#> .
@prefix ex: <https://example.test/> .

# The tree.
ex:banking a use-case:UseCase .
ex:lending a use-case:UseCase ;
    use-case:partOf ex:banking .
ex:loanApproval a use-case:UseCase ;
    use-case:partOf ex:lending .
ex:trading a use-case:UseCase ;
    use-case:partOf ex:banking .

# Each persona is defined where it belongs.
ex:employee a persona:Persona ;
    persona:partOfUseCase ex:banking .
ex:system a persona:Persona ;
    persona:partOfUseCase ex:banking .
ex:reviewer a persona:Persona ;
    persona:partOfUseCase ex:lending ;
    persona:isSubPersonaOf ex:employee .
ex:seniorReviewer a persona:Persona ;
    persona:partOfUseCase ex:loanApproval ;
    persona:isSubPersonaOf ex:reviewer .
ex:scoringModel a persona:Persona ;
    persona:partOfUseCase ex:loanApproval ;
    persona:isSubPersonaOf ex:system .
ex:trader a persona:Persona ;
    persona:partOfUseCase ex:trading ;
    persona:isSubPersonaOf ex:employee .
```

Loan Approval sees this hierarchy, in which its own personas are plugged into
different parts of the tree it inherits:

| Persona | Defined in |
| --- | --- |
| Employee | Banking |
| Employee / Reviewer | Lending |
| Employee / Reviewer / **Senior Reviewer** | Loan Approval |
| System | Banking |
| System / **Scoring Model** | Loan Approval |

Plugging in a persona changes nothing for the use cases above or beside it:
Lending does not see Senior Reviewer. Loan Approval does not see Trader, which
belongs to another branch, so it cannot plug a persona in there either.

## Find the personas of a use case

Bind `?useCase` to the use case:

```sparql
PREFIX persona: <https://ekgf.org/ontology/persona#>
PREFIX use-case: <https://ekgf.org/ontology/use-case#>

SELECT DISTINCT ?persona ?owner WHERE {
    ?useCase use-case:partOf* ?owner .
    ?persona persona:partOfUseCase ?owner .
}
```

## Merge them into one hierarchy

This adds the more general persona, when that one is available too:

```sparql
PREFIX persona: <https://ekgf.org/ontology/persona#>
PREFIX use-case: <https://ekgf.org/ontology/use-case#>

SELECT DISTINCT ?persona ?broader WHERE {
    ?useCase use-case:partOf* ?owner .
    ?persona persona:partOfUseCase ?owner .
    OPTIONAL {
        ?persona persona:isSubPersonaOf ?broader .
        ?broader persona:partOfUseCase ?broaderOwner .
        ?useCase use-case:partOf* ?broaderOwner .
    }
}
```

## Reusable personas bubble up

A persona is available in the use case that owns it and in everything below, but
not in its siblings. To make it available to sibling use cases and their
descendants, make it part of the parent use case instead.

Do not copy the persona, and do not give it two owners. Highly reusable, generic
personas bubble up the tree this way, and specific ones stay close to where they
are used.

## Validation

| Shape | Rule |
| --- | --- |
| `PersonaSingleUseCaseShape` | A persona must be part of a single use case, if any. |
| `PersonaAvailableBroaderShape` | A persona can only be a sub-persona of personas that its use case owns or inherits. Personas without an owner are not checked. |
| `PersonaValidUseCaseShape` | The owner must be a `UseCase` with an IRI. |

`tests/test_persona_ownership.py` runs the example and the queries on this page.
