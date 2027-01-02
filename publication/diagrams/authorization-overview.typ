#import "style.typ": *

#pair("How does a rule connect a group to a persona?",
  "One illustrative rule relates the Review team group to the Case reviewer persona. Separate rules for the East and West teams both refer to the Case reviewer persona.",
  ("What does one rule say?", {
    branch(
      ("Authorization rule", "Review team assignment"),
      ("Authorization group", "Review team"),
      ("Persona", "Case reviewer"),
      "hasGroup",
      "hasPersona",
    )
  }),
  ("Can different groups relate to the same persona?", {
    branch(
      ("Shared persona", "Case reviewer"),
      ("East team rule", "Eastern review assignment"),
      ("West team rule", "Western review assignment"),
      "hasPersona",
      "hasPersona",
      left-in: true,
      right-in: true,
    )
  }),
)
