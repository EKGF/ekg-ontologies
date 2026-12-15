---
title: Annotation
parent: Illustrated guides
nav_order: 16
permalink: /guides/annotation/
grapharch:
  subject: urn:ekgf-ontologies:website:guide:annotation
---
# How can one resource have several display names?

A family browser has room for a short name. A search result needs the full
title. Both can describe the same resource, which keeps its identity wherever
it appears.

![An ontology can have a full English label and a shorter English title for use under a family heading. A slug supplies a readable URL segment. A sort key controls where a resource appears among its siblings.](../figures/annotation-overview.svg)

## Which title should a reader see?

The Commons family heading already tells us which family we are browsing. Here
an editor supplies a shorter title for that context. Each short title carries
a language tag, with at most one per language.

## How does a page get its address and position?

Imagine a list of publication states. The address can use `working-draft`,
while a sort key places this state ahead of later stages. Another lifecycle
can reuse the slug. Use the resource IRI to distinguish the states.

## Explore further

See how [governance](artifact-governance.md) distinguishes a reference’s stable identity from its readable names.

[Read the Annotation Ontology](https://ekgf.org/ekg-ontologies/spec/main/ekg-annotation/) · [All illustrated guides](index.md)
