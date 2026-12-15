#import "@preview/fletcher:0.6.0": cetz, node, edge

#let ink = rgb("#192f48")
#let muted = rgb("#445d74")
#let rule = rgb("#c4d3df")
#let blue = rgb("#244eaa")
#let teal = rgb("#086858")
#let sky = rgb("#eaf1ff")
#let mint = rgb("#e3f5f1")
#let purple = rgb("#62439a")
#let lilac = rgb("#f2edff")

#let figure(title, description, body) = {
  set page(width: auto, height: auto, margin: 12pt, fill: white)
  set text(font: "Arial", size: 16pt, fill: ink, lang: "en")
  metadata((title: title, description: description))
  cetz.canvas(length: 1pt, body)
}

// Typst normally outlines SVG glyphs. For publication, retain each label's
// baseline and style so the exporter can emit native SVG text instead.
#let label(s, size: 16, color: ink, bold: false) = box({
  set text(size: size * 1pt, fill: color, weight: if bold { "bold" } else { "regular" })
  if "native" in sys.inputs {
    context {
      let p = here().position()
      metadata((s: s, x: p.x.pt(), y: (p.y + measure(s).height).pt(),
        size: size, color: color.to-hex(), bold: bold))
    }
    hide(s)
  } else {
    s
  }
})

#let item = node.with(inset: 0pt, stroke: none, fill: none)

// Every card is 96 pt tall. The two rows distinguish the role from its example.
#let card(pos, width, heading, example, palette: (teal, mint), note: none) = {
  let (accent, tint) = palette
  let row(content, fill, radius) = block(
    width: width * 1pt, height: 48pt, inset: (x: 15pt), fill: fill,
    radius: radius, align(left + horizon, content))
  item(pos, block(radius: 9pt, stroke: 1.6pt + rule, fill: white, stack(
    row(grid(columns: (1fr, auto), align: left + horizon,
      label(heading, size: 20, color: accent, bold: true),
      if note != none { label(note, size: 17, color: accent) }), tint, (top: 9pt)),
    row(label(example, size: 21), white, (bottom: 9pt)))))
}

// Endpoints are already on card boundaries. Disable automatic node snapping.
#let arrow = edge.with(snap-to: (none, none))
#let relation(a, b, caption, color, side: center) = arrow(a, b, "-|>",
  box(inset: 5pt, fill: white, label(caption, size: 17, color: color, bold: true)),
  label-side: side, stroke: 1.7pt + color)
