#import "style.typ": *

#figure("Can the technology change?",
  "A query and an API proxy can implement the same Find customer story. Each implementation belongs to one story.", {
  branch(
    ("Story", "Find customer"),
    ("Named statement", "Customer lookup query"),
    ("API proxy", "Customer directory API"),
    "implementedBy",
    "implementedBy",
  )
})
