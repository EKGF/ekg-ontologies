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
<urn:uuid:01942b6e-7c1a-768b-8a9b-33ad38d5d458> a use-case:UseCase .  # Banking
<urn:uuid:01942b6e-7c1a-733e-8c8d-9d589c9ec5ec> a use-case:UseCase ;  # Lending
    use-case:partOf <urn:uuid:01942b6e-7c1a-768b-8a9b-33ad38d5d458> .  # Banking
<urn:uuid:01942b6e-7c1a-740d-8508-b33bd0a9425b> a use-case:UseCase ;  # Loan approval
    use-case:partOf <urn:uuid:01942b6e-7c1a-733e-8c8d-9d589c9ec5ec> .  # Lending
<urn:uuid:01942b6e-7c1a-7003-85e3-bed3a10ebe81> a use-case:UseCase ;  # Trading
    use-case:partOf <urn:uuid:01942b6e-7c1a-768b-8a9b-33ad38d5d458> .  # Banking

# Each persona is defined where it belongs.
<urn:uuid:01942b6e-7c1a-72fd-8c01-77057d3a5c6c> a persona:Persona ;  # Employee
    persona:partOfUseCase <urn:uuid:01942b6e-7c1a-768b-8a9b-33ad38d5d458> .  # Banking
<urn:uuid:01942b6e-7c1a-7bbc-85e6-61e106c6dcd8> a persona:Persona ;  # System
    persona:partOfUseCase <urn:uuid:01942b6e-7c1a-768b-8a9b-33ad38d5d458> .  # Banking
<urn:uuid:01942b6e-7c1a-72d7-8099-9ae1805e4bce> a persona:Persona ;  # Reviewer
    persona:partOfUseCase <urn:uuid:01942b6e-7c1a-733e-8c8d-9d589c9ec5ec> ;  # Lending
    persona:isSubPersonaOf <urn:uuid:01942b6e-7c1a-72fd-8c01-77057d3a5c6c> .  # Employee
<urn:uuid:01942b6e-7c1a-7be8-8900-6079ed18bc45> a persona:Persona ;  # Senior reviewer
    persona:partOfUseCase <urn:uuid:01942b6e-7c1a-740d-8508-b33bd0a9425b> ;  # Loan approval
    persona:isSubPersonaOf <urn:uuid:01942b6e-7c1a-72d7-8099-9ae1805e4bce> .  # Reviewer
<urn:uuid:01942b6e-7c1a-743c-8cd9-d476c457cc8b> a persona:Persona ;  # Scoring model
    persona:partOfUseCase <urn:uuid:01942b6e-7c1a-740d-8508-b33bd0a9425b> ;  # Loan approval
    persona:isSubPersonaOf <urn:uuid:01942b6e-7c1a-7bbc-85e6-61e106c6dcd8> .  # System
<urn:uuid:01942b6e-7c1a-7c40-8e36-253c9be87e01> a persona:Persona ;  # Trader
    persona:partOfUseCase <urn:uuid:01942b6e-7c1a-7003-85e3-bed3a10ebe81> ;  # Trading
    persona:isSubPersonaOf <urn:uuid:01942b6e-7c1a-72fd-8c01-77057d3a5c6c> .  # Employee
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
