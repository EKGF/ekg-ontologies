---
title: Use Case
parent: Illustrated guides
nav_order: 1
permalink: /guides/use-case/
grapharch:
  subject: urn:ekgf-ontologies:website:guide:use-case
---
# Where does a use case belong?

Case intake collects the information a reviewer needs. It belongs to case
review, and a separate appeal process can reuse it. The two links answer
different questions about the same work.

![Case intake belongs to Case review. Appeal review also uses Case intake without becoming its parent. Case review owns the vocabulary. Case intake can use the customer identifier from that vocabulary.](../figures/use-case-overview.svg)

## Which link describes the tree?

Start at **Case intake**. Follow `partOf` to find its parent. Follow
`usedIn` to see where another process uses the same work. A use case with no
parent is a root.

## Who owns the words a story uses?

The parent owns a data element set. A child can draw on that vocabulary through the
use case tree. When intake needs a customer identifier, it can reuse the
existing meaning without taking ownership of the set.

## Explore further

See how [outcomes](outcome.md) capture each use case’s contribution. The [EKG/Method](https://ekgf.org/method/concept/use-case/) explains how to build a use case tree.

[Read the Use Case Ontology](https://ekgf.org/ekg-ontologies/spec/main/ekg-use-case/) · [All illustrated guides](index.md)
