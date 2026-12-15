#import "style.typ": *

#figure("Which revision is current?",
  "The series retains a link to the reviewed revision and selects the revised file as current in the branch being read.", {
  branch(
    ("File series", "Quarterly report"),
    ("Earlier file version", "Reviewed revision"),
    ("Current file version", "Revised report"),
    "hasVersion",
    "currentVersion",
  )
})
