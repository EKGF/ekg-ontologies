# Naming predicates

[Documentation index](../README.md#documentation)

## `is` means yes or no

A predicate whose name starts with `is` suggests a boolean value, as in
`lifecycle:isTerminal true`. Do not use `is` for a link to another resource:

| Not this | This | Because the value is |
| --- | --- | --- |
| `isPartOf` | `partOf` | a use case |
| `isUsedIn` | `usedIn` | a use case |
| `isInvolvedInUseCase` | `involvedInUseCase` | a use case |

The rule works in one direction. A boolean does not need `is`:
`file-system:supportsLinks`, `use-case:canBeRoot` and `story:canHaveStories`
already read as yes or no questions.

These older predicates still break the rule. Renaming them changes published
IRIs, so each needs its own decision. Do not add to this list:

- Persona: `isSubPersonaOf`
- Raw: `isColumnInView`, `isMemberOf`, `isRowInView`, `isViewIn`
- Specification by example: `isDependedOnInState`, `isGivenStateOf`,
  `isGraphInState`, `isUsedInGraph`

`tests/test_naming.py` checks the rule and this list.

## One direction is enough

Define a link in one direction only. An inverse states the same fact twice:

- It ties ontologies closer together than needed.
- A reasoner adds an extra triple for every use of the link.
- Every query and shape has to allow for both directions.

SPARQL and SHACL can follow a link backwards without an inverse, for example with
`^story:playedBy`. Put the link on the side that depends on the other: a story
names its persona, and an outcome names its use case.

These pairs already exist. Removing one changes published IRIs, so each needs its
own decision. Do not add to this table:

| Ontology | Predicate | Inverse |
| --- | --- | --- |
| Concept | `concept` | `hasManifestation` |
| Concept | `usesConcept` | `usedInUseCase` |
| Maturity model | `hasLevel` | `levelInModel` |
| Maturity model | `hasPillar` | `pillarInModel` |
| Outcome | `outcomeLink` | `useCase` |
| Persona | `involvesPersona` | `involvedInUseCase` |
| Persona | `hasInvolvement` | `useCase` |
| Raw | `hasColumn` | `isColumnInView` |
| Raw | `hasView` | `isViewIn` |
| Specification by example | `dataset` | `isDependedOnInState` |
| Specification by example | `given` | `isGivenStateOf` |
| Specification by example | `hasDataset` | `isUsedInGraph` |
| Specification by example | `hasGraph` | `isGraphInState` |
| Specification by example | `hasScenario` | `validates` |
| Specification by example | `storyParametersForScenario` | `when` |
| Story service | `hasParameter` | `parameterFor` |
| Story | `implementationOf` | `implementedBy` |

`tests/test_naming.py` checks this table.

## How the use case links got their names

| Predicate | Meaning | If the use case is deleted | In a drawing of the tree |
| --- | --- | --- | --- |
| `use-case:attachedTo` | any link to a use case | depends on the specific link | |
| `use-case:partOf` | exclusive part; one parent | the part goes too | vertical |
| `story:partOfUseCase` | a story as an exclusive part; one use case | the story goes too | listed with the use case |
| `persona:partOfUseCase` | a persona as an exclusive part; at most one use case | the persona goes too | listed with the use case |
| `use-case:usedIn` | shared; any number | the thing used stays | horizontal, across branches |

- **`partOf` and `usedIn` are siblings.** If `partOf` were a subproperty of
  `usedIn`, a reasoner would derive `usedIn` for every part, and a query for
  `usedIn` could no longer tell shared components from parts.
- **`attachedTo` is their super-property.** Its name claims only that there is a
  link. A project that supports a use case is attached to it, but is not used in
  it.
- **`usedIn` serves use cases and other things alike.** The type of the subject
  says which it is. Separate `usedIn` and `isUsedIn` predicates were easy to
  confuse.
- **`story:partOfUseCase` and `persona:partOfUseCase` are not `partOf`.** `partOf` links use cases to each
  other. If these links were subproperties of it, a reasoner would conclude that
  every story and every persona is a use case.
- **`partOf` decides where a use case is drawn.** A use case is drawn once, under
  its parent. `usedIn` adds a link between branches and moves nothing.
  `UseCaseHorizontalUseShape` rejects a use case that is used in its own
  ancestor or descendant.
