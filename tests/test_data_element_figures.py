"""The site guide and the Data Element Ontology chapter share the worked example."""
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

from rdflib import Graph, Namespace, RDF, URIRef
from rdflib.namespace import DCTERMS

ROOT = Path(__file__).resolve().parents[1]
PUBLICATION = ROOT / "publication"
GA = Namespace("https://ekgf.org/ontology/grapharch#")
PROJECT = URIRef("urn:ekgf-ontologies:documentation:project")
DATA_ELEMENT = Namespace("https://ekgf.org/ontology/data-element#")
SVG = "{http://www.w3.org/2000/svg}"


class DataElementFigureTests(unittest.TestCase):
    def test_chapter_and_guide_use_the_same_ordered_figures(self):
        config = Graph().parse(PUBLICATION / "grapharch.ttl")
        # build-site discovers Markdown images itself and rejects family collectors.
        self.assertFalse(list(config.subjects(GA.collectorType, GA.ImageCollector)))
        self.assertIn("publication/data-element-figures.ttl",
                      map(str, config.objects(PROJECT, GA.excludeSourcePath)))
        config.parse(PUBLICATION / "data-element-figures.ttl")
        figures = sorted(config.objects(URIRef(DATA_ELEMENT), GA.figure),
                         key=lambda f: int(config.value(f, GA.order, any=False)))
        self.assertEqual(len(figures), 4)
        paths = []
        for order, figure in enumerate(figures, 1):
            self.assertIn((figure, RDF.type, GA.Figure), config)
            self.assertEqual(int(config.value(figure, GA.order)), order)
            self.assertTrue(config.value(figure, DCTERMS.title))
            asset = config.value(figure, GA.asset, any=False)
            collector, = (c for c in config.objects(PROJECT, GA.collector)
                          if (c, GA.asset, asset) in config)
            self.assertIn((collector, GA.collectorType, GA.ImageCollector), config)
            path = PUBLICATION / str(config.value(collector, GA.sourcePath, any=False))
            self.assertTrue(path.is_file(), path)
            paths.append(path.relative_to(PUBLICATION / "site").as_posix())
        guide = (PUBLICATION / "site/data-elements.md").read_text()
        self.assertEqual(re.findall(r"!\[[^\]]+\]\(([^)]+)\)", guide), paths)

    def test_scanner_links_the_python_name_and_records_a_separate_sighting(self):
        document = (ROOT / "docs/data-elements.md").read_text()
        example, = re.findall(r"```turtle\n(.*?)```", document, re.DOTALL)
        data = Graph().parse(data=example, format="turtle")
        ex = Namespace("https://example.org/")
        self.assertIn((ex.customerIdentifier, DATA_ELEMENT.manifestation, ex.customerIdPython), data)
        self.assertIn((ex.scannerOccurrence, DATA_ELEMENT.occurrenceOf, ex.customerIdPython), data)
        self.assertIn((ex.scannerOccurrence, DATA_ELEMENT.foundIn, ex.customersFile), data)
        figure = ET.parse(PUBLICATION / "site/figures/code-scanner.svg")
        labels = [element.text for element in figure.iter(SVG + "text")]
        self.assertIn(str(data.value(ex.customerIdPython, DATA_ELEMENT.manifestationValue)), labels)
        self.assertIn(str(data.value(ex.scannerOccurrence, DATA_ELEMENT.sourcePath)), labels)
        self.assertIn(f"Line {data.value(ex.scannerOccurrence, DATA_ELEMENT.sourceLine)}", labels)

    def test_sightings_match_the_executable_story_example(self):
        document = (ROOT / "docs/story-data-element-usages.md").read_text()
        example, = re.findall(r"```turtle\n(.*?)```", document, re.DOTALL)
        data = Graph().parse(data=example, format="turtle")
        figure = ET.parse(PUBLICATION / "site/figures/sightings.svg")
        labels = [element.text for element in figure.iter(SVG + "text")]
        manifestation, = data.subjects(RDF.type, DATA_ELEMENT.TemplateParameterManifestation)
        self.assertIn(str(data.value(manifestation, DATA_ELEMENT.manifestationValue)), labels)
        sightings = list(data.subjects(DATA_ELEMENT.occurrenceOf, manifestation))
        self.assertEqual(labels.count("occurrenceOf"), len(sightings))
        for sighting in sightings:
            self.assertIn(str(data.value(sighting, DATA_ELEMENT.sourcePath)), labels)
