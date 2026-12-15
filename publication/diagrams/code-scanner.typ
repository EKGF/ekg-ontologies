#import "style.typ": *

#figure("A code scanner finds another manifestation",
  "The scanner traces the Customer ID field to customer_id. Its sighting at line 42 points to both the Python identifier and the file customers.py.", {
  card((0, 0), 266, "Data element concept", "Customer identifier", palette: (blue, sky))
  card((446, 0), 266, "Python variable", "customer_id")
  card((0, -194), 266, "Source file", "customers.py", palette: (muted, rgb("#eff4f8")))
  card((446, -194), 266, "Scanner sighting", "Line 42", palette: (purple, lilac))

  relation((133, 0), (313, 0), "hasManifestation", blue, side: top)
  relation((446, -146), (446, -48), "occurrenceOf", purple)
  relation((313, -194), (133, -194), "foundIn", purple, side: top)
})
