#import "style.typ": *

#pair("How can one resource have several display names?",
  "An ontology can have a full English label and a shorter English title for use under a family heading. A slug supplies a readable URL segment. A sort key controls where a resource appears among its siblings.",
  ("Which title should a reader see?", {
    branch(
      ("Example resource", "Identifiers vocabulary"),
      ("Full label in English", "Commons Identifiers Ontology"),
      ("Short title in English", "Identifiers Ontology"),
      "rdfs:label",
      "shortTitle",
    )
  }),
  ("How does a page get its address and position?", {
    branch(
      ("Example state", "Working draft"),
      ("URL segment", "working-draft"),
      ("Sort key", "01"),
      "slug",
      "sortKey",
    )
  }),
)
