# Data quality issues

[Documentation index](../README.md#documentation)

The [Data Quality Ontology](../ekgf-data-quality.ttl), `ekg-data-quality`,
names the kinds of problem that reasoners, validators and data converters find
in data. With shared names, the reports of different tools can be combined
and queried together.

## What comes from where

| To say | Use |
| --- | --- |
| Which thing, property and value have the problem, and how serious it is | A SHACL validation report |
| Which tool found it, when, and in which input | PROV |
| Which graph has the statements about the quality of a dataset | `dqv:hasQualityMetadata` |
| Which aspect of quality it is about | `dqv:inDimension`, with the [W3C dimensions](https://www.w3.org/2016/05/ldqd) |
| **What kind of problem it is** | **This ontology**, or a constraint component of SHACL where one fits |

## Example

Two sources disagree about whether two customer records are the same. The
report is in a named graph of its own, and the dataset points to it.

```trig
@prefix dcat: <http://www.w3.org/ns/dcat#> .
@prefix dqv: <http://www.w3.org/ns/dqv#> .
@prefix ekg-data-quality: <https://ekgf.org/ontology/data-quality#> .
@prefix ex: <https://example.org/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix sh: <http://www.w3.org/ns/shacl#> .

ex:quality {
    ex:customers a dcat:Dataset ;
        dqv:hasQualityMetadata ex:quality .
    ex:quality a dqv:QualityMetadata .

    ex:report a sh:ValidationReport ;
        sh:conforms false ;
        sh:result ex:result-1 .

    ex:result-1 a sh:ValidationResult ;
        sh:focusNode ex:customer-17 ;
        sh:resultPath owl:sameAs ;
        sh:value ex:customer-42 ;
        sh:resultSeverity sh:Violation ;
        sh:sourceConstraintComponent ekg-data-quality:SameAndDifferent ;
        sh:resultMessage "These two are stated to be both the same and different."@en .
}
```

This query lists all issues with an explanation. Load the ontology together
with the report:

```sparql
PREFIX dqv: <http://www.w3.org/ns/dqv#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX sh: <http://www.w3.org/ns/shacl#>

SELECT ?thing ?value ?problem ?explanation ?dimension
WHERE {
    GRAPH ?quality {
        ?result sh:focusNode ?thing ;
            sh:sourceConstraintComponent ?kind .
        OPTIONAL { ?result sh:value ?value }
    }
    ?kind rdfs:label ?problem ;
        rdfs:comment ?explanation .
    OPTIONAL { ?kind dqv:inDimension ?dimension }
}
```

## Kinds of issue

The contradictions are in the W3C dimension *consistency*, and undeclared
personal data is in *security*. `UncheckedLiteral` has no dimension, because it
is a limit of the check and not a flaw of the data.

A literal with an invalid lexical form, such as `"abc"^^xsd:integer`, is not
in these tables: SHACL already has `sh:DatatypeConstraintComponent` for it.

### Values and datatypes

| Kind | What is wrong | OWL 2 RL rules |
| --- | --- | --- |
| `ValueOutsideDatatype` | A value is required to be in a datatype, but is not in it. For example, a property has the range xsd:integer and its value is "soon". | [dt-not-type](https://www.w3.org/TR/owl2-profiles/#dt-not-type) |
| `DatatypeUsedAsValue` | A datatype itself is stated or derived to be a value of a datatype. For example, xsd:integer is said to be of type xsd:string. | – |
| `FalseDatatypeInclusion` | A datatype is stated or derived to be a subclass of another datatype that lacks some of its values. For example, xsd:string is said to be a subclass of xsd:integer. | – |
| `NoCommonDatatypeValue` | A resource is required to be in several datatypes that have no value in common, so no value can satisfy them all. | – |
| `UncheckedLiteral` | A literal was not checked against its datatype, for example because it is too large for the memory the check may use. This says nothing about whether the literal is valid. It has no quality dimension, because it is a limit of the check and not a flaw of the data. | – |

### Equality and difference

| Kind | What is wrong | OWL 2 RL rules |
| --- | --- | --- |
| `SameAndDifferent` | Two names are stated or derived to mean the same thing and also to mean different things. For example, one source links two customer records with owl:sameAs and another source separates them with owl:differentFrom. | [eq-diff1](https://www.w3.org/TR/owl2-profiles/#eq-diff1), [eq-diff2](https://www.w3.org/TR/owl2-profiles/#eq-diff2), [eq-diff3](https://www.w3.org/TR/owl2-profiles/#eq-diff3) |
| `EqualLiteralsWithDifferentValues` | Two literals with different values are stated or derived to be the same. For example, a property that can have only one value has both 41 and 42. | [eq-diff1](https://www.w3.org/TR/owl2-profiles/#eq-diff1) |
| `EqualTermsWithFixedMeanings` | Two terms that RDF gives a fixed meaning of their own are stated or derived to be the same, such as two terms of the RDF vocabulary. | – |
| `UnresolvedContradictions` | Statements that make a set of names equal contradict each other, and there are too many names to find out which statements are at fault. At least one contradiction exists; the issue does not say which. | – |

### Membership of classes

| Kind | What is wrong | OWL 2 RL rules |
| --- | --- | --- |
| `MemberOfDisjointClasses` | Something is a member of two classes that cannot share members. For example, Tom is both a cat and a dog, and the ontology says that nothing is both. | [cax-dw](https://www.w3.org/TR/owl2-profiles/#cax-dw), [cax-adc](https://www.w3.org/TR/owl2-profiles/#cax-adc) |
| `MemberOfClassAndComplement` | Something is a member of a class and also of the class of everything that is not in it, stated with owl:complementOf. | [cls-com](https://www.w3.org/TR/owl2-profiles/#cls-com) |
| `MemberOfNothing` | Something is a member of owl:Nothing, the class that has no members. The cause is usually a class defined in a way that nothing can satisfy. | [cls-nothing2](https://www.w3.org/TR/owl2-profiles/#cls-nothing2) |

### Use of properties

| Kind | What is wrong | OWL 2 RL rules |
| --- | --- | --- |
| `IrreflexivePropertyWithSelf` | Something is related to itself by a property that can only relate different things. For example, a person is their own parent. | [prp-irp](https://www.w3.org/TR/owl2-profiles/#prp-irp) |
| `AsymmetricPropertyBothWays` | Two things are related in both directions by a property that can only hold in one. For example, A is the parent of B and B is the parent of A. | [prp-asyp](https://www.w3.org/TR/owl2-profiles/#prp-asyp) |
| `DisjointPropertiesSharePair` | The same two things are related by two properties that exclude each other. For example, A is both the parent and the spouse of B. | [prp-pdw](https://www.w3.org/TR/owl2-profiles/#prp-pdw), [prp-adp](https://www.w3.org/TR/owl2-profiles/#prp-adp) |
| `DeniedStatementHolds` | A statement is stated or derived, while a negative property assertion says that it is not true. | [prp-npa1](https://www.w3.org/TR/owl2-profiles/#prp-npa1), [prp-npa2](https://www.w3.org/TR/owl2-profiles/#prp-npa2) |
| `ValueWhereNoneAllowed` | Something has a value for a property that may have none for members of its class, because the maximum is zero. | [cls-maxc1](https://www.w3.org/TR/owl2-profiles/#cls-maxc1), [cls-maxqc1](https://www.w3.org/TR/owl2-profiles/#cls-maxqc1), [cls-maxqc2](https://www.w3.org/TR/owl2-profiles/#cls-maxqc2) |

### Personal data

| Kind | What is wrong | OWL 2 RL rules |
| --- | --- | --- |
| `UndeclaredPersonalData` | The data appears to contain personal data, such as an email address, a bank account number or a user name in a file path, and no description of the dataset says so. This is a suspicion based on the form of the values, not proof. A report should name the kind of data and where it is, and not repeat the value. | – |

## Your own kinds

A tool can define more kinds in its own namespace, as instances of
`ekg-data-quality:IssueKind`. Each needs a label and an explanation, which
`ekg-data-quality:IssueKindShape` checks.
