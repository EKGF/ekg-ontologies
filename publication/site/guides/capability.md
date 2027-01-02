---
title: Capability
parent: Illustrated guides
nav_order: 6
permalink: /guides/capability/
grapharch:
  subject: urn:ekgf-ontologies:website:guide:capability
---
# What can the business do?

A team says it can share data through a marketplace. Another team describes
the more specific work of designing and managing data products. The vocabulary
gives these examples distinct classifications.

![Data sharing and marketplace is a Capability. Designing and managing data products is a SubCapability. A capability describes an ability. A domain describes a subject area. The vocabulary supplies no link assigning the ability to a domain.](../figures/capability-overview.svg)

## How are the two examples classified?

The ontology calls the second example **Designing and managing data
products**. Read down each column to its declared type. The names suggest a
connection. The model leaves the parent relationship open, so a query for
instances of `Capability` alone can miss the second example.

## Where would a subject area fit?

Suppose a team proposes **Data management** as a domain. It can describe the
domain and the ability separately. Assigning the ability to that domain would
require an additional modeling decision.

## Explore further

Compare the [maturity model](maturity-model.md), which has a separate vocabulary for assessment.

[Read the Capability Ontology](https://ekgf.org/ekg-ontologies/spec/main/ekg-capability/) · [All illustrated guides](index.md)
