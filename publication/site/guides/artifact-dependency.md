---
title: Artifact Dependency
parent: Illustrated guides
nav_order: 17
permalink: /guides/artifact-dependency/
grapharch:
  subject: urn:ekgf-ontologies:website:guide:artifact-dependency
---
# Why does one ontology need another?

The Story Ontology imports the Data Element Ontology. A maintainer investigating
a missing dependency needs two answers. What in the source establishes the
dependency? Can this workspace resolve it?

## What is the evidence?

Give the dependency its own identity so a tool can attach evidence to it. Here
the evidence is a source triple with the predicate `owl:imports`. A term
reference can instead suggest an implicit dependency even when there is no
import statement.

![The Story Ontology has an explicit dependency on the Data Element Ontology. Its import statement supplies the evidence.](../figures/dependency-evidence.svg)

## Why can two workspaces disagree?

A resolution records the context in which a tool checked the target. These
example workspaces see different local contents. The two status records can
change independently while the import and its evidence stay the same.

![The same dependency is loaded in one example workspace and known but unloaded in another.](../figures/dependency-resolution.svg)

## Explore further

See [how a registry identifies the target](artifact-governance.md) and [how a load request works](dataops.md).

[Read the Artifact Dependency Ontology](https://ekgf.org/ekg-ontologies/spec/main/ekg-artdep/) · [All illustrated guides](index.md)
