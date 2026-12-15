---
title: Outcome
parent: Illustrated guides
nav_order: 3
permalink: /guides/outcome/
grapharch:
  subject: urn:ekgf-ontologies:website:guide:outcome
---
# What changes when two teams improve the same result?

Intake staff collect information early. Reviewers spend less time assembling
it. Both teams aim for a shorter case handling time, but each needs to explain
its own contribution.

![One contribution connects Case intake to the shared outcome. Its description explains why collecting details early helps. Two distinct contributions point to the same outcome. A summary can list the outcome without the explanations.](../figures/outcome-overview.svg)

## Where does the explanation belong?

An `OutcomeRelationship` has its own identity. It names one source use case
and one target outcome. The optional description belongs on this relationship,
so a reviewer can change the explanation without changing the outcome.

## How can we see both contributions?

Find the records whose `targetOutcome` is the shared outcome, and read the
`useCase` of each. OWL can derive a direct `hasOutcome` summary for each use case. To explain how each team helps, keep
the two contribution records.

## Explore further

Follow the [use case tree](use-case.md) or run the [worked contribution query](https://github.com/EKGF/ekg-ontologies/blob/main/docs/outcome-relationships.md).

[Read the Outcome Ontology](https://ekgf.org/ekg-ontologies/spec/main/ekg-outcome/) · [All illustrated guides](index.md)
