#import "style.typ": *

#figure("One meaning, three manifestations",
  "The customer identifier appears as a business term, a Python variable and a template placeholder.", {
  card((0, 0), 352, "Data element concept", "Customer identifier", palette: (blue, sky))
  card((-244, -202), 224, "Business term", "Customer ID")
  card((0, -202), 224, "Python variable", "customer_id")
  card((244, -202), 224, "Placeholder", "$m")

  // One shared predicate applies to all three branches.
  import cetz.draw: line
  line((0, -48), (0, -107), stroke: 1.7pt + blue)
  line((-244, -107), (244, -107), stroke: 1.7pt + blue)
  for x in (-244, 0, 244) {
    arrow((x, -107), (x, -154), "-|>", stroke: 1.7pt + blue)
  }
  item((0, -77), box(inset: 5pt, fill: white,
    label("hasManifestation", size: 17, color: blue, bold: true)))
})
