# Policies for semantic artifacts

[Documentation index](../README.md#documentation)

A policy holds the practical rules that an [authority](governance.md) sets for
its own ontologies, shapes graphs, taxonomies, datasets and data products. SHACL
shapes check the artifacts against it. Every rule is optional. An artifact that
breaks a rule gets a warning.

Only rules that differ between authorities belong in a policy. External
artifacts, such as those of FIBO or W3C, are used as published.

## Say what the policy is for

| Policy | For |
| --- | --- |
| `artgov:OntologyPolicy` | `owl:Ontology` |
| `artgov:ShapesPolicy` | `sh:ShapesGraph` |
| `artgov:TaxonomyPolicy` | `skos:ConceptScheme` |
| `artgov:DatasetPolicy` | `dcat:Dataset` |
| `artgov:DistributionPolicy` | `dcat:Distribution` |
| `artgov:DataProductPolicy` | `dprod:DataProduct` |

All of them are subclasses of `artgov:SemanticArtifactPolicy`. For another kind
of artifact, define a subclass with `artgov:appliesToType`.

## Example

Ontologies and shapes have different namespaces here:

```turtle
@prefix artgov: <https://ekgf.org/ontology/artifact-governance#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix use-case: <https://ekgf.org/ontology/use-case#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix ex: <https://example.test/id/> .

ex:ontologyPolicy a artgov:OntologyPolicy ;
    rdfs:label "Policy for our ontologies"@en ;
    artgov:namespaceBaseIri "https://example.test/ontology/"^^xsd:anyURI ;
    artgov:nameStyle artgov:KebabCase ;
    artgov:namespaceSeparator "#" ;
    artgov:prefixStart "ex-" ;
    artgov:classNameStyle artgov:PascalCase ;
    artgov:propertyNameStyle artgov:CamelCase ;
    artgov:requiredAnnotation rdfs:label , dcterms:license ;
    artgov:requiredTermAnnotation rdfs:label , rdfs:comment ;
    artgov:requiredLanguage "en"^^xsd:language .

ex:shapesPolicy a artgov:ShapesPolicy ;
    rdfs:label "Policy for our shapes"@en ;
    artgov:namespaceBaseIri "https://example.test/shapes/"^^xsd:anyURI ;
    artgov:nameStyle artgov:KebabCase ;
    artgov:namespaceSeparator "/" .

ex:authority a artgov:Authority ;
    artgov:statesPolicy ex:ontologyPolicy , ex:shapesPolicy .

# The authority governs a branch of the use case tree.
<urn:uuid:01942b6e-7c1a-733e-8c8d-9d589c9ec5ec> a use-case:UseCase ;  # Lending
    artgov:governedBy ex:authority .
<urn:uuid:01942b6e-7c1a-740d-8508-b33bd0a9425b> a use-case:UseCase ;  # Loan approval
    use-case:partOf <urn:uuid:01942b6e-7c1a-733e-8c8d-9d589c9ec5ec> .  # Lending

# This ontology follows ex:ontologyPolicy, through its use case.
<https://example.test/ontology/loan-approval> a owl:Ontology ;
    artgov:partOfUseCase <urn:uuid:01942b6e-7c1a-740d-8508-b33bd0a9425b> ;  # Loan approval
    rdfs:label "Loan Approval Ontology"@en ;
    dcterms:license <https://opensource.org/licenses/MIT> ;
    sh:declare [
        sh:prefix "ex-loan-approval" ;
        sh:namespace "https://example.test/ontology/loan-approval#"^^xsd:anyURI
    ] .

# This shapes graph names its policy.
<https://example.test/shapes/loan-approval/> a sh:ShapesGraph ;
    artgov:conformsToPolicy ex:shapesPolicy .
```

A namespace is the base IRI, the name and the separator, as in
`https://example.test/ontology/` + `loan-approval` + `#`.

When ontologies and shapes follow the same rules, give one policy both types.
Do that too when one file is both an ontology and a shapes graph: such a file
has one namespace, so it cannot satisfy two different ones. The
[EKGF policy](../dataset/well-known-policies.ttl) is an example.

## The rules

| Predicate | Rule |
| --- | --- |
| `namespaceBaseIri` | What the namespace starts with |
| `nameStyle` | How the name after the base is written |
| `namespaceSeparator` | `#`, `/` or, for a URN, `:` |
| `artifactIriIncludesSeparator` | Whether the IRI of the artifact ends with the separator |
| `keepsReleasedIris` | Whether a released IRI may only disappear if it is recorded as retired |
| `prefixStart` | What the declared prefix starts with |
| `classNameStyle`, `propertyNameStyle` | How the terms of an ontology are written |
| `requiredAnnotation` | A property that the artifact needs |
| `requiredTermAnnotation` | A property that each of its terms needs |
| `requiredLanguage` | A language that the required texts need |
| `allowedLicense` | A license that the artifact may have |
| `owlProfile` | The OWL 2 profile that an ontology stays within |

The terms of an artifact are those that name it with `rdfs:isDefinedBy`.
`KebabCase`, `PascalCase`, `CamelCase` and `SnakeCase` are built in. An authority
can define its own `artgov:NameStyle` with a pattern.

SHACL cannot check two of these rules. For `owlProfile`, use an OWL profile
validator. For `keepsReleasedIris`, use the check of [IRI stability](iri-stability.md).

## Which policy applies

For each kind of artifact, use the first of these that has a policy for it:

1. The policy that the artifact names with `artgov:conformsToPolicy`.
2. The authority that governs the artifact or its reference.
3. The authority of the nearest use case. Start at the use case that the artifact
   is part of, and go up the tree.
4. The authority of its family.

`artgov:partOfUseCase` says which use case owns an artifact, at most one. An
artifact that several branches share belongs to a use case above them all.

`conformsToPolicy` says which rules apply. It does not prove that the artifact
passes them. An [application profile](application-profiles.md) is something else: it
says what a use case uses, not how to name what it creates.

## Check your artifacts

The shapes check artifacts that name a policy. To include the others, first run
[`applicable-policies.rq`](../scripts/applicable-policies.rq), which finds their
policies, and add its result to a copy of your data. Do not store that result,
because it changes when an authority or its policy changes.

Include the Artifact Governance Ontology itself in the data as well. The shapes
need it to know which policy is for which kind of artifact. Then validate with
the shapes in the same ontology. `PolicyComplianceShape` reports a broken rule as
`sh:Warning`. A mistake in the policy itself is a `sh:Violation`.
