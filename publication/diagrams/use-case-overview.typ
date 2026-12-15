#import "style.typ": *

#pair("Where does a use case belong?",
  "Case intake belongs to Case review. Appeal review also uses Case intake without becoming its parent. Case review owns the vocabulary. Case intake can use the customer identifier from that vocabulary.",
  ("Which link describes the tree?", {
    branch(
      ("Use case", "Case intake"),
      ("Parent use case", "Case review"),
      ("Also used by", "Appeal review"),
      "partOf",
      "usedIn",
    )
  }),
  ("Who owns the words a story uses?", {
    columns(
      ("Child use case", "Case intake"),
      ("Parent use case", "Case review"),
      ("Data element", "Customer identifier"),
      ("Data element set", "Case vocabulary"),
      "usedInUseCase",
      "ownsDataElementSet",
      top-link: "partOf",
      bottom-link: "inDataElementSet",
      left-in: true,
    )
  }),
)
