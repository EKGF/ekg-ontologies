#import "style.typ": *

#figure("Which move actually happened?",
  "The task points to its latest state record. That record identifies Running and links back to the earlier record for Queued.", {
  card((-185, 0), 342, "Task", "Import customer data", palette: primary)
  relation((-185, -48), (-185, -136), "inState", blue)
  for (y, heading, value) in ((-184, "Latest occurrence", "Running"), (-368, "Prior occurrence", "Queued")) {
    card((-185, y), 342, heading, if y == -184 { "Execution started" } else { "Work queued" })
    card((248, y), 216, "State", value, palette: context-card)
    relation((-14, y), (140, y), "currentState", teal, side: top)
  }
  relation((-185, -232), (-185, -320), "priorStateTransition", teal)
})
