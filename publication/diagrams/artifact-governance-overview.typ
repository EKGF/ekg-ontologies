#import "style.typ": *

#pair("Who governs an ontology?",
  "The registered reference points to the Data Element Ontology and identifies its membership in EKGF Ontologies. The same reference points to the EKGF authority. The Enterprise Knowledge Graph Forum plays that role, and EDM Association is its legal owner.",
  ("What is the registry entry for?", {
    branch(
      ("Artifact reference", "ekgf-data-element"),
      ("Artifact", "Data Element Ontology"),
      ("Family", "EKGF Ontologies"),
      "refersTo",
      "inFamily",
    )
  }),
  ("Who plays the authority role?", {
    card((0, 0), 520, "Artifact reference", "ekgf-data-element", palette: neutral)
    relation((0, -48), (0, -132), "governedBy", muted)
    card((0, -180), 520, "Authority role", "EKGF", palette: primary)
    for (x, link, role, name) in (
      (-212, "isPlayedBy", "Organization", "Enterprise Knowledge Graph Forum"),
      (212, "legalOwner", "Legal owner", "EDM Association"),
    ) {
      relation((x, -228), (x, -312), link, blue)
      card((x, -360), 400, role, name)
    }
  }),
)
