#import "style.typ": *

#pair("What stays the same when a file changes?",
  "The directory entry puts the name report.pdf in Reviews and points to the report’s file series. One attachment pins the reviewed file version. Another follows the series as its current version changes.",
  ("Where does the filename belong?", {
    branch(
      ("Directory entry", "report.pdf"),
      ("Parent directory", "Reviews"),
      ("File series", "Quarterly report"),
      "parent",
      "target",
    )
  }),
  ("Should a link follow future edits?", {
    columns(
      ("Review attachment", "ExactVersion"),
      ("Reading list attachment", "TrackSeries"),
      ("Immutable file version", "Reviewed revision"),
      ("File series", "Quarterly report"),
      "targetVersion",
      "targetSeries",
    )
  }),
)
