# Outcome relationships

[Documentation index](../README.md#documentation)

The [Outcome Ontology](../ekgf-outcome.ttl) models an
`outcome:OutcomeRelationship` as an identified contribution from one Use Case
to one shared Outcome. The source is the Method's
[Outcome Relationship](https://ekgf.org/method/concept/outcome/outcome-relationship/#ontology)
and its endpoint cardinalities. The relationship and its endpoints have
separate identities.

It is a subclass of `outcome:OutcomeContribution`, which a story uses to say
[what it contributes to an outcome](outcome-contributions.md). A use case's
contribution has extra rules: a UUID URN and exactly one use case.

## Model

| Resource or property | Meaning |
| --- | --- |
| `outcome:OutcomeRelationship` | One independently identified contribution. |
| `outcome:useCase` | Exactly one source Use Case. |
| `outcome:targetOutcome` | Exactly one shared Outcome. |
| `outcome:contributionDescription` | Optional nonblank plain or language-tagged text describing this contribution. |
| `outcome:soThat` | Optional short clause after "so that". At most one per language. |
| `outcome:hasOutcome` | An outcome of any resource. For a use case, OWL derives it from the relationship path. |

Use a stable UUID URN for each relationship. Generate a fresh random UUIDv4
when creating a contribution record, and retain it when names or descriptions
change. The validation profile requires the `urn:uuid:` prefix and hyphenated
UUID syntax. It does not constrain the UUID version or prove random generation
or global uniqueness. Namespace IRIs, names and endpoint pairs are not
relationship identifiers.

Several relationships can have the same source, the same target, or both.
No inverse-functional endpoint or pair-based key merges their identities.
Applications must explicitly decide whether two records describe the same
contribution. A relationship cannot itself be a Use Case or an Outcome.

## Example

These use cases explicitly contribute to the same outcome, describing different
parts of the work. Parentage does not create the child's relationship.

Save this complete example as `outcome-data.ttl`:

```turtle
@prefix outcome: <https://ekgf.org/ontology/outcome#> .
@prefix use-case: <https://ekgf.org/ontology/use-case#> .
@prefix ex: <https://example.test/> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

<urn:uuid:01942b6e-7c1a-780d-8171-c3d08e3f326f> a outcome:Outcome ;  # Shorter handling time
    rdfs:label "Shorter case handling time"@en ;
    rdfs:comment "Reduce elapsed time from case intake to a completed review."@en .

<urn:uuid:01942b6e-7c1a-725d-8917-0a2f1ddf1215> a use-case:UseCase ;  # Case review
    rdfs:label "Case review"@en .

<urn:uuid:fa48a552-6f45-4f01-872e-0146622295d6>
    a outcome:OutcomeRelationship ;
    outcome:useCase <urn:uuid:01942b6e-7c1a-725d-8917-0a2f1ddf1215> ;  # Case review
    outcome:targetOutcome <urn:uuid:01942b6e-7c1a-780d-8171-c3d08e3f326f> ;  # Shorter handling time
    outcome:contributionDescription
        "Reduce the time reviewers spend assembling the information for a decision."@en .

<urn:uuid:01942b6e-7c1a-79a0-85aa-41e380de9965> a use-case:UseCase ;  # Case intake
    rdfs:label "Case intake"@en ;
    use-case:partOf <urn:uuid:01942b6e-7c1a-725d-8917-0a2f1ddf1215> .  # Case review

<urn:uuid:4fabf150-e1e0-4414-91a7-11b31f92d3ad>
    a outcome:OutcomeRelationship ;
    outcome:useCase <urn:uuid:01942b6e-7c1a-79a0-85aa-41e380de9965> ;  # Case intake
    outcome:targetOutcome <urn:uuid:01942b6e-7c1a-780d-8171-c3d08e3f326f> ;  # Shorter handling time
    outcome:contributionDescription
        "Collect the required information at intake to reduce later clarification."@en .
```

Each relationship identifies one source. Multiple contribution descriptions are allowed,
including translations. An absent description is valid; every supplied value
must be nonblank text.

## Query contributions

This query does not rely on materialized summary triples:

```sparql
PREFIX outcome: <https://ekgf.org/ontology/outcome#>
PREFIX use-case: <https://ekgf.org/ontology/use-case#>

SELECT DISTINCT ?useCase ?relationship ?outcome ?contribution WHERE {
    ?relationship outcome:useCase ?useCase ;
        outcome:targetOutcome ?outcome .
    OPTIONAL {
        ?relationship outcome:contributionDescription ?contribution .
    }
}
```

The example returns two contribution records targeting one outcome. Translations
of a contribution can produce additional rows.

With both ontology modules loaded, OWL infers the summary
`outcome:hasOutcome` through the property chain
`^outcome:useCase / outcome:targetOutcome`. RDFS inference alone does not
execute that chain. A direct summary assertion supplies no relationship identity
or contribution metadata and does not create a relationship object.
Any resource can carry `outcome:hasOutcome`. It and `story:contributesTo` refer
directly to an outcome; neither is interpreted as a relationship object.

## Validate before identity reasoning

Install the [test dependencies](../README.md#validation) and run from the
repository root:

```sh
pyshacl -s ekgf-outcome.ttl -f human outcome-data.ttl
```

This command uses explicit endpoint types, as supplied in the example.
For application data without explicit endpoint types, combine the local
`ekgf-outcome.ttl` and `ekgf-use-case.ttl` ontology graphs and supply that graph
to the validator with RDFS inference. The Outcome module imports the Use Case
module, which does not refer back to Outcome. No network import loading is
required.

`OutcomeRelationshipShape` validates instances and subclasses, and subjects of
`useCase`. It checks UUID URNs and one source use case, and includes
`OutcomeContributionShape`. That shape also validates every subject of
`targetOutcome`, `contributionDescription` and `soThat`: one target, IRI
endpoints, endpoint classes, separation of contribution and endpoint roles, and
supplied text. A record without an explicit type and without a `useCase` is
checked as a contribution, not as a relationship.

The validator and its nested shapes belong to the Outcome Ontology's shapes
graph, the ontology IRI typed `sh:ShapesGraph`.

OWL exact cardinality and functional endpoints express the model. They do not
report a missing supplied assertion as a data error, and can equate different
endpoint names. Run SHACL before OWL identity reasoning to detect multiple
supplied endpoint terms. Validate a coherent version context: the same
relationship IRI in two separate snapshots can validate individually while their
merged graph fails if they name different endpoint versions. Named graphs do
not automatically isolate snapshots once their triples are combined.

## Ownership, reuse and remaining decisions

Contribution does not establish outcome ownership. The Method describes local
and ancestor outcomes, but it does not give a property that distinguishes
ownership from contribution. The derived `hasOutcome` assigns no
owner. `outcome:useCase` is a subproperty of `use-case:attachedTo`, so the
relationship is found among the things
[attached to the use case](attaching-to-use-cases.md). The shared outcome is not.

Child and reused use cases can explicitly reference the same Outcome as another
use case. `partOf` and `usedIn` imply no inherited relationships,
descriptions, ownership or scoring. There is no requirement that a contribution
target an ancestor's outcome; contributions can cross the use-case tree.

Existing `outcome:priority` applies to the Outcome itself. It must not be used
for relationship priority: its domain would classify the relationship as an
Outcome, conflicting with role separation. Confidence scores, contribution
priority and explicit outcome ownership need separately agreed definitions.
This change adds no scoring scales, ownership properties or defaults.

The Method asks complete Use Cases to have outcomes. This validator focuses on
the relationship records; it does not impose a global minimum relationship
count on every Use Case in a partial dataset or validate complete Use Case
documentation. It also cannot establish that the contribution is accurate or
that the target outcome has been achieved.

`tests/test_outcome_relationships.py` validates and queries this example and
checks endpoint inference and cardinality, identity, shared outcomes, optional
multilingual text, snapshot contexts, summary inference, and independence from
hierarchy and ownership.
