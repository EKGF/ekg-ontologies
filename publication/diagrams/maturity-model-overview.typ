#import "style.typ": *

#pair("What does a maturity level tell us?",
  "The EKGF example model has four pillars and five numbered levels. A pillar describes the area of assessment and a level belongs to the scale. In this illustrative assessment, the Cataloguing area sits in the Data pillar and includes a capability for recording provenance.",
  ("What are the two dimensions?", {
    branch(
      ("Maturity model", "EKGF example model"),
      ("One of four pillars", "Data"),
      ("One of five levels", "Level 3"),
      "pillarInModel",
      "levelInModel",
      left-in: true,
      right-in: true,
    )
  }),
  ("Where would an assessor look for a capability?", {
    branch(
      ("Example capability area", "Cataloguing"),
      ("Example capability", "Record provenance"),
      ("Pillar", "Data"),
      "inArea",
      "inPillar",
      left-in: true,
    )
  }),
)
