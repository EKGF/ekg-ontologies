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

// Worked examples share a 712 pt drawing area. Place names and values in
// separate rows, with spacing for the full predicate on each connector.
#let primary = (blue, sky)
#let detail = (teal, mint)
#let context-card = (purple, lilac)
#let neutral = (muted, rgb("#eff4f8"))

#let branch(root, left-card, right-card, left-link, right-link,
            left-in: false, right-in: false) = {
  card((0, 0), 504, ..root, palette: primary)
  for (x, child, predicate, inward, colors) in (
    (-185, left-card, left-link, left-in, detail),
    (185, right-card, right-link, right-in, context-card),
  ) {
    card((x, -194), 342, ..child, palette: colors)
    let a = (x, -48)
    let b = (x, -146)
    relation(if inward { b } else { a }, if inward { a } else { b },
      predicate, if inward { colors.first() } else { blue })
  }
}

// Two columns for comparisons. The top cards can also be related.
#let columns(a, b, c, d, left-link, right-link, top-link: none, bottom-link: none,
             left-in: false, right-in: false) = {
  let across = top-link != none or bottom-link != none
  let width = if across { 254 } else { 342 }
  let x = (712 - width) / 2
  let gap = x - width / 2
  card((-x, 0), width, ..a, palette: primary)
  card((x, 0), width, ..b, palette: primary)
  card((-x, -194), width, ..c, palette: detail)
  card((x, -194), width, ..d, palette: detail)
  if top-link != none { relation((-gap, 0), (gap, 0), top-link, blue, side: top) }
  if bottom-link != none { relation((-gap, -194), (gap, -194), bottom-link, teal, side: top) }
  for (x, predicate, inward) in ((-x, left-link, left-in), (x, right-link, right-in)) {
    let a = (x, -48)
    let b = (x, -146)
    relation(if inward { b } else { a }, if inward { a } else { b },
      predicate, if inward { teal } else { blue })
  }
}

// Pair related questions on one plate, keeping each diagram at full width.
#let pair(title, description, first, second) = {
  set page(width: auto, height: auto, margin: 12pt, fill: white)
  set text(font: "Arial", size: 16pt, fill: ink, lang: "en")
  metadata((title: title, description: description))
  let panel(number, question, drawing) = stack(dir: ttb, spacing: 16pt,
    box(inset: (x: 2pt, y: 4pt))[
      #label(number, size: 20, bold: true, color: blue)
      #h(10pt)
      #label(question, size: 23, bold: true)
    ],
    cetz.canvas(length: 1pt, drawing))
  stack(dir: ttb, spacing: 22pt,
    panel("01", ..first),
    line(length: 712pt, stroke: 1pt + rule),
    panel("02", ..second))
}
