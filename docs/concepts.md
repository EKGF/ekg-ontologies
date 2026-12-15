# Data element concepts and manifestations

[Documentation index](../README.md#documentation)

The [concept ontology](../ekgf-concept.ttl) defines
`ekg-concept:DataElementConcept`, called a **data element** for short:

> A logical data element with all its various forms of physical
> manifestations and their sightings.

The concept resource identifies the reusable meaning. Its manifestations
record how that meaning is expressed, as business terms or as technical terms
of many kinds. Manifestation occurrences record where each manifestation was
sighted physically and, within a statement, in which position. The meaning,
its manifestations and their sightings keep separate identities; see
[manifestation sightings](manifestation-sightings.md).

The vocabulary's class labels use English title case, for example
`"Data Element Concept"@en`, `"Business Term"@en` and
`"SPARQL Variable Manifestation"@en`. Acronyms and programming-language names
keep their conventional capitalization. These labels name the OWL classes;
business-term manifestations provide names for individual concepts.

## Reuse and identity

A concept identifies a shared meaning. Its manifestations and graph
relationships express and describe that meaning. Reuse the same
concept across use cases, stories, languages and systems wherever
that meaning applies.

A concept is not inherently scoped to a particular context. Separate
concepts may be created where needed; independently created concepts
may later be merged when their owners establish that they represent
the same meaning. Matching names alone do not establish that identity.

`ConceptSet` groups related concepts under governance.
`ConceptManifestation` represents their business and technical
expressions. Properties such as `hasConcept`, `hasManifestation` and
`concept` use the everyday short form in their names.

Stories reference concepts through story-owned `StoryInput`, `StoryOutput`,
and `StoryDependent` usage objects. Requiredness and server provision belong
to an input usage. See [story concept usages](story-concept-usages.md) for the
declared model, executable example, validation and migration.

## Relationship to ISO/IEC 11179

This class deliberately generalizes the data element concept in
[ISO/IEC 11179-31:2023][iso-11179], section 3.25. It follows the
distinction between a concept and its representation. In the ISO
model, a data element concept is associated with an object class and
a property, such as Customer and Identifier; a data element provides
a representation through an associated value domain.

The EKG class extends that scope to compound data constructs. A
concept may identify the meaning of a whole entity type or compound
structure, with an entire OWL class or SHACL shape as a manifestation.
This is a broader scope, rather than a claim of formal equivalence to
the ISO model.

[iso-11179]: https://www.iso.org/standard/78925.html

## Manifestations and occurrences

Users and code encounter a concept through its manifestations. The
same customer-identifier concept might appear as the business term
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

`foundIn` links an occurrence to the artifacts in which it was sighted, such
as a dataset, a file, a statement template or a story implementation. The
manifestation's class records how the concept appears there, for example as a
source column or a template placeholder. Within a statement,
`statementPosition` records whether the appearance is a parameter, a projected
result, a graph-template term or a graph-pattern term. The Story Ontology
compares those positions with a story's declared usages. See
[manifestation sightings](manifestation-sightings.md) for an example, a query
and validation.

`occursWithin` links an occurrence to another occurrence directly containing
it in the same source context. This records where an attribute manifestation
was found within a compound manifestation. Several direct containers are
permitted; containment is acyclic and is not transitive. Shared concepts and
manifestations do not inherit those occurrence-specific links. See
[occurrence containment](occurrence-containment.md) for validation, a complete
example and a query relating the attribute and compound meanings.

`SourceCodeIdentifierManifestation` groups programming-language
identifiers. JavaScript, Python and Java identifiers have dedicated
subclasses: `JavaScriptIdentifierManifestation`,
`PythonIdentifierManifestation` and `JavaIdentifierManifestation`.
Use the parent class directly for other programming languages.
Query-language identifiers retain their existing technical types,
such as `CypherIdentifierManifestation`.

For example, a code scanner can trace the Customer ID form field to the Python
variable `customer_id` and identify it as another technical manifestation of
the customer-identifier concept. The scanner records the file and line on
`ex:scannerOccurrence`. A sighting of the same manifestation in a legacy
system keeps its own provenance.

```turtle
@prefix ex: <https://example.org/> .
@prefix ekg-concept: <https://ekgf.org/ontology/concept#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

ex:customerIdentifier
    a ekg-concept:DataElementConcept ;
    ekg-concept:preferredBusinessTerm ex:customerIdentifierTerm ;
    ekg-concept:preferredQueryParameterManifestation ex:customerIdAPI ;
    ekg-concept:hasManifestation ex:customerIdSPARQL, ex:customerIdPython .

ex:customerIdentifierTerm
    a ekg-concept:BusinessTerm ;
    rdfs:label "Customer identifier"@en .

ex:customerIdSPARQL
    a ekg-concept:SPARQLVariableManifestation ;
    ekg-concept:manifestationValue "?customerId" .

ex:customerIdPython
    a ekg-concept:PythonIdentifierManifestation ;
    ekg-concept:manifestationValue "customer_id" .

ex:scannerOccurrence
    a ekg-concept:ManifestationOccurrence ;
    ekg-concept:occurrenceOf ex:customerIdPython ;
    ekg-concept:foundIn ex:customersFile ;
    ekg-concept:sourcePath "customers.py" ;
    ekg-concept:sourceLine 42 .

ex:legacyOccurrence
    a ekg-concept:ManifestationOccurrence ;
    ekg-concept:occurrenceOf ex:customerIdPython ;
    ekg-concept:sourceSystem ex:legacyCustomerSystem .

ex:customerIdAPI
    a ekg-concept:URIParameterManifestation ;
    ekg-concept:manifestationValue "customerId" .
```

`DataElementConcept` has no `skos:Concept` superclass. A SKOS concept
can be linked through a `SKOSConceptManifestation`, just as an OWL
class or SHACL shape can be linked through its respective technical
manifestation. This does not classify the shared concept as any of
those resources or identify it with them.

## Migration from Concept

The formal class IRI changes from `ekg-concept:Concept` to
`ekg-concept:DataElementConcept`. Update stored RDF, SPARQL queries,
SHACL shapes and consumer code that refer to the old class. There is
no alias or equivalence axiom for the retired IRI.

The namespace `https://ekgf.org/ontology/concept#`, preferred prefix
`ekg-concept`, source filename, `ConceptSet`, `ConceptManifestation`
and property names retain the short form. Concept references from story usages
and use cases, class disjointness and the default lifecycle now reference the
new class.

Replace previous ontology graphs when loading this version so the
retired class declarations and the former SKOS superclass axiom in
the persona ontology are removed. The concept ontology supplies the
class definition; the story ontology no longer supplies a separate
definition tied to a business term.
