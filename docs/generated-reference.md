# Generate the EKGF ontology family website

[Documentation index](../README.md#documentation)

[GraphArch](https://github.com/EKGF/grapharch/releases) builds
the EKGF website, a multipage ontology family reference and a PDF directly from
this checkout. The publication settings are in
[`publication/grapharch.ttl`](../publication/grapharch.ttl), which
[`.grapharch/grapharch.ttl`](../.grapharch/grapharch.ttl) names. They refer to
the existing EKGF family and authority UUIDs; they do not redefine those identities
or change ontology axioms. The generated reference is an editor's draft, not an
approved standards release.

This repository publishes from `main`. The website contains two further
publications, declared through `ga:containsTarget`: the family reference at
`spec/main/` and the PDF edition at `pdf/`. The paginated family reference does
not produce a combined PDF, so the PDF edition is a separate target. Its
`ga:TypstRenderer` renders the whole family as one document,
`pdf/ekgf-spec-ekg-ontologies.pdf`.

The [website](https://ekgf.org/ekg-ontologies/) uses the shared EKGF header,
footer, typography and theme controls, as other EKGF websites do. Its authored
introduction, illustrated guides and usage page live in
[`publication/site/`](../publication/site/). The site's primary navigation
places **Ontology family** and **PDF** in the second bar beside the site name.
The top bar carries shared EKGF navigation. These links are relative to the
website root. Links between publications, such as the reference's
download links, name the target IRI and GraphArch resolves its published
location.

The [family reference](https://ekgf.org/ekg-ontologies/spec/main/)
uses the same `ga:SpecificationPagesRenderer` as GraphArch's Commons showcase:
a family overview, one reference page per ontology, links between terms, and
shared search. The registered family explicitly selects `ga:collectionTerm
"family"`. It retains its own name, EKGF publishing authority and namespaces.
The [PDF edition](https://ekgf.org/ekg-ontologies/pdf/ekgf-spec-ekg-ontologies.pdf)
contains the complete reference as a book. The reference's
[documentation graph](https://ekgf.org/ekg-ontologies/spec/main/documentation.nq)
is available as a restorable RDF archive.

## Illustrated ontology guides

The [guide index](../publication/site/guides/index.md) lists the illustrated
guides. The Claim, Data Quality and Package ontologies have no guide yet. The
website, HTML reference and PDF share the same
[SVGs](../publication/site/figures/). GraphArch reads the website images from
Markdown, and the ordered figures and captions of the chapters as RDF: [the Data
Element figures](../publication/data-element-figures.ttl) and [the remaining
chapter figures](../publication/family-figures.ttl).

Use `pair` for two related diagrams that fit on a single page. It gives
each panel a numbered question. Use `figure` for a standalone diagram. When
adding diagrams, check that the complete chapter figure fits in the PDF and
stays legible.

To change a figure, edit its [Typst source](../publication/diagrams/) or the
shared `style.typ`. With Typst 0.15.1, Fletcher 0.6.0 and Arial available,
run these commands from the repository root.

```sh
python3 -B publication/diagrams/render.py
python3 -B publication/diagrams/render.py --check
```

Check that the guide and chapter use the same ordered illustrations.

```sh
python3 -B -m unittest discover -s tests -p test_ontology_guides.py
```

Keep the SVGs with the sources. They preserve native text labels and let
the normal site build run without a separate Typst installation.

## Build locally

Install the latest [GraphArch](https://github.com/EKGF/grapharch/releases), then
run this from the repository's root:

```sh
grapharch build --output _site
```

One command builds the three targets of `publication/grapharch.ttl`:

| Target | Renderer | Generated destination |
| --- | --- | --- |
| `doc:website` | `ga:WebsiteRenderer`, EKGF theme and documentation layout | `_site/site/` |
| `doc:specification` | `ga:SpecificationPagesRenderer` | `_site/site/spec/main/` |
| `doc:pdf` | `ga:TypstRenderer` | `_site/site/pdf/` |

Here `doc:` is `urn:ekgf-ontologies:documentation:`. The website has its own
scope and profile. The reference and the PDF edition use their own profiles,
which both publish the registered family. The configuration records this
arrangement in `annotation:markdownDescription`.

The build reads this checkout, including local edits. It copies no ontologies
into another repository and downloads no imports. `docs/` and `README.md` are
documentation for maintainers and are not part of the website.

The website and the family reference each have their own restorable
`documentation.nq`, at their `ga:documentationGraphPath`. `pdf/` holds only the
PDF, named `pdf/ekgf-spec-ekg-ontologies.pdf` on `main` and
`pdf/ekgf-spec-ekg-ontologies-pr-<number>.pdf` in pull-request previews.

Each ontology's earlier address, such as `spec/ekg-story/`, leads to its page
in the family reference. `ga:routeAlias` states these addresses.

To look at the website while you edit, run `grapharch serve`.

`_site/` is ignored by Git and by the build. Do not commit generated output.

## Build in GitHub Actions

The [GraphArch workflow](../.github/workflows/grapharch.yml) builds the site
for pull requests, pushes to `main`, scheduled runs and manual runs. It uses
the GraphArch action at `latest`, which runs the same command as above. Pull
requests build a preview and skip deployment. Successful builds on `main`
deploy the website, including the family reference, PDF and graphs, to GitHub
Pages.

Update the publication date and version URLs in the Turtle configuration when
preparing a new publication. Authority labels, family members, descriptions and
ontology terms continue to come from their existing source files and registry.
