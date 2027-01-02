#import "style.typ": *

#pair("Who received the update, and where?",
  "The recipient represents a person and has an email endpoint. The address belongs to the endpoint. A newsletter membership links a particular recipient to a collection. Consent evidence can refer to that membership.",
  ("How can one recipient have several addresses?", {
    branch(
      ("Recipient", "Newsletter subscriber"),
      ("Person", "Alex"),
      ("Email endpoint", "alex@example.org"),
      "representedResource",
      "hasEndpoint",
    )
  }),
  ("Which subscription are we discussing?", {
    branch(
      ("List membership", "Alex’s newsletter subscription"),
      ("Recipient list", "Monthly newsletter"),
      ("Recipient", "Newsletter subscriber"),
      "membershipCollection",
      "membershipRecipient",
    )
  }),
)
