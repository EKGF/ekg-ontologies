# Personas play stories

[Documentation index](../README.md#documentation)

A persona takes part in a use case by playing its stories. This is the normal reason
for an [involvement](persona-involvement.md), which is the main link between the two:

| Question | Link |
| --- | --- |
| What does the persona do, and where? | `story:playedBy` a persona, and `story:partOfUseCase` a use case |
| In which use cases is the persona involved? | `persona:UseCaseInvolvement`, see [Personas in use cases](persona-involvement.md) |
| Where is the persona defined? | `persona:partOfUseCase`, see [Own and inherit personas](persona-ownership.md) |

If the persona is an agent, the agent sees these stories as the
[tools it can use](#stories-are-the-tools-of-an-agent).

## Example

```turtle
@prefix persona: <https://ekgf.org/ontology/persona#> .
@prefix story: <https://ekgf.org/ontology/story#> .
@prefix use-case: <https://ekgf.org/ontology/use-case#> .
@prefix ex: <https://example.test/> .

<urn:uuid:01942b6e-7c1a-768b-8a9b-33ad38d5d458> a use-case:UseCase .  # Banking
<urn:uuid:01942b6e-7c1a-733e-8c8d-9d589c9ec5ec> a use-case:UseCase ;  # Lending
    use-case:partOf <urn:uuid:01942b6e-7c1a-768b-8a9b-33ad38d5d458> .  # Banking
<urn:uuid:01942b6e-7c1a-740d-8508-b33bd0a9425b> a use-case:UseCase ;  # Loan approval
    use-case:partOf <urn:uuid:01942b6e-7c1a-733e-8c8d-9d589c9ec5ec> .  # Lending

<urn:uuid:01942b6e-7c1a-72fd-8c01-77057d3a5c6c> a persona:Persona ;  # Employee
    persona:partOfUseCase <urn:uuid:01942b6e-7c1a-768b-8a9b-33ad38d5d458> .  # Banking
<urn:uuid:01942b6e-7c1a-72d7-8099-9ae1805e4bce> a persona:Persona ;  # Reviewer
    persona:partOfUseCase <urn:uuid:01942b6e-7c1a-733e-8c8d-9d589c9ec5ec> ;  # Lending
    persona:isSubPersonaOf <urn:uuid:01942b6e-7c1a-72fd-8c01-77057d3a5c6c> .  # Employee
<urn:uuid:01942b6e-7c1a-7be8-8900-6079ed18bc45> a persona:Persona ;  # Senior reviewer
    persona:partOfUseCase <urn:uuid:01942b6e-7c1a-740d-8508-b33bd0a9425b> ;  # Loan approval
    persona:isSubPersonaOf <urn:uuid:01942b6e-7c1a-72d7-8099-9ae1805e4bce> .  # Reviewer

<urn:uuid:01942b6e-7c1a-765f-8e67-08b0cd18fbbe> a story:Story ;  # Report conflict
    story:partOfUseCase <urn:uuid:01942b6e-7c1a-768b-8a9b-33ad38d5d458> ;  # Banking
    story:playedBy <urn:uuid:01942b6e-7c1a-72fd-8c01-77057d3a5c6c> .  # Employee
<urn:uuid:01942b6e-7c1a-75f6-8ccd-be30d19b16d8> a story:Story ;  # Review application
    story:partOfUseCase <urn:uuid:01942b6e-7c1a-733e-8c8d-9d589c9ec5ec> ;  # Lending
    story:playedBy <urn:uuid:01942b6e-7c1a-72d7-8099-9ae1805e4bce> .  # Reviewer
<urn:uuid:01942b6e-7c1a-7017-8d46-ee9517614e8d> a story:Story ;  # Approve loan
    story:partOfUseCase <urn:uuid:01942b6e-7c1a-740d-8508-b33bd0a9425b> ;  # Loan approval
    story:playedBy <urn:uuid:01942b6e-7c1a-7be8-8900-6079ed18bc45> .  # Senior reviewer

ex:employeeInBanking a persona:UseCaseInvolvement ;
    persona:involvedPersona <urn:uuid:01942b6e-7c1a-72fd-8c01-77057d3a5c6c> ;  # Employee
    persona:useCase <urn:uuid:01942b6e-7c1a-768b-8a9b-33ad38d5d458> .  # Banking
ex:reviewerInLending a persona:UseCaseInvolvement ;
    persona:involvedPersona <urn:uuid:01942b6e-7c1a-72d7-8099-9ae1805e4bce> ;  # Reviewer
    persona:useCase <urn:uuid:01942b6e-7c1a-733e-8c8d-9d589c9ec5ec> .  # Lending
ex:seniorReviewerInLoanApproval a persona:UseCaseInvolvement ;
    persona:involvedPersona <urn:uuid:01942b6e-7c1a-7be8-8900-6079ed18bc45> ;  # Senior reviewer
    persona:useCase <urn:uuid:01942b6e-7c1a-740d-8508-b33bd0a9425b> .  # Loan approval
```

## Who can play a story

A story names the persona that is needed *at least*. A more specific persona can
play it too. In the example, a Senior Reviewer approves loans, and can also review
applications and report a conflict. A Reviewer cannot approve loans.

This query finds every story that `?persona` can play:

```sparql
PREFIX persona: <https://ekgf.org/ontology/persona#>
PREFIX story: <https://ekgf.org/ontology/story#>

SELECT DISTINCT ?story ?useCase WHERE {
    ?persona persona:isSubPersonaOf* ?required .
    ?story story:playedBy ?required ;
        story:partOfUseCase ?useCase .
}
```

## Stories are the tools of an agent

If the persona is an agent, such as an AI agent, the query above returns its
list of tools. The definition of a story describes the tool, its input data
elements are the parameters, and its output data elements are the result. There
is no separate list of tools to maintain, and an agent sees only the stories
that its persona can play.

## Stories are the normal reason for an involvement

A persona that plays a story is involved in the use case of that story. A reasoner
that supports OWL property chains derives
from it that the persona Reviewer is involved (`persona:involvedInUseCase`) in the
use case Lending.

Record the involvement itself as a
[`persona:UseCaseInvolvement`](persona-involvement.md). It is the main link between a
persona and a use case, and the place that security roles refer to. A data quality
check reports where it is missing, and
[a query](persona-involvement.md#create-the-missing-involvements) creates it.

Nothing is derived for the more specific personas that could play the story: being
able to play it does not mean that they do.

A persona can also be involved without a story, such as someone who is asked for an
approval in a workflow. See
[stakeholders in the background](persona-involvement.md#stakeholders-in-the-background).

## Validation

`StoryAvailablePersonaShape` in the [Story Ontology](../ekgf-story.ttl) reports, as a
Warning, a story that is played by a persona that its use case neither owns nor
inherits. The data is accepted. A persona without an owner is not checked. See
[all exceptions that are reported](persona-involvement.md#exceptions-are-accepted-and-reported).

`tests/test_persona_stories.py` runs the example and the query on this page.
