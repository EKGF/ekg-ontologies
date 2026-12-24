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

    def test_all_chapters_have_guides_and_ordered_illustrations(self):
        self.assertEqual(set(self.figures.subjects(GA.figure)), set(self.members))
        index = (SITE / "guides/index.md").read_text()
        for ontology, slug in self.members.items():
            with self.subTest(ontology=ontology):
                guide = "../concepts.md" if slug == "concept" else f"{slug}.md"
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
                    image = PUBLICATION / str(self.figures.value(collector, GA.sourcePath))
                    self.assertEqual(image, (path.parent / src).resolve())
                    self.assertTrue(alt.strip())
                    svg = ET.parse(image)
                    self.assertTrue(svg.findtext(SVG + "title"))
                    description = svg.findtext(SVG + "desc")
                    self.assertTrue(description)
                    if slug != "concept":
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

    def test_shared_images_have_editable_sources_and_stay_out_of_site_data(self):
        excluded = set(map(str, self.settings.objects(DOC.project, GA.excludeSourcePath)))
        for config in PUBLICATION.glob("*-figures.ttl"):
            self.assertIn(config.relative_to(ROOT).as_posix(), excluded)
        # GraphArch counts all configured sources before selecting collectors.
        self.assertLessEqual(len(set(self.figures.objects(DOC.project, GA.collector))), 32)
        self.assertFalse(list(self.settings.subjects(GA.collectorType, GA.ImageCollector)))
        images = {p.stem for p in (SITE / "figures").glob("*.svg")}
        self.assertEqual(images, {Path(str(p)).stem for p in self.figures.objects(None, GA.sourcePath)})
        self.assertEqual(images, {p.stem for p in (PUBLICATION / "diagrams").glob("*.typ")
                                  if p.stem != "style"})
