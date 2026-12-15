#import "style.typ": *

#pair("What can the business do?",
  "Data sharing and marketplace is a Capability. Designing and managing data products is a SubCapability. A capability describes an ability. A domain describes a subject area. The vocabulary supplies no link assigning the ability to a domain.",
  ("How are the two examples classified?", {
    columns(
      ("Example activity", "Data sharing and marketplace"),
      ("Example activity", "Design and management"),
      ("Declared class", "Capability"),
      ("Declared class", "SubCapability"),
      "rdf:type",
      "rdf:type",
    )
  }),
  ("Where would a subject area fit?", {
    columns(
      ("Business ability", "Data sharing and marketplace"),
      ("Proposed subject area", "Data management"),
      ("Declared class", "Capability"),
      ("Proposed class", "CapabilityDomain"),
      "rdf:type",
      "rdf:type",
    )
  }),
)
