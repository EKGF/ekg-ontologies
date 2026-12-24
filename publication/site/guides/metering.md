---
title: Metering
parent: Illustrated guides
nav_order: 11
permalink: /guides/metering/
grapharch:
  subject: urn:ekgf-ontologies:website:guide:metering
---
# How much work belongs on one tab?

A caller starts a session that retrieves data and runs a job. Even when one
provider does both, each kind of service has its own pricing agreement.

## When does the caller need another tab?

A tab covers one session, provider and service kind. At most one tab for that
combination can be open at a time. Each tab points to its signed terms. Its
lines divide the work by root and resource.

![One caller session has two tabs with the same provider, one for retrieval and one for compute.](../figures/metering-tabs.svg)

## Which total should we read?

The provider signs cumulative totals. Adding 8 and 12 would count the first 8
twice. This example shows what the caller owes. A negative unit price can also
create an amount owed by the provider, which the total records separately.

![The second signed total supersedes the first. The caller now owes 12 units in total, including the earlier 8.](../figures/metering-totals.svg)

## Explore further

See how [story services](story-service.md) describe execution. Metering covers the agreement and totals, leaving settlement to other systems.

[Read the Metering Ontology](https://ekgf.org/ekg-ontologies/spec/main/ekg-metering/) · [All illustrated guides](index.md)
