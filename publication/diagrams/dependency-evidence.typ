#import "style.typ": *

#figure("What is the evidence?",
  "The Story Ontology has an explicit dependency on the Data Element Ontology. Its import statement supplies the evidence.", {
  card((0, 0), 504, "Semantic artifact", "Story Ontology", palette: neutral)
  relation((0, -48), (0, -132), "hasDependency", muted)
  card((0, -180), 504, "Explicit dependency", "Declared import", palette: primary)
  for (x, link, heading, value) in (
    (-185, "dependencyTarget", "Import target", "Data Element Ontology"),
    (185, "dependencyEvidence", "Source evidence", "owl:imports triple"),
  ) {
    relation((x, -228), (x, -312), link, blue)
    card((x, -360), 342, heading, value)
  }
})
