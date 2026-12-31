# Manifestation sightings

[Documentation index](../README.md#documentation)

A data element is a logical data element with all its various
forms of physical manifestations and their sightings. The
[Data Element Ontology](../ekgf-data-element.ttl) keeps these as three layers:

| Layer | Resource | Answers |
| --- | --- | --- |
| Meaning | `DataElement` | What does the data element mean? |
| Manifestation | `DataElementManifestation` | How is it expressed: as a business term, or as one of many kinds of technical term? |
| Sighting | `ManifestationOccurrence` | Where was each manifestation observed, and in which statement position? |

Sightings are the evidence of how a logical data element manifests physically.
The same data element can be a column in one dataset and a placeholder in a
story's statement template. Both are true facts about where the data element
turns up, but they are different kinds of appearance.

## Where: `foundIn`

`data-element:foundIn` links a sighting to each artifact in which it was
observed: a dataset, a dataset file, a statement template, a story
implementation, a raw-data view or a code file. Record every level that the
harvester resolves. A placeholder in a template can be found in the template, in
the story implementation using it, and in the dataset containing the template's
file.

The values are resources, not paths. Paths, lines and columns remain literals
that locate the sighting within an artifact. Two sightings with the same path
do not share an artifact unless the harvester asserts the same artifact
resource. Containment between sightings uses
[`occursWithin`](occurrence-containment.md).

## How: manifestation type and statement position

The manifestation's class records the kind of expression, for example
`RawSourceFieldManifestation` for a source column or
`TemplateParameterManifestation` for a template placeholder. Within a query or
update statement, `data-element:statementPosition` records the role of an
appearance:

| Position | Appearance | Expected Story usage |
| --- | --- | --- |
| `ParameterPosition` | A value supplied for the invocation: a template placeholder, or a variable the service pre-binds under its documented binding profile. | Input |
| `ProjectionPosition` | A result the statement returns: a projected `SELECT` variable or alias, or a `DESCRIBE` target. | Output |
| `GraphTemplatePosition` | A term in the statement's `CONSTRUCT` template, `INSERT` template or `INSERT DATA`. | Output |
| `GraphPatternPosition` | A term in the graph pattern matched against data: the `WHERE` clause, its filters, bindings and nested patterns, and its solution modifiers. | Dependent |

One appearance can have several positions. A placeholder inside a triple
pattern is a parameter appearing in the graph pattern; record both. Classify
the parameter position from the template language or the service's binding
profile, not from spelling: SPARQL treats `$name` and `?name` as the same
variable. A projection inside a subquery belongs to the enclosing graph
pattern. A positioned sighting must identify at least one artifact through
`foundIn`.

The positions do not classify terms in `DELETE` templates or `DELETE DATA`.
Which Story usage such a term implies is an open modeling decision, so an
analyzer must not record it as `GraphTemplatePosition`.

`StatementPosition` is an extensible classification. Application-defined
positions need an IRI, a label and a definition. When they are compared with
Story declarations, they must also map to one usage role through
`ekg-story:expectedUsageRole`.

## Used, not declared

The [Story Ontology](../ekgf-story.ttl) maps each position to the usage that
it leads an analysis to expect. `UndeclaredDataElementUsageShape` compares that
evidence with the usages declared by the implemented story. It reports a
**warning** per implementation, data element and missing role:

- Parameter evidence without an input usage of the data element.
- Projection or graph-template evidence without an output usage.
- A data element sighted only in graph patterns, without any declared usage.
  Inputs and outputs also appear in graph patterns, so any declared role
  satisfies this expectation.

The result's focus node is the implementation and its value is the data element.
Its message names the expected usage class. Sightings outside story
implementations, for example in a dataset alone, are not compared.

The comparison does not report the reverse: a declared usage without a
matching sighting. Harvest coverage, indirect use, template rendering and
service-side input handling can each explain a missing sighting, so it
requires interpretation rather than a warning. Sightings never create or
change declared usages.

## Example

A product-category data element manifests as a column in a catalog extract and
as a placeholder in a story's statement template. The template `SELECT ?product
WHERE { ?product ex:inCategory $category }` filters by the category. The story
declares its product output, but not the category input. Save this as
`sightings.ttl`:

```turtle
@prefix data-element: <https://ekgf.org/ontology/data-element#> .
@prefix dcat: <http://www.w3.org/ns/dcat#> .
@prefix story: <https://ekgf.org/ontology/story#> .
@prefix sparql: <https://ekgf.org/ontology/story-impl-sparql#> .
@prefix use-case: <https://ekgf.org/ontology/use-case#> .
@prefix ex: <https://example.test/> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

# The logical data elements and how they manifest.
<urn:uuid:01942b6e-7c1a-7717-89a6-f4038e7072db> a data-element:DataElement ;  # Product category
    data-element:preferredBusinessTerm ex:productCategoryTerm ;
    data-element:manifestation ex:categoryColumn , ex:categoryPlaceholder .

ex:productCategoryTerm a data-element:BusinessTerm ;
    rdfs:label "Product category"@en .

ex:categoryColumn a data-element:RawSourceFieldManifestation ;
    data-element:manifestationValue "product_category" .

ex:categoryPlaceholder a data-element:TemplateParameterManifestation ;
    data-element:templateLanguage ex:dollarTemplateLanguage ;
    data-element:manifestationValue "$category" .

<urn:uuid:01942b6e-7c1a-7a87-8921-57cb4f27fb94> a data-element:DataElement ;  # Product
    data-element:manifestation ex:productVariable .

ex:productVariable a data-element:SPARQLVariableManifestation ;
    data-element:manifestationValue "?product" .

ex:dollarTemplateLanguage a data-element:TemplateLanguage ;
    rdfs:label "Python string.Template syntax"@en ;
    rdfs:seeAlso <https://docs.python.org/3/library/string.html#template-strings> .

# The artifacts.
ex:catalogExtract a dcat:Dataset ;
    rdfs:label "Product catalog extract"@en .

ex:storyDefinitions a dcat:Dataset ;
    rdfs:label "Story definitions"@en .

<urn:uuid:01942b6e-7c1a-7155-8e2c-26e9a6e4956d> a use-case:UseCase ;  # Product catalog
    rdfs:label "Product catalog"@en .

<urn:uuid:01942b6e-7c1a-768a-840c-17af841134e9> a story:Story ;  # List products
    story:partOfUseCase <urn:uuid:01942b6e-7c1a-7155-8e2c-26e9a6e4956d> ;  # Product catalog
    story:output [ data-element:dataElement <urn:uuid:01942b6e-7c1a-7a87-8921-57cb4f27fb94> ] ;  # Product
    story:implementedBy ex:listProductsImplementation .

ex:listProductsImplementation
    a story:NamedStatementImplementation , sparql:StorySPARQLTemplateImplementation ;
    sparql:hasTemplate ex:listProductsTemplate ;
    sparql:usesRenderer ex:exampleRenderer .

ex:listProductsTemplate a sparql:StatementTemplate ;
    data-element:templateLanguage ex:dollarTemplateLanguage ;
    sparql:templateFileName "list-products.rq.template" .

ex:exampleRenderer a sparql:TemplateRenderer ;
    sparql:supportsTemplateLanguage ex:dollarTemplateLanguage .

# Where and how the manifestations were sighted.
ex:categoryColumnSighting a data-element:ManifestationOccurrence ;
    data-element:occurrenceOf ex:categoryColumn ;
    data-element:foundIn ex:catalogExtract ;
    data-element:sourcePath "extracts/catalog.csv" .

ex:categoryPlaceholderSighting a data-element:ManifestationOccurrence ;
    data-element:occurrenceOf ex:categoryPlaceholder ;
    data-element:foundIn ex:listProductsTemplate , ex:listProductsImplementation ,
        ex:storyDefinitions ;
    data-element:statementPosition data-element:ParameterPosition , data-element:GraphPatternPosition ;
    data-element:sourcePath "stories/list-products.rq.template" .

ex:productProjectionSighting a data-element:ManifestationOccurrence ;
    data-element:occurrenceOf ex:productVariable ;
    data-element:foundIn ex:listProductsTemplate , ex:listProductsImplementation ,
        ex:storyDefinitions ;
    data-element:statementPosition data-element:ProjectionPosition ;
    data-element:sourcePath "stories/list-products.rq.template" .
```

This query lists the datasets in which the product category was sighted, and
how it appears in each:

```sparql
PREFIX data-element: <https://ekgf.org/ontology/data-element#>
PREFIX dcat: <http://www.w3.org/ns/dcat#>
PREFIX ex: <https://example.test/>

SELECT DISTINCT ?dataset ?how ?position WHERE {
    ?sighting data-element:occurrenceOf ?manifestation ;
        data-element:foundIn ?dataset .
    ?dataset a dcat:Dataset .
    ?manifestation ^data-element:manifestation <urn:uuid:01942b6e-7c1a-7717-89a6-f4038e7072db> ;  # Product category
        a ?how .
    OPTIONAL { ?sighting data-element:statementPosition ?position }
}
```

It returns the catalog extract with a `RawSourceFieldManifestation` and no
position, and the story definitions with a `TemplateParameterManifestation` in
the parameter and graph-pattern positions. Run on the asserted data, `?how` is
the asserted manifestation class. With RDFS inference, superclasses such as
`TechnicalManifestation` also match.

## Validation

With the [test dependencies](../README.md#validation) installed, validate the
sightings against the Data Element Ontology:

```sh
pyshacl -s ekgf-data-element.ttl -e ekgf-data-element.ttl -i rdfs sightings.ttl
```

Then compare them with the Story declarations:

```sh
pyshacl -s ekgf-story.ttl -e ekgf-story.ttl -i rdfs sightings.ttl
```

The second command reports one warning: the data element Product category was
sighted in `ex:listProductsImplementation` in a position expecting a `StoryInput`
usage, and the story List products declares none. The product output is declared, and
the category's graph-pattern position adds no dependent expectation, because
the same data element has input evidence. Add `--allow-warnings` to treat the
warning as conforming while violations still fail.

`OccurrenceSightingShape` and `StatementPositionShape` belong to the Data
Element Ontology's shapes graph. `StatementPositionUsageRoleShape` and
`UndeclaredDataElementUsageShape` belong to the Story Ontology's shapes graph.
The first Story shape rejects a position without exactly one expected role, so a
missing mapping fails instead of disabling the comparison.

Validation checks the supplied graph. It does not read sources, establish
harvest completeness or confirm that asserted artifacts and positions match the
source text. Harvesters are responsible for those observations.

[`tests/test_manifestation_sightings.py`](../tests/test_manifestation_sightings.py)
validates and queries this example. It also covers artifact and position
constraints, the position mappings, each expected role, per-implementation
scoping, missing mappings, and independence of
sightings from Story declarations.
