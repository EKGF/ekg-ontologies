---
title: Artifact Governance
parent: Illustrated guides
nav_order: 16
permalink: /guides/artifact-governance/
grapharch:
  subject: urn:ekgf-ontologies:website:guide:artifact-governance
---
# Who governs an ontology?

The Data Element Ontology has a registry entry, belongs to a family and has a
governing authority. Looking up each fact separately tells us what stays
stable if a website or organization changes.

![The registered reference points to the Data Element Ontology and identifies its membership in EKGF Ontologies. The same reference points to the EKGF authority. The Enterprise Knowledge Graph Forum plays that role, and EDM Association is its legal owner.](../figures/artifact-governance-overview.svg)

## What is the registry entry for?

Find the reference by its slug, `ekgf-data-element`. Its UUID identifies the
registry entry. `refersTo` points to the ontology IRI. The reference also
records a family membership here. An artifact can have a governing authority
without joining a family.

## Who plays the authority role?

Follow `governedBy` to the authority role. The Commons property `isPlayedBy`
then identifies the organization that plays it. The registry gives the role
and the organization different UUIDs. Legal ownership is a separate
relationship.

## Explore further

Inspect the [authority registry](https://github.com/EKGF/ekg-ontologies/blob/main/dataset/well-known-authorities.ttl) or see [how a release is approved](artifact-publication.md).

[Read the Artifact Governance Ontology](https://ekgf.org/ekg-ontologies/spec/main/ekg-artgov/) · [All illustrated guides](index.md)
