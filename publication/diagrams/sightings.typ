#import "style.typ": *

#figure("One placeholder, two sightings",
  "Two separate parameter sightings point to the same $m placeholder in the Python string.Template language.", {
  card((0, 0), 520, "Template placeholder", "$m", note: "Python string.Template")
  for (x, title, source) in (
    (-185, "Find customer", "find-customer.rq.template"),
    (185, "Update customer", "update-customer.rq.template"),
  ) {
    card((x, -202), 342, title, source, palette: (purple, lilac), note: "Sighting")
    relation((x, -154), (x, -48), "occurrenceOf", purple)
  }
})
