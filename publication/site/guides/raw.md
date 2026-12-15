---
title: Raw Data
parent: Illustrated guides
nav_order: 12
permalink: /guides/raw/
grapharch:
  subject: urn:ekgf-ontologies:website:guide:raw
---
# What did the source actually contain?

An orders workbook shows 00123 in one cell and 0007 in another. Keeping the
original evidence lets a later transformation distinguish an identifier from a
formatted number.

![A captured value points to one row and one physical column. Both belong to the same worksheet view. A typed integer has the literal value 7 and can retain the original text 0007. A text identifier can keep all its leading zeros in the literal itself.](../figures/raw-overview.svg)

## Where was the value found?

A row number alone cannot locate a cell. Follow `valueOf` and `forColumn` from
the value. The row and column must belong to the same view:
the row names its view, and the view lists its columns. Two similarly
named columns can still occupy different physical positions.

## Which zeros are meaningful?

Here the source reader supplies an integer and also exposes its original text.
If the reader supplied the identifier `00123` as text, keep it as text. An
explicit source null has its own `NullValue` occurrence with no literal.

## What if there are many files?

A directory of Parquet files can form one view. A row keeps its file of origin
through `fromPart`. A partition name such as `year=2026` belongs to the file’s
path metadata and need not appear as a physical column.

![A row points to the part file it came from. The partitioned dataset also identifies that file as one of its parts.](../figures/raw-parts.svg)

## Explore further

Run the [capture examples](https://github.com/EKGF/ekg-ontologies/blob/main/docs/raw-data.md) or follow a [DataOps load](dataops.md).

[Read the Raw Data Ontology](https://ekgf.org/ekg-ontologies/spec/main/ekg-raw/) · [All illustrated guides](index.md)
