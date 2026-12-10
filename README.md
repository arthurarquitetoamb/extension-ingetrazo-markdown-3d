
# Markdown 3D for IngeTrazo

[](https://github.com/arthurarquitetoamb/extension-ingetrazo-markdown-3d#markdown-3d-for-ingetrazo)

Sync a Markdown note onto a 3D Text that already exists in the model, created with IngeTrazo's native 3D Text tool. The first Markdown item replaces the picked text in place, and every further item becomes sibling groups below it, in the same font, size and position.

Tested on IngeTrazo 0.6.5.1 (Windows 10).

The two headline features are **KaTeX mathematics** and **Mermaid diagrams**: math expressions render as readable 3D text with their limits stacked the way KaTeX stacks them, and Mermaid blocks draw as real diagrams - boxes, lifelines, arrows and shapes as native geometry - instead of text rows. 

## KaTeX mathematics

[](https://github.com/arthurarquitetoamb/extension-ingetrazo-markdown-3d#katex-mathematics)

Inline math (`$...$`) and display math (`$$...$$`, and fenced `math`, `katex`, `latex` or `tex` blocks) are converted to readable Unicode/linear notation for native 3D text. This is not a full KaTeX renderer, so complex matrices and fractions stay as compact linear text. What it does render faithfully is the layout of limits and the common symbols: Greek letters, sums, products, roots, fractions, relations and the operators of the Navier-Stokes equations, for instance.

## Mermaid diagrams (UML)

[](https://github.com/arthurarquitetoamb/extension-ingetrazo-markdown-3d#mermaid-diagrams-uml)

A fenced `` ```mermaid ```` block is drawn as a real diagram in the viewport, not as text rows: boxes, lifelines, arrows and shapes, all as native geometry (real edges and faces), with only the labels made from the native 3D Text tool. The diagram is one item in the block; its first text (the first participant's name, or the first node's label) is what the anchor rebuild takes, and the rest of the diagram hangs below it. The geometry lives in one group per element, so it selects, moves and exports like anything drawn by hand, and a whole diagram is one object the same way a line is.

-   **Sequence diagram** (`sequenceDiagram`): participants stand in columns, each with a box at the top and one at the bottom and a dashed lifeline between them. A message is a horizontal line from one lifeline to another, with its label centred above it and an arrowhead at the far end (`->` solid, `->>` open, `-->` / `-->>` dashed, `-x` / `--x` a cross for a lost message). A note (`Note left/right/over of X: ...`) is a box beside the participant it belongs to, holding its lines (`<br/>` breaks the note into lines). Columns are spaced so the longest message label fits between two boxes.
-   **Flowchart** (`graph` / `flowchart` with `LR`, `RL`, `TB`, `TD` or `BT`): nodes sit in ranks along the diagram's direction, and edges run from one node's edge to the next's, with an arrowhead at the far end and the label above the middle. An edge that goes and comes back between the same two nodes is two parallel lines, one to each side of the line they would share, with the labels at opposite ends, so the going and the returning arrow do not lie on top of each other. A diagram's central vertical axis sits on the symmetric vertical axis of the title that announces it - the line through the middle of the title's text - so the diagram is centred under its heading; with no title, the leftmost vertical axis, the extreme left of the leftmost card, sits at x = 0, the axis the Markdown text starts on. The start point's axis follows the text's axis: when the diagram is not the document's first item, its first text is a sibling, not the anchor, so the first node - its word and, for a state diagram, its dot - moves with the other cards instead of staying at x = 0. `A[rect]` is a rectangle, `A((circle))` a circle, `A{rhombus}` a diamond, `A(round rect)` a rounded rectangle, `A[[subroutine]]` a double rectangle. `-->`, `-- text -->`, `==>`, `---`, `-.->`, `--o` and `--x` are supported.



[![Markdown](https://private-user-images.githubusercontent.com/336195115/736750502-3222bc42-812d-4118-82f3-12dff7111594.jpg?jwt=eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpc3MiOiJnaXRodWIuY29tIiwiYXVkIjoicmF3LmdpdGh1YnVzZXJjb250ZW50LmNvbSIsImtleSI6ImtleTUiLCJleHAiOjE3OTY5Mzg3MzQsIm5iZiI6MTc5NjkzODQzNCwicGF0aCI6Ii8zMzYxOTUxMTUvNzM2NzUwNTAyLTMyMjJiYzQyLTgxMmQtNDExOC04MmYzLTEyZGZmNzExMTU5NC5qcGc_WC1BbXotQWxnb3JpdGhtPUFXUzQtSE1BQy1TSEEyNTYmWC1BbXotQ3JlZGVudGlhbD1BS0lBVkNPRFlMU0E1M1BRSzRaQSUyRjIwMjYxMjEwJTJGdXMtZWFzdC0xJTJGczMlMkZhd3M0X3JlcXVlc3QmWC1BbXotRGF0ZT0yMDI2MTIxMFQyMTMzNTRaJlgtQW16LUV4cGlyZXM9MzAwJlgtQW16LVNpZ25hdHVyZT1jYWZkZTk0MDAxZjg0MzVjNzczNjEwZDk5MjIzZTgwNWIyNTA4MzQ1YTZjZmI1MDlhOTkyNTYyZDJlOTMxZjg1JlgtQW16LVNpZ25lZEhlYWRlcnM9aG9zdCZyZXNwb25zZS1jb250ZW50LXR5cGU9aW1hZ2UlMkZqcGVnIn0.86oDv8AfE9sKhtOdCqCbMvu9KxP89ClOXKZ02Me3WAE)](https://private-user-images.githubusercontent.com/336195115/736750502-3222bc42-812d-4118-82f3-12dff7111594.jpg?jwt=eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJpc3MiOiJnaXRodWIuY29tIiwiYXVkIjoicmF3LmdpdGh1YnVzZXJjb250ZW50LmNvbSIsImtleSI6ImtleTUiLCJleHAiOjE3OTY5Mzg3MzQsIm5iZiI6MTc5NjkzODQzNCwicGF0aCI6Ii8zMzYxOTUxMTUvNzM2NzUwNTAyLTMyMjJiYzQyLTgxMmQtNDExOC04MmYzLTEyZGZmNzExMTU5NC5qcGc_WC1BbXotQWxnb3JpdGhtPUFXUzQtSE1BQy1TSEEyNTYmWC1BbXotQ3JlZGVudGlhbD1BS0lBVkNPRFlMU0E1M1BRSzRaQSUyRjIwMjYxMjEwJTJGdXMtZWFzdC0xJTJGczMlMkZhd3M0X3JlcXVlc3QmWC1BbXotRGF0ZT0yMDI2MTIxMFQyMTMzNTRaJlgtQW16LUV4cGlyZXM9MzAwJlgtQW16LVNpZ25hdHVyZT1jYWZkZTk0MDAxZjg0MzVjNzczNjEwZDk5MjIzZTgwNWIyNTA4MzQ1YTZjZmI1MDlhOTkyNTYyZDJlOTMxZjg1JlgtQW16LVNpZ25lZEhlYWRlcnM9aG9zdCZyZXNwb25zZS1jb250ZW50LXR5cGU9aW1hZ2UlMkZqcGVnIn0.86oDv8AfE9sKhtOdCqCbMvu9KxP89ClOXKZ02Me3WAE)

## Install

[](https://github.com/arthurarquitetoamb/extension-ingetrazo-markdown-3d#install)

1.  Close IngeTrazo.
    
2.  Copy `markdown_3d.py` into the plugins folder:
    
    `C:\Program Files\IngeTrazo\_internal\plugins\`
    
3.  Remove any older copy of the plugin from that folder.
    
4.  Open IngeTrazo again.
    

## Use

[](https://github.com/arthurarquitetoamb/extension-ingetrazo-markdown-3d#use)

1.  Create a 3D Text with the native tool (Draw > 3D Text), in the place, font, size and depth you want. That text is the anchor.
2.  Open Extensions > Markdown 3D. The plugin lives in the side tray, as a panel, and stays there while you model.
3.  Pick the anchor: click a 3D Text in the list, or select it in the viewport first and click "Use selected in viewport".
4.  Open a `.md` file with "Open .md...", or write Markdown in the panel editor.
5.  Click "Sync now" (or leave "Sync automatically" on). The 3D follows the Markdown: edit the note and the model updates.

Each line is one object in the viewport, not one group per formatted run: the runs of a line sit under a single parent group for that line, and the anchor line's further runs sit under the anchor itself, so selecting or moving a line moves the whole line. A diagram is one object the same way.

There are no size or position controls in the panel on purpose: font, height, depth and position all come from the native text you picked. Move, resize or restyle the anchor with the native tools and the next sync follows it. Its color comes along too: the anchor's own paint is given to every line the plugin creates, and its real extruded depth is measured from the letters themselves, so a text pushed deeper by hand still syncs at its true depth.

### Color and extruded

[](https://github.com/arthurarquitetoamb/extension-ingetrazo-markdown-3d#color-and-extruded)

The panel has a "Color and extruded" section, with both controls side by side, and a "Faces" row below them:

-   **Color:** a button showing the current color. Click "Choose..." and pick a color; it applies to every line the plugin creates, including the first line (the anchor itself). Picking a 3D Text as the anchor does not clear a color chosen here: it only changes the starting point, so a fresh pick with no choice shows the new anchor's own color.
-   **Extruded:** the depth of the created text, in the units configured in the system (0 to 1).
-   **Faces:** the color of the diagram's faces: the fields, lines, shapes and arrowheads of a Mermaid diagram. The field behind a quote (`>`) wears it too. It starts as the same light grey as a quote's field. It is not an anchor property, so picking a new 3D Text does not change it.
-   **Distance:** how far behind the text the faces sit, in the units configured in the system (0 to 0.1). 0 joins a face to the back of the text; the default keeps a small gap. A field sits a little deeper than a line, so the border lines read on top of it.

Both Color and Extruded start from the picked text's own color and depth. Picking a new 3D Text sets both controls from that text again.

### Options

[](https://github.com/arthurarquitetoamb/extension-ingetrazo-markdown-3d#options)

-   **Sync automatically:** syncs a short time after you stop typing or editing the file.
-   **Save to the .md file when editing here:** writes editor changes back to the linked file.
-   **Undoable sync (slower on large models):** off by default. When off, a sync applies directly, which is much faster on large models, but Ctrl+Z will not undo it. When on, the sync goes through the history, so it can be undone.
-   **Remove extra lines:** deletes the sibling groups the plugin created, leaving only the anchor.

The status line reports how long each sync took and which phase was slowest (`parse`, `rebuild`, `build` or `apply`).

## Markdown symbols

[](https://github.com/arthurarquitetoamb/extension-ingetrazo-markdown-3d#markdown-symbols)

-   `#` ... `######` headings: larger and bold. H1 is 2x the anchor height, H2 1.5x, H3 1.2x, H4 1.1x, H5 1x, H6 0.9x. `#` and `##` titles get a short thin bar under them, a fine line a quarter of the height of a rule bar.
-   `**bold**` / `__bold__`: bold only where marked.
-   `*italic*` / `_italic_`: italic only where marked. `***both***` is bold and italic where marked.
-   `` `code` `` and fenced code blocks: shown in Courier New.
-   `~~struck~~`: struck through.
-   `[text](url)`: shows the text only. `![alt](url)`: shows the alt text, or `[image]`.
-   `-`, `*`, `+` lists with bullets; numbered lists keep their numbers; nested lists are shifted right; `- [ ]` / `- [x]` tasks show empty and checked boxes.
-   `> quote`: shifted right and backed by a soft grey field behind the text.
-   `---`, `***`, `___` (and a line of `===` under a title): a short thin bar. A `---` at the very start of a file is a rule unless the lines under it look like YAML front matter.
-   Tables: each cell is a group, side by side, with the header in bold and a thin bar under each row. Column alignment (`:--`, `--:`, `:--:`) is respected.
-   Footnotes: the marker is dropped from the running text and the definition renders as `[n] text`.
-   `<br>` breaks a line; `\*` and other escapes show the symbol literally.

`example.md` shows all of these in one short document.

## Notes

[](https://github.com/arthurarquitetoamb/extension-ingetrazo-markdown-3d#notes)

-   The plugin creates one group per formatted run, so **bold** is bold only where it is marked and _italic_ only where it is marked. Widths are measured from the actual font, so runs and table columns sit next to each other without touching.
-   Long lines wrap at 56 visible characters, keeping their formatting.
-   Only changed lines are rebuilt on a sync; unchanged lines keep their groups.
-   The quote field is a soft grey; the color control does not change it.

## License

[](https://github.com/arthurarquitetoamb/extension-ingetrazo-markdown-3d#license)

This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public License as published by the Free Software Foundation, either version 3 of the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License along with this program. If not, see [https://www.gnu.org/licenses/](https://www.gnu.org/licenses/).

SPDX-License-Identifier: GPL-3.0-or-later
