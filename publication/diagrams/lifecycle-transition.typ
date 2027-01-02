#import "style.typ": *

#figure("Which move is permitted?",
  "The execution lifecycle permits a transition from Queued to Running. The same rule can apply to many tasks.", {
  branch(
    ("Permitted transition", "Queued to running"),
    ("Starting state", "Queued"),
    ("Destination state", "Running"),
    "fromState",
    "toState",
  )
})
