#import "style.typ": *

#pair("Who plays the story?",
  "The case reviewer plays the Check evidence story and carries responsibility for evidence quality. A senior reviewer is a more specific case reviewer. The example assigns escalation review to that specialist.",
  ("What is the reviewer responsible for?", {
    branch(
      ("Persona", "Case reviewer"),
      ("Story", "Check evidence"),
      ("Accountability", "Evidence quality"),
      "playedBy",
      "accountability",
      left-in: true,
    )
  }),
  ("When is a more specific persona useful?", {
    branch(
      ("Specialist persona", "Senior reviewer"),
      ("Broader persona", "Case reviewer"),
      ("Accountability", "Escalation review"),
      "isSubPersonaOf",
      "accountability",
    )
  }),
)
