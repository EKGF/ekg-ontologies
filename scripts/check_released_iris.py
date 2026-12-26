"""Check that no IRI of an earlier release disappears without a record.

An authority asks for this check with artgov:keepsReleasedIris in its policy. The
IRIs of the release that are not defined now must be recorded as retired, with
artgov:renamedTo or artgov:retirementNote.
"""

import argparse
from dataclasses import dataclass
from pathlib import Path
import subprocess
import sys

from rdflib import Graph, Literal, Namespace, RDF, URIRef


ARTGOV = Namespace("https://ekgf.org/ontology/artifact-governance#")


class CheckError(RuntimeError):
    """The check cannot run."""


@dataclass(frozen=True)
class Problem:
    iri: str
    text: str

    def __str__(self):
        return f"{self.iri}: {self.text}"


def protected_bases(graph):
    """The namespace base IRIs of the policies that keep their released IRIs."""
    bases = set()
    for policy in graph.subjects(ARTGOV.keepsReleasedIris, Literal(True)):
        base = graph.value(policy, ARTGOV.namespaceBaseIri)
        if base is None:
            raise CheckError(f"Policy {policy} keeps released IRIs but has no namespace base IRI")
        bases.add(str(base))
    return tuple(sorted(bases))


def defined(graph, bases):
    return {term for term in graph.subjects(RDF.type, None)
            if isinstance(term, URIRef) and str(term).startswith(bases)}


def retired(graph, bases):
    return {term for predicate in (ARTGOV.renamedTo, ARTGOV.retirementNote)
            for term in graph.subjects(predicate, None)
            if isinstance(term, URIRef) and str(term).startswith(bases)}


def problems(released, current):
    """What is wrong with the current graph, given the graph of a release."""
    bases = protected_bases(current)
    if not bases:
        return []
    now, gone = defined(current, bases), retired(current, bases)
    found = [Problem(iri, "in the release, but no longer defined and not recorded as retired")
             for iri in (defined(released, bases) | retired(released, bases)) - now - gone]
    found += [Problem(iri, "recorded as retired, but still defined") for iri in gone & now]
    for old, new in current.subject_objects(ARTGOV.renamedTo):
        if str(new).startswith(bases) and new not in now:
            found.append(Problem(old, f"renamed to {new}, which is not defined"))
    return sorted(found, key=str)


class Repository:
    """The Turtle files of a Git repository, now and in a release."""

    def __init__(self, root):
        self.root = Path(root)

    def _git(self, *arguments):
        result = subprocess.run(["git", "-C", str(self.root), *arguments],
                                capture_output=True, text=True)
        if result.returncode != 0:
            raise CheckError(f"git {' '.join(arguments)} failed: {result.stderr.strip()}")
        return result.stdout

    def latest_release(self):
        """The latest release that the checked-out commit builds on."""
        return self._git("describe", "--tags", "--abbrev=0", "--match", "v[0-9]*").strip()

    def current(self):
        graph = Graph()
        names = self._git("ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", "*.ttl")
        for name in sorted(set(filter(None, names.split("\0")))):
            if (self.root / name).exists():
                graph.parse(self.root / name, format="turtle")
        return graph

    def released(self, release):
        graph = Graph()
        names = self._git("ls-tree", "-r", "-z", "--name-only", release)
        for name in filter(None, names.split("\0")):
            if name.endswith(".ttl"):
                graph.parse(data=self._git("show", f"{release}:{name}"), format="turtle")
        return graph


def main():
    parser = argparse.ArgumentParser(description="Check that no released IRI disappears without a record.")
    parser.add_argument("--repository", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--release", help="Git tag to compare with (default: the latest release)")
    arguments = parser.parse_args()
    try:
        repository = Repository(arguments.repository)
        current = repository.current()
        if not protected_bases(current):
            print("No policy asks to keep released IRIs; nothing to check.")
            return 0
        release = arguments.release or repository.latest_release()
        found = problems(repository.released(release), current)
    except CheckError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    for problem in found:
        print(problem)
    if found:
        print(f"\n{len(found)} problems compared with {release}. Record each retired IRI as "
              "docs/iri-stability.md describes.")
        return 1
    print(f"Every IRI of {release} is still defined or recorded as retired.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
