#import "style.typ": *

#pair("What did the source actually contain?",
  "A captured value points to one row and one physical column. Both belong to the same worksheet view. A typed integer has the literal value 7 and can retain the original text 0007. A text identifier can keep all its leading zeros in the literal itself.",
  ("Where was the value found?", {
    card((0, 0), 520, "Captured value", "00123", palette: primary)
    card((0, -364), 520, "Worksheet view", "Orders", palette: context-card)
    for (x, role, location, link, back) in (
      (-185, "Row", "Order row", "valueOf", "isRowInView"),
      (185, "Column", "Customer identifier", "forColumn", "isColumnInView"),
    ) {
      card((x, -182), 342, role, location)
      relation((x, -48), (x, -134), link, blue)
      relation((x, -230), (x, -316), back, teal)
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
