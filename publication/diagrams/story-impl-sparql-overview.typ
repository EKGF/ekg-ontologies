#import "style.typ": *

#pair("What turns a template into a SPARQL query?",
  "The lookup implementation selects both a statement template and a renderer for that template. The template declares Python string.Template syntax. The selected renderer must support that same language profile.",
  ("What does the implementation select?", {
    branch(
      ("Template implementation", "Find customer"),
      ("Statement template", "find-customer.rq.template"),
      ("Template renderer", "Lookup renderer"),
      "hasTemplate",
      "usesRenderer",
    )
  }),
  ("Does the renderer understand this template?", {
    branch(
      ("Template language", "Python string.Template"),
      ("Statement template", "find-customer.rq.template"),
      ("Template renderer", "Lookup renderer"),
      "templateLanguage",
      "supportsTemplateLanguage",
      left-in: true,
      right-in: true,
    )
  }),
)
