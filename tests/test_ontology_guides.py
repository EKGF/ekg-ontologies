"""Keep the illustrated website, chapter figures and source vocabulary aligned."""
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

from rdflib import Graph, Namespace, OWL, RDF
from rdflib.namespace import DCTERMS

ROOT = Path(__file__).resolve().parents[1]
PUBLICATION = ROOT / "publication"
SITE = PUBLICATION / "site"
GA = Namespace("https://ekgf.org/ontology/grapharch#")
DOC = Namespace("urn:ekgf-ontologies:documentation:")
SVG = "{http://www.w3.org/2000/svg}"
# Ontologies that have no illustrated guide yet.
WITHOUT_GUIDE = {"claim", "data-quality", "package"}


class OntologyGuideTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.members = {}
        cls.vocabulary = Graph()
        for path in ROOT.glob("ekgf-*.ttl"):
            source = Graph().parse(path)
            ontology, = source.subjects(RDF.type, OWL.Ontology)
            cls.members[ontology] = path.stem.removeprefix("ekgf-")
            cls.vocabulary += source
        cls.settings = Graph().parse(PUBLICATION / "grapharch.ttl")
        cls.figures = Graph()
        for path in PUBLICATION.glob("*-figures.ttl"):
            cls.figures.parse(path)

    def test_illustrated_chapters_have_guides_and_ordered_illustrations(self):
        illustrated = {self.members[ontology] for ontology in self.figures.subjects(GA.figure)}
        self.assertEqual(illustrated, set(self.members.values()) - WITHOUT_GUIDE)
        index = (SITE / "guides/index.md").read_text()
        for ontology, slug in self.members.items():
            if slug in WITHOUT_GUIDE:
                continue
            with self.subTest(ontology=ontology):
                guide = "../data-elements.md" if slug == "data-element" else f"{slug}.md"
                self.assertIn(f"]({guide})", index)
                path = SITE / "guides" / guide
                images = re.findall(r"!\[([^\]]+)\]\(([^)]+)\)", path.read_text())
                ordered = sorted(self.figures.objects(ontology, GA.figure),
                                 key=lambda f: int(self.figures.value(f, GA.order, any=False)))
                panels = 0
                self.assertEqual(len(ordered), len(images))
                for order, (figure, (alt, src)) in enumerate(zip(ordered, images), 1):
                    self.assertIn((figure, RDF.type, GA.Figure), self.figures)
                    self.assertEqual(int(self.figures.value(figure, GA.order)), order)
                    self.assertTrue(self.figures.value(figure, DCTERMS.title, any=False))
                    asset = self.figures.value(figure, GA.asset, any=False)
                    collector, = (c for c in self.figures.objects(DOC.project, GA.collector)
                                  if (c, GA.asset, asset) in self.figures)
                    self.assertIn((collector, GA.collectorType, GA.ImageCollector), self.figures)
                    image = ROOT / str(self.figures.value(collector, GA.sourcePath))
                    self.assertEqual(image, (path.parent / src).resolve())
                    self.assertTrue(alt.strip())
                    svg = ET.parse(image)
                    self.assertTrue(svg.findtext(SVG + "title"))
                    description = svg.findtext(SVG + "desc")
                    self.assertTrue(description)
                    if slug != "data-element":
                        self.assertEqual(alt, description)
                        self.assertEqual(alt, str(self.figures.value(figure, DCTERMS.title)))
                    labels = {t.text for t in svg.iter(SVG + "text")}
                    panels += 2 if {"01", "02"} <= labels else 1
                self.assertGreaterEqual(panels, 2)

    def test_arrow_labels_name_vocabulary_properties(self):
        properties = {"rdf:type", "rdfs:label", "isPlayedBy"}  # RDF, RDFS and Commons
        for kind in (OWL.ObjectProperty, OWL.DatatypeProperty, OWL.AnnotationProperty):
            properties.update(str(p).split("#")[-1]
                              for p in self.vocabulary.subjects(RDF.type, kind))
        for path in (SITE / "figures").glob("*.svg"):
            with self.subTest(figure=path.name):
                # Predicates use lower camel case, headings use initial capitals.
                arrows = {t.text for t in ET.parse(path).iter(SVG + "text")
                          if t.get("font-weight") == "bold" and t.text[0].islower()}
                self.assertTrue(arrows)
                self.assertFalse(arrows - properties, arrows - properties)

    def test_shared_images_have_editable_sources(self):
        self.assertFalse(list(self.settings.subjects(GA.collectorType, GA.ImageCollector)))
        images = {p.stem for p in (SITE / "figures").glob("*.svg")}
        self.assertEqual(images, {Path(str(p)).stem for p in self.figures.objects(None, GA.sourcePath)})
        self.assertEqual(images, {p.stem for p in (PUBLICATION / "diagrams").glob("*.typ")
                                  if p.stem != "style"})
