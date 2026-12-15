---
title: Specification by Example
parent: Illustrated guides
nav_order: 5
permalink: /guides/specification-by-example/
grapharch:
  subject: urn:ekgf-ontologies:website:guide:specification-by-example
---
# How do we know the story works?

An agent expects customer 42 to appear in a lookup. A scenario makes that
expectation testable by recording the starting data, the request and the
result to check.

![The scenario starts with customer 42 on file, calls the lookup and expects customer 42 in the result. The lookup scenario follows the creation scenario. Each belongs to a different story and both run on the same branch.](../figures/specification-by-example-overview.svg)

## What should the test compare?

Read the three branches as **given**, **when** and **then**. The scenario owns
all three links. Its initial state describes the test fixture, while the
expected state tells the test what to verify.

## What if the identifier is generated?

The first scenario captures the new identifier at run time. The second uses
that capture in its request. The `follows` arrow points back to the earlier
scenario, even though the creation runs first.

## Explore further

See [the story contract](story.md) and [test scenarios in EKG/Method](https://ekgf.org/method/concept/story/test-scenarios/).

[Read the Specification by Example Ontology](https://ekgf.org/ekg-ontologies/spec/main/ekg-sbe/) · [All illustrated guides](index.md)
