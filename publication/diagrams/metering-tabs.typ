#import "style.typ": *

#figure("When does the caller need another tab?",
  "One caller session has two tabs with the same provider, one for retrieval and one for compute.", {
  card((0, 0), 520, "Caller session", "Run a customer report", palette: primary)
  for (x, service, terms) in ((-185, "Data retrieval", "Price per block"), (185, "Compute", "Price per job")) {
    relation((x, -48), (x, -134), "hasTab", blue)
    card((x, -182), 342, "Tab with provider A", service)
    relation((x, -230), (x, -316), "hasTerms", teal)
    card((x, -364), 342, "Agreed terms", terms, palette: context-card)
  }
})
