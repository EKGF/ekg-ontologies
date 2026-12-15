---
title: Story
parent: Illustrated guides
nav_order: 4
permalink: /guides/story/
grapharch:
  subject: urn:ekgf-ontologies:website:guide:story
---
# What does a story promise?

An agent needs to find a customer. The request supplies an identifier, the
response returns a customer, and the lookup checks whether the customer is
active. Each meaning has a role in this interaction.

## What goes in and what comes back?

The identifier is an **input**. The customer is an **output**. The
active-customer check can be a **dependent** use inside the lookup. A separate
usage for each role keeps the input requirements local to this story.

![Find customer owns an input and an output. Each usage refers to the data element that gives it meaning.](../figures/story-roles.svg)

## Can the technology change?

A team can replace a database query with an API proxy while keeping the
business interaction. Each implementation has exactly one owning story.
Follow `implementedBy` backwards to trace either implementation to its owner.

![A query and an API proxy can implement the same Find customer story. Each implementation belongs to one story.](../figures/story-implementations.svg)

## Explore further

Follow [the identifier](../data-elements.md) into code or see [what turns a template into a query](story-impl-sparql.md).

[Read the Story Ontology](https://ekgf.org/ekg-ontologies/spec/main/ekg-story/) · [All illustrated guides](index.md)
