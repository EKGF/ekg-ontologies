# IRI stability

[Documentation index](../README.md#documentation)

Once an IRI is in a release, others use it in their data, queries and code. It
may still be renamed or removed, but never without a record. The old IRI is not
kept as an alias.

The [EKGF policy](../dataset/well-known-policies.ttl) asks for this with
`artgov:keepsReleasedIris true`. The record is
[`dataset/retired-iris.ttl`](../dataset/retired-iris.ttl). It covers every release
since v0.1.0.

## Rename or remove a released IRI

When the new IRI means the same, state the new name:

```turtle
@prefix artgov: <https://ekgf.org/ontology/artifact-governance#> .

<https://ekgf.org/ontology/raw#25pct>
    artgov:renamedTo <https://ekgf.org/ontology/raw#percentile25> .
```

When no single IRI replaces it, say what to do instead:

```turtle
@prefix artgov: <https://ekgf.org/ontology/artifact-governance#> .

<https://ekgf.org/ontology/raw#isViewIn>
    artgov:retirementNote "Follow https://ekgf.org/ontology/raw#hasView backwards."@en .
```

- Use `renamedTo` only if the old IRI can be replaced everywhere without
  changing the meaning.
- When a new name changes again, update the older entries too, so that each points
  to the newest name.
- Do not give a retired IRI a new meaning. If it returns with its old meaning,
  remove its entry.

## Find the new names

This query lists every rename:

```sparql
PREFIX artgov: <https://ekgf.org/ontology/artifact-governance#>

SELECT ?old ?new WHERE { ?old artgov:renamedTo ?new }
ORDER BY ?old
```

## The check

```sh
python3 -B scripts/check_released_iris.py
```

It compares the working tree with the latest release that it builds on, and
fails when:

- an IRI of that release is gone without a record
- a retired IRI is still defined
- an IRI is renamed to one that does not exist
- an entry is removed while its IRI is still gone

It only looks at IRIs that start with the `artgov:namespaceBaseIri` of a policy
with `artgov:keepsReleasedIris true`. It runs for every pull request. Use
`--release v0.1.0` to compare with an older release, and `--repository` to check
another repository that has such a policy and tags its releases as `v1.2.3`.

The check looks at whether an IRI is still there. It does not notice that its
meaning, domain or range changed.
