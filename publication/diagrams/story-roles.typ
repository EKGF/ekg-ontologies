#import "style.typ": *

#figure("What goes in and what comes back?",
  "Find customer owns an input and an output. Each usage refers to the concept that gives it meaning.", {
  card((0, 0), 512, "Story", "Find customer", palette: primary)
  for (x, role, predicate, meaning) in (
    (-185, "Story input", "hasInputConcept", "Customer identifier"),
    (185, "Story output", "hasOutputConcept", "Customer"),
  ) {
    relation((x, -48), (x, -136), predicate, blue)
    card((x, -184), 342, role, if x < 0 { "Required" } else { "Returned record" })
    relation((x, -232), (x, -320), "hasConcept", teal)
    card((x, -368), 342, "Data element concept", meaning, palette: context-card)
  }
})
