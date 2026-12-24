#import "style.typ": *

#figure("Which total should we read?",
  "The second signed total supersedes the first. The caller now owes 12 units in total, including the earlier 8.", {
  columns(
    ("Latest total", "Sequence 2"),
    ("Earlier total", "Sequence 1"),
    ("Cumulative amount", "12 units"),
    ("Cumulative amount", "8 units"),
    "callerOwes",
    "callerOwes",
    top-link: "supersedes",
  )
})
