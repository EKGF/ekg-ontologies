---
title: File System
parent: Illustrated guides
nav_order: 14
permalink: /guides/file-system/
grapharch:
  subject: urn:ekgf-ontologies:website:guide:file-system
---
# What stays the same when a file changes?

A team edits a report after a review. The directory still shows the same name.
The reviewer needs yesterday’s evidence, while readers want the latest
revision.

![The directory entry puts the name report.pdf in Reviews and points to the report’s file series. One attachment pins the reviewed file version. Another follows the series as its current version changes.](../figures/file-system-overview.svg)

## Where does the filename belong?

A directory entry carries a name and has a parent directory. Its target can be
a file series. This separation lets two entries refer to the same series even
if the entries have different names or parents.

## Should a link follow future edits?

Choose `ExactVersion` for the attachment that must keep showing the reviewed
evidence. Choose `TrackSeries` for a living report. A new edit produces a new
immutable version and changes which version the series points to in that
branch.

## Which revision is current?

Follow `currentVersion` at the selected commit. Earlier versions can still
belong to the series through `hasVersion`. A read at an older commit can give
a different answer.

![The series retains a link to the reviewed revision and selects the revised file as current in the branch being read.](../figures/file-versions.svg)

## Explore further

See [how the Raw Data Ontology traces source files](raw.md).

[Read the File System Ontology](https://ekgf.org/ekg-ontologies/spec/main/ekg-file-system/) · [All illustrated guides](index.md)
