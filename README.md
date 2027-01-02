# EKG ontologies

Ontologies and registry datasets for Enterprise Knowledge Graphs (EKGs),
maintained by the Enterprise Knowledge Graph Forum (EKGF).

The ontologies describe use cases and stories based on the
[EKG/Method](https://ekgf.org/method/), the artifacts used to implement
an EKG, and their governance, publication and lifecycles.

## Using the ontologies

The ontology and dataset sources are RDF in Turtle. Ontologies live in
`ekgf-*.ttl` at the repository root; registry datasets live in
[`dataset/`](dataset/).

Start with the [ontology catalog](docs/ontologies.md) to find the
vocabulary and source file for your use case. Each ontology declares
its preferred `ekg-` prefix and namespace using SHACL `sh:declare`,
`sh:prefix` and `sh:namespace`. These mappings are available as RDF
for consumers to reuse.

Authorities and organizations have separate registered UUID identities
that persist through name and domain changes. Families are optional:
artifacts can be governed and published directly. Versions and
approvals belong to individual releases.

The Data Product Ontology is maintained in the separate
[EKGF/dprod](https://github.com/EKGF/dprod) repository. The ontologies here
use that version. The version that the OMG has published is in
[EKGF/omg-dprod](https://github.com/EKGF/omg-dprod).

## Documentation

- [EKGF Ontologies website](https://ekgf.org/ekg-ontologies/):
  the EKGF home for this ontology family.
- [Ontology family reference](https://ekgf.org/ekg-ontologies/spec/main/):
  an overview, one page per ontology, shared search, a PDF and documentation graphs.
- [Generate the website and family reference](docs/generated-reference.md):
  build directly from this checkout with GraphArch.

- [Documentation coverage and modeling review](docs/documentation-audit.md):
  annotation coverage, corrected labels, and model decisions requiring review.
- [Ontology catalog and prefixes](docs/ontologies.md): all ontologies,
  their preferred prefixes, namespace conventions and SHACL
  declarations.
- [Illustrated guides](publication/site/guides/index.md) explain the ontologies
  through worked examples and diagrams shared with the reference and PDF.
- [Understanding data elements](publication/site/data-elements.md) follows a
  customer identifier from a form into Python code and two story templates.
- [Data elements](docs/data-elements.md): reusable meanings,
  business and technical manifestations, compound constructs and the
  relationship to ISO/IEC 11179.
- [Manifestation sightings](docs/manifestation-sightings.md): where and how a
  data element was sighted, statement positions, and data elements used but not
  declared by a story.
- [Occurrence containment](docs/occurrence-containment.md): observed attributes
  within compounds, direct source structure, validation and contextual queries.
- [Story data element usages](docs/story-data-element-usages.md): typed input,
  output, and dependent usages, ownership, input defaults, validation and
  migration.
- [Story stereotypes](docs/story-stereotypes.md): extensible primary-purpose
  classifications, independent of implementation technology.
- [Naming predicates](docs/naming.md): when to use `is`, and how the use case
  links got their names.
- [EKGID](docs/ekgid.md): the identifier of a use case, persona, story, outcome
  and data element, and why it is a UUID of version 7.
- [Attaching your own things to use cases](docs/attaching-to-use-cases.md):
  how a project, business process or product links to a use case.
- [Limits on use case stereotypes](docs/use-case-stereotypes.md): which kinds of
  use case go below and above each other, can be a root, and can have stories.
- [Packaging of use cases](docs/use-case-packaging.md): whether a use case is in
  the package of its parent, has its own package, or both.
- [Kinds of stereotypes](docs/stereotype-kinds.md): a stereotype that is a kind
  of another one, the rules it inherits, and what a tool does that does not know
  it.
- [Claims](docs/claims.md): how anyone places a use case, persona, outcome or
  stereotype under a parent of somebody else, with one file for each claim, and
  how needs, same-as claims and endorsements work.
- [Personas in use cases](docs/persona-involvement.md): involvement as the main
  link, stakeholders in the background, security roles, and the exceptions that a
  data quality check reports.
- [Personas play stories](docs/persona-stories.md): how personas take part in use
  cases, and who can play a story.
- [Own and inherit personas](docs/persona-ownership.md): where a persona is
  defined, and how one hierarchy is put together for a use case.
- [Outcome relationships](docs/outcome-relationships.md): identified use-case
  contributions to shared outcomes, endpoint validation and summary inference.
- [What a story contributes to an outcome](docs/outcome-contributions.md): the
  phrase after "so that", and the short form without one.
- [Raw data capture](docs/raw-data.md): captured literals, original source text,
  explicit source nulls, physical source locations, validation and migration.
- [Data quality issues](docs/data-quality.md): shared names for the kinds of
  problem that reasoners, validators and data converters report.
- [Authorities and organizations](docs/governance.md): registered
  identities, Commons roles, organization categories and artifact
  references.
- [Families and artifact recognition](docs/families.md): optional
  membership, IRI and source path matching, conflict handling and the
  reference matcher.
- [Policies for semantic artifacts](docs/policies.md): the practical rules that an
  authority sets for names, annotations and licenses, and how to check them.
- [Application profiles of a use case](docs/application-profiles.md): which rules and
  vocabularies the data of a use case is held to, and how use cases beneath inherit them.
- [IRI stability](docs/iri-stability.md): how to rename or remove a released IRI,
  and how to find its new name.
- [Publication, releases and approvals](docs/publication.md): family
  or artifact scopes, versioned releases, approval records and SHACL
  validation.
- [Lifecycles and states](docs/lifecycles.md): reusable lifecycles,
  class defaults and explicit state assignments.

## Datasets

The Turtle files are the registry. Reuse existing entries when adding
references to an authority, organization, family or artifact.

- [Packages](docs/packages.md): the manifest of a package, its included
  parts, its dependencies and their reasons, and the version and content
  checksum of a release.
- [Authorities](dataset/well-known-authorities.ttl): roles that govern
  artifacts, such as those exercised by W3C, OMG and EKGF.
- [Organizations](dataset/well-known-organizations.ttl): organizations
  that play authority roles or host their communities.
- [Families](dataset/well-known-families.ttl): optional groupings of
  artifacts, such as FIBO, and their recognition prefixes.
- [Retired IRIs](dataset/retired-iris.ttl): the released IRIs that no longer
  exist, and what replaces them.
- [Policies](dataset/well-known-policies.ttl): the rules that authorities
  set for their own artifacts.
- [Lifecycles](dataset/well-known-lifecycles.ttl): reusable lifecycles,
  phases and states.
- [Lifecycle bindings](dataset/lifecycle-bindings.ttl): default
  lifecycle assignments for members of a class.
- [Outcome states](dataset/outcome-states.ttl): the current state of
  each theme and other outcome in the outcome ontology.
- [Local artifact references](dataset/ekgf-family-references.ttl):
  registered references to the ontologies in this repository.

## Validation

From the repository root, create a virtual environment outside the
repository, install the test dependencies and run the tests:

```sh
python3 -m venv ../ekg-ontologies-venv
source ../ekg-ontologies-venv/bin/activate
python3 -m pip install -r requirements-test.txt
python3 -B scripts/run_tests.py
git diff --check
```

Every pull request runs the same tests. To run one module, use
`python3 -B -m unittest discover -s tests -p test_naming.py -v`.

The [tests](tests/) check registered identities, references, Commons
role semantics, namespace declarations, family recognition and
publication constraints, including publication without families.
They also check documentation coverage for locally defined named terms and
ontology headers, data element inference, manifestation
separation, class disjointness, lifecycle bindings, and exactly one owning
story per implementation, including validation of versioned snapshots.
Occurrence-containment checks cover endpoint roles, identity, multiple
containers, cycles, ancestor queries and separation of observations from
Story declarations and shared data elements.
Sighting checks cover artifact and position constraints, position-to-usage
mappings, warnings for data elements used but not declared, per-implementation
scoping, and missing mappings.
Story-usage checks cover role inference, one owner and data element per usage,
shared meanings, input flags and defaults, and rejection of retired vocabulary.
Story-classification checks cover built-in and custom stereotypes, metadata,
optionality, cardinality, and independence from implementation technology.
Outcome-relationship checks cover UUID identities, endpoint cardinality in
either source direction, shared outcomes, contribution text, summary inference,
and explicit references independent of use-case hierarchy and ownership.
Claim checks cover a correct and a refused example of every class of claim, one
claimant, one parent at a time for each claimant, endorsements with their
checksum, and things of the wrong class, such as a persona under an outcome.
Stereotype checks cover kinds of stereotypes, inherited rules, and two parents
that disagree.
Outcome-contribution checks cover the short form and contributions of stories,
phrases in several languages, one owning story, the derived short form, and
warnings for wording and for outcomes that the use case does not have.
Application-profile checks cover the link between a use case and a profile, inheritance
over several levels, two parents, a cycle, and the source of an inherited profile
after reasoning.
Template checks cover source languages, renderer support, separation of
template documents from native SPARQL, and RDF-aware value substitution.
Raw-data checks cover literal content, source text, explicit nulls, physical
columns, row/column view consistency, and rejection of incomplete or conflicting
value occurrences and memberships.
Shapes-graph checks confirm that every ontology containing SHACL shapes is
typed `sh:ShapesGraph` and that its shapes pass SHACL meta-validation.
They run offline using the relevant Commons 1.3 axioms in a test
fixture. Its `.ttl.txt` suffix keeps it out of RDF file discovery
when consumers load this repository.

Use the [reference matcher](docs/families.md#reference-matcher) to
recognize a family from an artifact IRI, source path or graph IRI.
See [publication validation](docs/publication.md#validation) for the
command to check release and approval records with SHACL.

## GitHub Actions

The [Publish ontology reference](.github/workflows/grapharch.yml)
workflow builds the EKGF website, multipage family reference, PDF and documentation graphs
when ontology, registry, documentation or publication sources change. Pull
requests build the reference for review; successful builds on `main` deploy it
to [GitHub Pages](https://ekgf.org/ekg-ontologies/). It can also
be started manually from the Actions tab.

The workflow uses the latest GraphArch release, which builds the three targets
declared in this repository. It requires no Rust build and does not publish an ontology release or change its approval status. See the
[reference generation guide](docs/generated-reference.md) for details.

The publication build does not execute the complete ontology validation suite.
Run the checks in [Validation](#validation) locally before submitting changes.

## License

The ontologies and registry datasets are licensed under the [MIT License](LICENSE),
following the OMG Commons ontologies:

- Copyright (c) 2020-2024 agnos.ai U.K. Ltd
- Copyright (c) 2024-2026 DataRoad Inc, Delaware USA, operating under the name Legra
- Copyright (c) 2025-2026 EDM Association

Each ontology header records the license with `dct:license`, the copyright
notices with `cmns-av:copyright`, and the rights holders with `dct:rightsHolder`.
agnos.ai U.K. Ltd sold all its intellectual property to DataRoad Inc in 2024. This work
is donated to the Enterprise Knowledge Graph Forum, a
managed community of the Object Management Group, which is part of EDM
Association (legal entity EDMCouncil Inc., doing business as Enterprise Data
Management Association). Authorship is recorded once per ontology with
`dct:creator`, not on individual terms.
