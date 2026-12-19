# Limits on use case stereotypes

[Documentation index](../README.md#documentation)

A stereotype says what kind of node a use case is in the tree. It can also limit
which kinds of use case go directly below and above it:

| Property of the stereotype | Meaning |
| --- | --- |
| `use-case:allowedChildStereoType` | Direct children must have one of these stereotypes. |
| `use-case:allowedParentStereoType` | The parent must have one of these stereotypes. |

Both can have several values. A stereotype without a value has no limit in that
direction. Once a limit is given, a use case without a stereotype does not meet
it.

## Example

A capability area contains only capability domains, and a capability domain is
only found in a capability area:

```turtle
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix use-case: <https://ekgf.org/ontology/use-case#> .
@prefix ex: <https://example.test/> .

ex:CapabilityArea a owl:NamedIndividual , use-case:UseCaseStereoType ;
    rdfs:label "Capability Area"@en ;
    rdfs:comment "A group of related capability domains."@en ;
    use-case:allowedChildStereoType ex:CapabilityDomain .

ex:CapabilityDomain a owl:NamedIndividual , use-case:UseCaseStereoType ;
    rdfs:label "Capability Domain"@en ;
    rdfs:comment "A domain within a capability area."@en ;
    use-case:allowedParentStereoType ex:CapabilityArea .

ex:customer a use-case:UseCase ;
    use-case:hasStereoType ex:CapabilityArea .

ex:customerIdentity a use-case:UseCase ;
    use-case:hasStereoType ex:CapabilityDomain ;
    use-case:partOf ex:customer .
```

The two limits are independent. Without `allowedParentStereoType`, a capability
domain could also be placed elsewhere in the tree.

## Built-in stereotypes

The stereotypes in the Use Case Ontology have no limits, because organizations
arrange their trees differently. Set limits on them in your own dataset:

```turtle
@prefix use-case: <https://ekgf.org/ontology/use-case#> .

use-case:UseCaseStereoTypeBusinessCapabilityArea
    use-case:allowedChildStereoType use-case:UseCaseStereoTypeBusinessCapability .
```

Values from several datasets add up: each one allows more.

## Validation

| Shape | Rule |
| --- | --- |
| `UseCaseAllowedChildShape` | A use case must have a stereotype that its parent's stereotype allows as a child. |
| `UseCaseAllowedParentShape` | A use case must have a parent whose stereotype its own stereotype allows. A root has no parent, so it passes. |
| `UseCaseStereoTypeValidLimitShape` | A limit must name a `UseCaseStereoType` with an IRI. |

The limits must be in the validated graph, together with the use cases. Only
direct children and parents are checked.

`tests/test_use_case_stereotypes.py` runs the examples on this page.
