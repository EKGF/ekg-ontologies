#import "style.typ": *

#figure("What if there are many files?",
  "A row points to the part file it came from. The partitioned dataset also identifies that file as one of its parts.", {
  branch(
    ("Parquet file", "year=2026/part-01.parquet"),
    ("Partitioned dataset", "Orders"),
    ("Captured row", "Order 42"),
    "hasPart",
    "fromPart",
    left-in: true,
    right-in: true,
  )
})
