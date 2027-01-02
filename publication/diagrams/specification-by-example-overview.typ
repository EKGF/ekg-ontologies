#import "style.typ": *

#pair("How do we know the story works?",
  "The scenario starts with customer 42 on file, calls the lookup and expects customer 42 in the result. The lookup scenario follows the creation scenario. Each belongs to a different story and both run on the same branch.",
  ("What should the test compare?", {
    card((0, 0), 574, "Scenario", "Lookup of an existing customer", palette: primary)
    for (x, heading, example, link, colors) in (
      (-244, "Initial state", "42 on file", "given", neutral),
      (0, "Story request", "Find ID 42", "when", detail),
      (244, "Expected result", "42 returned", "then", context-card),
    ) {
      card((x, -194), 224, heading, example, palette: colors)
      relation((x, -48), (x, -146), link, blue)
    }
  }),
  ("What if the identifier is generated?", {
    columns(
      ("Later scenario", "Look up new ID"),
      ("Earlier scenario", "Create a record"),
      ("Story", "Find customer"),
      ("Story", "Add customer"),
      "hasScenario",
      "hasScenario",
      top-link: "follows",
      left-in: true,
      right-in: true,
    )
  }),
)
