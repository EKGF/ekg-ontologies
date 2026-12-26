# What a story contributes to an outcome

[Documentation index](../README.md#documentation)

A story reads "As a *persona*, I want *story*, so that *outcome*". An outcome such as
"Operational efficiency" is broad, and many stories share it. An
`outcome:OutcomeContribution` says what this one story adds to it:

> As a KYC analyst, I want to see a customer in one view, so that we spend less time
> on manual reviews (Operational efficiency).

| Property | Meaning |
| --- | --- |
| `story:outcomeContribution` | A contribution of this story. Any number. |
| `outcome:targetOutcome` | The one outcome it contributes to. |
| `outcome:soThat` | Optional clause after "so that". At most one per language. |
| `outcome:contributionDescription` | Optional longer explanation. |
| `story:contributesTo` | The short form: a direct link from the story to an outcome. |

Write `soThat` without "so that" and without a final full stop, because the sentence
adds them.

A contribution belongs to exactly one story, so two stories never share one. They
share the outcome. The contribution can be a blank node or have any IRI. The
contribution of a use case is an
[outcome relationship](outcome-relationships.md), a subclass with its own rules.

## Example

```turtle
@prefix outcome: <https://ekgf.org/ontology/outcome#> .
@prefix persona: <https://ekgf.org/ontology/persona#> .
@prefix story: <https://ekgf.org/ontology/story#> .
@prefix use-case: <https://ekgf.org/ontology/use-case#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix ex: <https://example.test/> .

ex:operationalEfficiency a outcome:Outcome ;
    rdfs:label "Operational efficiency"@en .
ex:customerTrust a outcome:Outcome ;
    rdfs:label "Customer trust"@en .

ex:customerReview a use-case:UseCase ;
    rdfs:label "Customer review"@en ;
    outcome:hasOutcome ex:operationalEfficiency , ex:customerTrust .

ex:kycAnalyst a persona:Persona ;
    rdfs:label "KYC analyst"@en .
ex:kycAnalystInCustomerReview a persona:UseCaseInvolvement ;
    persona:involvedPersona ex:kycAnalyst ;
    persona:useCase ex:customerReview .

# With a phrase, and with a second contribution that has none.
ex:seeCustomer a story:Story ;
    rdfs:label "see a customer in one view"@en ;
    story:partOfUseCase ex:customerReview ;
    story:playedBy ex:kycAnalyst ;
    story:outcomeContribution [
        a outcome:OutcomeContribution ;
        outcome:targetOutcome ex:operationalEfficiency ;
        outcome:soThat "we spend less time on manual reviews"@en ,
            "we minder tijd kwijt zijn aan handmatige controles"@nl
    ] , [
        a outcome:OutcomeContribution ;
        outcome:targetOutcome ex:customerTrust
    ] .

# The short form.
ex:recordDecision a story:Story ;
    rdfs:label "record my decision"@en ;
    story:partOfUseCase ex:customerReview ;
    story:playedBy ex:kycAnalyst ;
    story:contributesTo ex:operationalEfficiency .
```

## Both forms are valid

Use `contributesTo` when there is nothing to add to the outcome itself. A reasoner that
supports OWL property chains derives `contributesTo` from each contribution, so do not
state both for the same outcome. It never derives a contribution from `contributesTo`.

A query must read both forms, because the data may not have been through a reasoner:

```sparql
PREFIX outcome: <https://ekgf.org/ontology/outcome#>
PREFIX story: <https://ekgf.org/ontology/story#>

SELECT DISTINCT ?story ?outcome ?soThat WHERE {
    {
        ?story story:outcomeContribution ?contribution .
        ?contribution outcome:targetOutcome ?outcome .
        OPTIONAL {
            ?contribution outcome:soThat ?soThat .
            FILTER (LANG(?soThat) IN ("en", ""))
        }
    } UNION {
        ?story story:contributesTo ?outcome .
        FILTER NOT EXISTS {
            ?story story:outcomeContribution/outcome:targetOutcome ?outcome .
        }
    }
}
```

The filter leaves out a `contributesTo` link that repeats a contribution, whether it was
derived or stated. If only the outcomes matter, the property path
`story:contributesTo|(story:outcomeContribution/outcome:targetOutcome)` is enough.

## Validation

| Shape | Rule |
| --- | --- |
| `outcome:OutcomeContributionShape` | One outcome, nonblank texts, and at most one phrase per language. |
| `outcome:OutcomeContributionWordingShape` | Warning: the phrase starts with "so that" or ends with a full stop. It knows the English words only. |
| `story:StoryOutcomeContributionShape` | The contribution belongs to exactly one story, or to a use case. |
| `story:StoryAvailableOutcomeShape` | Warning: the outcome is not one of the story's use case or of a use case above it. |

The last rule counts outcomes stated with `outcome:hasOutcome` and with an outcome
relationship. It checks contributions, not the short form. To avoid false warnings when
only part of the data is loaded, it does nothing unless the use case and every use case
above it have an `rdfs:label`, and at least one of them states an outcome. If the
outcomes of these use cases are in several files, load all of them.

A SHACL report with only warnings still says that the data does not conform. Use
`pyshacl --allow-warnings` to fail on violations only.

Validate before OWL identity reasoning. OWL can conclude that two outcomes of one
contribution are the same outcome, where SHACL reports a mistake.

`tests/test_outcome_contributions.py` runs the example and the query on this page.
