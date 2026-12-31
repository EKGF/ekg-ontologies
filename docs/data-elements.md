# Data elements and manifestations

[Documentation index](../README.md#documentation)

The [data element ontology](../ekgf-data-element.ttl) defines
`ekg-data-element:DataElement`:

> A logical data element with all its various forms of physical
> manifestations and their sightings.

The data element resource identifies the reusable meaning. Its manifestations
record how that meaning is expressed, as business terms or as technical terms
of many kinds. Manifestation occurrences record where each manifestation was
sighted physically and, within a statement, in which position. The meaning,
its manifestations and their sightings keep separate identities; see
[manifestation sightings](manifestation-sightings.md).

The vocabulary's class labels use English title case, for example
`"Data Element"@en`, `"Business Term"@en` and
`"SPARQL Variable Manifestation"@en`. Acronyms and programming-language names
keep their conventional capitalization. These labels name the OWL classes;
business-term manifestations provide names for individual data elements.

## Reuse and identity

A data element identifies a shared meaning. Its manifestations and graph
relationships express and describe that meaning. Reuse the same
data element across use cases, stories, languages and systems wherever
that meaning applies.

A data element is not inherently scoped to a particular context. Separate
data elements may be created where needed; independently created data elements
may later be merged when their owners establish that they represent
the same meaning. Matching names alone do not establish that identity.

`DataElementSet` groups related data elements under governance.
`DataElementManifestation` represents their business and technical
expressions. A link is named after what it points to,
such as `dataElement` and `manifestation`.

Stories reference data elements through story-owned `StoryInput`, `StoryOutput`,
and `StoryDependent` usage objects. Requiredness and server provision belong to
an input usage. See [story data element usages](story-data-element-usages.md)
for the declared model, executable example, validation and migration.

## Relationship to ISO/IEC 11179

ISO/IEC 11179 also has data elements, but uses the name for something else:

| | Here | In [ISO/IEC 11179-31:2023][iso-11179] |
| --- | --- | --- |
| The meaning, such as "customer identifier" | `DataElement` | data element concept |
| The meaning in one representation | `DataElementManifestation`, linked to its `DataElement` | data element: a data element concept with a value domain |

- **We name the meaning a data element**, because that is what business and data
  governance teams call it, for example when they list critical data elements.
- **One data element here can match several in ISO.** When a customer identifier
  is text in one system and a number in another, ISO has two data elements for
  one data element concept. Here it is one `DataElement` with several
  manifestations.
- **The scope here is wider.** In ISO, a data element concept combines an object
  class and a property, such as Customer and Identifier. Here, a data element
  can also be a compound construct, such as a whole customer record with an OWL
  class or a SHACL shape as a manifestation.

To map from an ISO metadata registry, map each data element concept to a
`DataElement`, and each data element to a manifestation of it. This is a
guideline for mapping, not a formal equivalence.

[iso-11179]: https://www.iso.org/standard/78925.html

## Manifestations and occurrences

Users and code encounter a data element through its manifestations. The
same customer-identifier data element might appear as the business term
"Customer identifier", the SPARQL variable `?customerId`, the Python
variable `customer_id`, and the API parameter `customerId`.

A business term supplies a human-facing name or description.
Technical manifestations supply expressions in particular languages
and systems. For RDF resources, a manifestation links to the resource
through `manifestationResource`. A `ManifestationOccurrence` records
a particular sighting in a source, including its repository, path,
line or commit. `sourceSystem` links an occurrence to the resource IRI
of the system where it was observed, including legacy systems without
a source repository. System provenance belongs to each occurrence;
one manifestation may occur in several systems.

`foundIn` links an occurrence to the artifacts in which it was sighted, such as
a dataset, a file, a statement template or a story implementation. The
manifestation's class records how the data element appears there, for example as
a source column or a template placeholder. Within a statement,
`statementPosition` records whether the appearance is a parameter, a projected
result, a graph-template term or a graph-pattern term. The Story Ontology
compares those positions with a story's declared usages. See [manifestation
sightings](manifestation-sightings.md) for an example, a query and validation.

`occursWithin` links an occurrence to another occurrence directly containing it
in the same source context. This records where an attribute manifestation was
found within a compound manifestation. Several direct containers are permitted;
containment is acyclic and is not transitive. Shared data elements and
manifestations do not inherit those occurrence-specific links. See [occurrence
containment](occurrence-containment.md) for validation, a complete example and a
query relating the attribute and compound meanings.

`SourceCodeIdentifierManifestation` groups programming-language
identifiers. JavaScript, Python and Java identifiers have dedicated
subclasses: `JavaScriptIdentifierManifestation`,
`PythonIdentifierManifestation` and `JavaIdentifierManifestation`.
Use the parent class directly for other programming languages.
Query-language identifiers retain their existing technical types,
such as `CypherIdentifierManifestation`.

For example, a code scanner can trace the Customer ID form field to the Python
variable `customer_id` and identify it as another technical manifestation of
the customer-identifier data element. The scanner records the file and line on
`ex:scannerOccurrence`. A sighting of the same manifestation in a legacy
system keeps its own provenance.

```turtle
@prefix ex: <https://example.org/> .
@prefix ekg-data-element: <https://ekgf.org/ontology/data-element#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

<urn:uuid:01942b6e-7c1a-7536-8633-cf094bdebe7c>  # Customer identifier
    a ekg-data-element:DataElement ;
    ekg-data-element:preferredBusinessTerm ex:customerIdentifierTerm ;
    ekg-data-element:preferredQueryParameterManifestation ex:customerIdAPI ;
    ekg-data-element:manifestation ex:customerIdSPARQL, ex:customerIdPython .

ex:customerIdentifierTerm
    a ekg-data-element:BusinessTerm ;
    rdfs:label "Customer identifier"@en .

ex:customerIdSPARQL
    a ekg-data-element:SPARQLVariableManifestation ;
    ekg-data-element:manifestationValue "?customerId" .

ex:customerIdPython
    a ekg-data-element:PythonIdentifierManifestation ;
    ekg-data-element:manifestationValue "customer_id" .

ex:scannerOccurrence
    a ekg-data-element:ManifestationOccurrence ;
    ekg-data-element:occurrenceOf ex:customerIdPython ;
    ekg-data-element:foundIn ex:customersFile ;
    ekg-data-element:sourcePath "customers.py" ;
    ekg-data-element:sourceLine 42 .

ex:legacyOccurrence
    a ekg-data-element:ManifestationOccurrence ;
    ekg-data-element:occurrenceOf ex:customerIdPython ;
    ekg-data-element:sourceSystem ex:legacyCustomerSystem .

ex:customerIdAPI
    a ekg-data-element:URIParameterManifestation ;
    ekg-data-element:manifestationValue "customerId" .
```

`DataElement` has no `skos:Concept` superclass. A SKOS concept
can be linked through a `SKOSConceptManifestation`, just as an OWL
class or SHACL shape can be linked through its respective technical
manifestation. This does not classify the shared data element as any of
those resources or identify it with them.
