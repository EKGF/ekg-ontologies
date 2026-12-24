# Raw data capture

[Documentation index](../README.md#documentation)

The [Raw Data Ontology](../ekgf-raw.ttl) records source data before transformation
into domain ontologies. Its captured-content contract distinguishes a value
occurrence from its literal content and locates that occurrence within one
source row and one physical column in the same view.

## Captured content

Each `raw:Value` must have exactly one `raw:literalValue`, or be explicitly
classified as `raw:NullValue` or `raw:CompositeValue` without a literal value. Occurrences can be IRIs
or blank nodes. A literal retains its RDF datatype or language; there is no
requirement to convert native source values to strings.

Keep text as text when the source supplies no type. Capture must not infer that
an identifier such as `"00123"` is numeric merely because it contains digits.
Source readers are responsible for producing valid RDF literals and mapping
available source types faithfully; domain interpretation belongs to subsequent
transformations.

`raw:sourceText` is an optional, single `xsd:string` recording original text
exposed by the source reader before normalization. It can preserve `"0007"`
alongside the typed number `7`. Do not invent original text by formatting a
parsed value. Reader-exposed cell text does not preserve file bytes, delimiter
quoting, spreadsheet formulas, or complete display formatting; those require
retaining the source or additional format-specific metadata.

| Captured condition | Representation |
| --- | --- |
| A source-supplied scalar value | One `literalValue` with its available datatype or language. |
| An empty string or whitespace | A string literal retaining that content. |
| Zero or false | A numeric or boolean literal; neither denotes missing content. |
| Explicit source null | `a raw:NullValue`, with no `literalValue`. Optional `sourceText` can retain the source null marker. |
| A list, struct or record, or map | `a raw:ListValue`, `raw:StructValue` or `raw:MapValue` (each a `raw:CompositeValue`), with no `literalValue`; see below. |
| Content metadata missing | Invalid. Missing triples do not imply a source null. |
| Source field absent | Do not invent a value or null occurrence. Source-structure rules are separate from this content contract. |

Nested source values keep their structure. A composite value's members are
ordinary values, possibly composite themselves, that point at it with
`raw:isMemberOf` and share its `raw:valueOf` row and `raw:forColumn` column. A
list member has a 0-based `raw:memberIndex`; a struct member has its field
name as `raw:memberKey`, a string; a map member has its key as `raw:memberKey`,
a literal with the key's datatype. Positions and keys are unique within their
composite. An empty list or struct is a composite without members, which is
content, unlike a null.

```text
<v> a raw:ListValue ; raw:valueOf <row> ; raw:forColumn <tags> .
<v/0> raw:isMemberOf <v> ; raw:memberIndex 0 ; raw:literalValue "red" ;
      raw:valueOf <row> ; raw:forColumn <tags> .
```

A string such as `"NULL"` remains a string unless the source format or an
explicit capture policy identifies it as a null marker. The distinction between
original text and an interpreted value is also present in the
[W3C tabular data model](https://www.w3.org/TR/tabular-data-model/#cells).

## Source location

| Relationship | Meaning |
| --- | --- |
| `raw:valueOf` | Each value occurrence identifies exactly one source `Row`. |
| `raw:forColumn` | Each value occurrence identifies exactly one physical `Column`. |
| `raw:isRowInView` | Each row belongs to exactly one `View`. |
| `raw:hasColumn` | Each column belongs to exactly one view. |

Domains and ranges infer the endpoint classes. A view can contain many columns;
one column can have value occurrences from many rows. A column is specific to
its view: a column in a different view is a different physical column even when
the headers or mapped predicates match. The model permits IRIs and blank nodes
for these resources.

The row and column of an occurrence must belong to the same view. Validation
rejects missing or multiple rows, columns, or containing views,
nonresource endpoints, and mismatched row/column views. `NullValue` occurrences
have the same location requirements as literal-bearing occurrences.

`forPredicate` and a column's `predicate` record mappings, not physical source
locations. They do not replace `forColumn` or establish column identity.

## Executable examples

```turtle
@prefix raw: <https://ekgf.org/ontology/raw#> .
@prefix ex: <https://example.test/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

ex:source a raw:XlsxFile ; raw:hasView ex:view ;
    raw:gitBlob "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391" ;
    raw:gitCommit "7cb0e12ad31958cab0cac1994784b5ccd90c8d8b" ;
    raw:gitPath "data/orders.xlsx" ; raw:gitModified false .
ex:view raw:viewNumber 1 ;
    raw:hasColumn ex:textColumn, ex:numberColumn, ex:amountColumn,
    ex:dateColumn, ex:translationColumn, ex:emptyColumn, ex:zeroColumn,
    ex:falseColumn, ex:nullColumn, ex:totalColumn .
ex:totalColumn raw:formulaR1C1 "RC[-2]*RC[-1]" .
ex:row raw:isRowInView ex:view .

ex:text a raw:Value ; raw:valueOf ex:row ; raw:forColumn ex:textColumn ;
    raw:literalValue "00123" .
ex:paddedNumber a raw:Value ;
    raw:valueOf ex:row ; raw:forColumn ex:numberColumn ;
    raw:literalValue 7 ; raw:sourceText "0007" .
ex:amount a raw:Value ; raw:valueOf ex:row ; raw:forColumn ex:amountColumn ;
    raw:literalValue "12.50"^^xsd:decimal .
ex:date a raw:Value ; raw:valueOf ex:row ; raw:forColumn ex:dateColumn ;
    raw:literalValue "2026-10-26"^^xsd:date .
ex:translation a raw:Value ;
    raw:valueOf ex:row ; raw:forColumn ex:translationColumn ;
    raw:literalValue "bonjour"@fr .
ex:empty a raw:Value ; raw:valueOf ex:row ; raw:forColumn ex:emptyColumn ;
    raw:literalValue "" .
ex:zero a raw:Value ; raw:valueOf ex:row ; raw:forColumn ex:zeroColumn ;
    raw:literalValue 0 .
ex:false a raw:Value ; raw:valueOf ex:row ; raw:forColumn ex:falseColumn ;
    raw:literalValue false .
ex:null a raw:NullValue ; raw:valueOf ex:row ; raw:forColumn ex:nullColumn .
ex:total a raw:Value ; raw:valueOf ex:row ; raw:forColumn ex:totalColumn ;
    raw:literalValue 20.0 ;
    raw:formula "A2*B2" ; raw:formulaR1C1 "RC[-2]*RC[-1]" .
```

The view contains ten physical columns. The single row has one occurrence for
each demonstrated field. Column types are inferred from `hasColumn` and
`forColumn`; explicit column type assertions are unnecessary with inference.
`tests/test_raw_values.py` parses and validates them and checks null/content
conflicts, missing or multiple literals, nonliteral payloads, optional source
text, subclass coverage, inference, and standard SHACL meta-validation.
`tests/test_raw_locations.py` validates the complete example and tests required
locations, view consistency, untyped and subclassed
resources, and distinct columns sharing a mapping.

## Validation and migration

From the repository root, with the test dependencies installed:

```sh
pyshacl -s ekgf-raw.ttl -e ekgf-raw.ttl -i rdfs raw-data.ttl
```

This loads the local schema without fetching imports. `ValueContentShape`
targets `Value` instances and subclasses, plus subjects using `literalValue`,
`sourceText`, `valueOf`, `forPredicate`, or `forColumn`. Untyped occurrence
metadata cannot bypass content or location checks. `ValueLocationShape`,
`RowLocationShape`, and `ColumnLocationShape` check the physical location and
the shared view. All four shapes and their nested constraints belong to the
Raw Data Ontology's shapes graph. RDFS inference suffices; no OWL reasoning is needed.

Existing value occurrences without content now fail validation. Add their
source-supplied `literalValue`, or explicitly classify actual source nulls as
`NullValue`; preserve occurrence identities and references. Recover content
from the original source or the capture application's documented representation.
Do not derive it from IRIs or assign a mapped row value to an occurrence without
establishing the correspondence. When content cannot be recovered, recapture
the source instead of guessing.

Existing occurrences also need `valueOf` and `forColumn`. Retain valid row
links, identify the actual physical column from the source or documented
capture metadata, and record each row's and column's containing view. Do not
assign columns by joining mapped predicates alone; that can select several
columns or columns from unrelated views. Missing or ambiguous correspondence
requires recapturing or resolving the source metadata, not a guessed mapping.

OWL describes content alternatives, endpoint classes, and
cardinalities. Functional relationships can equate conflicting row, column,
or view IRIs under OWL semantics. Validate a coherent capture context before
running OWL identity reasoning; the SHACL checks compare supplied resource
terms and reject conflicting assignments. Named graphs do not isolate
historical captures unless the application selects them for validation.
Neither mechanism fabricates content, null classifications, original text,
or physical source locations.

## Capture metadata

These terms describe where captured data came from and how a spreadsheet
computed it. They are validated by `ViewNumberShape`, `GitOriginShape`,
`FormulaShape` and `FormulaR1C1Shape` in the Raw Data Ontology's shapes graph.

- **Formats.** `CsvFile` and `TsvFile` are `File`s whose fields are always
  captured as text. `XlsxFile` covers workbooks. A `PostgresDumpFile` (plain `pg_dump` SQL) has one
  view per `COPY` block, labelled with its table name; values keep the types
  that `CREATE TABLE` declares, and each column records that declaration as
  `sourceType`. A `MysqlDumpFile` (`mysqldump` or `mariadb-dump` SQL) is
  captured the same way, with one view per table's `INSERT` statements. A
  `ParquetFile` is one view
  whose columns are the schema's top-level fields. Its values keep the
  datatypes that Parquet's types define. An `AvroFile` (object container
  file) and an `OrcFile` are captured the same way: one view, columns from
  the schema's top-level fields, values typed by the schema. A `JsonFile` is
  one view whose columns are the top-level keys of its objects, and a
  `JsonLinesFile` is the same with one row per line; both keep JSON's types.
  An `XmlFile` has one view per kind of record element, with text values.
- **View order.** `viewNumber` is the 1-based position of a view within its
  source, such as the worksheet order. Names can repeat and change, so they do
  not identify a view.
- **Git origin.** `gitBlob` is the git object id of the captured bytes. It is
  recorded for every file, whether or not the file is in a repository. A file in
  a work tree also records `gitCommit` (HEAD), `gitPath` (work-tree relative,
  using `/`) and `gitModified`. The optional `gitRepository` is the default
  remote's URL. `gitModified false` means the capture can be reproduced from
  history. Commit and path are recorded together. A stored copy, such as an S3
  object, can state its repository, commit and path in its metadata. The
  capture step then records them without `gitModified`, unless it compared the
  bytes with the commit: an absent `gitModified` means unknown, not unmodified.
- **Suggested values.** A capture step may add a typed suggestion beside a
  captured value when a column-level rule is unambiguous, such as every value
  of a column being `Y` or `N`. The column records `suggestedDatatype`
  (`xsd:boolean`) with `suggestedTrueText` and `suggestedFalseText`, and each
  value gets a `suggestedValue`. Suggestions save transformation steps a
  conversion; they are not source data, and `literalValue` remains the
  captured value.
- **Embedded checksums.** A file cannot contain the checksum of its own final
  bytes. A capture step that embeds a checksum in its output therefore computes
  it over the bytes before the checksum and records their number with
  `checksumByteCount` on the `spdx:Checksum`. Verifying it means hashing the
  first `checksumByteCount` bytes, for example `head -c N file | sha256sum`.
  A checksum without `checksumByteCount` covers the whole file.
- **Formulas.** A formula cell is an ordinary `Value` whose `literalValue` is
  the result the source cached. If there is no cached result, it is a
  `NullValue`. `formula` keeps the A1 text verbatim, without the leading `=`.
  `formulaR1C1` keeps the same formula with references made relative to the
  cell. On a `Column`, `formulaR1C1` states that every formula in the column
  has this one relative form. Such a column is a derivation rule, for example
  `RC[-2]*RC[-1]`, which a later step can translate into a SPARQL or SHACL rule.

The executable example below shows a formula occurrence, its column rule,
the view number and the git origin of its source.

## Column profile

A capture step may profile each column. It writes exact measures on the
`Column`, computed over the column's value occurrences; header cells are not
occurrences. `ColumnProfileShape` validates the profile.

- **Counts.** `count` is the number of non-null occurrences, and `nullCount`
  the number of `NullValue`s. `unique` is the number of distinct literal terms.
  `top` is the most frequent literal and `freq` how often it occurs. A measure
  that was not computed is absent rather than zero.
- **Datatype evidence.** `inferredDatatype` names a datatype that the column's
  values conform to, and `conformingCount` says how many do. The values
  themselves keep their source literals, so a column of mostly ISO dates is
  stated as `inferredDatatype xsd:date` with, for example, `conformingCount 98`
  of `count 100`. A later step can cast with known confidence and inspect the
  exceptions. The candidate datatypes and the required share are capture policy.
- **Statistics.** These cover the occurrences that conform to the inferred
  datatype. `min` and `max` are literals of that datatype. `mean`, `std`
  (sample standard deviation) and the percentiles `percentile25`,
  `percentile50` and `percentile75` (linear interpolation, Hyndman and Fan type 7)
  are `xsd:double` values and apply only to numeric datatypes.
- **Omitted measures.** `omittedMeasure` names each measure that the capture
  step left out for this column, and `omissionReason` says why, for example
  `MemoryBudgetReached` when an exact result needed too much memory. Consumers
  can then tell an omitted measure from one that does not apply, such as the
  mean of a text column. A measure is never both stated and omitted.

## S3 objects

A source read from Amazon S3, or from an S3-compatible store, is also an
`S3Object`, alongside its format class. The capture step records the object
as the store reported it when it was read:

- **Location:** `s3Bucket`, `s3Key`, and optionally `s3Region`, `s3Endpoint`
  (for stores other than Amazon S3) and `s3VersionId`.
- **Object metadata:** `s3ETag` (without its quotes), `s3ContentType`,
  `s3ContentEncoding`, `s3ContentLanguage`, `s3ContentDisposition`,
  `s3CacheControl`, `s3StorageClass`, `s3PartsCount`, `s3ReplicationStatus`
  and `s3Expiration`, each verbatim.
- **Checksums:** `s3ChecksumType` and the CRC32, CRC32C, CRC64NVME, SHA-1 and
  SHA-256 checksums S3 stores, base64-encoded as S3 returns them. These are
  separate from the SHA-256 the capture step computes over the content.
- **Encryption and retention:** `s3ServerSideEncryption`, `s3KmsKeyId`,
  `s3BucketKeyEnabled`, `s3ObjectLockMode`, `s3ObjectLockRetainUntil` and
  `s3ObjectLockLegalHold`.
- **Tags and user metadata:** key-value entries, linked with `s3Tag` and
  `s3UserMetadata`, each with `s3EntryKey` and `s3EntryValue`.

`S3ObjectShape` and `S3EntryShape` validate these.

The S3 properties, like the git origin properties, describe one place where
the content was found, but they are stated on the content-addressed source.
The same bytes stored under two keys and captured in separate runs therefore
give one source with conflicting location metadata. Whether locations should
become resources of their own is an open modelling question.

## Partitioned datasets

A `PartitionedDataset` is a source made of several part files of one format,
such as a directory that Spark or Hive wrote, captured as one view. Each part
is linked with `hasPart` and described as a `File` of its own format, with its
own checksum, location and git or S3 metadata, plus:

- `partNumber`: its 1-based position, the order in which its rows were
  captured (the order of the part paths).
- `partPath`: its path relative to the dataset root, verbatim.
- `hivePartition`: each `key=value` directory segment on that path, as a
  `HivePartition` with `partitionKey` and `partitionValue`, both verbatim.
  Partition values are recorded on the part, not added as columns.

Every row of the dataset's view names the part it was read from with
`fromPart`. `PartitionedDatasetShape`, `PartShape`, `HivePartitionShape` and
`FromPartShape` validate these.

## Row digests

A capture step may state `rowDigest` on each data row: the SHA-256, as 64
lowercase hexadecimal characters, of the row's captured content in a canonical
form. Two captures of the same row content give the same digest whatever the
file's byte layout: quoting, whitespace between fields, line endings and
encoding do not matter, because the digest is computed over the captured
literals, not over the source bytes. `RowDigestShape` validates it.

The canonical form (version 1) is the UTF-8 encoding of one line per value
occurrence of the row, in ascending `columnNumber`:

```text
<column-number> TAB <literal-or-null> LF
```

- `<column-number>` is the decimal column number, without leading zeros.
- `<literal-or-null>` is the occurrence's `literalValue` in canonical
  N-Triples literal syntax: the lexical form between double quotes, with
  backspace, tab, line feed, form feed, carriage return, `"` and `\` written
  as `\b`, `\t`, `\n`, `\f`, `\r`, `\"` and `\\`, the other characters
  U+0000 to U+001F and U+007F as `\u` with four uppercase hexadecimal digits,
  and every other character as itself; then `^^<datatype IRI>`, or `@language`
  for a language-tagged string. `xsd:string` is written explicitly. For a
  `NullValue` it is the word `null`.
- A value with members (a composite value) contributes its class IRI in angle
  brackets; its members are not part of version 1.
- A cell without a value occurrence contributes nothing. Header cells are not
  occurrences.

For example, a row with `"Ada"` in column 1, no cell in column 2 and a
`NullValue` in column 3 is digested over these bytes:

```text
1<TAB>"Ada"^^<http://www.w3.org/2001/XMLSchema#string><LF>
3<TAB>null<LF>
```

where `<TAB>` is U+0009 and `<LF>` is U+000A, giving the digest
`907bc0dfa2eca8072e675dadfb74f1bd208ae410d564dba2c5230678af793d77`.

Digests are compared, not interpreted. With two captures of one source loaded
as named graphs into one store, keyed rows (rows with `rowKey`, whose
identifier is derived from the key and so is the same in both captures) can be
compared in SPARQL. Replace `<urn:capture:old>` and `<urn:capture:new>` with
the names of the two graphs. They are written as constants because a variable
bound outside the `UNION` is not bound inside `FILTER NOT EXISTS` of a branch:

```text
PREFIX raw: <https://ekgf.org/ontology/raw#>
SELECT ?change ?key ?row WHERE {
  {
    GRAPH <urn:capture:new> { ?row raw:rowKey ?key }
    FILTER NOT EXISTS { GRAPH <urn:capture:old> { ?row raw:rowKey ?key } }
    BIND ("added" AS ?change)
  } UNION {
    GRAPH <urn:capture:old> { ?row raw:rowKey ?key }
    FILTER NOT EXISTS { GRAPH <urn:capture:new> { ?row raw:rowKey ?key } }
    BIND ("removed" AS ?change)
  } UNION {
    GRAPH <urn:capture:old> { ?row raw:rowKey ?key ; raw:rowDigest ?before }
    GRAPH <urn:capture:new> { ?row raw:rowKey ?key ; raw:rowDigest ?after }
    FILTER (?before != ?after)
    BIND ("changed" AS ?change)
  }
}
ORDER BY ?key
```

Rows without a key have positional identifiers that differ between captures of
different content, so their digests detect identical rows but not which row
changed.

## Remaining model work

Content and row/column location are validated. The following work is still open:

- Preservation of original column headers and view names.
- Further structural validation, including view-to-source ownership and
  distinct structural roles.
- Coordinate conventions and bounds.
- Source-key structure and identity policy.
- The semantics and property type of predicate mappings.
- Separating where content was found (file paths, git origins, S3 objects)
  from the content itself.
- Translation of column formulas (`formulaR1C1`) into SPARQL or SHACL rules,
  and cross-view formula references.

Content and location validation do not establish that a whole capture dataset is
structurally complete or faithful to its original source.
