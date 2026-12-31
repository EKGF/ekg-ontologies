# Occurrence containment

[Documentation index](../README.md#documentation)

`data-element:occursWithin` links an observed manifestation occurrence to
another occurrence directly containing it in the same source context. For
example, a column occurrence can appear within a worksheet occurrence. The
relationship belongs to the [Data Element Ontology](../ekgf-data-element.ttl).

## Meaning and identity

A DataElement identifies reusable meaning. A DataElementManifestation expresses
that meaning, and a ManifestationOccurrence records one appearance of that
expression. Occurrences are disjoint from data elements and manifestations.

The same attribute data element can occur in different compound structures.
Record the context on the occurrence rather than asserting universal containment
between the data elements or their manifestations. A column token appearing in
two worksheets has two occurrences, even if both express the same data element
through one shared manifestation.

`occursWithin` is neither functional nor inverse-functional. An occurrence can
have several direct containers when source analysis establishes those contexts,
and each container can have several children. Sharing a container or a
manifestation does not merge occurrence identities. Both named and blank-node
occurrences are supported.

Containment is irreflexive and must be acyclic. The property is not transitive:
an indirect ancestor is found with the SPARQL path `occursWithin+` and is not
materialized as a direct parent. The harvester determines which edges represent
direct containment in its observed structural model.

## Example

The worksheet and its identifier column express separate compound and attribute
data elements. Their occurrences record where the column was found. Save this as
`observations.ttl`:

```turtle
@prefix data-element: <https://ekgf.org/ontology/data-element#> .
@prefix ex: <https://example.test/> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

<urn:uuid:01942b6e-7c1a-7f74-855d-d4b2526c37c7> a data-element:DataElement ;  # Record identifier
    rdfs:label "Record identifier"@en ;
    data-element:manifestation ex:identifierColumn .

<urn:uuid:01942b6e-7c1a-78b0-8f9b-2ba2108c54d2> a data-element:DataElement ;  # Record
    rdfs:label "Record"@en ;
    data-element:manifestation ex:recordsWorksheet .

ex:identifierColumn a data-element:RawSourceFieldManifestation ;
    data-element:manifestationValue "record_id" .

ex:recordsWorksheet a data-element:TechnicalManifestation ;
    data-element:manifestationResource ex:worksheetResource .

ex:identifierOccurrence a data-element:ManifestationOccurrence ;
    data-element:occurrenceOf ex:identifierColumn ;
    data-element:occursWithin ex:worksheetOccurrence ;
    data-element:sourceSystem ex:recordsSource ;
    data-element:sourcePath "capture/records.xlsx" .

ex:worksheetOccurrence a data-element:ManifestationOccurrence ;
    data-element:occurrenceOf ex:recordsWorksheet ;
    data-element:sourceSystem ex:recordsSource ;
    data-element:sourcePath "capture/records.xlsx" .
```

This query relates the observed attribute data element to the observed compound
data element, retaining the occurrence identities that supply the context:

```sparql
PREFIX data-element: <https://ekgf.org/ontology/data-element#>

SELECT DISTINCT ?attributeOccurrence ?compoundOccurrence
                ?attributeDataElement ?compoundDataElement WHERE {
    ?attributeOccurrence data-element:occursWithin ?compoundOccurrence ;
        data-element:occurrenceOf/^data-element:manifestation
            ?attributeDataElement .
    ?compoundOccurrence
        data-element:occurrenceOf/^data-element:manifestation
            ?compoundDataElement .
}
```

The example returns the identifier data element in the context of the record
data element. If data element links use specialized preferred-manifestation
properties, load their schema and apply RDFS inference to expose the general
`manifestation` relationship first.

## Source context

An analyzer must establish containment from the source structure. Matching a
path, position, type or manifestation identifier is insufficient to create an
edge. A reference to a named definition has its own occurrence; the definition
does not become physically contained in every location referencing it. Typing
one source variable with several classes does not by itself establish nesting.

The path, line and column literals do not form a unique statement or
source-artifact key. A file can contain several statements, and the same path
can recur in different systems, repositories or versions. Harvesters must
resolve the source and structural boundaries explicitly and identify the
artifacts with [`foundIn`](manifestation-sightings.md). Select a coherent
source/version view when validating and querying observations.

Source metadata remains on the occurrence recording that observation.
Containment does not copy artifacts, paths, systems, commits or coordinates from
a parent to its children. The ontology does not prescribe coordinate indexing
conventions.

## Declarations and observations

A Story's input, output and dependent usages describe its declared data element
contract. Occurrences in an implementation describe observed source appearances.
Neither side is inferred from the other.

An analyzer can compare those sets once it has scoped occurrences to the
selected implementation and its actual statement or template. A file path and
line number alone do not establish that scope; `foundIn` links an occurrence to
the implementation. Include dependent usages when checking whether an observed
data element was declared; not every internal data element is an input or
output.

`statementPosition` records how an appearance is used within the statement.
Each position maps to the usage role it leads an analysis to expect, and the
Story Ontology reports a data element used but not declared in that role as a
warning. See [manifestation sightings](manifestation-sightings.md). The
expectation is evidence for review; it does not establish or create a declared
input or output.

A declared data element without a matching observation is a diagnostic requiring
interpretation. It does not alone prove that an input is ignored: harvest
coverage, indirect use, template rendering and service-side input handling can
affect what the analyzer observes.

An occurrence in a shape specification records the observed appearance of
that specification. The constraints expressed by the shape describe requirements
on data; the occurrence record does not establish that the data satisfies them.

## Validation

With the [test dependencies](../README.md#validation) installed, run:

```sh
pyshacl -s ekgf-data-element.ttl -e ekgf-data-element.ttl -i rdfs observations.ttl
```

`OccurrenceContainmentShape` targets both endpoints, including endpoints without
explicit types. RDFS inference supplies ManifestationOccurrence types from the
property's domain and range. With inference disabled, supply those types
explicitly. Validation rejects literal endpoints, data element or manifestation
role conflicts, direct self-links and longer cycles. It permits roots, multiple
parents and multiple children.

The validator and its nested constraints belong to the Data Element Ontology's
shapes graph, the ontology IRI typed `sh:ShapesGraph`.

Validation checks the supplied RDF structure. It does not read files, prove
same-source membership, compare provenance values for equality, establish
harvest completeness, or execute a Story mismatch analysis. Harvesters are
responsible for asserting observed same-context containment.

`tests/test_occurrence_containment.py` validates and queries this example and
checks endpoint inference, identity separation, multiple containers, optional
parents, named and blank occurrences, cycles, metadata and independence from
Story declarations and shared manifestation identity.
