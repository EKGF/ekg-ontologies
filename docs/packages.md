# Packages

[Documentation index](../README.md#documentation)

A package is a downloadable unit with the original files of one use case, or of
an ontology, taxonomy, dataset or data product. The
[package ontology](../ekgf-package.ttl) has the terms that describe a package:
what is inside, which parts are included, what it depends on and why, and the
version and checksum of each release.

The examples use the prefix `ekg-package:` and an invented use case, Loan
Approval. It is part of Lending, which is part of Banking.

## Two descriptions

A package is described in two places, because the two descriptions change at
different moments.

| Description | Class | Says | Changes when |
| --- | --- | --- | --- |
| The manifest, `package.ttl` | `ekg-package:Package` | Name, kind, identifier, title, license, included parts, and dependencies with version ranges and reasons | The content changes |
| The release record | `ekg-package:PackageRelease` | Name, version, original version and content checksum | Every release |

The release record is stated in the bill of materials of the package and in the
index of the site that offers it, never in `package.ttl`. A new release that
changes nothing in Loan Approval then leaves `package.ttl` the same, so nobody
who already has the content needs to download it again.

The SPDX bill of materials also has what these terms leave out: the checksum of
every file, the exact version of every part and dependency, and where the
release came from.

## Terms that are reused

The package ontology adds terms only where the other ontologies have none.

| Need | Term |
| --- | --- |
| A dependency, and the link to it | `ekg-artdep:Dependency`, `ekg-artdep:hasDependency` |
| The identifier of what is needed | `ekg-artdep:dependencyTarget` |
| The reason for a dependency | `ekg-artdep:dependencyKind` |
| The file or thing that caused it | `ekg-artdep:dependencyEvidence`, with `evidenceSubject`, `evidencePredicate`, `evidenceObject` and `referencedNamespace` |
| No package supplies it, or not yet resolved | `ekg-artdep:resolution`, `ekg-artdep:resolutionStatus`, `ekg-artdep:resolutionMessage` |
| The version of a release | `ekg-artpub:releaseVersion` |
| What a release contains | `ekg-artpub:releaseReference`, or `ekg-artpub:releaseFamily` for a family that is released together |
| Approval by the business owner | `ekg-artpub:ReleaseApproval` |
| An artifact in a use case directory that is also published on its own | `ekg-artpub:publishesReference` |
| The stereotype of a use case | `ekg-use-case:hasStereoType` |
| Title, description and license | `rdfs:label` or `dcterms:title`, `rdfs:comment` or `dcterms:description`, `dcterms:license` |

## The manifest

This is the complete `package.ttl` of Loan Approval. `<>` is the manifest
itself, which stands for the package.

```turtle
# package.ttl of acme/use-case-loan-approval
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix ekg-artdep: <https://ekgf.org/ontology/artifact-dependency#> .
@prefix ekg-artgov: <https://ekgf.org/ontology/artifact-governance#> .
@prefix ekg-package: <https://ekgf.org/ontology/package#> .
@prefix ekg-story: <https://ekgf.org/ontology/story#> .
@prefix ekg-use-case: <https://ekgf.org/ontology/use-case#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

<> a ekg-package:Package ;
    ekg-package:packageName "acme/use-case-loan-approval" ;
    ekg-package:artifactKind ekg-package:UseCaseKind ;
    ekg-package:artifact <urn:uuid:01a2cd6f-ae3f-7c79-b1e7-3473501e2bef> ;
    ekg-package:includedPart <urn:uuid:01a2cd6f-b9b2-7323-94b5-ffe053097c0d> ;
    ekg-artdep:hasDependency
        _:fraudScreening, _:identityCheck, _:loanOfficer, _:customerData,
        _:bankingDataProfile, _:fasterLoanDecisions, _:loansOntology,
        _:creditBureauData .

# What is inside.
<urn:uuid:01a2cd6f-ae3f-7c79-b1e7-3473501e2bef> a ekg-use-case:UseCase ;
    rdfs:label "Loan Approval"@en ;
    rdfs:comment "Decide on a loan application within one working day."@en ;
    dcterms:license <https://opensource.org/licenses/MIT> ;
    ekg-use-case:hasStereoType ekg-use-case:UseCaseStereoTypeUseCase .

# An included part: its files are in this package.
<urn:uuid:01a2cd6f-b9b2-7323-94b5-ffe053097c0d> a ekg-use-case:UseCase ;
    rdfs:label "Affordability Rules"@en ;
    ekg-use-case:partOf <urn:uuid:01a2cd6f-ae3f-7c79-b1e7-3473501e2bef> ;
    ekg-use-case:packaging ekg-use-case:PackagingWithParentAndAlone .

# A separate part: it has its own package and is not inside this one.
_:fraudScreening a ekg-package:PackageDependency ;
    ekg-package:packageName "acme/use-case-fraud-screening" ;
    ekg-package:versionRange "1.2" ;
    ekg-artdep:dependencyTarget <urn:uuid:01a2cd6f-bd83-70d4-815e-0ef8c731967c> ;
    ekg-artdep:dependencyKind ekg-package:SeparatePartDependency ;
    ekg-artdep:dependencyEvidence [
        ekg-artdep:evidenceSubject <urn:uuid:01a2cd6f-bd83-70d4-815e-0ef8c731967c> ;
        ekg-artdep:evidencePredicate ekg-use-case:partOf ;
        ekg-artdep:evidenceObject <urn:uuid:01a2cd6f-ae3f-7c79-b1e7-3473501e2bef>
    ] .
<urn:uuid:01a2cd6f-bd83-70d4-815e-0ef8c731967c> rdfs:label "Fraud Screening"@en .

# A shared use case from another branch of the tree.
_:identityCheck a ekg-package:PackageDependency ;
    ekg-package:packageName "acme/use-case-identity-check" ;
    ekg-package:versionRange "3" ;
    ekg-artdep:dependencyTarget <urn:uuid:01a2cd6f-c154-7a84-8147-b6da1f29a32a> ;
    ekg-artdep:dependencyKind ekg-package:SharedUseCaseDependency ;
    ekg-artdep:dependencyEvidence [
        ekg-package:evidenceFile "use-case/banking/lending/loan-approval/loan-approval.ttl" ;
        ekg-artdep:evidenceSubject <urn:uuid:01a2cd6f-c154-7a84-8147-b6da1f29a32a> ;
        ekg-artdep:evidencePredicate ekg-use-case:usedIn ;
        ekg-artdep:evidenceObject <urn:uuid:01a2cd6f-ae3f-7c79-b1e7-3473501e2bef>
    ] .
<urn:uuid:01a2cd6f-c154-7a84-8147-b6da1f29a32a> rdfs:label "Identity Check"@en .

# A persona that Lending owns: the story Approve Loan is played by it.
_:loanOfficer a ekg-package:PackageDependency ;
    ekg-package:packageName "acme/use-case-lending" ;
    ekg-package:versionRange "2.0" ;
    ekg-artdep:dependencyTarget <urn:uuid:01a2cd6f-c525-7e3c-a7e1-00862ea764db> ;
    ekg-artdep:dependencyKind ekg-package:InheritedPersonaDependency ;
    ekg-artdep:dependencyEvidence [
        ekg-package:evidenceFile
            "use-case/banking/lending/loan-approval/story/approve-loan/approve-loan.ttl" ;
        ekg-artdep:evidenceSubject <urn:uuid:01a2cd6f-d098-7925-b775-6771aeb10d2a> ;
        ekg-artdep:evidencePredicate ekg-story:playedBy ;
        ekg-artdep:evidenceObject <urn:uuid:01a2cd6f-c525-7e3c-a7e1-00862ea764db>
    ] .
<urn:uuid:01a2cd6f-c525-7e3c-a7e1-00862ea764db> rdfs:label "Loan Officer"@en .

# Data elements that Banking owns: the story Approve Loan uses one of them.
_:customerData a ekg-package:PackageDependency ;
    ekg-package:packageName "acme/business-capability-area-banking" ;
    ekg-package:versionRange "4.1" ;
    ekg-artdep:dependencyTarget <urn:uuid:01a2cd6f-c8f6-7f6f-96ce-af69f03d9e8a> ;
    ekg-artdep:dependencyKind ekg-package:InheritedDataElementDependency ;
    ekg-artdep:dependencyEvidence [
        ekg-package:evidenceFile
            "use-case/banking/lending/loan-approval/story/approve-loan/approve-loan.ttl" ;
        ekg-artdep:evidenceSubject <urn:uuid:01a2cd6f-d098-7925-b775-6771aeb10d2a>
    ] .
<urn:uuid:01a2cd6f-c8f6-7f6f-96ce-af69f03d9e8a> rdfs:label "Customer Data"@en .

# An application profile that Banking states: it applies to every use case below.
_:bankingDataProfile a ekg-package:PackageDependency ;
    ekg-package:packageName "acme/business-capability-area-banking" ;
    ekg-package:versionRange "4.1" ;
    ekg-artdep:dependencyTarget <https://acme.example/profile/banking-data> ;
    ekg-artdep:dependencyKind ekg-package:InheritedApplicationProfileDependency ;
    ekg-artdep:dependencyEvidence [
        ekg-artdep:evidenceSubject <urn:uuid:01a2cd6f-b5e1-7502-bdc2-a1f2e9585957> ;
        ekg-artdep:evidencePredicate ekg-artgov:applicationProfile ;
        ekg-artdep:evidenceObject <https://acme.example/profile/banking-data>
    ] .
<https://acme.example/profile/banking-data> rdfs:label "Banking Data Profile"@en .

# An outcome that Lending defines: the story Approve Loan contributes to it.
_:fasterLoanDecisions a ekg-package:PackageDependency ;
    ekg-package:packageName "acme/use-case-lending" ;
    ekg-package:versionRange "2.0" ;
    ekg-artdep:dependencyTarget <urn:uuid:01a2cd6f-ccc7-7bae-9db2-13353a5bc2bf> ;
    ekg-artdep:dependencyKind ekg-package:OutcomeDependency ;
    ekg-artdep:dependencyEvidence [
        ekg-package:evidenceFile
            "use-case/banking/lending/loan-approval/story/approve-loan/approve-loan.ttl" ;
        ekg-artdep:evidenceSubject <urn:uuid:01a2cd6f-d098-7925-b775-6771aeb10d2a> ;
        ekg-artdep:evidencePredicate ekg-story:contributesTo ;
        ekg-artdep:evidenceObject <urn:uuid:01a2cd6f-ccc7-7bae-9db2-13353a5bc2bf>
    ] .
<urn:uuid:01a2cd6f-ccc7-7bae-9db2-13353a5bc2bf> rdfs:label "Faster Loan Decisions"@en .

# An ontology: one file imports it, and a query uses its terms.
_:loansOntology a ekg-package:PackageDependency ;
    ekg-package:packageName "acme/ontology-loans" ;
    ekg-package:versionRange "2.1" ;
    ekg-artdep:dependencyTarget <https://acme.example/ontology/loans> ;
    ekg-artdep:dependencyKind ekg-artdep:DeclaredImportDependency,
        ekg-artdep:NamespaceReferenceDependency ;
    ekg-artdep:dependencyEvidence [
        ekg-package:evidenceFile "use-case/banking/lending/loan-approval/loan-approval.ttl" ;
        ekg-artdep:evidencePredicate owl:imports ;
        ekg-artdep:evidenceObject <https://acme.example/ontology/loans>
    ], [
        ekg-package:evidenceFile
            "use-case/banking/lending/loan-approval/story/approve-loan/approve-loan.rq" ;
        ekg-artdep:referencedNamespace <https://acme.example/ontology/loans#>
    ] .
<https://acme.example/ontology/loans> rdfs:label "Loans Ontology"@en .

# A dataset of another publisher: the story Approve Loan reads it.
_:creditBureauData a ekg-package:PackageDependency ;
    ekg-package:packageName "globex/dataset-credit-bureau" ;
    ekg-package:versionRange "=2026.4.0" ;
    ekg-artdep:dependencyTarget <https://globex.example/dataset/credit-bureau> ;
    ekg-artdep:dependencyKind ekg-package:DataUseDependency ;
    ekg-artdep:dependencyEvidence [
        ekg-package:evidenceFile
            "use-case/banking/lending/loan-approval/story/approve-loan/approve-loan.ttl" ;
        ekg-artdep:evidenceSubject <urn:uuid:01a2cd6f-d098-7925-b775-6771aeb10d2a>
    ] .
<https://globex.example/dataset/credit-bureau> rdfs:label "Credit Bureau Data"@en .
```

### What is inside

- `ekg-package:packageName` is the long slug: the publisher, a slash, then the
  kind or stereotype and the slug. It is never written in the source files.
- `ekg-package:artifactKind` is one of `UseCaseKind`, `OntologyKind`,
  `TaxonomyKind`, `DatasetKind` and `DataProductKind`. Something that is both a
  use case and a data product is of the kind use case.
- `ekg-package:artifact` is the identifier of what is inside. For a use case it
  is its EKGID: a UUID URN of version 7 in lower case. An ontology, taxonomy,
  dataset or data product keeps the IRI it already has.
- The manifest gives the type and the title of what is inside, and can give a
  description, a license and a stereotype.

An ontology gets a package in the same way:

```turtle
# package.ttl of acme/ontology-loans
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix ekg-package: <https://ekgf.org/ontology/package#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .

<> a ekg-package:Package ;
    ekg-package:packageName "acme/ontology-loans" ;
    ekg-package:artifactKind ekg-package:OntologyKind ;
    ekg-package:artifact <https://acme.example/ontology/loans> .

<https://acme.example/ontology/loans> a owl:Ontology ;
    dcterms:title "Loans Ontology"@en ;
    dcterms:license <https://opensource.org/licenses/MIT> .
```

### Included parts

`ekg-package:includedPart` names every use case whose files are inside the
package, also a part of a part. Only a package of a use case has included
parts. A part with its own package that is not inside this one is a dependency
with the reason `SeparatePartDependency`.

How a part is packaged is stated on the part itself with
`ekg-use-case:packaging`, or follows from the default of its stereotype.
Affordability Rules is packaged with its parent and alone, so it is inside this
package and also has a package of its own. See the
[packaging guide](use-case-packaging.md).

### Dependencies

Each dependency is an `ekg-package:PackageDependency` with four facts:

| Fact | Term |
| --- | --- |
| The package that supplies it | `ekg-package:packageName` |
| The versions that fit | `ekg-package:versionRange` |
| The identifier of what is needed | `ekg-artdep:dependencyTarget` |
| The reason | `ekg-artdep:dependencyKind`, and `ekg-artdep:dependencyEvidence` for the file or thing that caused it |

The version range is written as in `ekgf.toml`: `2.1` means 2.1 or any later
2.x, and `=2026.4.0` means exactly that version. The exact version that a
release was built against is in the bill of materials.

There is one dependency for each thing that is needed. It can have several
reasons, each with its own evidence, as for the Loans Ontology above. One
package can supply several things: Lending supplies both the persona and the
outcome.

These are the reasons, with the relationship that the bill of materials uses
for each:

| Reason | What is needed | In SPDX |
| --- | --- | --- |
| `ekg-package:SeparatePartDependency` | A part with its own package | `hasOptionalComponent` |
| `ekg-package:SharedUseCaseDependency` | A use case from another branch | `dependsOn` |
| `ekg-package:InheritedPersonaDependency` | A persona that a parent owns | `hasProvidedDependency` |
| `ekg-package:InheritedDataElementDependency` | Data elements that a parent owns | `hasProvidedDependency` |
| `ekg-package:InheritedApplicationProfileDependency` | An application profile that a parent states | `hasProvidedDependency` |
| `ekg-package:OutcomeDependency` | An outcome that is defined elsewhere | `dependsOn` |
| `ekg-artdep:DeclaredImportDependency`, `ekg-artdep:TermReferenceDependency`, `ekg-artdep:NamespaceReferenceDependency`, `ekg-artdep:ShapeGraphDependency` | An ontology or taxonomy | `dependsOn` |
| `ekg-package:DataUseDependency` | A dataset or data product | `dependsOn` |

An included part is the SPDX relationship `contains`.

The evidence says which file or thing caused the dependency.
`ekg-package:evidenceFile` is the path of a file, relative to `files/` in the
package. `ekg-artdep:evidenceSubject` is the thing, such as the story. Give at
least one of the two. The predicate and object of the statement, or the
namespace that was referred to, can be added.

### Three special dependencies

```turtle
# More dependencies of acme/use-case-loan-approval
@prefix ekg-artdep: <https://ekgf.org/ontology/artifact-dependency#> .
@prefix ekg-package: <https://ekgf.org/ontology/package#> .
@prefix ekg-use-case: <https://ekgf.org/ontology/use-case#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

<> ekg-artdep:hasDependency _:countries, _:currencies, _:private .

# No package supplies this taxonomy: the dependency is external.
_:countries a ekg-package:PackageDependency ;
    ekg-artdep:dependencyTarget <https://standards.example/taxonomy/countries> ;
    ekg-package:targetVersion "2026-10" ;
    ekg-artdep:dependencyKind ekg-artdep:TermReferenceDependency ;
    ekg-artdep:dependencyEvidence [
        ekg-package:evidenceFile "use-case/banking/lending/loan-approval/loan-approval.ttl"
    ] ;
    ekg-artdep:resolution [
        ekg-artdep:resolutionStatus ekg-package:WithoutPackage
    ] .
<https://standards.example/taxonomy/countries> rdfs:label "Countries"@en .

# Named in ekgf.toml, but not looked up yet: not yet resolved.
_:currencies a ekg-package:PackageDependency ;
    ekg-package:packageName "globex/taxonomy-currencies" ;
    ekg-package:versionRange "=2026.4.0" ;
    ekg-artdep:dependencyKind ekg-artdep:TermReferenceDependency ;
    ekg-artdep:dependencyEvidence [
        ekg-package:evidenceFile "use-case/banking/lending/loan-approval/approval-limits.xlsx"
    ] ;
    ekg-artdep:resolution [
        ekg-artdep:resolutionStatus ekg-package:NotYetResolved ;
        ekg-artdep:resolutionMessage "Run ekgf update to look up globex/taxonomy-currencies."
    ] .

# A use case in a private repository: named by its identifier only.
_:private a ekg-package:PrivateDependency ;
    ekg-artdep:dependencyTarget <urn:uuid:01a2cd6f-d469-7188-b889-4e4b0620dcc0> ;
    ekg-artdep:dependencyKind ekg-package:SharedUseCaseDependency ;
    ekg-artdep:dependencyEvidence [
        ekg-artdep:evidenceSubject <urn:uuid:01a2cd6f-d469-7188-b889-4e4b0620dcc0> ;
        ekg-artdep:evidencePredicate ekg-use-case:usedIn ;
        ekg-artdep:evidenceObject <urn:uuid:01a2cd6f-ae3f-7c79-b1e7-3473501e2bef>
    ] .
```

| Dependency | Marked with | States | Leaves out |
| --- | --- | --- | --- |
| External: no package supplies it | The resolution status `ekg-package:WithoutPackage` | Identifier, and the version as its publisher writes it (`ekg-package:targetVersion`) | Package name and version range |
| Not yet resolved | The resolution status `ekg-package:NotYetResolved` | Package name and version range | The identifier, until the lock file has it |
| Private | The class `ekg-package:PrivateDependency` | Identifier and reason | Package name, version range, and the title and description of what is needed |

`ekg-package:WithoutPackage` is not `ekg-artdep:External`. The second says that
a target need not be loaded. The first says that it still has to be obtained in
another way.

## The release record

A `ekg-package:PackageRelease` is an `ekg-artpub:StandardsRelease`, so the
[publication terms](publication.md) apply: one version, a reference to what is
released, and approvals of that exact release.

```turtle
# Release 1.4.0 of acme/use-case-loan-approval
@prefix ekg-artgov: <https://ekgf.org/ontology/artifact-governance#> .
@prefix ekg-artpub: <https://ekgf.org/ontology/artifact-publication#> .
@prefix ekg-package: <https://ekgf.org/ontology/package#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix acme: <https://acme.example/packages/use-case-loan-approval/> .

acme:release-1.4.0 a ekg-package:PackageRelease ;
    ekg-package:packageName "acme/use-case-loan-approval" ;
    ekg-artpub:releaseVersion "1.4.0" ;
    ekg-artpub:releaseReference acme:reference ;
    ekg-package:contentChecksum
        "9f2b6c0e4d1a7b3c5e8f0a1b2c3d4e5f60718293a4b5c6d7e8f9a0b1c2d3e4f5" .

acme:reference a ekg-artgov:Reference ;
    ekg-artgov:refersTo <urn:uuid:01a2cd6f-ae3f-7c79-b1e7-3473501e2bef> .

# The business owner signed the PDF of this release.
acme:approval-1.4.0 a ekg-artpub:ReleaseApproval ;
    ekg-artpub:approvesRelease acme:release-1.4.0 ;
    ekg-artpub:approvedBy <https://acme.example/authority/lending> ;
    ekg-artpub:approvedAt "2026-12-31T09:00:00Z"^^xsd:dateTime ;
    rdfs:seeAlso <https://acme.example/approvals/use-case-loan-approval-1.4.0-signed.pdf> .

<https://acme.example/authority/lending> a ekg-artgov:Authority .
```

### Version

The version is `ekg-artpub:releaseVersion`, and it is mandatory. For a package
it is a semantic version:

- Three numbers, such as `1.4.0`. A preview adds a suffix after a hyphen, such as
  `0.0.0-preview.07cffb3`.
- No `+build` suffix, because registries do not allow a plus sign in a tag.
- One version never has two contents.

A publisher that releases by date or quarter has no semantic version. The
packager translates it and records the original with
`ekg-package:originalVersion`:

```turtle
# Release of globex/taxonomy-currencies with a translated version
@prefix ekg-artgov: <https://ekgf.org/ontology/artifact-governance#> .
@prefix ekg-artpub: <https://ekgf.org/ontology/artifact-publication#> .
@prefix ekg-package: <https://ekgf.org/ontology/package#> .
@prefix globex: <https://globex.example/packages/taxonomy-currencies/> .

globex:release-2026.4.0 a ekg-package:PackageRelease ;
    ekg-package:packageName "globex/taxonomy-currencies" ;
    ekg-artpub:releaseVersion "2026.4.0" ;
    ekg-package:originalVersion "2026-Q4" ;
    ekg-artpub:releaseReference globex:reference ;
    ekg-package:contentChecksum
        "0c1d2e3f4a5b6c7d8e9f00112233445566778899aabbccddeeff0a1b2c3d4e5f" .

globex:reference a ekg-artgov:Reference ;
    ekg-artgov:refersTo <https://globex.example/taxonomy/currencies> .
```

### Content checksum

`ekg-package:contentChecksum` is the SHA-256 of a list, as 64 hexadecimal
digits in lower case. The list has one line for `package.ttl` and one for every
file under `files/`, each with the SHA-256 of the file and its path, in the
format that `sha256sum` writes. The lines are sorted by path. From the
directory of an unpacked package:

```sh
find package.ttl files -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum | sha256sum
```

The bill of materials and the merged dataset are not in the list. SPDX has a
checksum for a package too, but that one does not notice a renamed file.

`package.ttl` is itself in the list. A manifest can therefore not state its own
content checksum: writing it down would change the file, and with it the
checksum. The content checksum is stated on the release:

- in the bill of materials, `bom.spdx.json`, which is not in the list;
- in the index of the site, which lists every package.

The shapes reject a content checksum or a version on a `ekg-package:Package`.

### Approval

A signed PDF is evidence that the business owner approved one release. Record it
as an `ekg-artpub:ReleaseApproval` that approves the package release, as in the
example above. When the content changes, the next release has another content
checksum and needs its own approval.

## Published on its own

An ontology, taxonomy, dataset or data product inside a use case directory is in
the package of that use case. To give it a package of its own as well, select it
in a publication profile with `ekg-artpub:publishesReference`. This needs no
term of the package ontology.

## Validation

The [package ontology](../ekgf-package.ttl) has SHACL shapes for manifests and
release records. Put the ontologies in the data graph too: the shapes need the
classes of the kinds, the reasons and the statuses.

```sh
cat ekgf-package.ttl ekgf-artifact-dependency.ttl ekgf-artifact-publication.ttl \
    ekgf-artifact-governance.ttl ekgf-use-case.ttl > package-ontologies.ttl
pyshacl -s package-ontologies.ttl -e package-ontologies.ttl -f human package.ttl
```

| Shape | Rejects |
| --- | --- |
| `PackageShape` | A package without one name, one kind, an identifier or a title; a version or content checksum in the manifest |
| `UseCasePackageShape` | A use case without an EKGID of version 7, a second use case, included parts in a package of another kind |
| `PackageKindShape` | A kind that does not agree with the type of what is inside |
| `PackageDependencyShape` | A dependency without a reason or evidence; a malformed name, version range or identifier |
| `PackageDependencyNameShape` | A dependency without package name or version range that is not private or external |
| `PackageDependencyTargetShape` | A dependency without identifier that is not marked as not yet resolved |
| `DependencyWithoutPackageShape` | An external dependency that still names a package |
| `PrivateDependencyShape` | A private dependency that reveals a name, range, title or description |
| `PackageReleaseShape` | A release without one semantic version, with a `+build` suffix, or without one content checksum |

Validation of one graph cannot see that a version has two contents, or that a
checksum is wrong. A registry checks the first when a release is published, and
a tool that unpacks a package checks the second.
