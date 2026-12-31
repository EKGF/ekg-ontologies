# Attaching your own things to use cases

[Documentation index](../README.md#documentation)

The use case is the center of the Use Case Tree Method. The
[Use Case Ontology](../ekgf-use-case.ttl) describes the use case, its stereotype
and its place in the tree, and nothing else. It imports only the Annotation
Ontology and the [Claim Ontology](../ekgf-claim.ttl), which has the general
terms for [claims](claims.md) and knows nothing about use cases.

Everything around a use case is a satellite with its own ontology. A satellite
imports the Use Case Ontology and defines its own links to it. The Use Case
Ontology never imports a satellite or mentions its terms.

| Satellite | Link to the use case |
| --- | --- |
| [Story](../ekgf-story.ttl) | `story:partOfUseCase` |
| [Outcome](../ekgf-outcome.ttl) | `outcome:useCase`, on the outcome relationship |
| [Persona](../ekgf-persona.ttl) | `persona:useCase`, on the [involvement](persona-involvement.md), or the short form `persona:involvedInUseCase` |
| [Data element](../ekgf-data-element.ttl) | `data-element:usedInUseCase` |
| [Artifact governance](../ekgf-artifact-governance.ttl) | `artgov:partOfUseCase`, on an [ontology, dataset or other artifact](policies.md) |

## Share a use case, not a story

A story is part of exactly one use case. When a second use case needs the same
story, do not clone it and do not give it two use cases. Create a new use case
around the story and link that to both with `use-case:usedIn`. You then have a
reusable component with clear ownership and its own outcomes. The description of
`story:partOfUseCase` in the [Story Ontology](../ekgf-story.ttl) gives the full
reasons and an example.

## Add your own

Attach a project, business process or product in the same way. Import the Use
Case Ontology, define your class, and define a link that is a subproperty of
`use-case:attachedTo`. No EKGF ontology changes, and Outcome, Persona, Story and
Data element are not needed.

```turtle
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix use-case: <https://ekgf.org/ontology/use-case#> .
@prefix project: <https://example.test/ontology/project#> .

<https://example.test/ontology/project#> a owl:Ontology ;
    owl:imports <https://ekgf.org/ontology/use-case#> ;
    rdfs:label "Project Ontology"@en .

project:Project a owl:Class ;
    rdfs:label "Project"@en ;
    rdfs:comment "A planned piece of work with a start and an end."@en .

project:supportsUseCase a owl:ObjectProperty ;
    rdfs:subPropertyOf use-case:attachedTo ;
    rdfs:domain project:Project ;
    rdfs:range use-case:UseCase ;
    rdfs:label "supports use case"@en ;
    rdfs:comment "A use case that the project helps to deliver."@en .
```

Use the link in your data:

```turtle
@prefix project: <https://example.test/ontology/project#> .
@prefix use-case: <https://ekgf.org/ontology/use-case#> .
@prefix ex: <https://example.test/> .

<urn:uuid:01942b6e-7c1a-725d-8917-0a2f1ddf1215> a use-case:UseCase .  # Case review

ex:portalRenewal a project:Project ;
    project:supportsUseCase <urn:uuid:01942b6e-7c1a-725d-8917-0a2f1ddf1215> .  # Case review
```

## Find everything attached to a use case

`attachedTo` finds a satellite because the satellite's link is declared a
subproperty of it. From the data above, a reasoner that supports RDFS derives
that `ex:portalRenewal` is attached (`use-case:attachedTo`) to the use case Case
review, and a query for `attachedTo` alone is enough.

Without a reasoner, let the query follow the declarations. The data and the
ontologies of the satellites must both be in the queried graph:

```sparql
PREFIX ex: <https://example.test/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX use-case: <https://ekgf.org/ontology/use-case#>

SELECT DISTINCT ?satellite ?link WHERE {
    ?link rdfs:subPropertyOf* use-case:attachedTo .
    ?satellite ?link <urn:uuid:01942b6e-7c1a-725d-8917-0a2f1ddf1215> .  # Case review
    FILTER NOT EXISTS { ?satellite a use-case:UseCase }
}
```

The filter leaves out other use cases: child use cases are attached with `partOf`
and shared components with `usedIn`. Remove it to find those too.

The limits are:

- A link that is not declared a subproperty of `attachedTo`, directly or
  through another property, is not found.
- An outcome contribution is found as its `outcome:OutcomeRelationship`. Follow
  `outcome:targetOutcome` to reach the outcome itself, which can be shared by
  several use cases.
- `data-element:ownsDataElementSet` points from the use case to the data element
  set, so data element sets are not found.
- `artgov:applicationProfile` points from the use case to the
  [application profile](application-profiles.md), so profiles are not found.

`attachedTo` says only that there is a link, not that the use case owns the
satellite. State the specific link in your data, and use `attachedTo` to ask what
is attached. See [naming predicates](naming.md) for how `attachedTo`, `partOf`
and `usedIn` differ.

`tests/test_use_case_satellites.py` runs the examples on this page.
