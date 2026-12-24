---
title: DataOps
parent: Illustrated guides
nav_order: 12
permalink: /guides/dataops/
grapharch:
  subject: urn:ekgf-ontologies:website:guide:dataops
---
# How did this graph get here?

A reviewer sees a graph of customer records and asks which load produced it.
Start with the single-graph dataset, find its load request and follow that
request to the pipeline.

![The load request identifies the source RDF file and the graph that should receive its data. The staging dataset points to its load request. The request belongs to the nightly pipeline.](../figures/dataops-overview.svg)

## What did the pipeline try to load?

Suppose the nightly pipeline reads an RDF file into a staging graph. The
request records two addresses as `xsd:anyURI` literals. The source tells us
where the input came from. The graph identifies the destination.

## Which pipeline made the dataset?

Read from the single-graph dataset on the left to the request, then down to
its pipeline. The request can be queued, loading, finished or failed. A
pipeline can later assemble several single-graph datasets into a multi-graph
dataset.

## Explore further

Look at [raw capture](raw.md) for the source values and [lifecycles](lifecycle.md) for execution history.

[Read the DataOps Ontology](https://ekgf.org/ekg-ontologies/spec/main/ekg-dataops/) · [All illustrated guides](index.md)
