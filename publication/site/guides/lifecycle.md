---
title: Lifecycle
parent: Illustrated guides
nav_order: 20
permalink: /guides/lifecycle/
grapharch:
  subject: urn:ekgf-ontologies:website:guide:lifecycle
---
# How did a task reach its current state?

A task was queued and is now running. To explain what happened, distinguish
the allowed move in the execution lifecycle from the record of this particular
task making that move.

## Which move is permitted?

Read both links from the transition. `fromState` names the starting state and
`toState` names the permitted destination. The rule alone tells us nothing
about when any task started.

![The execution lifecycle permits a transition from Queued to Running. The same rule can apply to many tasks.](../figures/lifecycle-transition.svg)

## Which move actually happened?

Follow `inState` to the current `StateTransition` occurrence. Each record
points to a reusable state through `currentState`. Follow
`priorStateTransition` backwards for history. A later return to Queued would
create a fresh record.

![The task points to its latest state record. That record identifies Running and links back to the earlier record for Queued.](../figures/lifecycle-history.svg)

## Explore further

See [the lifecycle registry and history examples](https://github.com/EKGF/ekg-ontologies/blob/main/docs/lifecycles.md) or [trace a pipeline load](dataops.md).

[Read the Lifecycle Ontology](https://ekgf.org/ekg-ontologies/spec/main/ekg-lifecycle/) · [All illustrated guides](index.md)
