#import "style.typ": *

#figure("Why can two workspaces disagree?",
  "The same dependency is loaded in one example workspace and known but unloaded in another.", {
  card((0, 0), 520, "Dependency", "Import of Data Element Ontology", palette: primary)
  for (x, workspace, status) in ((-185, "Workspace A", "Loaded"), (185, "Workspace B", "Unloaded")) {
    relation((x, -48), (x, -134), "resolution", blue)
    card((x, -182), 342, "Resolution", workspace)
    relation((x, -230), (x, -316), "resolutionStatus", teal)
    card((x, -364), 342, "Status", status, palette: context-card)
  }
})
