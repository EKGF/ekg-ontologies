#import "style.typ": *

#pair("How did this graph get here?",
  "The load request identifies the source RDF file and the graph that should receive its data. The staging dataset points to its load request. The request belongs to the nightly pipeline.",
  ("What did the pipeline try to load?", {
    branch(
      ("Load request", "Nightly customer load"),
      ("Source file", "https://example.org/c.ttl"),
      ("Target graph", "urn:example:staging"),
      "source",
      "graph",
    )
  }),
  ("Which pipeline made the dataset?", {
    branch(
      ("Load request", "Nightly customer load"),
      ("Single-graph dataset", "Customer staging graph"),
      ("Pipeline", "Nightly import"),
      "loadedByLoadRequest",
      "inPipeline",
      left-in: true,
    )
  }),
)
