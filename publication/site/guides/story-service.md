---
title: Story Service
parent: Illustrated guides
nav_order: 8
permalink: /guides/story-service/
grapharch:
  subject: urn:ekgf-ontologies:website:guide:story-service
---
# How does a story become a service call?

A client requests a customer record. The story defines what the client needs.
The service runs an implementation, and the parameter and result descriptions
tell us how the call connects to the story.

![Find customer points to its service. A SPARQL result description points back to the story that produces the rows. The customerId parameter belongs to the lookup statement and also identifies the Find customer story.](../figures/story-service-overview.svg)

## Which service runs the lookup?

Start with the story to find the service through `providedBy`. Starting with
the result description, follow `resultFor` in the opposite direction to find
the business interaction that produced it.

## Which statement takes this parameter?

A parameter describes a technical binding. `parameterFor` identifies its one
statement, while `on` points to the story. To decide whether the caller must
supply the identifier, inspect the story input’s mandatory and server-provided
flags.

## Explore further

Compare the [story’s declared inputs](story.md) with the [SPARQL implementation](story-impl-sparql.md).

[Read the Story Service Ontology](https://ekgf.org/ekg-ontologies/spec/main/ekg-story-service/) · [All illustrated guides](index.md)
