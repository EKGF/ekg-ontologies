"""Source discovery for tests that inspect all repository Turtle files."""


def turtle_sources(root):
    # The publication tree contains both generated RDF and directories named *.ttl.
    return sorted(path for path in root.rglob("*.ttl")
                  if not path.is_relative_to(root / "_site") and path.is_file())
