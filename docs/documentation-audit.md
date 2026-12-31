# Documentation coverage and modeling review

[Documentation index](../README.md#documentation)

The initial October 2026 documentation pass covered the 24 root ontology files.
At that point, all 704 locally defined, named, explicitly typed resources had an
English label, a definition, and `rdfs:isDefinedBy` pointing to their source
ontology. These included classes, properties, named individuals, datatypes, and
named SHACL shapes. Each ontology header also received a name, a description,
and the repository's license link. Coverage checks continue to apply as the
model evolves.

That pass added 135 labels, 288 definitions, 665 defining-ontology links, and 24
ontology license links. It corrected the unused Outcome Dublin Core namespace
binding, with regression checks. It corrects capability class labels that contained the
names of example individuals and replaces an internal story-service question
with a description of the declared relationship. Existing terse descriptions
are clarified where the intended scope is supported by the surrounding model.

External vocabulary declarations are excluded from local coverage: repeating
`dc:creator` or a class from another ontology does not make this file the owner
of that term. Namespace ownership comes from the ontology's SHACL declarations,
including the maturity model's distinct ontology IRI and namespace.

## Resource metadata ownership

The Platform API Ontology has been removed. `ekg-annotation:slug` now provides
resource URL names, and `ekg-data-element:taxonomyKind` describes the kind of a
SKOS concept scheme. Both remain string-valued OWL datatype properties. Their
move does not introduce domain inference, cardinality rules or global
uniqueness. The Annotation and Data Element ontologies carry Markdown
explanations of these decisions. Registry slugs and ontology imports use the new
namespace; the removed ontology's artifact reference is no longer a family
member. The family now contains 23 ontologies. Existing identities of the
remaining artifacts are retained.


## What the coverage test establishes

`tests/test_documentation_coverage.py` checks English labels and definitions,
local ownership links, ontology headers, and the corrected class/individual
labels. It also checks that the maturity-model descriptions mention the actual
domain members of the affected properties.

English `annotation:markdownDescription` literals also count as definitions,
including when a resource has no plain-text definition. A regression check
exercises that case. Markdown explanations in the Story,
Data element, and Use Case ontologies record ownership, reuse, and the agreed
story-usage model. The initial pending implementation has since been completed
as described below.

The test detects missing documentation. It does not certify business accuracy,
completeness of examples, a publishable standards release, or a sound OWL model.
During that initial pass, the before/after RDF graphs were compared with documentation
annotations excluded: structural assertions remained isomorphic in all 24 files.
No domains, ranges, imports, restrictions, class relationships, SHACL constraints,
or registered identities were changed by the documentation pass. Subsequent
semantic changes are recorded separately below.

## Story implementation ownership

The [Story Ontology](../ekgf-story.ttl) now uses `implementedBy` as its canonical
implementation relationship. It is inverse-functional, and `StoryImplementation` has an OWL
exactly-one-owner restriction. A story can have zero or more implementations;
each implementation belongs to exactly one story.

`StoryImplementationShape` rejects missing or multiple owners. Predicate
targets also cover untyped endpoints and implementation metadata. RDFS
inference with the ontology graph provides endpoint types and subclass
relationships. `LegacyImplementationShape` rejects the removed
`hasImplementation` predicate; stored assertions must migrate to the
canonical relationship.

Validate a coherent version context. Named graphs may hold historical
snapshots, but their contents must be selected explicitly for validation.
Repeated owner assertions for the same story identity count once. Graphs that
link one implementation IRI to different story-version IRIs cannot be combined
into a valid single ownership view.

`tests/test_story_implementations.py` covers multiple
implementations per story, missing and conflicting owners, subclass coverage,
invalid endpoints, retired links, and separate versus combined snapshots.

## Use-case outcome relationships

The [Outcome Ontology](../ekgf-outcome.ttl) now models the Method's
`OutcomeRelationship` as a separately identified contribution from one use case
to one shared outcome. `outcome:useCase` and `outcome:targetOutcome` are
functional endpoints with exact cardinalities. Optional `contributionDescription` supports
nonblank plain and language-tagged text, including translations.

Relationship identities use UUID URNs. Neither shared endpoints nor a repeated
source-target pair merges relationship identities. Relationship, UseCase and
Outcome roles are separated. OWL derives `outcome:hasOutcome` through the
relationship path as an unqualified summary; direct summary assertions do not
create contribution records. Existing story contribution links retain their
direct-outcome meaning.

`OutcomeRelationship` is a subclass of `OutcomeContribution`, which holds the target
outcome and the texts. A story links to its own contributions with
`story:outcomeContribution`, and OWL derives `story:contributesTo` from them. See
[what a story contributes to an outcome](outcome-contributions.md).

`OutcomeRelationshipShape` checks UUID URN syntax and the source use case, and
includes `OutcomeContributionShape`, which checks the target outcome and the texts. Predicate
targets cover incomplete records without explicit relationship types. The
validator and its nested shapes belong to the Outcome Ontology's shapes
graph. All new terms have
English Markdown explanations.

`tests/test_outcome_relationships.py` covers inference, endpoint cardinality,
identity separation, shared outcomes, text, snapshot contexts, metadata and
standard SHACL meta-validation. It validates and queries the
[complete example](outcome-relationships.md). Validate supplied terms before
OWL identity reasoning and select one coherent snapshot context.

Parentage and reuse create no outcome relationships, inherited contribution
metadata or ownership. Outcome priority remains on the shared Outcome.
Confidence scales, contribution priority, explicit outcome ownership, and
global complete-UseCase validation remain separate decisions.

Use-case parentage and reuse imply no profile inheritance, graph selection,
conformance, or positional warnings. Child use cases can choose stricter,
looser, or different requirements. Future inheritance policy requires an
explicit decision. Profile ownership, conformance-evidence processing, and
SHACL-based Story implementation links remain separate work.

## Observed occurrence containment

`data-element:occursWithin` links ManifestationOccurrences in an observed direct
containment context. It permits multiple children and parents without merging
their identities. The property is irreflexive, non-transitive and has no
functional or inverse-functional constraint. Occurrences are disjoint from
DataElements and DataElementManifestations.

`OccurrenceContainmentShape` rejects literal endpoints, role conflicts and
containment cycles. It belongs to the Data Element Ontology's shapes graph with
its nested shapes. RDFS inference supplies endpoint types, and ancestor queries
use `occursWithin+` without materializing indirect links as direct containment.

`tests/test_occurrence_containment.py` covers inference, optional and multiple
parents, identity, blank nodes, cycles, source metadata and independence from
Story declarations. It validates and queries the
[complete example](occurrence-containment.md). Markdown explanations accompany
the property, occurrence class and validator.

Harvesters establish actual same-source containment. The validator does not
inspect source content, compare provenance for equality, or prove source-span
and harvest completeness. Comparing declared Story data elements to observations
requires an explicitly selected implementation context and produces diagnostics;
an absent observation alone does not prove an ignored input.

## Sighting artifacts and statement positions

`DataElement` is now defined as a logical data element with all its various
forms of physical manifestations and their sightings. The data element, its
manifestations and their occurrences keep separate identities.

`data-element:foundIn` links an occurrence to the artifacts in which it was
sighted, at every resolved granularity, such as a dataset, file, statement
template or story implementation. It is not functional. Paths and coordinates
remain literals within those artifacts. `data-element:statementPosition`
classifies an appearance within a statement with the extensible
`StatementPosition` vocabulary. The four built-in, pairwise distinct positions
are parameter, projection, graph template and graph pattern. One appearance can
have several positions. `OccurrenceSightingShape` and `StatementPositionShape`
validate resource-valued artifacts, documented position IRIs, role separation
and an identified artifact for every positioned occurrence.

`ekg-story:expectedUsageRole` maps each position to `StoryInput`, `StoryOutput`
or `StoryDependent`. The Story Ontology declares the four positions as
individuals without claiming ownership, so it supplies its mappings when used
alone as the ontology graph. `StatementPositionUsageRoleShape` rejects a
position without exactly one role. `UndeclaredDataElementUsageShape` warns once
per implementation, data element and missing role. A dependent expectation
applies only without input or output evidence for the data element, and any
declared usage satisfies it. Sightings create no declarations, and the reverse
comparison remains a diagnostic outside SHACL.

`tests/test_manifestation_sightings.py` covers these constraints, mappings,
warnings, scoping and the [executable example](manifestation-sightings.md).

## Communication endpoint validation

`EmailRecipientShape` requires at least one `EmailEndpoint` through
`hasEndpoint`. It uses a qualified minimum count so that a recipient can also
have SMS, voice, or other channel endpoints. The previous class constraint
incorrectly required every endpoint of an email recipient to be an email
endpoint. All endpoints remain subject to the general channel and address
constraints in `CommunicationEndpointShape`.

`tests/test_communication_endpoints.py` covers email and SMS endpoints on the
same recipient, multiple email endpoints, missing email endpoints, endpoint
subclasses, recipient-specific endpoint links, invalid additional endpoints,
and standard SHACL meta-validation.

## Communication target validation

`MembershipShape` requires a `membershipRecipient`, a `membershipEndpoint`,
or both. `CommunicationAttemptShape` similarly requires an `attemptRecipient`,
an `attemptEndpoint`, or both. Each shape uses `sh:or` to reject records that
identify no target. The existing target type checks and maximum of one value
per link remain in force, along with the required collection or program.

`tests/test_communication_targets.py` covers missing targets, subclass
validation, recipient-only and endpoint-only records, both links together,
multiple targets of the same kind, and literal targets. Unlinked recipients
and endpoints elsewhere in the graph do not satisfy a record's requirement.

## Story data element usage model

The implemented model uses `StoryInput`, `StoryOutput`, and
`StoryDependent` as subclasses of `StoryDataElementUsage`. Specific story
predicates range over those usage objects and specialize `dataElementUsage`,
so the reasoner can infer the usage types. Each usage has one owning story and
references one shared data element. The application that runs
the story interprets absent `isMandatory` and `isServerProvided` flags as false.
Missing flags remain valid; SHACL default annotations do not populate the graph.

The [Story Ontology](../ekgf-story.ttl) declares these classes and predicates,
OWL ownership and data element cardinalities, disjoint usage roles, and boolean
input flags. SHACL enforces one owner, one data element, one role, and valid
flags. Its validators belong to the Story Ontology's shapes graph. The former
global domain on `data-element:dataElement` is removed: story-specific
constraints apply to usage objects without narrowing the general `dataElement`
property.

Retired `hasInput`, `hasOutput`, `serverProvidedIRI`, `MandatoryParameter`,
`OptionalParameter`, and `OptionalStoryOutput` declarations are removed and
their use is rejected by validation. Direct data element links must migrate to
story-owned usage objects. The [usage guide](story-data-element-usages.md)
provides an executable example and migration instructions, including legacy
records whose input or output contract needs an explicit decision.

`tests/test_story_data_element_usages.py` checks range and subproperty
inference, usage/concept separation, shared data element reuse, OWL identity
consequences, ownership and data element cardinalities, role distinctions,
boolean defaults and invalid flags, input-role inference from flags, distinct
usages of one data element, retired vocabulary, general `dataElement` behavior,
and the complete documentation example with a shared template-placeholder
manifestation. Tests first reproduced the missing axioms and constraints before
the migration was implemented.

## Story stereotypes

The Story Ontology defines `StoryStereoType` and functional `hasStereoType`
for an optional primary-purpose classification. Query, Update, Transformation
Rule, and Validation Rule are distinct named individuals; applications can
define additional stereotypes with their own IRIs, labels, and definitions.
No default classification, execution technology, or mutation flag is inferred.

`StoryClassificationShape` validates zero or one classification per story and
keeps assignments off implementations and usages. `StoryStereoTypeShape`
requires a stereotype IRI, label, and plain-text or Markdown definition,
including for custom types and subclasses. Both shapes belong to the Story
Ontology's shapes graph. Story and StoryImplementation are now disjoint, matching
their separate requirement and realization roles.

`tests/test_story_stereotypes.py` covers inference, extensibility, cardinality,
metadata validation, role separation, identity consequences, implementation
independence, and the executable [stereotype guide](story-stereotypes.md).
Explicit SHACL-based implementation selection and rule-execution metadata
remain separate modeling work.

All six built-in identity differences are direct `owl:differentFrom` assertions,
and the tests exercise every pair. The pinned `owlrl==7.6.2` checker skips the
final member when checking an `owl:AllDifferent` list. That reasoner limitation
remains; passing its checks is not complete evidence for other such assertions.

## Statement templates and renderers

The SPARQL Story Implementation Ontology distinguishes template source from
the generated SPARQL statement. `StorySPARQLTemplateImplementation` links
one `StatementTemplate` and one `TemplateRenderer`. Documents identify their
source language through `data-element:templateLanguage`; renderers explicitly
declare matching `supportsTemplateLanguage` capabilities. Template text and
file references are stored on the template document, while native SPARQL
source fields are rejected on template-based implementations.

The Data Element Ontology declares `TemplateLanguage` and requires each
`TemplateParameterManifestation` to identify a documented language and exact
token. The shared language property has no global domain, so labeling a document
does not classify it as a placeholder manifestation. These validators belong to
each ontology's own shapes graph. The Data Element
`LegacyTemplateManifestationShape` explicitly rejects the retired
`LegraDollarManifestation` type, including instances that also carry the current
type and language metadata. Removing a class declaration alone does not reject
its instances under open-world semantics.

`tests/test_statement_templates.py` covers type inference, source requirements,
language and renderer cardinalities, renderer compatibility, source separation,
template-placeholder metadata and migration, standard SHACL meta-validation,
the complete documentation example, and RDF literal substitution with query-like input.
The runtime renderer and its approval policy remain service implementation
responsibilities; these ontologies declare and validate their metadata.

## Raw captured content

The Raw Data Ontology now gives `Value` occurrences explicit content through
`literalValue`, preserving available RDF datatypes and languages. Optional
`sourceText` records original text when exposed by the source reader.
`NullValue` represents an explicit source null without a literal payload.
Empty strings, whitespace, zero, and false remain values; missing content
metadata is not interpreted as null.

`ValueContentShape` enforces the alternatives and cardinalities, covers
subclasses and untyped subjects of occurrence metadata, and belongs to the
Raw Data Ontology's shapes graph. The [raw-data guide](raw-data.md) provides
executable examples, migration instructions, and an explicit list of remaining
work. `tests/test_raw_values.py` covers these behaviors and SHACL meta-validation.

## Raw source locations

`forColumn` locates a value occurrence in exactly one physical source column.
The existing `valueOf` now has a Value domain and is functional; each occurrence
requires one row. Rows belong to one view through `isRowInView`. Columns belong
to one view through `hasColumn`, which allows many
columns per view. Sharing a mapped predicate does not merge column identities
or substitute for these physical links.

`ValueLocationShape`, `RowLocationShape`, and `ColumnLocationShape` require
these memberships, reject nonresource endpoints, and require a value's row
and column to have the same containing view. These validators join `ValueContentShape` in
the Raw Data Ontology's shapes graph. `tests/test_raw_locations.py` checks inference,
cardinalities, view mismatches, null locations, mapping ambiguity, reuse of a
column across rows, blank nodes, subclass coverage, and the complete example.

Original headers and view names, further structural validation including
view-to-source ownership and distinct structural roles, coordinate constraints,
mapping-property semantics, and source-key identities remain separate improvements.

## Decisions needed before changing axioms

| Area | Evidence in the current sources | Opportunity |
| --- | --- | --- |
| Accepted same-as claims | A `claim:SameAsClaim` names no ordinary property, unlike a parent claim with `claim:acceptedAs`. | Decide what the data of a viewer states after accepting one, such as `owl:sameAs`, and whether the two identifiers both stay in use. |
| Needs without a claim | A use case fills a need only through a `claim:NeedClaim`. There is no ordinary property for the same fact inside one repository. | Decide whether a use case can state its need directly, as it states `partOf`. |
| Cycles of personas | `persona:isSubPersonaOf` is irreflexive, but no shape reports a longer cycle. The three other tree properties have one. | Add an acyclic shape for personas when the persona tree is reviewed. |
| Fallback with several parents | A tool that does not know a stereotype treats it as its parent. With several parents the ontology does not say which one. | Decide whether a stereotype names a preferred parent for display, or the tool chooses. |
| Capability structure | `SubCapability` is not declared a subclass of `Capability`; `CapabilityDomain` has no membership property. | Define the intended hierarchy and domain membership. The documentation deliberately does not invent those axioms. |
| Two capability vocabularies | Capability and maturity-model ontologies both define `Capability` with separate IRIs. | Decide whether they represent the same concept, related concepts, or intentionally separate assessment and operational models. |
| Maturity assessment criteria | The example model declares five numbered levels but no assessment criteria or named maturity stages. | Supply actual criteria and evidence requirements before presenting the example as a complete assessment standard. |
| Maturity membership | `inModel` is transitive and has a union domain of capability, capability area, level, and pillar. | Explain intended inference across `inArea`, `inPillar`, and model membership; transitivity alone does not provide cross-property inference. |
| Source occurrence positions | `data-element:sourceLine` and `sourceColumn` are integers without an indexing convention. | Choose and document zero-based or one-based positions, with examples. |
| Deletion template positions | The built-in statement positions do not classify terms in SPARQL `DELETE` templates or `DELETE DATA`. | Decide which Story usage role a deleted term implies, then add a position and its `expectedUsageRole` mapping. |
| SPARQL flavors | SPARQL flavors are classes, while `flavor` is an object property ranging over `SPARQLFlavor`. | Document whether implementations reference flavor instances or use class IRIs with OWL punning. |
| Empty distinctness assertion | The SPARQL implementation ontology contains `owl:AllDifferent` with an empty member list. | Remove the ineffective axiom or populate an intentional list in a separate model change. |
| Communication classification | Legal categories and basis values record classifications; consent records can reference bases other than consent. | Keep classification evidence separate from the policy that decides eligibility, and review whether the consent class name accurately covers its intended scope. |

## Local import closure

Each ontology is usable with only the ontologies it imports. Every ontology
reaches the Annotation Ontology, which declares the Dublin Core, SHACL and OMG
Commons metadata properties that the ontology headers use. The Claim Ontology
imports nothing else. The Use Case Ontology imports only these two; the
ontologies of
[things attached to a use case](attaching-to-use-cases.md) import it, and no
imports form a cycle. `tests/test_import_closure.py` and
`tests/test_use_case_satellites.py` check this.

An import names the exact ontology IRI, including a trailing `#`:
`https://ekgf.org/ontology/use-case#` resolves and
`https://ekgf.org/ontology/use-case` does not.

The check does not cover the SHACL vocabulary used by shapes, or terms from the
OMG Commons ontologies, which are imported but not stored here.

## Further documentation work

Add executable examples for implementation bindings, authorization-rule
interpretation, capability organization, and maturity assessment. Existing names
or broad superclass declarations do not provide enough evidence to invent those
application policies.

Continue reviewing existing definitions for depth: a nonempty annotation is a
minimum coverage requirement. Add application examples, lifecycle diagrams, and
cross-ontology navigation as part of the generated family reference.

SPARQL query-form descriptions link to the
[W3C query specification](https://www.w3.org/TR/sparql11-query/#QueryForms), and
update descriptions link to the
[W3C update specification](https://www.w3.org/TR/sparql11-update/#graphManagement).
The product and vendor entries document the identities already present in this
ontology; they do not assert current product availability, ownership, or support.
