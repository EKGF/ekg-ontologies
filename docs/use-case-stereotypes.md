# Limits on use case stereotypes

[Documentation index](../README.md#documentation)

A stereotype says what kind of node a use case is in the tree. It can also limit
what a use case of that kind can do.

## Children and parents

| Property of the stereotype | Meaning |
| --- | --- |
| `use-case:allowedChildStereoType` | Direct children must have one of these stereotypes. |
| `use-case:allowedParentStereoType` | The parent must have one of these stereotypes. |

Both can have several values. A stereotype without a value has no limit in that
direction. Once a limit is given, a use case without a stereotype does not meet
it.

A stereotype can be a [kind of another one](stereotype-kinds.md), with
`use-case:subStereoTypeOf`. It then has the limits of that one unless it states
its own, and it is allowed wherever that one is allowed. The same holds for
`canBeRoot` and `canHaveStories` below.

### Example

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

<urn:uuid:01942b6e-7c1a-7b6c-8458-63875e34487c> a use-case:UseCase ;  # Customer
    use-case:hasStereoType ex:CapabilityArea .

<urn:uuid:01942b6e-7c1a-7454-899f-985286b1968d> a use-case:UseCase ;  # Customer identity
    use-case:hasStereoType ex:CapabilityDomain ;
    use-case:partOf <urn:uuid:01942b6e-7c1a-7b6c-8458-63875e34487c> .  # Customer
```

The two limits are independent. Without `allowedParentStereoType`, a capability
domain could also be placed elsewhere in the tree.

## Roots

A root is a use case without a parent. `use-case:canBeRoot` on a stereotype says
whether its use cases can be roots:

| Value | Effect |
| --- | --- |
| `true` | These use cases can be roots, and **only** stereotypes with `true` can. |
| `false` | These use cases must have a parent. |
| none | No limit, unless another stereotype has `true`. |

So a single statement rejects every other use case without a parent, including
one without a stereotype:

```turtle
@prefix use-case: <https://ekgf.org/ontology/use-case#> .

use-case:UseCaseStereoTypeEnterprise use-case:canBeRoot true .
```

This finds use cases that were never given a place in the tree. Validate the
whole tree together: in a dataset that leaves out the parent link, a use case
looks like a root.

## Stories

Use cases can have stories. A stereotype can opt out with
`story:canHaveStories false`, for use cases that only group others:

```turtle
@prefix story: <https://ekgf.org/ontology/story#> .
@prefix ex: <https://example.test/> .

ex:CapabilityArea story:canHaveStories false .
```

Without a value, stories are allowed. This property is in the
[Story Ontology](../ekgf-story.ttl), because the Use Case Ontology does not know
about stories.

## Built-in stereotypes

The stereotypes in the Use Case Ontology have no limits, because organizations
arrange their trees differently. Set limits on them in your own dataset:

```turtle
@prefix use-case: <https://ekgf.org/ontology/use-case#> .

use-case:UseCaseStereoTypeBusinessCapabilityArea
    use-case:allowedChildStereoType use-case:UseCaseStereoTypeBusinessCapability .
```

Allowed children and parents from several datasets add up: each one allows more.

The built-in stereotypes do say how their use cases are packaged, with
`use-case:canIncludeParts` and `use-case:defaultPackaging`. That does not limit
the tree. See [Packaging of use cases](use-case-packaging.md).

## Validation

| Shape | Rule |
| --- | --- |
| `UseCaseAllowedChildShape` | A use case must have a stereotype that its parent's stereotype allows as a child. |
| `UseCaseAllowedParentShape` | A use case must have a parent whose stereotype its own stereotype allows. A root has no parent, so it passes. |
| `UseCaseAllowedRootShape` | A use case without a parent must have a stereotype that allows it to be a root. |
| `StoryAllowedUseCaseShape` | A story must be part of a use case whose stereotype allows stories. |
| `UseCaseStereoTypeValidLimitShape` | A limit must name a `UseCaseStereoType` with an IRI. |
| `UseCaseStereoTypeValidRootShape` | `canBeRoot` must be a single boolean. |
| `UseCaseStereoTypeValidStorySupportShape` | `canHaveStories` must be a single boolean. |

The two story shapes are in the Story Ontology, the others in the Use Case
Ontology.

The limits must be in the validated graph, together with the use cases. Only
direct children and parents are checked.

`tests/test_use_case_stereotypes.py` runs the examples on this page.
