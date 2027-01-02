#import "style.typ": *

#pair("Does a published PDF mean a release was approved?",
  "A profile can select a family or select individual artifact references. A standalone ontology can be published on its own. An example run uses the handbook profile and produces a PDF. The run records how that output was generated.",
  ("What will the run publish?", {
    columns(
      ("Family profile", "Complete handbook"),
      ("Reference profile", "Single ontology guide"),
      ("Family", "EKGF Ontologies"),
      ("Artifact reference", "ekgf-data-element"),
      "publishesFamily",
      "publishesReference",
    )
  }),
  ("What produced this document?", {
    branch(
      ("Publication run", "Handbook build"),
      ("Profile", "Complete handbook"),
      ("Publication artifact", "Handbook PDF"),
      "publicationProfile",
      "publicationArtifact",
    )
  }),
)
