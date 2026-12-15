#import "style.typ": *

#pair("What changes when two teams improve the same result?",
  "One contribution connects Case intake to the shared outcome. Its description explains why collecting details early helps. Two distinct contributions point to the same outcome. A summary can list the outcome without the explanations.",
  ("Where does the explanation belong?", {
    branch(
      ("Contribution", "Collect missing details early"),
      ("Use case", "Case intake"),
      ("Outcome", "Shorter case handling time"),
      "useCase",
      "targetOutcome",
    )
  }),
  ("How can we see both contributions?", {
    branch(
      ("Shared outcome", "Shorter case handling time"),
      ("Intake contribution", "Collect details early"),
      ("Review contribution", "Assemble evidence faster"),
      "targetOutcome",
      "targetOutcome",
      left-in: true,
      right-in: true,
    )
  }),
)
