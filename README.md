# Markdown 3D for IngeTrazo

Sync a Markdown note onto a 3D Text that already exists in the model,
created with IngeTrazo's native 3D Text tool. The first Markdown item
replaces the picked text in place, and every further item becomes
sibling groups below it, in the same font, size and position.

Tested on IngeTrazo 0.6.5.1 (Windows 10).

The two headline features are **KaTeX mathematics** and **Mermaid
diagrams**: math expressions render as readable 3D text with their
limits stacked the way KaTeX stacks them, and Mermaid blocks draw
as real diagrams - boxes, lifelines, arrows and shapes as native
geometry - instead of text rows. Both are described in full below,
and `katex_mermaid_examples.md` and
`navier_stokes_architecture.md` show them working together.

## KaTeX mathematics

Inline math (`$...$`) and display math (`$$...$$`, and fenced
`math`, `katex`, `latex` or `tex` blocks) are converted to
readable Unicode/linear notation for native 3D text. This is not
a full KaTeX renderer, so complex matrices and fractions stay as
compact linear text. What it does render faithfully is the
layout of limits and the common symbols: Greek letters, sums,
products, roots, fractions, relations and the operators of the
Navier-Stokes equations, for instance.

An integral's limits are positioned as limits: the lower limit
sits low (a subscript) and the upper limit high (a superscript).
A limit with no raised or lowered glyph - infinity, for
instance - is a smaller run shifted up (or down), so it reads
as a limit with no caret in the viewport: `\int_0^\infty`
shows a raised infinity at the top of the integral. That run is
created at body height and shrunk by the matrix in both
directions: a glyph created at a small height directly does not
render at its requested size (a lone infinity comes out giant).
A raised or lowered limit sits on the vertical axis of the
limit below it: the infinity above the zero of an integral is
centred on the zero, the way KaTeX stacks them. When a limit
follows another limit (the upper infinity of an integral from
minus infinity to infinity), it is centred on the whole limit
cluster below it. That centre is the centre of the drawn ink,
measured from the letters' meshes, not the font's advance: the
native 3D Text tool draws a glyph narrower than the room the
font gives it (a subscript zero) or wider (an infinity), and at
a different scale, so a run centred on the advance alone lands
visibly off the limit it belongs to. The advance still sets the
run's first position; the ink then pulls it onto the limit's
axis. The text after a pulled-back limit starts where that
limit actually ends, and moves with it when the ink correction
moves it, so no gap opens between the limit and what follows
it. The ink correction is best effort: it only refines a
position the advance already set, so a mesh that cannot be
read leaves the line on its advance position instead of
stopping the sync.

`katex_mermaid_examples.md` has integrals, sums, products,
roots, fractions and Greek letters. `navier_stokes_architecture.md`
has the Navier-Stokes equations in KaTeX: momentum, continuity,
the Reynolds number, the x-component and the viscous stress.

## Mermaid diagrams (UML)

A fenced `` ```mermaid ```` block is drawn as a real diagram in
the viewport, not as text rows: boxes, lifelines, arrows and
shapes, all as native geometry (real edges and faces), with only
the labels made from the native 3D Text tool. The diagram is
one item in the block; its first text (the first participant's
name, or the first node's label) is what the anchor rebuild
takes, and the rest of the diagram hangs below it. The geometry
lives in one group per element, so it selects, moves and exports
like anything drawn by hand, and a whole diagram is one object
the same way a line is.

- **Sequence diagram** (`sequenceDiagram`): participants stand in
  columns, each with a box at the top and one at the bottom and a
  dashed lifeline between them. A message is a horizontal line
  from one lifeline to another, with its label centred above it
  and an arrowhead at the far end (`->` solid, `->>` open,
  `-->` / `-->>` dashed, `-x` / `--x` a cross for a lost
  message). A note (`Note left/right/over of X: ...`) is a box
  beside the participant it belongs to, holding its lines
  (`<br/>` breaks the note into lines). Columns are spaced so
  the longest message label fits between two boxes.
- **Flowchart** (`graph` / `flowchart` with `LR`, `RL`, `TB`,
  `TD` or `BT`): nodes sit in ranks along the diagram's
  direction, and edges run from one node's edge to the next's,
  with an arrowhead at the far end and the label above the
  middle. An edge that goes and comes back between the same
  two nodes is two parallel lines, one to each side of the line
  they would share, with the labels at opposite ends, so the
  going and the returning arrow do not lie on top of each
  other. A diagram's central vertical axis sits on the
  symmetric vertical axis of the title that announces it -
  the line through the middle of the title's text - so the
  diagram is centred under its heading; with no title, the
  leftmost vertical axis, the extreme left of the leftmost
  card, sits at x = 0, the axis the Markdown text starts on.
  The start point's axis follows the text's axis: when the
  diagram is not the document's first item, its first text
  is a sibling, not the anchor, so the first node - its word
  and, for a state diagram, its dot - moves with the other
  cards instead of staying at x = 0.
  `A[rect]` is a rectangle, `A((circle))` a circle,
  `A{rhombus}` a diamond, `A(round rect)` a rounded rectangle,
  `A[[subroutine]]` a double rectangle. `-->`, `-- text -->`,
  `==>`, `---`, `-.->`, `--o` and `--x` are supported.
- **Class diagram** (`classDiagram`): a class is a box with its
  name in bold at the top, its members on their own lines
  below, and a divider between the two when it has members.
  Classes sit in ranks top to bottom, so a superclass sits
  above its subclasses, with room between the ranks, and a
  relationship runs as an elbow from one box's edge to the
  next's - out of one box, across, then into the next - so the
  long runs are vertical, with a filled triangle at the end its
  operator points to and the label above the middle.
- **State diagram** (`stateDiagram`): a state is a
  round-rectangle node, and a transition is a labelled arrow
  from one state to the next. States run top to bottom, with
  half as much room again between one card and the next. The
  start point is a small dot, 20% of the circle it would
  otherwise be, the way Mermaid draws it, with its word beside
  it.
- **Entity-relationship diagram** (`erDiagram`): an entity is
  a box with its name in bold at the top and its attributes
  below, and a relationship is a line between two boxes with
  its label, like a class diagram.
- A text that rides an arrow - a message label, a transition
  label, a relationship label - is half the size of the other
  texts, so it reads as a caption and does not crowd the
  diagram.
- Diagram types the graphical render does not cover yet still
  render as text rows: a list of classes and relationships,
  one line each.
- A line is a thin filled rectangle, half the height of a rule
  bar, so its length is exact; a circle, a rhombus and a round
  rectangle are filled faces, like Mermaid's node symbols, a
  participant box, a note box and a rectangular node are filled
  fields behind their labels, and an arrowhead is a filled
  triangle. The geometry wears the Faces colour from the panel
  (the default is the same light grey as a quote's field, and
  the quote's field wears it too). Every face sits at the base
  of the text's extrusion - just behind the letters' back face -
  so the labels read on top of it. Two diagrams are kept apart,
  with a clear line gap between them.

`example.md` includes a sequence diagram and a flowchart.
`katex_mermaid_examples.md` has a class diagram, a state
diagram and a Kanban board. `navier_stokes_architecture.md`
has a system diagram, a class diagram, a state diagram, an
entity-relationship diagram and a solver-loop flowchart.

<img width="640" height="314" alt="Markdown" src="https://github.com/user-attachments/assets/3222bc42-812d-4118-82f3-12dff7111594" />


## Install

1. Close IngeTrazo.
2. Copy `markdown_3d.py` into the plugins folder:

   `C:\Program Files\IngeTrazo\_internal\plugins\`
3. Remove any older copy of the plugin from that folder.
4. Open IngeTrazo again.

## Use

1. Create a 3D Text with the native tool (Draw > 3D Text), in the
   place, font, size and depth you want. That text is the anchor.
2. Open Extensions > Markdown 3D. The plugin lives in the side tray,
   as a panel, and stays there while you model.
3. Pick the anchor: click a 3D Text in the list, or select it in the
   viewport first and click "Use selected in viewport".
4. Open a `.md` file with "Open .md...", or write Markdown in the
   panel editor.
5. Click "Sync now" (or leave "Sync automatically" on). The 3D
   follows the Markdown: edit the note and the model updates.

Each line is one object in the viewport, not one group per
formatted run: the runs of a line sit under a single parent
group for that line, and the anchor line's further runs sit
under the anchor itself, so selecting or moving a line moves
the whole line. A diagram is one object the same way.

There are no size or position controls in the panel on purpose:
font, height, depth and position all come from the native text you
picked. Move, resize or restyle the anchor with the native tools
and the next sync follows it. Its color comes along too: the
anchor's own paint is given to every line the plugin creates, and
its real extruded depth is measured from the letters themselves,
so a text pushed deeper by hand still syncs at its true depth.

### Color and extruded

The panel has a "Color and extruded" section, with both controls
side by side, and a "Faces" row below them:

- **Color:** a button showing the current color. Click "Choose..."
  and pick a color; it applies to every line the plugin creates,
  including the first line (the anchor itself). Picking a 3D Text
  as the anchor does not clear a color chosen here: it only
  changes the starting point, so a fresh pick with no choice
  shows the new anchor's own color.
- **Extruded:** the depth of the created text, in the units
  configured in the system (0 to 1).
- **Faces:** the color of the diagram's faces: the fields, lines,
  shapes and arrowheads of a Mermaid diagram. The field behind
  a quote (`>`) wears it too. It starts as the same light grey
  as a quote's field. It is not an anchor property, so picking
  a new 3D Text does not change it.
- **Distance:** how far behind the text the faces sit, in the
  units configured in the system (0 to 0.1). 0 joins a face to
  the back of the text; the default keeps a small gap. A field
  sits a little deeper than a line, so the border lines read
  on top of it.

Both Color and Extruded start from the picked text's own color
and depth. Picking a new 3D Text sets both controls from that
text again.

### Options

- **Sync automatically:** syncs a short time after you stop typing
  or editing the file.
- **Save to the .md file when editing here:** writes editor changes
  back to the linked file.
- **Undoable sync (slower on large models):** off by default. When
  off, a sync applies directly, which is much faster on large
  models, but Ctrl+Z will not undo it. When on, the sync goes
  through the history, so it can be undone.
- **Remove extra lines:** deletes the sibling groups the plugin
  created, leaving only the anchor.

The status line reports how long each sync took and which phase was
slowest (`parse`, `rebuild`, `build` or `apply`).

## Markdown symbols

- `#` ... `######` headings: larger and bold. H1 is 2x the anchor
  height, H2 1.5x, H3 1.2x, H4 1.1x, H5 1x, H6 0.9x. `#` and `##`
  titles get a short thin bar under them, a fine line a quarter
  of the height of a rule bar.
- `**bold**` / `__bold__`: bold only where marked.
- `*italic*` / `_italic_`: italic only where marked.
  `***both***` is bold and italic where marked.
- `` `code` `` and fenced code blocks: shown in Courier New.
- `~~struck~~`: struck through.
- `[text](url)`: shows the text only. `![alt](url)`: shows the
  alt text, or `[image]`.
- `-`, `*`, `+` lists with bullets; numbered lists keep their
  numbers; nested lists are shifted right; `- [ ]` / `- [x]`
  tasks show empty and checked boxes.
- `> quote`: shifted right and backed by a soft grey field
  behind the text.
- `---`, `***`, `___` (and a line of `===` under a title): a
  short thin bar. A `---` at the very start of a file is a rule
  unless the lines under it look like YAML front matter.
- Tables: each cell is a group, side by side, with the header in
  bold and a thin bar under each row. Column alignment (`:--`,
  `--:`, `:--:`) is respected.
- Footnotes: the marker is dropped from the running text and the
  definition renders as `[n] text`.
- `<br>` breaks a line; `\*` and other escapes show the symbol
  literally.

`example.md` shows all of these in one short document.

## Kanban boards

A fenced `` ```kanban ```` block is a board, versioned in
Markdown and rendered in the viewport. Each `##` heading is a
column and each list item is a card: columns stand side by
side, left to right, and a column is its title in bold at the
top with its cards stacked below it, each card a filled field
with a border and its text inside. A checked card (`- [x]`) is
struck through; an unchecked card (`- [ ]`) is open. Move a
card by moving its line under another heading, and the board
follows the file: edit the Markdown, sync, and the 3D board
moves with it.

`kanban.md` is a dedicated board example.

## Notes

- The plugin creates one group per formatted run, so **bold** is
  bold only where it is marked and *italic* only where it is
  marked. Widths are measured from the actual font, so runs and
  table columns sit next to each other without touching.
- Long lines wrap at 56 visible characters, keeping their
  formatting.
- Only changed lines are rebuilt on a sync; unchanged lines keep
  their groups.
- There is no GLB export.
- The quote field is a soft grey; the color control does not
  change it.

## License

This program is free software: you can redistribute it and/or
modify it under the terms of the GNU General Public License as
published by the Free Software Foundation, either version 3 of
the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program. If not, see <https://www.gnu.org/licenses/>.

SPDX-License-Identifier: GPL-3.0-or-later
