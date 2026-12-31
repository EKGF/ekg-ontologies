# Ontology catalog and prefixes

[Documentation index](../README.md#documentation)

These ontologies describe Enterprise Knowledge Graphs, their use cases
and the artifacts used to build and govern them. Each catalog entry
links to its Turtle source and names its preferred prefix.

## Ontology titles

An ontology's canonical English `rdfs:label` uses **"\<Subject> Ontology"**,
with title capitalization, no leading "The", and no trailing punctuation.
For example: "Artifact Governance Ontology", "DataOps Ontology", and
"SPARQL Story Implementation Ontology". Each ontology has one canonical
English title, tagged `@en`; other-language translations can be added separately.

Titles omit the EKGF or EKG prefix. The family and governing authority are
identified by RDF relationships such as `ekg-artgov:inFamily` and
`ekg-artgov:governedBy`, including assertions on the registered artifact
references. Changing a display title does not change an ontology IRI,
namespace, family identity, or authority identity.

## Predicate names

A name starting with `is` is reserved for booleans. See
[naming predicates](naming.md) for the rule and for how the use case links got
their names.

## Markdown explanations

Ontologies and individual terms can carry explanatory Markdown through
`annotation:markdownDescription`, defined in the
[Annotation Ontology](../ekgf-annotation.ttl). Use an English `@en` literal for
scope, modeling rationale, examples, ownership rules, and application behavior.
For example:

```turtle
@prefix annotation: <https://ekgf.org/ontology/annotation#> .
@prefix ekg-story: <https://ekgf.org/ontology/story#> .

ekg-story: annotation:markdownDescription """
## Data element usage

Stories share data elements through story-owned usage objects.
"""@en .
```

Keep short definitions in `rdfs:comment` where useful. Renderers use the
Markdown description when present and `rdfs:comment` when absent.
Documentation coverage accepts either description format.

Descriptions record decisions separately from their implementation in OWL,
SHACL, and applications. State explicitly when an agreed model still requires
axiom migration. The [Story](../ekgf-story.ttl) ontology documents
the implemented data element usage model and the false input-flag defaults.

## Namespaces and prefixes

Each ontology lives in `ekgf-<name>.ttl`. Its ontology IRI and term
namespace are both `https://ekgf.org/ontology/<name>#`. The maturity model keeps
`ekgf-` in its name: `https://ekgf.org/ontology/ekgf-maturity-model#`.

Preferred prefixes start with `ekg-`, reflecting their use in Enterprise
Knowledge Graphs. Source filenames retain `ekgf-`. A prefix is a local
abbreviation for a namespace; changing that abbreviation leaves the
term IRIs unchanged.

### SHACL declarations

Every ontology records its preferred mapping on the ontology resource
using `sh:declare`, with one `sh:prefix` string and one `sh:namespace`
literal typed `xsd:anyURI`. A matching named Turtle `@prefix` binding
appears in the same file. For example:

```turtle
@prefix ekg-artgov: <https://ekgf.org/ontology/artifact-governance#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

ekg-artgov: a owl:Ontology ;
    sh:declare [
        sh:prefix "ekg-artgov" ;
        sh:namespace
            "https://ekgf.org/ontology/artifact-governance#"^^xsd:anyURI
    ] .
```

Consumers should read these declarations as the repository's preferred
prefix mappings. Turtle `@prefix` bindings alone are serialization
syntax and do not add declaration triples to the graph.

SHACL-SPARQL constraints can reuse the declarations through
`sh:prefixes` pointing to the ontology IRI. Load the relevant ontology
declarations into the shapes graph. For the maturity model, point to
the ontology IRI without `#`; its declared term namespace retains `#`.

## Method ontologies

- [Use case](../ekgf-use-case.ttl), `ekg-use-case`: the use case tree
  and the stereotype of each use case. The root stereotype is `Enterprise`
  (`UseCaseStereoTypeEnterprise`, slug `enterprise`). A use case
  has one parent (`partOf`) and can be a shared component of others
  (`usedIn`). Four shapes validate the tree: `UseCaseSingleParentShape`,
  `UseCaseAcyclicShape`, `UseCaseValidParentShape` and
  `UseCaseHorizontalUseShape`. A stereotype can limit the
  [stereotypes above and below it, and who can be a root](use-case-stereotypes.md). A use case is
  [packaged](use-case-packaging.md) with its parent only, with its parent and alone, or alone
  (`packaging`, `defaultPackaging`, `canIncludeParts`). A stereotype can be a
  [kind of another one](stereotype-kinds.md) (`subStereoTypeOf`) and then has its
  rules. `PartOfClaim` and `StereoTypeClaim` are the [claims](claims.md) that
  place a use case or a stereotype under a parent of another organization.
  Everything else attaches to a use case from its own ontology; see
  [attaching your own things](attaching-to-use-cases.md).
- [Claim](../ekgf-claim.ttl), `ekg-claim`: what a party claims about things
  that need not be its own. A claim is one file in the repository of the
  claimant: that a child belongs under a parent (`ParentClaim`), that two
  things are the same (`SameAsClaim`), that a use case fills a need
  (`NeedClaim`, `Need`), or that a claim is recommended (`Endorsement`). The
  class for each tree is in the ontology of that tree. It imports only the
  Annotation Ontology. See [claims](claims.md).
- [Story](../ekgf-story.ttl), `ekg-story`: stories, their inputs and outputs,
  and their implementations. A story is part of exactly one use case
  (`partOfUseCase`). It contributes to outcomes, optionally
  [in its own words](outcome-contributions.md) (`outcomeContribution`). Optional [story stereotypes](story-stereotypes.md) classify
  primary purpose through an extensible vocabulary. Typed story-owned usages
  reference shared data elements; see [data element usages and
  migration](story-data-element-usages.md). `implementedBy` links each
  implementation to exactly one story; a story can have several implementations.
  The ontology includes SHACL ownership validation and Markdown migration and
  snapshot-validation guidance. `expectedUsageRole` maps statement positions to
  usage roles, and `UndeclaredDataElementUsageShape` warns about data elements
  sighted in an implementation but not declared by its story; see [manifestation
  sightings](manifestation-sightings.md).
- [SPARQL story implementation](../ekgf-story-impl-sparql.ttl),
  `ekg-story-impl-sparql`: native SPARQL implementations and template-based
  implementations that render documents in declared template languages into
  SPARQL. Includes renderer capabilities and validation of language compatibility.
- [Specification by example](../ekgf-specification-by-example.ttl),
  `ekg-sbe`: scenarios that say what a story must do, as given, when
  and then.
- [Data element](../ekgf-data-element.ttl), `ekg-data-element`: reusable data
  elements and their business and technical manifestations, including whole
  classes and shapes. See [data elements and manifestations](data-elements.md)
  for the broader scope of `DataElement` and its relationship to ISO/IEC 11179.
  Template-placeholder manifestations identify their documented source language.
  `taxonomyKind` describes the kind of a SKOS concept scheme, such as a
  thesaurus. `occursWithin` records direct, acyclic containment between observed
  occurrences; see [occurrence containment](occurrence-containment.md).
  `foundIn` and `statementPosition` record where a sighting was found and how it
  is used within a statement; see [manifestation
  sightings](manifestation-sightings.md).
- [Persona](../ekgf-persona.ttl), `ekg-persona`: personas that play
  stories, and their
  [involvement in use cases](persona-involvement.md), which is the main link
  between the two. A use case can
  [own personas and inherit them](persona-ownership.md), and personas
  [play its stories](persona-stories.md). A `SubPersonaClaim` is the
  [claim](claims.md) that a persona is a kind of a persona of another
  organization.
- [Outcome](../ekgf-outcome.ttl), `ekg-outcome`: outcomes that use cases
  and stories contribute to. An `OutcomeContribution` puts
  [what a story contributes](outcome-contributions.md) into words, and its
  subclass `OutcomeRelationship` is the identified contribution of a use case.
  [Outcome relationships](outcome-relationships.md) have one source use case,
  one target outcome, optional contribution text and SHACL validation.
  `hasOutcome` provides an OWL-derived unqualified summary. An outcome can
  contribute to other outcomes (`contributesTo`), and an outcome stereotype can
  be a [kind of another one](stereotype-kinds.md) (`subStereoTypeOf`).
  `ContributionClaim` and `StereoTypeClaim` are the [claims](claims.md) that
  state this across organizations.
- [Capability](../ekgf-capability.ttl), `ekg-capability`: business
  capabilities.
- [DataOps](../ekgf-dataops.ttl), `ekg-dataops`: pipelines and load
  requests.
- [Maturity model](../ekgf-maturity-model.ttl), `ekg-mm`: EKG maturity.

## Artifact ontologies

- [Artifact governance](../ekgf-artifact-governance.ttl), `ekg-artgov`:
  who governs an ontology, shapes graph, taxonomy, dataset or data product,
  its optional family membership, its module within the family and the policy
  it follows. See [governance](governance.md),
  [families and modules](families.md) and [policies](policies.md). It also links a
  use case to its [application profiles](application-profiles.md)
  (`applicationProfile`).
- [Artifact publication](../ekgf-artifact-publication.ttl), `ekg-artpub`:
  publication by family or individual artifact references, with
  profiles, targets, runs, releases and approvals. See
  [publication](publication.md).
- [Artifact dependency](../ekgf-artifact-dependency.ttl), `ekg-artdep`:
  what an artifact depends on, the evidence for it and whether the
  dependency resolves.
- [Package](../ekgf-package.ttl), `ekg-package`: downloadable packages of
  use cases, ontologies, taxonomies, datasets and data products. A manifest
  says what is inside, which parts are included and what the package depends
  on and why; a release adds the version and the content checksum. It reuses
  the dependency and publication terms. See [packages](packages.md).
- [Lifecycle](../ekgf-lifecycle.ttl), `ekg-lifecycle`: lifecycles and
  the states their members occupy. See [lifecycles](lifecycles.md).

## General ontologies

- [Annotation](../ekgf-annotation.ttl), `ekg-annotation`: a description
  in Markdown, a subtitle, a summary, a short title, resource URL slugs,
  a hexadecimal color and a sort key.
- [Authorization](../ekgf-authorization.ttl), `ekg-authorization`:
  role-based access control for personas.
- [Communication](../ekgf-communication.ttl), `ekg-communication`:
  recipients, audiences, consent and delivery.
- [Data quality](../ekgf-data-quality.ttl), `ekg-data-quality`: names for the
  kinds of problem that tools find in data, for use in SHACL validation
  reports. See [data quality issues](data-quality.md).
- [File system](../ekgf-file-system.ttl), `ekg-file-system`: files,
  directories, versions and links.
- [Metering](../ekgf-metering.ttl), `ekg-metering`: a caller's session, the
  tabs it opens with providers, their content-hashed terms with signed unit
  prices, tab lines per root and resource, and the cumulative tab totals the
  provider signs. Amounts can be owed in either direction.
- [Raw](../ekgf-raw.ttl), `ekg-raw`: data captured from a source before
  it is mapped to other ontologies. Captured-content validation distinguishes
  literals, original source text, and explicit source nulls. Source locations
  identify a value's row and physical column within the same view. See
  [raw data capture](raw-data.md) for examples, migration, and remaining
  structural modeling work.

## Data products

The Data Product Ontology (DPROD) is maintained separately. It exists as
two ontologies, whose terms have different IRIs:

| Version | Namespace | Load it from |
| ------- | --------- | ------------ |
| 1.0 beta 2, [published by the OMG](https://www.omg.org/spec/DPROD/) | `https://www.omg.org/spec/DPROD/` | [EKGF/omg-dprod](https://github.com/EKGF/omg-dprod) |
| The next version, in development at the EKGF | `https://ekgf.org/dprod/spec/develop/` | [EKGF/dprod](https://github.com/EKGF/dprod) |

The ontologies here use the version in development, with prefix `dprod`. Its
address changes when the OMG publishes it, and the ontologies here then follow.
