#import "style.typ": *

#figure("Two stories share a data element",
  "Find customer requires the identifier. Update customer leaves the mandatory flag unset, so the service treats the input as optional.", {
  let story = (muted, rgb("#eff4f8"))
  for (x, name, flag) in (
    (-185, "Find customer", "Required"),
    (185, "Update customer", "Optional by default"),
  ) {
    card((x, 0), 342, "Story", name, palette: story)
    relation((x, -48), (x, -136), "input", muted)
    card((x, -184), 342, "Story input", flag, palette: story)
    relation((x, -232), (x, -320), "dataElement", blue)
  }
  card((0, -368), 520, "Data element", "Customer identifier",
    palette: (blue, sky), note: "Shared by both stories")
})
