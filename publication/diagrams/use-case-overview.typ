#import "style.typ": *

#pair("Where does a use case belong?",
  "Case intake belongs to Case review. Appeal review also uses Case intake without becoming its parent. Case review owns the vocabulary. Case intake can use the customer identifier from that vocabulary.",
  ("Which link describes the tree?", {
    branch(
      ("Use case", "Case intake"),
      ("Parent use case", "Case review"),
      ("Also used by", "Appeal review"),
      "isPartOf",
      "isUsedIn",
    )
  }),
  ("Who owns the words a story uses?", {
    columns(
      ("Child use case", "Case intake"),
      ("Parent use case", "Case review"),
      ("Concept", "Customer identifier"),
      ("Concept set", "Case vocabulary"),
      "usesConcept",
      "ownsConceptSet",
      top-link: "isPartOf",
      bottom-link: "inConceptSet",
    )
  }),
)
