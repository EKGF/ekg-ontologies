# Application profiles of a use case

[Documentation index](../README.md#documentation)

An application profile says which rules and vocabularies data is held to. For
example, a profile of [DCAT](https://www.w3.org/TR/vocab-dcat-3/) can say that every
dataset needs a title and an owner.

Link a use case to a profile with `artgov:applicationProfile`. The profile applies to
that use case and to every use case beneath it in the tree, at any depth. A use case
can have several profiles, and several use cases can share one.

A profile is a `prof:Profile` of the W3C
[Profiles Vocabulary](https://www.w3.org/TR/dx-prof/). That vocabulary also describes
what the profile is based on (`prof:isProfileOf`) and where its files are
(`prof:hasResource`).

## Example

```turtle
@prefix artgov: <https://ekgf.org/ontology/artifact-governance#> .
@prefix prof: <http://www.w3.org/ns/dx/prof/> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix use-case: <https://ekgf.org/ontology/use-case#> .
@prefix ex: <https://example.test/> .

ex:catalogProfile a prof:Profile ;
    rdfs:label "Data catalog profile"@en ;
    prof:isProfileOf <https://www.w3.org/TR/vocab-dcat-3/> .
ex:creditProfile a prof:Profile ;
    rdfs:label "Credit data profile"@en .

ex:company a use-case:UseCase ;
    rdfs:label "Company"@en ;
    artgov:applicationProfile ex:catalogProfile .
ex:lending a use-case:UseCase ;
    rdfs:label "Lending"@en ;
    use-case:partOf ex:company ;
    artgov:applicationProfile ex:creditProfile .
ex:loanApproval a use-case:UseCase ;
    rdfs:label "Loan approval"@en ;
    use-case:partOf ex:lending .
```

These profiles apply:

| Use case | Profile | Stated by |
| --- | --- | --- |
| Company | Data catalog profile | Company |
| Lending | Data catalog profile | Company |
| Lending | Credit data profile | Lending |
| Loan approval | Data catalog profile | Company |
| Loan approval | Credit data profile | Lending |

## Find the profiles of a use case

State a profile once, on the highest use case it applies to. Do not copy it to the use
cases beneath. This query finds the profiles of every use case, and the use case that
states each one:

```sparql
PREFIX artgov: <https://ekgf.org/ontology/artifact-governance#>
PREFIX use-case: <https://ekgf.org/ontology/use-case#>

SELECT DISTINCT ?useCase ?profile ?statedBy WHERE {
    ?useCase a use-case:UseCase ;
        use-case:partOf* ?statedBy .
    ?statedBy artgov:applicationProfile ?profile .
}
```

A profile is inherited when `?statedBy` is another use case. The ontology has no axiom
that copies a profile down the tree, so the answer is the same after OWL reasoning.
[Data element sets](data-elements.md) and [personas](persona-ownership.md) are
inherited in the same way.

- **Profiles add up.** A profile lower in the tree does not replace one from above.
- **`usedIn` passes nothing on.** A shared use case keeps the profiles of its own place
  in the tree.

## Not the same as `dcterms:conformsTo` or a policy

| Link | Meaning |
| --- | --- |
| `artgov:applicationProfile` | The data of the use case is held to this profile. Use cases beneath inherit it. |
| `dcterms:conformsTo` | The resource itself conforms to a standard. On a use case, that is the use case, not its data. It is not inherited. |
| `artgov:conformsToPolicy` | An ontology, dataset or other artifact follows the [policy](policies.md) of an authority, for example for names and licenses. |

`applicationProfile` says which profile applies. It does not prove that the data
passes.

## Validation

`artgov:UseCaseApplicationProfileShape` checks that the link goes from a `UseCase` to
a `prof:Profile` with an IRI. Include at least the type of each profile in your data.

The Use Case Ontology reports a use case with two parents, or one that is part of
itself. Until that is corrected, the query returns the profiles of both parents, or of
every use case in the cycle.

`tests/test_application_profiles.py` runs the example and the query on this page.
