#import "style.typ": *

#pair("What did the source actually contain?",
  "A captured value points to one row and one physical column. Both belong to the same worksheet view. A typed integer has the literal value 7 and can retain the original text 0007. A text identifier can keep all its leading zeros in the literal itself.",
  ("Where was the value found?", {
    card((0, 0), 520, "Captured value", "00123", palette: primary)
    card((0, -364), 520, "Worksheet view", "Orders", palette: context-card)
    for (x, role, location, link, view-link, from-view) in (
      (-185, "Row", "Order row", "valueOf", "isRowInView", false),
      (185, "Column", "Customer identifier", "forColumn", "hasColumn", true),
    ) {
      card((x, -182), 342, role, location)
      relation((x, -48), (x, -134), link, blue)
      let (a, b) = ((x, -230), (x, -316))
      relation(if from-view { b } else { a }, if from-view { a } else { b }, view-link,
        if from-view { purple } else { teal })
    }
  }),
  ("Which zeros are meaningful?", {
    branch(
      ("Captured value", "Padded number"),
      ("Typed integer", "7"),
      ("Original text", "0007"),
      "literalValue",
      "sourceText",
    )
  }),
)
