---
title: SPARQL Story Implementation
parent: Illustrated guides
nav_order: 8
permalink: /guides/story-impl-sparql/
grapharch:
  subject: urn:ekgf-ontologies:website:guide:story-impl-sparql
---
# What turns a template into a SPARQL query?

Imagine a lookup template with the placeholder `$m`. It looks like a SPARQL
variable. Its role depends on the declared source language and how the
implementation processes it.

![The lookup implementation selects both a statement template and a renderer for that template. The template declares Python string.Template syntax. The selected renderer must support that same language profile.](../figures/story-impl-sparql-overview.svg)

## What does the implementation select?

An implementation with direct SPARQL can supply the query text or file. A
template implementation points to a document and a renderer. Keeping them
separate lets the application that runs the story check the selected renderer
first.

## Does the renderer understand this template?

Read both arrows upwards. A template declares exactly one language profile. A
renderer can support several. In this example `$m` is a placeholder. Validate
and serialize the supplied RDF term for its position, then parse the rendered
SPARQL before execution.

## Explore further

See [the story’s declared inputs](story.md) and the [template processing contract](https://github.com/EKGF/ekg-ontologies/blob/main/docs/story-data-element-usages.md#template-processing-contract).

[Read the SPARQL Story Implementation Ontology](https://ekgf.org/ekg-ontologies/spec/main/ekg-story-impl-sparql/) · [All illustrated guides](index.md)
