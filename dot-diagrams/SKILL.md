---
name: dot-diagrams
description: Conventions for Graphviz .dot diagrams and their SVG renders. Load before creating or changing any .dot file, however small the change and even in passing during an unrelated task, and when the user asks for a diagram, schema or sketch of an architecture, workflow or data flow.
---

# Dot diagrams

## Sketch

When a request for a new diagram leaves its shape open, settle it with a sketch in your reply: boxes and arrows drawn with text characters in a fenced code block, laid out as the diagram will be, redrawn whole after each change. Write the `.dot` only once the user approves the sketch.

## Build

- Edit the `.dot` source only, the SVG is a build output never edited by hand.
- Generate SVGs with `make`, using the project's existing Makefile if any, otherwise one next to the `.dot` files:

  ```make
  all: $(patsubst %.dot,%.svg,$(wildcard *.dot))

  %.svg: %.dot
  	dot -Tsvg $< -o $@
  ```

- Gitignore the SVG, unless a Markdown file hosted on a public forge embeds it: then build a light and a dark SVG from the same `.dot`, and commit both. Replace the Makefile rules above with:

  ```make
  sources := $(wildcard *.dot)

  all: $(sources:.dot=-light.svg) $(sources:.dot=-dark.svg)

  %-light.svg: %.dot
  	dot -Gbgcolor=transparent -Tsvg $< -o $@

  %-dark.svg: %-light.svg svg-dark
  	./svg-dark $< $@
  ```

  Copy `<skill-dir>/svg-dark` next to the Makefile, where `<skill-dir>` is the directory you read this file from. It computes the dark colors from the light ones: set only the light colors, in the `.dot`.

  Embed them with:

  ```html
  <a href="name-light.svg">
    <picture>
      <source media="(prefers-color-scheme: light)" srcset="name-light.svg">
      <img src="name-dark.svg" alt="...">
    </picture>
  </a>
  ```

  If `rumdl check` then reports the inline HTML, add `<!-- rumdl-disable-file MD033 -->` at the top of the Markdown file.

## Check

After every change, run `make`, then:

1. Run `<skill-dir>/dot-check name.dot`. It prints warnings, then the defects, then the crossings between arrows, then the SVG's size. Positions are in points from the SVG's top left corner. It exits with status 1 on defects. Set the layout engine and its options in the `.dot` file, not on the build's command line.
2. Look at the result: rasterize the SVG itself with `rsvg-convert --dpi-x=72 --dpi-y=72 name.svg -o <scratchpad>/name.png`, not `dot -Tpng`, which draws with Graphviz's own renderer and fonts. When its look depends on the page embedding it (for example a slide), screenshot that page with a headless browser instead. The PNG is for your own check, show the user the SVG. Zoom on dense areas and crop: images are scaled down before you see them, and a gap of a few points disappears in a full view. `rsvg-convert` zooms and crops in one command, with a negative offset and a page size in pixels after the zoom. At 72 dpi, a point is a pixel before the zoom: a position (x, y) printed by `dot-check` lands at (z·x, z·y)px in a render zoomed z times. For example, this takes the 60 × 40pt area around (188, 167) of a 4× render:

   ```sh
   rsvg-convert --dpi-x=72 --dpi-y=72 -z 4 --left=-632px --top=-588px --page-width=240px --page-height=160px name.svg -o <scratchpad>/crop.png
   ```

With a light and a dark SVG, run `dot-check` once, on `name.dot`, then step 2 on `name-light.svg` and on `name-dark.svg`, the latter with `--background-color='#0d1117'`.

Show the user a diagram once `dot-check` reports no defects, or say which remain and why.

## Layout and text

- Readability over completeness: show the main flow and leave details to the prose. Split into several diagrams rather than cramming one.
- **Untangle arrows first:** keep them short and straight, with as few crossings as possible. Curve an arrow when that untangles the drawing.
- Align boxes on shared rows and columns, as far as the other aims allow.
- Draw the nodes the user agreed on. When the layout would read better with nodes added, merged or duplicated, propose it rather than doing it.
- Labels are a few words. Label an edge only when its meaning is not obvious.
- Give each node role its own style. Add a legend only as a last resort.
- Draw text, arrows and box outlines in black, or in gray for secondary elements, unless the user asks for color.
- Fill boxes with pale colors, of an OKLCH chroma close to 0.05, unless the user asks for brighter ones.
- Draw boxes with rounded corners: set `node [shape=box, style=rounded]` once at the top of the file. A node or role that sets its own `style` replaces the whole list, so repeat `rounded` in it, as in `style="rounded,filled"`.
- Draw boxes as rectangles clearly wider than tall, about twice or more. Give a box room for its arrows by widening it or aiming them with ports.
- Leave a margin around the drawing with `pad=0.2` on the graph.
- Set `fontname="DejaVu Sans,sans-serif"` at the top of the file on `graph`, `node` and `edge`, unless the user or the page embedding the diagram needs another font: the graph's font does not carry over to nodes and edges. Keep text sizes the same across the project's diagrams.

## Graphviz behavior

- To fix an arrow end that stops short at a rounded corner or at the fold of a `note`, widen the box with `width`, or aim that end at the middle of the side facing the arrow with a compass port (`tailport=e`, `headport=w`). Aim an arrowhead meeting its box at a shallow angle the same way, at the left or right side when the arrow runs more across than up or down, at the top or bottom otherwise, then move the boxes farther apart if `dot-check` still reports it. In a `dot` layout, a port also reroutes the arrow, and can bend it. Corner ports (`ne`, `sw`, ...) sit on the square corner, off the drawn line. A port shared by two arrows stacks their heads.
- `samehead` and `sametail` on `constraint=false` edges can start or end an arrow away from its node.
- In a `dot` layout, an edge label often touches its arrow or one nearby: pad it with a borderless HTML table, as in `label=<<table border="0" cellpadding="2"><tr><td>start</td></tr></table>>`.
- `dot` chooses the order within each row itself: `rank=same` fixes a row, but `group`, `weight` and invisible edges only nudge the order. When the drawing needs the order within rows set too, pin positions by hand with `neato`: `layout=neato`, `inputscale=72` for positions in points, `pos="x,y!"` on every node, `splines=line`, not `splines=true`, whose arrows detour around boxes and out of frames. Then:
  - A frame hugs its nodes, ignores `margin`, and its title lands on them: pad it with two invisible corner nodes, `[shape=point, style=invis, width=0, pos="x,y!"]`, the same distance beyond its outer boxes on every side: 8pt, or 16pt when an arrow crosses the frame. Add 20pt more at the top when the frame has a title. `width=0` keeps them from taking the size set by the frame's `node [width=...]`.
  - Nested frames are not drawn: declare the inner frame on its own, and place its nodes inside the outer one.
  - `lhead` and `ltail` are ignored, and an arrow runs straight between its nodes: to put an arrow's end on a frame's line or at a given spot on a box's side, place a node `[shape=point, style=invis, width=0]` there and attach the end to it; to bend an arrow, split it into arrows through such nodes, with `dir=none` on all but the last. Set `headclip=false` on each arrow ending at such a node and `tailclip=false` on each one leaving it: Graphviz stops arrows short of even a `width=0` point.
  - A `label` or `xlabel` is drawn against its arrow, and across it when the arrow slopes: place it with `taillabel`, `labelangle` and `labeldistance` instead.
- Place boxes yourself: try a change and read what `dot-check` reports, rather than working out its effects in advance or running a scripted search over positions.

## Source

- Comment groups of nodes and layout tricks. No dead code, no attribute set to its default value.
