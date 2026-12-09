# Markdown for 3D text

Sync a Markdown note onto a 3D Text that already exists in the model,
created with IngeTrazo's native 3D Text tool. The first Markdown item
replaces the picked text in place, and every further item becomes
sibling groups below it, in the same font, size and position.

Tested on IngeTrazo 0.6.4.2 (Windows).

<img width="640" height="328" alt="Markdown" src="https://github.com/user-attachments/assets/5b17f804-fd2d-4c27-b25d-920f2bd626e4" />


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

There are no size or position controls in the panel on purpose:
font, height, depth and position all come from the native text you
picked. Move, resize or restyle the anchor with the native tools
and the next sync follows it. Its color comes along too: the
anchor's own paint is given to every line the plugin creates, and
its real extruded depth is measured from the letters themselves,
so a text pushed deeper by hand still syncs at its true depth.

### Color and extruded

The panel has a "Color and extruded" section, with both controls
side by side:

- **Color:** a button showing the current color. Click "Choose..."
  and pick a color; it applies to every line the plugin creates,
  including the first line (the anchor itself).
- **Extruded:** the depth of the created text, in the units
  configured in the system (0 to 1).

Both start from the picked text's own color and depth. Picking a
new 3D Text sets both controls from that text again.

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
  titles get a short thin bar under them.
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
## Notes

- The plugin creates one group per formatted run, so **bold** is
  bold only where it is marked and *italic* only where it is
  marked. Widths are measured from the actual font, so runs and
  table columns sit next to each other without touching.
- Long lines wrap at 56 visible characters, keeping their
  formatting.
- Only changed lines are rebuilt on a sync; unchanged lines keep
  their groups.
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
