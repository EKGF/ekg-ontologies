---
title: Artifact Publication
parent: Illustrated guides
nav_order: 18
permalink: /guides/artifact-publication/
grapharch:
  subject: urn:ekgf-ontologies:website:guide:artifact-publication
---
# Does a published PDF mean a release was approved?

An editor can generate a PDF for review before any authority makes a decision.
To answer a question about publication, first decide whether you need the
build record, the version or the approval.

![A profile can select a family or select individual artifact references. A standalone ontology can be published on its own. An example run uses the handbook profile and produces a PDF. The run records how that output was generated.](../figures/artifact-publication-overview.svg)

## What will the run publish?

One editor wants the entire EKGF family. Another wants just the Data
Element Ontology. Each profile uses one scope form. The second profile can select a
reference directly, even though that reference also has a family membership.

## What produced this document?

A run can record the input commit and generator version. Its generated
artifact can carry a URL, media type and checksum. Those details help
reproduce the output without implying an approval.

## What exactly did the authority approve?

An approval points to one release and records who approved it and when. The
release has an identity of its own. Reusing a version label elsewhere cannot
transfer the decision to a different release.

![An illustrative approval links one authority to release 1.0. A later release needs its own decision.](../figures/publication-approval.svg)

## Explore further

See the [standalone release example](https://github.com/EKGF/ekg-ontologies/blob/main/docs/publication.md) and the [governing authority](artifact-governance.md).

[Read the Artifact Publication Ontology](https://ekgf.org/ekg-ontologies/spec/main/ekg-artpub/) · [All illustrated guides](index.md)
