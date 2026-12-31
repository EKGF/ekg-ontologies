# Packaging of use cases

[Documentation index](../README.md#documentation)

A package holds one use case and some of its parts. Being a part is not enough to
be inside the package of the parent: otherwise the package of a root would hold
the whole tree. The Use Case Ontology therefore says for each use case how it is
packaged.

## Three ways

| Value of `use-case:Packaging` | Label | Meant for |
| --- | --- | --- |
| `PackagingWithParentOnly` | With its parent only | A part that is tightly coupled to its parent and siblings. It has no package of its own. |
| `PackagingWithParentAndAlone` | With its parent and alone | A part that its parent cannot do without, but that others can reuse. It is in the package of its parent and has its own. |
| `PackagingAlone` | Alone | A part that stands on its own, and that its parent can do without. It has its own package only. |

The first two are *included parts*, the third is a *separate part*. A package
holds one use case and everything that can be reached from it through included
parts only. It stops at the first separate part.

## What decides the packaging

| Property | On | Meaning |
| --- | --- | --- |
| `use-case:canIncludeParts` | the stereotype of the parent | Whether a use case with this stereotype can include parts at all. |
| `use-case:packaging` | the use case | How this use case is packaged, next to its `partOf`. |
| `use-case:defaultPackaging` | the stereotype of the use case | How a use case with this stereotype is packaged when it does not say so itself. |

They apply in this order:

1. A root has no parent, so it is packaged alone.
2. A use case whose parent has a stereotype with `canIncludeParts false` is
   packaged alone.
3. Otherwise the `packaging` of the use case decides.
4. Without one, the `defaultPackaging` of its stereotype decides.

Only the direct parent counts. A use case under a use case under a capability can
be included in its parent.

A stereotype that states no `canIncludeParts` or `defaultPackaging` has the value
of the stereotypes it is a [kind of](stereotype-kinds.md). A Regulatory Report
that is a kind of Use Case is packaged like a use case.

A stereotype without `canIncludeParts`, also from the stereotypes above it,
states no rule, so its use cases can include parts. A stereotype without
`defaultPackaging` has no default. The ontology then does not say how a use case
without its own `packaging` is packaged; neither does it for a use case without
a stereotype.

## Built-in stereotypes

| Stereotype | `canIncludeParts` | `defaultPackaging` |
| --- | --- | --- |
| Enterprise | `false` | `PackagingAlone` |
| Business Capability Area | `false` | `PackagingAlone` |
| Business Capability | `false` | `PackagingAlone` |
| Data Landscape | `false` | `PackagingAlone` |
| Data Domain | `false` | `PackagingAlone` |
| Data Subdomain | `false` | `PackagingAlone` |
| Use Case | `true` | `PackagingWithParentOnly` |
| Data Transformation | `false` | `PackagingAlone` |
| Application | `true` | `PackagingAlone` |

Enterprises, capabilities and data domains are structural levels. They include
no parts, which keeps the package of a root small. Most use cases under another
use case or an application are tightly coupled to it, so Use Case defaults to
`PackagingWithParentOnly`.

Each property has a single value. Do not give a built-in stereotype a second
value in your own dataset; define your own stereotype for other rules.

## Example

Loan Approval is a use case under the capability Lending. Three of its parts show
the three ways:

```turtle
@prefix use-case: <https://ekgf.org/ontology/use-case#> .

# Lending
<urn:uuid:01942b6e-7c1a-733e-8c8d-9d589c9ec5ec> a use-case:UseCase ;
    use-case:hasStereoType use-case:UseCaseStereoTypeBusinessCapability .

# Loan Approval
<urn:uuid:01942b6e-7c1a-740d-8508-b33bd0a9425b> a use-case:UseCase ;
    use-case:hasStereoType use-case:UseCaseStereoTypeUseCase ;
    use-case:partOf <urn:uuid:01942b6e-7c1a-733e-8c8d-9d589c9ec5ec> .   # Lending

# Credit Check
<urn:uuid:01942b6e-7c1a-70af-8f7c-fe52bdb7f370> a use-case:UseCase ;
    use-case:hasStereoType use-case:UseCaseStereoTypeUseCase ;
    use-case:partOf <urn:uuid:01942b6e-7c1a-740d-8508-b33bd0a9425b> ;   # Loan Approval
    use-case:packaging use-case:PackagingWithParentOnly .

# Affordability Rules
<urn:uuid:01942b6e-7c1a-7ed1-8eca-ea9b3629718d> a use-case:UseCase ;
    use-case:hasStereoType use-case:UseCaseStereoTypeUseCase ;
    use-case:partOf <urn:uuid:01942b6e-7c1a-740d-8508-b33bd0a9425b> ;   # Loan Approval
    use-case:packaging use-case:PackagingWithParentAndAlone .

# Fraud Screening
<urn:uuid:01942b6e-7c1a-718c-851c-12973501fcca> a use-case:UseCase ;
    use-case:hasStereoType use-case:UseCaseStereoTypeUseCase ;
    use-case:partOf <urn:uuid:01942b6e-7c1a-740d-8508-b33bd0a9425b> ;   # Loan Approval
    use-case:packaging use-case:PackagingAlone .

# Device Check
<urn:uuid:01942b6e-7c1a-7d21-80cc-be26eed7578a> a use-case:UseCase ;
    use-case:hasStereoType use-case:UseCaseStereoTypeUseCase ;
    use-case:partOf <urn:uuid:01942b6e-7c1a-718c-851c-12973501fcca> .   # Fraud Screening
```

| Use case | Packaging | Because |
| --- | --- | --- |
| Lending | Alone | It is a root. |
| Loan Approval | Alone | A capability includes no parts. Its default does not apply. |
| Credit Check | With its parent only | It says so. The default says the same, so the statement can be left out. |
| Affordability Rules | With its parent and alone | It says so. |
| Fraud Screening | Alone | It says so. |
| Device Check | With its parent only | The default of Use Case. |

This gives four packages: Lending, Loan Approval with Credit Check and
Affordability Rules, Affordability Rules, and Fraud Screening with Device Check.
Device Check is included in Fraud Screening, so it is not in the package of Loan
Approval.

## Contradictions

A use case that says it is packaged with its parent must have a parent that can
include it. `UseCaseIncludedPartShape` reports a `packaging` of
`PackagingWithParentOnly` or `PackagingWithParentAndAlone` on:

- a use case whose parent has a stereotype with `canIncludeParts false`;
- a root, which has no parent.

Moving Credit Check directly under Lending, without changing its `packaging`, is
such a contradiction. `PackagingAlone` never contradicts.

A default never contradicts either. Loan Approval has the default
`PackagingWithParentOnly` and is still packaged alone, without a report.

Validate the whole tree together: in a dataset that leaves out the parent link, a
use case looks like a root.

## Your own stereotypes

Set both properties on your own stereotype:

```turtle
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix use-case: <https://ekgf.org/ontology/use-case#> .
@prefix ex: <https://example.test/> .

ex:RegulatoryReport a owl:NamedIndividual , use-case:UseCaseStereoType ;
    rdfs:label "Regulatory Report"@en ;
    rdfs:comment "A use case that delivers a report to a regulator."@en ;
    use-case:canIncludeParts true ;
    use-case:defaultPackaging use-case:PackagingWithParentAndAlone .
```

Both are optional. A stereotype that sets neither is valid.

A stereotype that is a kind of two stereotypes with different values, such as
Use Case and Business Capability, must set its own.
`UseCaseStereoTypeAgreeingParentsShape` reports it otherwise. See
[kinds of stereotypes](stereotype-kinds.md).

## Finding the packaging

This query gives the packaging of each use case. Run it on the use cases together
with the stereotypes and the Use Case Ontology:

```sparql
PREFIX use-case: <https://ekgf.org/ontology/use-case#>

SELECT ?useCase ?packaging WHERE {
    ?useCase a use-case:UseCase .
    OPTIONAL { ?useCase use-case:packaging ?stated }
    OPTIONAL {
        ?useCase use-case:hasStereoType/use-case:subStereoTypeOf* ?source .
        ?source use-case:defaultPackaging ?default .
        FILTER NOT EXISTS {
            ?useCase use-case:hasStereoType/use-case:subStereoTypeOf* ?nearer .
            ?nearer use-case:subStereoTypeOf+ ?source ;
                use-case:defaultPackaging ?own .
        }
    }
    OPTIONAL {
        ?useCase use-case:partOf ?parent .
        BIND (EXISTS {
            ?parent use-case:hasStereoType/use-case:subStereoTypeOf* ?limit .
            ?limit use-case:canIncludeParts ?included .
            FILTER (?included = false)
            FILTER NOT EXISTS {
                ?parent use-case:hasStereoType/use-case:subStereoTypeOf* ?closer .
                ?closer use-case:subStereoTypeOf+ ?limit ;
                    use-case:canIncludeParts ?other .
            }
        } AS ?refused)
    }
    BIND (IF(!BOUND(?parent), use-case:PackagingAlone,
             IF(?refused, use-case:PackagingAlone, COALESCE(?stated, ?default))) AS ?packaging)
}
```

`?packaging` has no value when the ontology does not say how the use case is
packaged. The two `FILTER NOT EXISTS` parts take the nearest value: that of the
stereotype itself, and otherwise that of the stereotypes it is a kind of.

## Validation

| Shape | Rule |
| --- | --- |
| `UseCaseIncludedPartShape` | A use case that is packaged with its parent must have a parent whose stereotype can include parts. |
| `UseCaseValidPackagingShape` | `packaging` must be a single one of the three values. |
| `UseCaseStereoTypeValidDefaultPackagingShape` | `defaultPackaging` must be a single one of the three values. |
| `UseCaseStereoTypeValidPartInclusionShape` | `canIncludeParts` must be a single boolean. |
| `UseCaseStereoTypeAgreeingParentsShape` | A stereotype that is a kind of two stereotypes with different values must state its own. |

All five are in the Use Case Ontology. The stereotypes, with their values, must
be in the validated graph, together with the use cases.

`tests/test_use_case_packaging.py` runs the examples and the query on this page.
