# Story stereotypes

[Documentation index](../README.md#documentation)

The [Story Ontology](../ekgf-story.ttl) provides an optional primary-purpose
classification through `story:hasStereoType`, with range `story:StoryStereoType`.
The naming follows `UseCaseStereoType` and `hasStereoType` in the Use Case
Ontology. The Story and Use Case properties have different domains and ranges.

A story can have **zero or one** primary stereotype. No classification is
inferred when none is asserted. A stereotype can classify many distinct stories.
It is an individual of `StoryStereoType`, not a Story subclass or an executable
implementation.

## Built-in classifications

| Individual in the Story namespace | Primary purpose |
| --- | --- |
| `StoryStereoTypeQuery` | Retrieve or present information, including values that it calculates. |
| `StoryStereoTypeUpdate` | Apply an explicitly requested change to data. |
| `StoryStereoTypeTransformation` | Change an input graph into an output graph, as one step of a data transformation. |
| `StoryStereoTypeValidationRule` | Assess data against requirements and report conformance or violations. |

Select the primary purpose when a story performs several activities. For
example, a story that looks up order lines, adds them up and returns the total
is a Query, even though it also calculates. Use an application-defined
stereotype when the existing definitions do not fit; do not assign two primary
classifications to describe secondary activities.

The four built-ins are distinct individuals. They do not exhaust the vocabulary:
there is no `owl:oneOf` or SHACL enumeration restricting applications to them.
Additional stereotypes require an IRI, a nonempty literal `rdfs:label`, and a
meaningful nonempty literal definition in `rdfs:comment` or
`annotation:markdownDescription`. Language-tagged definitions are supported.
These checks establish metadata coverage, not the business accuracy of a
classification or definition.

## Transformation stories are a special case

A Transformation story belongs in a use case with the stereotype
`use-case:UseCaseStereoTypeDataTransformation`, which covers extract, transform
and load (ETL) work:

- It runs in batch, in a pipeline and often on a temporary triplestore.
- The stories of the use case form a directed acyclic graph (DAG) and run in
  that order.
- Each story changes an input graph into an output graph, often from one named
  graph to another. It can also change data within the same graph.
- It returns no data, only whether it succeeded. So it has no output data
  elements.

Someone who asks for one specific change, such as a new address, plays an Update
story instead. No shape checks which use case a Transformation story belongs to.

## Purpose and implementation

Classify the story, while its implementations describe how it is delivered.
A validation story can use a query or API. A transformation story is often a
SPARQL `INSERT`/`DELETE` statement, but can also use another language or a rule
engine. Neither the word "Query" nor the word "Rule" in "Validation Rule" selects
a language or processor.

Stereotypes do not infer `isUpdate`, `isDeletion`, or any execution behavior.
Those flags keep their separately documented meanings. Flags and implementation
classes also do not infer stereotypes. Dispatch must use the selected
implementation and its execution contract, not a classification label. The
story, its implementation, its data element usages, and the stereotype resource
have distinct roles; implementations and usages cannot receive story
classifications. Story and StoryImplementation are declared disjoint.

## Example

```turtle
@prefix story: <https://ekgf.org/ontology/story#> .
@prefix use-case: <https://ekgf.org/ontology/use-case#> .
@prefix ex: <https://example.test/> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

<urn:uuid:01942b6e-7c1a-79dc-856c-0ec968a51f54> a use-case:UseCase ;  # Record keeping
    rdfs:label "Record keeping"@en .
<urn:uuid:01942b6e-7c1a-796b-8f4a-b75b230a6464> a use-case:UseCase ;  # Record conversion
    rdfs:label "Record conversion"@en ;
    use-case:partOf <urn:uuid:01942b6e-7c1a-79dc-856c-0ec968a51f54> ;  # Record keeping
    use-case:hasStereoType use-case:UseCaseStereoTypeDataTransformation .

<urn:uuid:01942b6e-7c1a-7fed-844a-d38fcc8caab9> story:partOfUseCase <urn:uuid:01942b6e-7c1a-79dc-856c-0ec968a51f54> ;  # Find records, Record keeping
    story:hasStereoType story:StoryStereoTypeQuery .
<urn:uuid:01942b6e-7c1a-70cd-8470-1eab9becdaf3> story:partOfUseCase <urn:uuid:01942b6e-7c1a-79dc-856c-0ec968a51f54> ;  # Apply change, Record keeping
    story:hasStereoType story:StoryStereoTypeUpdate .
<urn:uuid:01942b6e-7c1a-7a70-84f9-2389a86e1f5b> story:partOfUseCase <urn:uuid:01942b6e-7c1a-796b-8f4a-b75b230a6464> ;  # Convert records, Record conversion
    story:hasStereoType story:StoryStereoTypeTransformation .
<urn:uuid:01942b6e-7c1a-7be4-898b-36fdd62f2dc3> story:partOfUseCase <urn:uuid:01942b6e-7c1a-79dc-856c-0ec968a51f54> ;  # Assess record, Record keeping
    story:hasStereoType story:StoryStereoTypeValidationRule .

ex:Reconciliation a story:StoryStereoType ;
    rdfs:label "Reconciliation"@en ;
    rdfs:comment "Identifies and explains differences between source records."@en .
<urn:uuid:01942b6e-7c1a-70ed-881d-937d7cd34f0b> story:partOfUseCase <urn:uuid:01942b6e-7c1a-79dc-856c-0ec968a51f54> ;  # Reconcile records, Record keeping
    story:hasStereoType ex:Reconciliation .
```

The property's domain infers that the five subjects are Stories. Its range
infers the stereotype type. The built-in definitions are supplied by the Story
ontology; the example supplies the custom definition explicitly. Stories do not
need an implementation or data element usage merely to be classified.
Implementations, when supplied, still require exactly one owning story.

## Validation

From the repository root, with the test dependencies installed:

```sh
pyshacl -s ekgf-story.ttl -e ekgf-story.ttl -i rdfs story-data.ttl
```

Load custom stereotype definitions with the data or in the supplied ontology
graph. `StoryClassificationShape` checks assignments and accepts stories without
one. `StoryStereoTypeShape` checks all supplied stereotype definitions, including
subclasses and objects of `hasStereoType`. A bare, undocumented IRI fails even
though the range can infer its class.

Both shapes and their nested constraints belong to the Story
Ontology's shapes graph. `tests/test_story_stereotypes.py` validates the example
and checks extensibility, metadata, inference, optionality, cardinality,
role separation, distinct story identities, and independence from implementation
technology and mutation flags.

OWL functionality may equate otherwise unconstrained custom stereotype IRIs.
SHACL counts supplied resource terms and rejects multiple assignments. Validate
a coherent version context before OWL identity reasoning. Named graphs do not
automatically isolate historical classifications when their contents are merged.

## Migration and remaining work

Existing unclassified stories remain valid. For an application-specific
classification, confirm its meaning before mapping it to a built-in individual.
Replace its assignment predicate with `story:hasStereoType` and its value with
the corresponding stereotype IRI. Retain story identities. When a custom
meaning is needed, keep its IRI, type it as `story:StoryStereoType`, and supply
its label and definition. Do not choose classifications automatically from
story titles, implementation languages, or boolean flags.

No presentation verb is required by this model. Human-readable labels and
definitions describe classifications; application sentence construction is a
separate concern.

SHACL-based implementation selection, including references to executable
shapes and the distinction between validation and rule execution, remains
separate modeling work. A Validation Rule stereotype alone does not declare a
SHACL implementation or provide an executable validator.
