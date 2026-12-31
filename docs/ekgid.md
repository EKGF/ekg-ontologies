# EKGID: the identifier of a use case

[Documentation index](../README.md#documentation)

Every use case, persona, story, outcome and data element is identified by an
**EKGID**: a UUID URN of version 7, in lower case. It is the subject of the thing
in RDF:

```turtle
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix use-case: <https://ekgf.org/ontology/use-case#> .
@prefix persona: <https://ekgf.org/ontology/persona#> .
@prefix story: <https://ekgf.org/ontology/story#> .
@prefix outcome: <https://ekgf.org/ontology/outcome#> .
@prefix data-element: <https://ekgf.org/ontology/data-element#> .

<urn:uuid:01942b6e-7c1a-7f3e-9b52-4d8e6a10c3f7> a use-case:UseCase ;
    rdfs:label "Loan Approval"@en .

<urn:uuid:01942b6e-80a2-7c11-8d04-91b6f2a7e350> a persona:Persona ;
    rdfs:label "Loan Officer"@en .

<urn:uuid:01942b6e-8f3d-7a6c-b1e9-3c5d7f0a2b48> a story:Story ;
    rdfs:label "Approve a loan"@en ;
    story:partOfUseCase <urn:uuid:01942b6e-7c1a-7f3e-9b52-4d8e6a10c3f7> .

<urn:uuid:01942b6e-9b77-7e02-a4c3-6d8f1b3e5a79> a outcome:Outcome ;
    rdfs:label "Faster loan decisions"@en .

<urn:uuid:01942b6e-a6c0-7d95-9f27-0e4a6c8b1d53> a data-element:DataElement ;
    rdfs:label "Loan amount"@en .
```

The EKGID says which thing is meant, and it never changes. Titles, slugs,
directories and publishers can all change. Every link in RDF to one of these
things, such as `use-case:partOf`, uses the EKGID.

## The rule

| Part | Rule |
| --- | --- |
| Form | `urn:uuid:` followed by a UUID in the usual 8-4-4-4-12 form |
| Version | 7, and no other version |
| Letters | Lower case only, in `urn:uuid:` and in the UUID |
| Kind of node | An IRI. A blank node has no identifier that others can use |

Each of the five ontologies has a shape for its own class, and all five have the
same rule:

| Class | Shape |
| --- | --- |
| `use-case:UseCase` | `use-case:UseCaseEkgidShape` |
| `persona:Persona` | `persona:PersonaEkgidShape` |
| `story:Story` | `story:StoryEkgidShape` |
| `outcome:Outcome` | `outcome:OutcomeEkgidShape` |
| `data-element:DataElement` | `data-element:DataElementEkgidShape` |

A need that use cases fill, a `claim:Need`, is identified by an EKGID in the
same way, and `claim:NeedEkgidShape` has the same rule. See [claims](claims.md).

A result of these shapes is a violation, so it is an error and not a warning.
These five are all refused:

```turtle
@prefix use-case: <https://ekgf.org/ontology/use-case#> .
@prefix persona: <https://ekgf.org/ontology/persona#> .
@prefix story: <https://ekgf.org/ontology/story#> .
@prefix outcome: <https://ekgf.org/ontology/outcome#> .
@prefix data-element: <https://ekgf.org/ontology/data-element#> .

# A web address, also when it ends in a slug or a UUID.
<https://ekgf.org/catalog/id/use-case/locations> a use-case:UseCase .

# A UUID of version 4.
<urn:uuid:0b0e6c1e-5d3a-4f6b-9c1d-2e7a8b9c0d1e> a persona:Persona .

# A UUID of version 5.
<urn:uuid:2ed6657d-e927-568b-95e1-2665a8aea6a2> a story:Story .

# Capitals.
<urn:uuid:01942B6E-9B77-7E02-A4C3-6D8F1B3E5A79> a outcome:Outcome .

# A blank node.
[] a data-element:DataElement .
```

## Why version 7 only

- **One rule from the start.** A UUID of version 4 is just as unique, but one
  simple rule costs little while there are few use cases.
- **Version 5 is a risk.** It is calculated from a name, so two publishers that
  start from the same name can get the same identifier.
- **Version 7 starts with the time of creation**, so identifiers sort in the
  order in which they were created. That helps databases and registries that
  index them. The order is only a convenience: do not draw conclusions from it.
- **Lower case only**, because two IRIs that differ in capitals are two
  different IRIs in RDF.

## Create it once

Create an EKGID when you create the thing, and keep it in the source file. Most
systems can make one, for example:

```sh
python3 -c "import uuid; print('urn:uuid:' + str(uuid.uuid7()))"   # Python 3.14
uuidgen -7                                                        # util-linux 2.40
```

- **Never calculate it** from a name, a path or the content. It would change when
  those change, or be the same as somebody else's.
- **A copy that goes its own way gets a new EKGID.** A copy that is only moved or
  mirrored keeps it.
- **It says which thing is meant, not who owns it.** Anyone can type the same
  UUID.

## What the shapes cannot see

The shapes check the form of an identifier. In RDF, two descriptions with the
same subject are one thing, so a shape cannot see that two files use one EKGID
for two different things. A tool that reads the files one by one has to check
that.

## What keeps its own identifier

Ontologies, taxonomies, datasets and data products keep the IRI that they
already have. So do stereotypes, data element sets and the other terms of an
ontology. They get no EKGID.

A [claim](claims.md) is identified by the address of its file. It names the
things it is about by their EKGID, and a stereotype by its own IRI.

The themes that the Outcome Ontology supplies, such as Resilience, are outcomes.
They have an EKGID like every other outcome, and are not terms of the ontology.
Their earlier IRIs are recorded in
[`dataset/retired-iris.ttl`](../dataset/retired-iris.ttl).
