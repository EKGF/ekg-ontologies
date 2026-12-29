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
| What a check has to say about itself, which is no problem of the data | **This ontology**: `ekg-data-quality:Note` |
| **What kind of problem it is** | **This ontology**, or a constraint component of SHACL where one fits |

## How the pieces fit

- Each kind is a member (`skos:member`) of exactly one **group**, an
  `ekg-data-quality:IssueGroup`, which is a `skos:Collection`. Reports can be
  summed up by group.
- Whether a kind is a contradiction is not a group: every contradiction is in
  the dimension `ldqd:consistency` (`dqv:inDimension`).
- The report is in a named graph of its own. The data it is about points to
  that graph with `dqv:hasQualityMetadata`.
- The report says which run made it with `prov:wasGeneratedBy`, and the run
  says what it read with `prov:used`.

**One input, or several.** When a check reads one distribution, its report is
linked to that distribution. When a check reads several distributions
together, its report is linked to a dataset that names each of them with
`dcat:distribution`. A contradiction may only arise from the combination, so it
does not belong to any one of the distributions.

## Example

`crm.csv` alone has a value outside its datatype. Read together with
`billing.csv`, the two sources disagree about whether two customers are the
same.

```trig
@prefix dcat: <http://www.w3.org/ns/dcat#> .
@prefix dqv: <http://www.w3.org/ns/dqv#> .
@prefix ekg-data-quality: <https://ekgf.org/ontology/data-quality#> .
@prefix ex: <https://example.org/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix sh: <http://www.w3.org/ns/shacl#> .

ex:crm a dcat:Distribution ;
    dcat:downloadURL <https://example.org/files/crm.csv> .

ex:billing a dcat:Distribution ;
    dcat:downloadURL <https://example.org/files/billing.csv> .

ex:crm-quality {
    ex:crm-quality a dqv:QualityMetadata .
    ex:crm dqv:hasQualityMetadata ex:crm-quality .
    ex:crm-report a sh:ValidationReport ;
        sh:conforms false ;
        prov:wasGeneratedBy ex:run-1 ;
        sh:result [
            a sh:ValidationResult ;
            sh:focusNode ex:customer-17 ;
            sh:resultPath ex:age ;
            sh:value "soon" ;
            sh:resultSeverity sh:Violation ;
            sh:sourceConstraintComponent ekg-data-quality:ValueOutsideDatatype
        ] .
    ex:run-1 a prov:Activity ;
        prov:used ex:crm .
}

ex:customers-quality {
    ex:customers-quality a dqv:QualityMetadata .
    ex:customers a dcat:Dataset ;
        dcat:distribution ex:crm , ex:billing ;
        dqv:hasQualityMetadata ex:customers-quality .
    ex:customers-report a sh:ValidationReport ;
        sh:conforms false ;
        prov:wasGeneratedBy ex:run-2 ;
        sh:result [
            a sh:ValidationResult ;
            sh:focusNode ex:customer-17 ;
            sh:resultPath owl:sameAs ;
            sh:value ex:customer-42 ;
            sh:resultSeverity sh:Violation ;
            sh:sourceConstraintComponent ekg-data-quality:SameAndDifferent
        ] .
    ex:run-2 a prov:Activity ;
        prov:used ex:crm , ex:billing .
}
```

This query counts all problems of `crm.csv` by group: those of its own
report, and those of every check that read it together with others. Load the ontology together
with the data.

```sparql
PREFIX dcat: <http://www.w3.org/ns/dcat#>
PREFIX dqv: <http://www.w3.org/ns/dqv#>
PREFIX ex: <https://example.org/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX sh: <http://www.w3.org/ns/shacl#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>

SELECT ?group (COUNT(DISTINCT ?result) AS ?problems)
WHERE {
    GRAPH ?quality {
        ?subject dcat:distribution? ex:crm ;
            dqv:hasQualityMetadata ?quality .
        ?report sh:result ?result .
        ?result sh:sourceConstraintComponent ?kind .
    }
    ?groupIri skos:member ?kind ;
        rdfs:label ?group .
}
GROUP BY ?group
ORDER BY ?group
```

| group | problems |
| --- | --- |
| Equality and difference | 1 |
| Values and datatypes | 1 |

## Notes about the check

A check can also have something to say about itself, such as that no rule reads
a statement. That is no problem of the data, and in SHACL every
`sh:ValidationResult` of a report can make `sh:conforms` false. So such a
finding is an `ekg-data-quality:Note`, another kind of `sh:AbstractResult`. The
report has it with `ekg-data-quality:note`, and not with `sh:result`. A note has
the same properties as a result, but no severity:

```turtle
ex:report a sh:ValidationReport ;
    sh:conforms true ;
    ekg-data-quality:note [
        a ekg-data-quality:Note ;
        sh:focusNode ex:Narcissist ;
        sh:value owl:hasSelf ;
        sh:resultMessage "2 statements with owl:hasSelf are not used by the selected rules." ;
        sh:sourceConstraintComponent ekg-data-quality:StatementWithoutEffect
    ] .
```

A tool that knows only SHACL follows `sh:result` and sees the results alone.

## Kinds of issue

Each kind is in one group, shown by the headings below. The contradictions
are in the W3C dimension *consistency*, a malformed list is in *syntactic
validity*, and undeclared personal data is in *security*. `UncheckedLiteral` and
`StatementWithoutEffect` have no dimension, because they are limits of the check
and not flaws of the data. `RuleOverturnedByLaterFacts` and `RulesMayNotEnd` have
none either, because they are about the rules.

A literal with an invalid lexical form, such as `"abc"^^xsd:integer`, is not
in these tables: SHACL already has `sh:DatatypeConstraintComponent` for it.

### Values and datatypes

Group `ekg-data-quality:ValuesAndDatatypes`.

| Kind | What is wrong | OWL 2 RL rules |
| --- | --- | --- |
| `ValueOutsideDatatype` | A value is required to be in a datatype, but is not in it. For example, a property has the range xsd:integer and its value is "soon". | [dt-not-type](https://www.w3.org/TR/owl2-profiles/#dt-not-type) |
| `DatatypeUsedAsValue` | A datatype itself is stated or derived to be a value of a datatype. For example, xsd:integer is said to be of type xsd:string. | – |
| `FalseDatatypeInclusion` | A datatype is stated or derived to be a subclass of another datatype that lacks some of its values. For example, xsd:string is said to be a subclass of xsd:integer. | – |
| `NoCommonDatatypeValue` | A resource is required to be in several datatypes that have no value in common, so no value can satisfy them all. | – |

### Equality and difference

Group `ekg-data-quality:EqualityAndDifference`.

| Kind | What is wrong | OWL 2 RL rules |
| --- | --- | --- |
| `SameAndDifferent` | Two names are stated or derived to mean the same thing and also to mean different things. For example, one source links two customer records with owl:sameAs and another source separates them with owl:differentFrom. | [eq-diff1](https://www.w3.org/TR/owl2-profiles/#eq-diff1), [eq-diff2](https://www.w3.org/TR/owl2-profiles/#eq-diff2), [eq-diff3](https://www.w3.org/TR/owl2-profiles/#eq-diff3) |
| `EqualLiteralsWithDifferentValues` | Two literals with different values are stated or derived to be the same. For example, a property that can have only one value has both 41 and 42. | [eq-diff1](https://www.w3.org/TR/owl2-profiles/#eq-diff1) |
| `EqualTermsWithFixedMeanings` | Two terms that RDF gives a fixed meaning of their own are stated or derived to be the same, such as two terms of the RDF vocabulary. | – |
| `UnresolvedContradictions` | Statements that make a set of names equal contradict each other, and there are too many names to find out which statements are at fault. At least one contradiction exists; the issue does not say which. | – |

### Membership of classes

Group `ekg-data-quality:ClassMembership`.

| Kind | What is wrong | OWL 2 RL rules |
| --- | --- | --- |
| `MemberOfDisjointClasses` | Something is a member of two classes that cannot share members. For example, Tom is both a cat and a dog, and the ontology says that nothing is both. | [cax-dw](https://www.w3.org/TR/owl2-profiles/#cax-dw), [cax-adc](https://www.w3.org/TR/owl2-profiles/#cax-adc) |
| `MemberOfClassAndComplement` | Something is a member of a class and also of the class of everything that is not in it, stated with owl:complementOf. | [cls-com](https://www.w3.org/TR/owl2-profiles/#cls-com) |
| `MemberOfNothing` | Something is a member of owl:Nothing, the class that has no members. The cause is usually a class defined in a way that nothing can satisfy. | [cls-nothing2](https://www.w3.org/TR/owl2-profiles/#cls-nothing2) |

### Use of properties

Group `ekg-data-quality:PropertyUse`.

| Kind | What is wrong | OWL 2 RL rules |
| --- | --- | --- |
| `IrreflexivePropertyWithSelf` | Something is related to itself by a property that can only relate different things. For example, a person is their own parent. | [prp-irp](https://www.w3.org/TR/owl2-profiles/#prp-irp) |
| `AsymmetricPropertyBothWays` | Two things are related in both directions by a property that can only hold in one. For example, A is the parent of B and B is the parent of A. | [prp-asyp](https://www.w3.org/TR/owl2-profiles/#prp-asyp) |
| `DisjointPropertiesSharePair` | The same two things are related by two properties that exclude each other. For example, A is both the parent and the spouse of B. | [prp-pdw](https://www.w3.org/TR/owl2-profiles/#prp-pdw), [prp-adp](https://www.w3.org/TR/owl2-profiles/#prp-adp) |
| `DeniedStatementHolds` | A statement is stated or derived, while a negative property assertion says that it is not true. | [prp-npa1](https://www.w3.org/TR/owl2-profiles/#prp-npa1), [prp-npa2](https://www.w3.org/TR/owl2-profiles/#prp-npa2) |
| `ValueWhereNoneAllowed` | Something has a value for a property that may have none for members of its class, because the maximum is zero. | [cls-maxc1](https://www.w3.org/TR/owl2-profiles/#cls-maxc1), [cls-maxqc1](https://www.w3.org/TR/owl2-profiles/#cls-maxqc1), [cls-maxqc2](https://www.w3.org/TR/owl2-profiles/#cls-maxqc2) |

### Structure of the data

Group `ekg-data-quality:Structure`.

| Kind | What is wrong | OWL 2 RL rules |
| --- | --- | --- |
| `MalformedList` | An OWL construct such as `owl:unionOf` or `owl:propertyChainAxiom` needs an RDF list, and the list is broken: an item or the end is missing, a cell has several items or several next cells, or the list leads back into itself. For example, the last cell of a union of classes has no `rdf:rest`. A reasoner cannot tell what the complete list was, so conclusions can be missing. | – |

### Rules

Group `ekg-data-quality:Rules`.

| Kind | What is wrong | OWL 2 RL rules |
| --- | --- | --- |
| `RuleOverturnedByLaterFacts` | A rule drew a conclusion because something was absent, or because a group of facts was complete, and facts inferred later changed that. The conclusion can be wrong. For example, a rule says that Bob has no manager, and a later rule infers that Bob has one. It has no quality dimension, because it is a problem of how the rules work together and not a flaw of the data. | – |
| `RulesMayNotEnd` | A rule can give itself new values again and again, or several rules can do so together, such as a rule that counts its own results. Unless a condition or the data stops them, the run does not end. For example, a rule states how many statements there are about a customer, and that number is one more statement about the customer. A check that finds such rules before they run reports them as a note, because they may still come to an end. It has no quality dimension, because it is about how the rules work together and not a flaw of the data. | – |

### Personal data

Group `ekg-data-quality:PersonalData`.

| Kind | What is wrong | OWL 2 RL rules |
| --- | --- | --- |
| `UndeclaredPersonalData` | The data appears to contain personal data, such as an email address, a bank account number or a user name in a file path, and no description of the dataset says so. This is a suspicion based on the form of the values, not proof. A report should name the kind of data and where it is, and not repeat the value. | – |

### Limits of the check

Group `ekg-data-quality:CheckLimits`.

| Kind | What is wrong | OWL 2 RL rules |
| --- | --- | --- |
| `UncheckedLiteral` | A literal was not checked against its datatype, for example because it is too large for the memory the check may use. This says nothing about whether the literal is valid. It has no quality dimension, because it is a limit of the check and not a flaw of the data. | – |
| `StatementWithoutEffect` | An OWL or SHACL statement had no effect on the result, because the check did not use it. For example, none of the rules reads `owl:hasSelf`, the check was run without the rules that read `owl:TransitiveProperty`, or the check did not follow a `sh:shapesGraph` link to other shapes. This says nothing about whether the statement is right. It has no quality dimension, because it is a limit of the check and not a flaw of the data. | – |

## Your own kinds

A tool can define more kinds in its own namespace, as instances of
`ekg-data-quality:IssueKind`. Each needs a label, an explanation and exactly
one group, which `ekg-data-quality:IssueKindShape` checks. A tool can use the
groups of this ontology or define an `ekg-data-quality:IssueGroup` of its own.
