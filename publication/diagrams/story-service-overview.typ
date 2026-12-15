#import "style.typ": *

#pair("How does a story become a service call?",
  "Find customer points to its service. A SPARQL result description points back to the story that produces the rows. The customerId parameter belongs to the lookup statement and also identifies the Find customer story.",
  ("Which service runs the lookup?", {
    branch(
      ("Story", "Find customer"),
      ("Story service", "Customer directory"),
      ("SPARQL results", "Customer rows"),
      "providedBy",
      "resultFor",
      right-in: true,
    )
  }),
  ("Which statement takes this parameter?", {
    branch(
      ("Parameter", "customerId"),
      ("Statement", "Customer lookup query"),
      ("Story", "Find customer"),
      "parameterFor",
      "on",
    )
  }),
)
