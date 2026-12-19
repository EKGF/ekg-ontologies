# Attaching your own things to use cases

[Documentation index](../README.md#documentation)

The use case is the center of the Use Case Tree Method. The
[Use Case Ontology](../ekgf-use-case.ttl) describes the use case, its stereotype
and its place in the tree, and nothing else. It imports only the Annotation
Ontology.

Everything around a use case is a satellite with its own ontology. A satellite
imports the Use Case Ontology and defines its own links to it. The Use Case
Ontology never imports a satellite or mentions its terms.

| Satellite | Link to the use case | Link from the use case |
| --- | --- | --- |
| [Story](../ekgf-story.ttl) | `use-case:usedIn` | |
| [Outcome](../ekgf-outcome.ttl) | `outcome:useCase`, on the outcome relationship | `outcome:outcomeLink` |
| [Persona](../ekgf-persona.ttl) | `persona:isInvolvedInUseCase` | `persona:involvesPersona` |
| [Concept](../ekgf-concept.ttl) | `concept:isUsedInUseCase` | `concept:usesConcept` |

## Add your own

Attach a project, business process or product in the same way. Import the Use
Case Ontology, define your class, and define a link that is a subproperty of
`use-case:usedIn`. No EKGF ontology changes, and Outcome, Persona, Story and
Concept are not needed.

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
    rdfs:subPropertyOf use-case:usedIn ;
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

ex:caseReview a use-case:UseCase .

ex:portalRenewal a project:Project ;
    project:supportsUseCase ex:caseReview .
```

## Find everything attached to a use case

`usedIn` finds a satellite because the satellite's link is declared a
subproperty of it. From the data above, a reasoner that supports RDFS derives
`ex:portalRenewal use-case:usedIn ex:caseReview`, and a query for `usedIn` alone
is enough.

Without a reasoner, let the query follow the declarations. The data and the
ontologies of the satellites must both be in the queried graph:

```sparql
PREFIX ex: <https://example.test/>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX use-case: <https://ekgf.org/ontology/use-case#>

SELECT DISTINCT ?satellite ?link WHERE {
    ?link rdfs:subPropertyOf* use-case:usedIn .
    {
        ?satellite ?link ex:caseReview .
    } UNION {
        ?link owl:inverseOf|^owl:inverseOf ?inverse .
        ex:caseReview ?inverse ?satellite .
    }
}
```

The second part finds satellites linked from the use case, such as
`ex:caseReview persona:involvesPersona ex:reviewer`. With a reasoner, deriving
`usedIn` from such a link also needs support for `owl:inverseOf`.

The limits are:

- A link that is not declared a subproperty of `usedIn`, directly or through
  another property, is not found.
- An outcome contribution is found as its `outcome:OutcomeRelationship`. Follow
  `outcome:targetOutcome` to reach the outcome itself, which can be shared by
  several use cases.
- `concept:ownsConceptSet` expresses ownership and has no inverse, so concept
  sets are not found.

`usedIn` says that something is attached to a use case. It does not say that the
use case owns it. Use your own link where the meaning matters, and `usedIn` to
ask what is attached.

`tests/test_use_case_satellites.py` runs the examples on this page.
