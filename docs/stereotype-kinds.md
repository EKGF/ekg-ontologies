# Kinds of stereotypes

[Documentation index](../README.md#documentation)

A stereotype can be a kind of another stereotype. A Regulatory Report is a kind
of Use Case, and a Key Result is a kind of Objective. This gives two things:

- **A fallback.** A tool that does not know Regulatory Report treats such a use
  case as a Use Case.
- **Rules.** Regulatory Report has the rules of Use Case, such as how it is
  packaged, unless it states its own.

There are two sorts of stereotype, each with its own property:

| Sort | Class | Property | The tops |
| --- | --- | --- | --- |
| Use case stereotypes | `use-case:UseCaseStereoType` | `use-case:subStereoTypeOf` | The nine stereotypes of the Use Case Ontology |
| Outcome stereotypes | `outcome:OutcomeStereoType` | `outcome:subStereoTypeOf` | Theme, Goal, Objective and Benefit |

A stereotype can be a kind of several others. It is always a kind of a
stereotype of its own sort. It keeps its own IRI and has no
[EKGID](ekgid.md).

## Example

```turtle
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix use-case: <https://ekgf.org/ontology/use-case#> .
@prefix outcome: <https://ekgf.org/ontology/outcome#> .
@prefix ex: <https://example.test/> .

ex:RegulatoryReport a owl:NamedIndividual , use-case:UseCaseStereoType ;
    rdfs:label "Regulatory Report"@en ;
    rdfs:comment "A use case that delivers a report to a regulator."@en ;
    use-case:subStereoTypeOf use-case:UseCaseStereoTypeUseCase .

ex:SharedService a owl:NamedIndividual , use-case:UseCaseStereoType ;
    rdfs:label "Shared Service"@en ;
    rdfs:comment "A business capability that is delivered as one use case."@en ;
    use-case:subStereoTypeOf use-case:UseCaseStereoTypeUseCase ,
        use-case:UseCaseStereoTypeBusinessCapability ;
    use-case:canIncludeParts true ;
    use-case:defaultPackaging use-case:PackagingWithParentAndAlone .

ex:KeyResult a owl:NamedIndividual , outcome:OutcomeStereoType ;
    rdfs:label "Key Result"@en ;
    rdfs:comment "A measurable result that shows progress towards an objective."@en ;
    outcome:subStereoTypeOf outcome:OutcomeStereoTypeObjective .
```

Regulatory Report states no rules, so it has those of Use Case: it can include
parts, and its use cases are packaged with their parent only.

Shared Service is a kind of Use Case and of Business Capability. Those two
disagree about both packaging rules, so Shared Service states its own.

## Which rules are inherited

Every rule of a use case stereotype is inherited:

| Rule | Value | Two parents with different values |
| --- | --- | --- |
| `use-case:canIncludeParts` | One boolean | State its own value |
| `use-case:defaultPackaging` | One way of [packaging](use-case-packaging.md) | State its own value |
| `use-case:canBeRoot` | One boolean | State its own value |
| `story:canHaveStories` | One boolean | State its own value |
| `use-case:allowedChildStereoType` | A list | The lists add up |
| `use-case:allowedParentStereoType` | A list | The lists add up |

The label, the description, the slug and the color of a stereotype are its own,
and are not inherited. Outcome stereotypes have no rules yet, so for them only
the fallback applies.

The rules work as follows:

1. **Its own value counts.** A stereotype that states a rule has that value, and
   nothing above it matters for that rule. An own list replaces the inherited
   list; it does not add to it.
2. **Otherwise the nearest value counts.** That is the value of the nearest
   stereotype above it that states the rule. A stereotype that states its own
   value hides the values above it, for everything below it.
3. **Otherwise the rule has no value**, with the meaning that the rule gives to
   that: parts can be included, stories are allowed, there is no default
   packaging and no limit.

A stereotype with two parents can find two nearest values:

- **For a rule with one value, they must be the same.** If they differ, the
  stereotype must state its own value. `UseCaseStereoTypeAgreeingParentsShape`
  reports it otherwise, and `UseCaseStereoTypeAgreeingStorySupportShape` does so
  for `canHaveStories`.
- **A parent that states nothing does not disagree.** Only stated values count.
- **Lists add up**, as they do when several datasets state them.

When one parent is itself a kind of the other, the nearer one counts. The same
holds for two parents with the same grandparent: when one of the two parents
states its own value, that value counts, and not the value of the grandparent
that the other parent passes on.

A limit also accepts kinds. Where a stereotype allows Use Case as a child, a
Regulatory Report is allowed too.

## Finding the rules

This query gives the rules of every stereotype, with the stereotype that states
each value. Run it on the stereotypes together with the Use Case Ontology and
the Story Ontology:

```sparql
PREFIX story: <https://ekgf.org/ontology/story#>
PREFIX use-case: <https://ekgf.org/ontology/use-case#>

SELECT ?stereoType ?rule ?value ?source WHERE {
    ?source ?rule ?value .
    FILTER (?rule IN (use-case:canIncludeParts, use-case:defaultPackaging,
                      use-case:canBeRoot, story:canHaveStories,
                      use-case:allowedChildStereoType, use-case:allowedParentStereoType))
    ?stereoType use-case:subStereoTypeOf* ?source .
    FILTER NOT EXISTS {
        ?stereoType use-case:subStereoTypeOf* ?nearer .
        ?nearer use-case:subStereoTypeOf+ ?source ;
            ?rule ?own .
    }
}
```

A rule with one value gives one row for each stereotype. Two rows with different
values mean that two parents disagree, which the shapes report.

The [packaging guide](use-case-packaging.md) has the query that gives the
packaging of each use case from these rules.

## A tool that does not know a stereotype

A tool uses the nearest stereotypes that it does know. This query gives them for
a tool that knows the stereotypes of the Use Case Ontology only:

```sparql
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX use-case: <https://ekgf.org/ontology/use-case#>

SELECT ?stereoType ?known WHERE {
    ?stereoType use-case:subStereoTypeOf+ ?known .
    ?known rdfs:isDefinedBy <https://ekgf.org/ontology/use-case#> .
    FILTER NOT EXISTS {
        ?stereoType use-case:subStereoTypeOf+ ?nearer .
        ?nearer use-case:subStereoTypeOf+ ?known ;
            rdfs:isDefinedBy <https://ekgf.org/ontology/use-case#> .
    }
}
```

For Regulatory Report it gives Use Case. For Shared Service it gives Use Case and
Business Capability: the tool then chooses how to show such a use case. The
rules do not depend on that choice, because they come from the data and not from
the tool.

A stereotype that is not a kind of any known stereotype gives no row. The tool
then has nothing to fall back on.

## Across organizations

Inside one repository, state `subStereoTypeOf` on the stereotype. When the
general stereotype belongs to another organization, state a claim in a file of
its own: a `use-case:StereoTypeClaim` or an `outcome:StereoTypeClaim`. See
[claims](claims.md).

## Validation

| Shape | Rule |
| --- | --- |
| `UseCaseStereoTypeAcyclicShape` | A use case stereotype must not be a kind of itself, directly or through others. |
| `UseCaseStereoTypeValidParentShape` | A use case stereotype must be a kind of a `UseCaseStereoType` with an IRI. |
| `UseCaseStereoTypeAgreeingParentsShape` | Two parents with different values of `canIncludeParts`, `defaultPackaging` or `canBeRoot` need an own value. |
| `UseCaseStereoTypeAgreeingStorySupportShape` | Two parents with different values of `canHaveStories` need an own value. |
| `OutcomeStereoTypeAcyclicShape` | An outcome stereotype must not be a kind of itself, directly or through others. |
| `OutcomeStereoTypeValidParentShape` | An outcome stereotype must be a kind of an `OutcomeStereoType` with an IRI. |

`UseCaseStereoTypeAgreeingStorySupportShape` is in the Story Ontology, the two
outcome shapes are in the Outcome Ontology, and the others are in the Use Case
Ontology.

The shapes that use a rule follow the same inheritance: `UseCaseIncludedPartShape`,
`UseCaseAllowedChildShape`, `UseCaseAllowedParentShape`, `UseCaseAllowedRootShape`
and `StoryAllowedUseCaseShape`.

The stereotypes, with their parents and their rules, must be in the validated
graph. A stereotype whose parent is not described is reported.

`tests/test_stereotype_kinds.py` runs the example and the queries on this page.
