"""Test data about stories, completed with the use case every story needs."""

from rdflib import Graph, Literal, Namespace, RDF, RDFS

from ekgid import ID
from test_governance_registry import turtle


STORY = Namespace("https://ekgf.org/ontology/story#")
USE_CASE = Namespace("https://ekgf.org/ontology/use-case#")

_ontology = turtle("ekgf-story.ttl")
_STORY_LINKS = set(_ontology.subjects(RDFS.domain, STORY.Story))
_LINKS_TO_STORIES = set(_ontology.subjects(RDFS.range, STORY.Story))


def in_use_case(data):
    """Return a copy in which each story without a use case is part of one.

    Tests of other story rules use this, so they fail only for their own reason.
    Documented examples must be complete and are validated without it.
    """
    stories = set(data.subjects(RDF.type, STORY.Story))
    for subject, predicate, value in data:
        if predicate in _STORY_LINKS:
            stories.add(subject)
        if predicate in _LINKS_TO_STORIES:
            stories.add(value)
    completed = Graph()
    completed += data
    for story in stories:
        if not isinstance(story, Literal) and (story, STORY.partOfUseCase, None) not in data:
            completed.add((story, STORY.partOfUseCase, ID.useCase))
            completed.add((ID.useCase, RDF.type, USE_CASE.UseCase))
    return completed
