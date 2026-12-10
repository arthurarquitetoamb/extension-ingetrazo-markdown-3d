# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Arthur and contributors.
"""Markdown 3D for IngeTrazo.

Sync a Markdown note onto a 3D Text that already exists in the
model, created with IngeTrazo's native 3D Text tool.

Workflow
--------
1. Create a 3D Text with the native tool (Draw > 3D Text), in the
   place, font, size and thickness you want. That text is the
   anchor.
2. Open Extensions > Markdown 3D. The plugin lives in the side
   tray, as a panel, and stays there while you model. Its list
   shows every 3D Text in the model. Click one in the list - or
   select it in the viewport first and click "Use selected in
   viewport".
3. Open a .md file, or write Markdown in the panel editor.
4. "Sync now" (or auto-sync) writes the Markdown into that text:
   the first Markdown item replaces the anchor text in place,
   using the anchor's own font, height and thickness, and every
   further item becomes sibling groups below it.

There are no size or position controls in this panel on purpose:
body height, thickness, font and position all come from the native
text you picked. Move, resize or restyle the anchor with the
native tools and the next sync follows it. Its color comes along
too: the anchor's own paint - the container's material, or the
paint on its letters - is given to every line the plugin creates,
and its real extruded depth is measured from the letters
themselves, so a text pushed deeper by hand still syncs at its
true depth. The panel also has its own color and extruded
controls, so the user can set the paint and the depth of the
created text directly; they start from the anchor's own values,
and picking a new anchor sets them from that text.

Markdown symbols and their 3D effect
-------------------------------------
A 3D Text group has one font, one bold/italic setting and one
height per group, so each formatted run of a line becomes its own
group, placed side by side along the text: **bold** is bold only
where it is marked, *italic* only where it is marked, and plain
text stays plain. Widths are measured from the actual font, so
runs and table columns sit next to each other without touching.

- ``#`` ... ``######`` headings: larger and bold. H1 is 2x the
  anchor height, H2 1.5x, H3 1.2x, H4 1.1x, H5 1x, H6 0.9x. The
  gap under the first line is set by that line's height, so a
  tall heading gets breathing room instead of crowding the line
  below it.
- ``**bold**`` / ``__bold__``: only the marked words are bold.
- ``*italic*`` / ``_italic_``: only the marked words are
  italic. ``***both***`` is bold and italic where marked.
- ``` `code` ``` and fenced code blocks: the line is set in
  "Courier New" (a monospace font on Windows), so code reads as
  code. Code block lines keep their text exactly as written.
- ``~~struck~~``: the words are shown with a combining strike
  line over each letter (U+0336), the closest the native 3D Text
  tool gets to a strikethrough.
- ``[text](url)`` links: the link text is shown; the URL is not
  clickable in 3D and is not shown. Bare ``<url>`` autolinks
  show the URL as text.
- ``![alt](url)`` images: the alt text is shown (or "[image]"
  when there is no alt text). The picture itself cannot become
  3D Text geometry.
- ``-`` / ``*`` / ``+`` lists: a bullet dot. Numbered lists keep
  their number ("1. "). Nested lists (indented) are shifted
  right in the 3D view.
- ``- [ ]`` / ``- [x]`` tasks: an empty box / a checked box.
- ``>`` quotes: shifted right and backed by a coloured field
  behind the text, not italic, and with no chevron mark: the
  ">>" prefix read as a repeated ">" in the viewport.
- ``---`` / ``***`` / ``___`` on a line of their own: a
  horizontal rule, drawn as a single em dash stretched into
  one solid bar, not a row of little dashes joined together.
  The bar is very thin, 1/20 of the dash stroke measured from
  the font, and short: 5% of the longest line in the document,
  so it reads as a small divider under a title or a section,
  however many dashes the source line carries. The dash is
  created at the anchor's body height and thinned to that thin
  height by the placement matrix, not created at the thin
  height directly: the 3D Text tool does not render a glyph
  that small at its requested size, so a dash created that
  small comes out far wider than measured and the bar
  overshoots its length. A line of ``===``
  under a title is a rule too. In the 3D view the bar is plain
  geometry, so it can also be scaled or moved with the native
  tools, but the next sync rebuilds it from the Markdown.
  A ``---`` block at the very start of the file is still read as
  front matter, but only when the lines under it look like YAML
  (``key: value``) before the closing ``---``; otherwise it is a
  rule.
- ``#`` and ``##`` titles get a short bar under them too, the
  way a rendered Markdown page underlines its main titles -
  unless the next line is already a rule, which is the bar.
  The bar is the same short bar as a rule: 5% of the longest
  line in the document, and half the height of the other bars.
- Tables ``| Name | Age |`` with a ``|---|---|`` separator row:
  each cell becomes its own 3D Text, side by side, so the table
  reads as columns. Column widths are measured from the actual
  font, with a clear gap between columns, so cells no longer
  touch. The gap is half again as wide as the columns need, so
  neighbouring cells read as separate columns. The header row is
  bold, and a single stretched dash makes a thin solid bar
  under every row of the table, from the start of the first
  column, short like the other bars: 5% of the table's width.
  The separator row itself is not drawn as text; it only sets
  the column alignments (``:---`` / ``---:`` / ``:---:``).
- ``[^1]`` footnotes: the marker is removed from the text and a
  footnote definition renders as "[1] text".
- ``<br>`` breaks a line in two. ``\\*`` and friends escape a
  symbol so it shows literally.

Sibling groups follow the anchor's frame, so a text placed on a
slope or a wall stacks along its own direction instead of the
world axes. The frame used is the anchor's WORLD frame: a text
container is an instance, Move/Rotate/Scale compose into its
``xform``, and the letters' matrices are in the container's
coordinates, so the text's world frame is the container's frame
composed with the letter frame. A reference text that was itself
moved (sunk into a wall, for example) keeps the whole block
where it is instead of the plugin dragging every other line
back to Y=0. After a rebuild, the frame is read from the new
letters, since rebuilding can shift the letter frame to keep
the back face where it was for texts laid out the older way.

Panel, not a floating dialog
----------------------------
The panel is created when the main window is built, and the
Extensions menu entry only brings it forward. If the panel cannot
be created for any reason, the menu entry opens the same controls
in a floating dialog instead, so the plugin still works. Creating
the panel can never stop the plugin from loading: any failure
there is caught and the panel is simply left unset.

Mathematics (KaTeX-compatible Markdown)
---------------------------------------
Inline math accepts ``$...$`` and ``\\(...\\)``. Display math accepts
``$$...$$``, ``\\[...\\]``, common equation/align/gather environments,
and fenced ``math``, ``katex``, ``latex`` or ``tex`` blocks. Expressions
are converted to readable Unicode/linear notation for native 3D text;
this is not a full KaTeX HTML/SVG renderer, so complex matrices and
fractions remain compact linear text. An integral's limits are
positioned as limits: the lower limit sits low (a subscript) and
the upper limit high (a superscript). A limit with no raised or
lowered glyph - infinity, for instance - is a smaller run
shifted up (or down), so it reads as a limit with no caret in
the viewport: ``\\int_0^\\infty`` shows a raised infinity at
the top of the integral. That run is created at body height and
shrunk by the matrix in both directions: a glyph created at a
small height directly does not render at its requested size
(a lone infinity comes out giant). A limit touches the character it belongs to: no gap between them, so the infinity above the zero of an integral sits directly against the integral sign, above the lower limit, the way KaTeX stacks them. When a limit follows another limit (the upper infinity of an integral from minus infinity to infinity), it is pulled back by the whole limit cluster - the lower limit and anything raised or lowered before it - so it reaches the integral sign too.

Mermaid diagrams (UML)
----------------------
A fenced ```` ```mermaid ```` block is drawn as a real diagram in
the viewport, not as text rows: boxes, lifelines, arrows and
shapes, all made from the native 3D Text tool. A diagram is one
item in the block, and its first text - the first participant's
name, or the first node's label - is what the anchor rebuild
takes, so the diagram hangs off the picked 3D Text like any
other line. The rest of the diagram is placed below it, and the
next line waits under the diagram's lowest element.

- ``sequenceDiagram``: participants stand in columns, each with
  a box at the top and one at the bottom and a dashed lifeline
  between them. A message is a horizontal line from one lifeline
  to another, with its label centred above it and an arrowhead
  at the far end (``->`` solid, ``->>`` open, ``-->`` / ``-->>``
  dashed, ``-x`` / ``--x`` a cross for a lost message). A note
  (``Note left/right/over of X: ...``) is a box beside the
  participant it belongs to, holding its lines (``<br/>`` breaks
  the note into lines). Columns are spaced so the longest
  message label fits between two boxes, the way Mermaid spaces
  them.
- ``graph`` / ``flowchart`` with ``LR``, ``RL``, ``TB``, ``TD``
  or ``BT``: nodes sit in ranks (longest path from a source)
  along the diagram's direction, centred on the first node's
  rank, and edges run from one node's edge centre to the next's,
  with an arrowhead at the far end and the label above the
  middle. ``A[rect]`` is a rectangle of four thin lines,
  ``A((circle))`` one circle, ``A{rhombus}`` one diamond,
  ``A(round rect)`` one rounded rectangle,
  ``A[[subroutine]]`` a double rectangle. ``-->`` is a solid
  arrow, ``-- text -->`` a labelled one, ``==>`` a thick arrow,
  ``---`` a plain line, ``-.->`` a dashed arrow, ``--o`` a line
  ending in a small circle, ``--x`` a line ending in a cross.
- ``classDiagram``: a class is a box with its name in bold at
  the top, its members on their own lines below, and a divider
  between the two when it has members. Classes sit in ranks
  top to bottom, so a superclass sits above its subclasses,
  with room between the ranks, and a relationship runs as an
  elbow from one box's edge to the next's - out of one box,
  across, then into the next - so the long runs are vertical,
  with a filled triangle at the end its operator points to
  (inheritance points at the superclass, association at the
  other class) and the label above the middle.
- ``stateDiagram``: a state is a round-rectangle node, and a
  transition is a labelled arrow from one state to the next.
  States run top to bottom, with half as much room again
  between one card and the next. The start point is a small
  dot, 20% of the circle it would otherwise be, the way
  Mermaid draws it, with its word beside it.
- ``erDiagram``: an entity is a box with its name in bold at
  the top and its attributes below, and a relationship is a
  line between two boxes with its label, like a class diagram.
- A text that rides an arrow - a message label, a transition
  label, a relationship label - is half the size of the other
  texts, so it reads as a caption and does not crowd the
  diagram.
- Diagram types the graphical render does not cover yet still
  render as text rows, the way they did before: a list of
  classes and relationships, one line each.
- A diagram is a picture, not a line of text, so its width does
  not stretch the text's bars: rules and title bars are still
  sized from the longest text line in the document.
- A diagram's lines and shapes are NATIVE geometry, not text:
  a line is a thin filled rectangle, as tall as the bar under
  a # / ## title, a circle, a rhombus and a round rectangle
  are filled faces, a participant box, a note box and a
  rectangular node are filled fields behind their labels, and
  an arrowhead is a filled triangle. Only the labels are 3D
  Text. That is how the diagram gets exact lengths and shapes:
  a line drawn from a stretched text glyph cannot be trusted
  to land at its measured length, but a face between two points
  can. The geometry wears the Faces colour from the panel (the
  default is the same light grey as a quote's field, and the
  quote's field wears it too). Every face sits at the base of
  the text's extrusion - just behind the letters' back face -
  so the labels read on top of it instead of fighting it for
  the front plane; the Faces distance on the panel sets how far
  behind, and 0 joins the face to the back of the text. Two
  diagrams are kept apart: a diagram that rises above its first
  line leaves room for that reach, with a clear line gap between
  the two. The geometry lives in one group per element, in the
  group's own mesh, at world positions from the anchor's frame,
  so it selects, moves and exports like anything drawn by hand.

Kanban boards
-------------
A fenced ```` ```kanban ```` block is a board, versioned in
Markdown and rendered in the viewport. Each ``##`` heading is
a column and each list item is a card: columns stand side by
side, left to right, and a column is its title in bold at the
top with its cards stacked below it, each card a filled field
with a border and its text inside. A checked card (``- [x]``)
is struck through; an unchecked card (``- [ ]``) is open.
Move a card by moving its line under another heading, and the
board follows the file: edit the Markdown, sync, and the 3D
board moves with it. The board is one item, and its first
column's title is what the anchor rebuild takes.

Performance
-----------
A sync only rebuilds the items that actually changed. Unchanged
items keep their existing letter groups, so typing one line does
not reshape the whole block again. The candidate list is only
rebuilt when you open the panel or click "Refresh list", never on
every sync, and never while the panel is being created, and the
anchor is checked by identity (``is``), not by value, so no group
is ever compared against the whole model.

The biggest cost on a large model is the undo snapshot: routing
a sync through the history copies the scene state so Ctrl+Z can
undo it, and on a heavy model that copy alone can take minutes
(an earlier version took almost 10 minutes on the first sync for this reason).
So a sync is applied directly by default - fast, and the panel
says so. Tick "Undoable sync (slower on large models)" only when
you need Ctrl+Z for a sync, knowing it may be slow.

The status line also times every sync now ("in 3.2 s, slowest:
apply 3.0 s"), so if it is ever slow again the slow phase is
named instead of guessed.

Registration pattern (IngeTrazo 0.6.4.2)
---------------------------------------
This file has exactly ONE ``Tool`` subclass at module level,
``Markdown3DTool``. IngeTrazo discovers every ``Tool`` subclass
defined in a plugin file and adds it to the Extensions menu
automatically. The panel hook is defensive only: it never raises.

The anchor text is updated the native way, with
``core.text3d.rebuild_text_group``: the new letters are laid out
where the anchor's letters already are, and a command swaps the
old letters for the new ones, so the edit is one undo step. The
return value of ``history.execute`` is checked: if the history
refuses or fails the sync, the panel says so in its status line
and applies the change directly instead of reporting a success
that never reached the model.

Installation (IngeTrazo 0.6.4.2, Windows)
-----------------------------------------
Close IngeTrazo first, then copy THIS file - a single file - to:

    C:\\Program Files\\IngeTrazo\\_internal\\plugins\\markdown_3d.py

Remove any older copy of this plugin first (the old
``markdown_3d`` folder and any older ``markdown_3d.py``, in
``_internal\\plugins`` and in ``%APPDATA%\\ingetrazo\\plugins``),
then start IngeTrazo again:

    C:\\Program Files\\IngeTrazo\\ingetrazo.exe

The "Markdown 3D" panel appears in the side tray and its entry
appears in the Extensions menu.

Target: IngeTrazo 0.6.4.2. The plugin API is still 0.x and can
change between minor versions - pin the IngeTrazo version if you
use this in production.
"""

from __future__ import annotations

import copy
import hashlib
import json
import math
import os
import re
import time
from pathlib import Path

try:
    from PySide6.QtCore import QFileSystemWatcher, Qt, QTimer
    from PySide6.QtGui import QColor, QMatrix4x4
    from PySide6.QtWidgets import (
        QCheckBox,
        QColorDialog,
        QDialog,
        QDoubleSpinBox,
        QFileDialog,
        QGroupBox,
        QHBoxLayout,
        QLabel,
        QLineEdit,
        QListWidget,
        QListWidgetItem,
        QPlainTextEdit,
        QPushButton,
        QVBoxLayout,
        QWidget,
    )
except Exception:  # pragma: no cover - outside IngeTrazo / tests
    QFileSystemWatcher = None
    Qt = None
    QTimer = None
    QColor = None
    QColorDialog = None
    QDoubleSpinBox = None
    QMatrix4x4 = None
    QCheckBox = QDialog = QFileDialog = QGroupBox = None
    QHBoxLayout = QLabel = QLineEdit = QListWidget = None
    QListWidgetItem = QPlainTextEdit = QPushButton = QVBoxLayout = QWidget = object

try:
    from tools.base import Tool
except Exception:  # pragma: no cover
    class _FallbackTool:  # type: ignore[no-redef]
        name = ""
        description = ""

        def on_activate(self, viewport):
            pass

        def on_deactivate(self, viewport):
            pass

    Tool = _FallbackTool


# Imported lazily, inside the functions that need them, so that a
# missing or changed ``core`` module can never stop this file from
# loading and the Extensions menu entry from appearing. The panel
# reports the import error in its status line instead.
_TEXT3D = None
_TEXT3D_TRIED = False
_COMMAND_CLASS = None
_COMMAND_TRIED = False


def _text3d():
    """Return the text3d helpers, importing on first use.

    Returns a dict with ``make_text_group``, ``text_params``,
    ``rebuild_text_group``, ``text_state`` and ``text_frame``,
    each None when unavailable.
    """
    global _TEXT3D, _TEXT3D_TRIED
    if not _TEXT3D_TRIED:
        _TEXT3D_TRIED = True
        out = {"make_text_group": None, "text_params": None,
               "rebuild_text_group": None, "text_state": None,
               "text_frame": None}
        try:
            import core.text3d as _t3d
            for key in out:
                out[key] = getattr(_t3d, key, None)
        except Exception:
            pass
        _TEXT3D = out
    return _TEXT3D


def _command_class():
    """Return the Command base class, importing on first use."""
    global _COMMAND_CLASS, _COMMAND_TRIED
    if not _COMMAND_TRIED:
        _COMMAND_TRIED = True
        try:
            from core.history import Command as _Command
            _COMMAND_CLASS = _Command
        except Exception:
            class _FallbackCommand:  # type: ignore[no-redef]
                def do(self, scene):
                    pass

                def undo(self, scene):
                    pass

            _COMMAND_CLASS = _FallbackCommand
    return _COMMAND_CLASS


_NATIVE = None
_NATIVE_TRIED = False


def _native():
    """Return the native-geometry helpers, importing on first use.

    Returns a dict with ``Mesh``, ``Group`` and ``QVector3D``,
    each None when unavailable. A diagram's lines and shapes
    are drawn as real edges and faces in a Group's own mesh,
    not as text glyphs: a line is an edge with exact endpoints,
    so its length cannot drift the way a stretched dash can.
    """
    global _NATIVE, _NATIVE_TRIED
    if not _NATIVE_TRIED:
        _NATIVE_TRIED = True
        out = {"Mesh": None, "Group": None, "QVector3D": None}
        try:
            from core.mesh import Mesh as _Mesh
            out["Mesh"] = _Mesh
        except Exception:
            pass
        try:
            from core.group import Group as _Group
            out["Group"] = _Group
        except Exception:
            pass
        try:
            from PySide6.QtGui import QVector3D as _QVector3D
            out["QVector3D"] = _QVector3D
        except Exception:
            pass
        _NATIVE = out
    return _NATIVE


def _map_point(frame, x: float, y: float, z: float):
    """A point through a frame matrix, as a QVector3D.

    ``frame`` is the anchor's world frame (a QMatrix4x4) and
    (x, y, z) is in the text's own coordinates: x along the
    text, y out of the text's face, z up from the baseline.
    Uses the matrix's own map when it has one, else multiplies
    the matrix out by hand from its data."""
    helpers = _native()
    QVector3D = helpers["QVector3D"]
    if QVector3D is None:
        raise RuntimeError(
            "QVector3D is not available in this IngeTrazo version. "
            "Target: 0.6.4.2."
        )
    if frame is not None:
        try:
            return frame.map(QVector3D(float(x), float(y), float(z)))
        except Exception:
            pass
        try:
            data = list(frame.data())
            # data() is column-major: element (r, c) is data[c*4+r].
            m = [[data[c * 4 + r] for c in range(4)] for r in range(4)]
            px = m[0][0] * x + m[0][1] * y + m[0][2] * z + m[0][3]
            py = m[1][0] * x + m[1][1] * y + m[1][2] * z + m[1][3]
            pz = m[2][0] * x + m[2][1] * y + m[2][2] * z + m[2][3]
            return QVector3D(float(px), float(py), float(pz))
        except Exception:
            pass
    return QVector3D(float(x), float(y), float(z))


PREFIX = "MD3D"

DEFAULT_SETTINGS = {
    "line_gap_factor": 0.35,
    "wrap_chars": 56,
}

HEADING_HEIGHTS = {1: 2.0, 2: 1.5, 3: 1.2, 4: 1.1, 5: 1.0, 6: 0.9}
CODE_FONT = "Courier New"
RULE_TEXT = "\u2014" * 10

# Bars are short: 5% of the longest line in the document (for a
# rule or a bar under a title) or 5% of the table's width (for a
# bar under a table row).
BAR_LENGTH_FRACTION = 0.05

# The coloured field behind a quote: one full block, painted a
# soft grey. The group carries it as its own material, the way
# IngeTrazo paints a container (``Group.material``): every face
# inside that wears the default material shows it. The colour is
# 0-1 RGB floats, light enough to sit behind the text and dark
# enough to read as a field against the text's own material.
QUOTE_FIELD_MATERIAL = {"color": (0.75, 0.77, 0.81)}


def _rule_text(count: int) -> str:
    """The rule's dashes: as many as the source line carries.

    The sync replaces them with a single dash stretched to the
    bar's length, so the source count only matters when the
    document has no longer line to span.
    """
    return "\u2014" * max(3, min(40, int(count or 10)))


# ---------------------------------------------------------------------------
# Markdown -> items (pure stdlib, testable without Qt / without IngeTrazo)
# ---------------------------------------------------------------------------

def _inline_flags(text: str) -> tuple[bool, bool, bool, bool]:
    """(bold, italic, code, strike) for a piece of Markdown text."""
    bold = ("**" in text or "__" in text
            or bool(re.search(r"\*\*\*[^*]+\*\*\*", text)))
    italic = bool(
        "***" in text
        or re.search(r"(^|\s)\*[^*]+\*(\s|$)", text)
        or re.search(r"(^|\s)_[^_]+_(\s|$)", text))
    code = "`" in text
    strike = "~~" in text
    return bold, italic, code, strike


def _clean_inline(text: str) -> str:
    """Strip inline markup, keeping only the readable content."""
    t = (text or "").strip()
    # Escaped symbols first, so "\*" survives as a literal "*".
    # \x00 is used as a private placeholder that Markdown never has.
    _escapes = {"*": "\x001", "_": "\x002", "`": "\x003", "|": "\x004",
                "\\": "\x005", "#": "\x006", "[": "\x007", "]": "\x008"}
    for char, placeholder in _escapes.items():
        t = t.replace("\\" + char, placeholder)
    # ![alt](url) -> alt, or "[image]" when there is no alt text.
    def _image(match):
        alt = match.group(1).strip()
        return alt if alt else "[image]"
    t = re.sub(r"!\[([^\]]*)\]\([^)]*\)", _image, t)
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"\[([^\]]+)\]\[[^\]]*\]", r"\1", t)
    # Footnote markers [^1] are dropped from running text.
    t = re.sub(r"\[\^[^\]]+\]", "", t)
    # Autolinks <https://...> keep the URL as text.
    t = re.sub(r"<(https?://[^>]+)>", r"\1", t)
    # ~~struck~~ -> the words, without the markers (no 3D equivalent).
    t = re.sub(r"~~([^~]+)~~", r"\1", t)
    # `code` -> the code, without the backticks.
    t = re.sub(r"`([^`]*)`", r"\1", t)
    t = re.sub(r"\*\*\*([^*]+)\*\*\*", r"\1", t)
    t = t.replace("**", "").replace("__", "")
    t = re.sub(r"\*([^*]+)\*", r"\1", t)
    t = re.sub(r"_([^_]+)_", r"\1", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = (t.replace("&amp;", "&").replace("&lt;", "<")
          .replace("&gt;", ">").replace("&quot;", '"')
          .replace("&#39;", "'").replace("&nbsp;", " "))
    for char, placeholder in _escapes.items():
        t = t.replace(placeholder, char)
    t = re.sub(r"\s+", " ", t).strip()
    return t


_ESCAPE_PLACEHOLDERS = {"*": "\x001", "_": "\x002", "`": "\x003",
                        "|": "\x004", "\\": "\x005", "#": "\x006",
                        "[": "\x007", "]": "\x008", "~": "\x009"}

_INLINE_RE = re.compile(
    r"(\*\*\*([^*]+)\*\*\*|\*\*([^*]+)\*\*|__([^_]+)__|"
    r"~~([^~]+)~~|`([^`]+)`|\*([^*]+)\*|_([^_]+)_)")


def _protect_escapes(text: str) -> str:
    """Replace backslash escapes with placeholders so the tokenizer
    never mistakes an escaped symbol for markup."""
    for char, placeholder in _ESCAPE_PLACEHOLDERS.items():
        text = text.replace("\\" + char, placeholder)
    return text


def _tokenize_inline(text: str) -> list[dict]:
    """Split one line into formatted runs.

    Each run: ``{"text", "bold", "italic", "code", "strike"}``.
    A ``~~struck~~`` run keeps its words with a combining strike
    line (U+0336) over each letter - the closest the native 3D
    Text tool gets to a strikethrough.
    """
    protected = _protect_escapes(text or "")
    runs: list[dict] = []
    pos = 0
    for match in _INLINE_RE.finditer(protected):
        if match.start() > pos:
            # Keep the space that joins this run to the marked run
            # next to it: _clean_inline strips edges, and without
            # it "A short **bold**" would render as "A shortbold".
            raw_chunk = protected[pos:match.start()]
            chunk = _clean_inline(raw_chunk)
            if chunk and raw_chunk.startswith(" ") and pos > 0:
                chunk = " " + chunk
            if chunk and raw_chunk.endswith(" "):
                chunk += " "
            if chunk:
                runs.append({"text": chunk,
                             "bold": False, "italic": False,
                             "code": False, "strike": False})
        whole = match.group(1)
        if match.group(2) is not None:      # ***both***
            inner, bold, italic, code, strike = match.group(2), True, True, False, False
        elif match.group(3) is not None:    # **bold**
            inner, bold, italic, code, strike = match.group(3), True, False, False, False
        elif match.group(4) is not None:    # __bold__
            inner, bold, italic, code, strike = match.group(4), True, False, False, False
        elif match.group(5) is not None:    # ~~struck~~
            inner, bold, italic, code, strike = match.group(5), False, False, False, True
        elif match.group(6) is not None:    # `code`
            inner, bold, italic, code, strike = match.group(6), False, False, True, False
        elif match.group(7) is not None:    # *italic*
            inner, bold, italic, code, strike = match.group(7), False, True, False, False
        else:                               # _italic_
            inner, bold, italic, code, strike = match.group(8), False, True, False, False
        clean = _clean_inline(inner)
        if strike:
            clean = "".join(ch + "\u0336" if ch != " " else ch
                            for ch in clean)
        runs.append({"text": clean, "bold": bold, "italic": italic,
                     "code": code, "strike": strike})
        pos = match.end()
    if pos < len(protected):
        raw_chunk = protected[pos:]
        chunk = _clean_inline(raw_chunk)
        if chunk and raw_chunk.startswith(" "):
            chunk = " " + chunk
        if chunk:
            runs.append({"text": chunk,
                         "bold": False, "italic": False,
                         "code": False, "strike": False})
    return _split_script_runs([run for run in runs if run["text"]])


def _visible_len(text: str) -> int:
    """Characters that take width: combining marks (the strike
    line U+0336, for example) ride on the letter before them and
    take none."""
    return sum(1 for ch in text
               if not (0x0300 <= ord(ch) <= 0x036F))


def _split_script_runs(runs: list[dict]) -> list[dict]:
    """Split a run's private script markers into their own runs.

    The math converter wraps a superscript or subscript that has
    no Unicode raised or lowered form (infinity, for instance) in
    private markers; that part becomes its own run, smaller and
    shifted up (a superscript) or down (a subscript), so it reads
    as a limit without any caret in the viewport. The markers
    themselves are dropped here and never reach a text group."""
    out: list[dict] = []
    for run in runs:
        text = run.get("text") or ""
        if _RAISE_START not in text and _LOWER_START not in text:
            out.append(run)
            continue
        base = {k: v for k, v in run.items() if k != "text"}
        pos = 0
        while pos < len(text):
            start = text.find(_RAISE_START, pos)
            lower = text.find(_LOWER_START, pos)
            if start < 0 and lower < 0:
                chunk = text[pos:]
                if chunk:
                    out.append(dict(base, text=chunk,
                                    vshift=0.0, scale=1.0))
                break
            if lower >= 0 and (start < 0 or lower < start):
                mark, raise_, scale = _LOWER_START, _SUB_LOWER, _SUB_SCALE
                at = lower
            else:
                mark, raise_, scale = _RAISE_START, _SUPER_RAISE, _SUPER_SCALE
                at = start
            if at > pos:
                out.append(dict(base, text=text[pos:at],
                                vshift=0.0, scale=1.0))
            end = text.find(_SHIFT_END, at + 1)
            if end < 0:
                chunk = text[at + 1:]
                if chunk:
                    out.append(dict(base, text=chunk,
                                    vshift=raise_, scale=scale))
                break
            chunk = text[at + 1:end]
            if chunk:
                out.append(dict(base, text=chunk,
                                vshift=raise_, scale=scale))
            pos = end + 1
    return [run for run in out if run.get("text")]


def _merge_runs(runs: list[dict]) -> list[dict]:
    """Merge neighbouring runs that share a style, so a line does
    not become one group per word. Runs at different heights or
    sizes (a raised limit, for instance) never merge."""
    merged: list[dict] = []
    for run in runs:
        if (merged and merged[-1]["bold"] == run["bold"]
                and merged[-1]["italic"] == run["italic"]
                and merged[-1]["code"] == run["code"]
                and merged[-1]["strike"] == run["strike"]
                and merged[-1].get("vshift", 0.0) == run.get("vshift", 0.0)
                and merged[-1].get("scale", 1.0) == run.get("scale", 1.0)):
            merged[-1]["text"] += run["text"]
        else:
            merged.append(dict(run))
    return merged


def _wrap_segments(segments: list[dict], width: int) -> list[list[dict]]:
    """Wrap formatted runs into lines of at most ``width`` chars,
    without breaking words and without losing who is bold or
    italic: each word keeps its run's style."""
    segments = _merge_runs(segments)
    if width is None or width <= 0:
        return [segments]
    total = sum(_visible_len(run["text"]) for run in segments)
    if total <= width:
        return [segments]
    words = []
    for run in segments:
        for piece in run["text"].split(" "):
            words.append((piece, run))
    lines: list[list[dict]] = []
    current: list[dict] = []
    current_len = 0
    for piece, run in words:
        if not piece:
            continue
        extra = _visible_len(piece) + (1 if current else 0)
        if current and current_len + extra > width:
            lines.append(current)
            current = []
            current_len = 0
            extra = _visible_len(piece)
        if current:
            current[-1]["text"] += " "
            current_len += 1
        current.append({"text": piece, "bold": run["bold"],
                        "italic": run["italic"], "code": run["code"],
                        "strike": run["strike"],
                        "vshift": run.get("vshift", 0.0),
                        "scale": run.get("scale", 1.0)})
        current_len += _visible_len(piece)
    if current:
        lines.append(current)
    if not lines:
        return [segments]
    return [_merge_runs(line) for line in lines]


_WIDTH_CACHE: dict = {}


def _width_ratio(text: str, font: str, bold: bool, italic: bool) -> float:
    """Width of ``text`` per metre of text height, measured from
    the actual font with QTextLayout - the same shaping the 3D
    Text tool uses. Falls back to a per-character estimate when
    Qt is unavailable."""
    try:
        from PySide6.QtGui import QFont, QFontMetricsF, QTextLayout
        qfont = QFont(font or "")
        qfont.setPointSizeF(100.0)
        qfont.setBold(bool(bold))
        qfont.setItalic(bool(italic))
        layout = QTextLayout(text, qfont)
        layout.beginLayout()
        line = layout.createLine()
        layout.endLayout()
        width = float(line.naturalTextWidth()) if line.isValid() else 0.0
        metrics = QFontMetricsF(qfont)
        # QTextLayout can report a zero-width line in some Qt/font
        # combinations even when the string is not empty. Use the
        # font metrics as an independent measurement before falling
        # back to the character estimate.
        if width <= 0.0 and text:
            try:
                width = float(metrics.horizontalAdvance(text))
            except Exception:
                width = float(metrics.boundingRect(text).width())
        extent = float(metrics.capHeight())
        if any(ch in text for ch in "gjpqyQ"):
            extent += float(metrics.descent())
        if extent <= 0 or (text and width <= 0.0):
            raise ValueError("font returned a zero text measurement")
        ratio = width / extent
        if not (ratio > 0.0) or not (ratio < float("inf")):
            raise ValueError("invalid text width ratio")
        return max(ratio, 0.01)
    except Exception:
        # Never allow a failed metric to collapse text spacing to 0.
        return max(1, _visible_len(text)) * (0.85 if bold else 0.8)


def _measure_width(text: str, height: float, font: str = "",
                   bold: bool = False, italic: bool = False) -> float:
    """Width of ``text`` in metres at ``height``, measured from
    the font, with a small safety margin so neighbours never
    touch. Results are cached per (text, font, bold, italic)."""
    key = (text, font or "", bool(bold), bool(italic))
    ratio = _WIDTH_CACHE.get(key)
    if ratio is None:
        ratio = _width_ratio(text, font, bold, italic)
        _WIDTH_CACHE[key] = ratio
    safe_height = max(0.001, abs(float(height)))
    width = ratio * safe_height * 1.05
    return max(width, safe_height * 0.01)


def _wrap_text(text: str, width: int) -> list[str]:
    """Wrap a long line into chunks, without breaking words."""
    if width is None or width <= 0 or len(text) <= width:
        return [text]
    words = text.split()
    if not words:
        return [text]
    chunks: list[str] = []
    current = words[0]
    for word in words[1:]:
        if len(current) + 1 + len(word) <= width:
            current += " " + word
        else:
            chunks.append(current)
            current = word
    chunks.append(current)
    return chunks


def _is_separator_row(stripped: str) -> bool:
    """True for a table separator row: |---|---|, ---|---, :---: ..."""
    s = stripped.strip()
    if "-" not in s:
        return False
    parts = [p.strip() for p in s.strip("|").split("|")]
    if not parts:
        return False
    return all(re.fullmatch(r":?-{2,}:?", p) for p in parts)


def _separator_alignments(stripped: str) -> list[str]:
    """Alignment per column from a separator row."""
    parts = [p.strip() for p in stripped.strip("|").split("|")]
    aligns = []
    for part in parts:
        if part.startswith(":") and part.endswith(":") and len(part) > 2:
            aligns.append("center")
        elif part.endswith(":"):
            aligns.append("right")
        else:
            aligns.append("left")
    return aligns


def _split_table_row(stripped: str) -> list[str]:
    """Cells of one table row, without the outer pipes."""
    s = stripped.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [cell.strip() for cell in s.split("|")]


def _looks_like_table_row(stripped: str) -> bool:
    if "|" not in stripped:
        return False
    cells = _split_table_row(stripped)
    return len(cells) >= 2 and any(cell for cell in cells)


def _is_rule(stripped: str) -> bool:
    """True for a horizontal-rule line: ---, ***, ___, - - -, ..."""
    if stripped in ("---", "***", "___", "- - -", "* * *", "_ _ _"):
        return True
    # A line of = under a title is its underline, and a rule here
    # too: it draws the bar below the title.
    if re.fullmatch(r"={2,}", stripped):
        return True
    return bool(re.fullmatch(r"([-*_])(?:\s*\1){2,}", stripped))


def _new_item(text: str, kind: str = "line", **extra) -> dict:
    item = {
        "text": text,
        "level": 0,
        "bold": False,
        "italic": False,
        "code": False,
        "strike": False,
        "gap_before": False,
        "kind": kind,
        "cells": None,
        "segments": None,
        "indent": 0,
        "aligns": None,
    }
    item.update(extra)
    return item


def _plain_segment(text: str, **flags) -> dict:
    seg = {"text": text, "bold": False, "italic": False,
           "code": False, "strike": False}
    seg.update(flags)
    return seg



_MATH_SYMBOLS = {
    r"\alpha": "\u03b1", r"\beta": "\u03b2", r"\gamma": "\u03b3",
    r"\delta": "\u03b4", r"\epsilon": "\u03b5", r"\theta": "\u03b8",
    r"\lambda": "\u03bb", r"\mu": "\u03bc", r"\pi": "\u03c0",
    r"\sigma": "\u03c3", r"\phi": "\u03c6", r"\omega": "\u03c9",
    r"\Gamma": "\u0393", r"\Delta": "\u0394", r"\Theta": "\u0398",
    r"\Lambda": "\u039b", r"\Pi": "\u03a0", r"\Sigma": "\u03a3",
    r"\Phi": "\u03a6", r"\Omega": "\u03a9",
    r"\rho": "\u03c1", r"\tau": "\u03c4", r"\nu": "\u03bd",
    r"\kappa": "\u03ba", r"\xi": "\u03be", r"\psi": "\u03c8",
    r"\zeta": "\u03b6", r"\eta": "\u03b7", r"\chi": "\u03c7",
    r"\upsilon": "\u03c5", r"\varphi": "\u03c6", r"\vartheta": "\u03b8",
    r"\varpi": "\u03d6",
    r"\times": "\u00d7", r"\cdot": "\u00b7", r"\div": "\u00f7",
    r"\pm": "\u00b1", r"\mp": "\u2213", r"\leq": "\u2264",
    r"\le": "\u2264", r"\geq": "\u2265", r"\ge": "\u2265",
    r"\neq": "\u2260", r"\approx": "\u2248", r"\equiv": "\u2261",
    r"\infty": "\u221e", r"\sum": "\u2211", r"\prod": "\u220f",
    r"\int": "\u222b", r"\partial": "\u2202", r"\nabla": "\u2207",
    r"\sqrt": "\u221a", r"\rightarrow": "\u2192", r"\to": "\u2192",
    r"\leftarrow": "\u2190", r"\Rightarrow": "\u21d2",
    r"\Leftarrow": "\u21d0", r"\leftrightarrow": "\u2194",
    r"\forall": "\u2200", r"\exists": "\u2203", r"\in": "\u2208",
    r"\notin": "\u2209", r"\subset": "\u2282", r"\subseteq": "\u2286",
    r"\cup": "\u222a", r"\cap": "\u2229", r"\land": "\u2227",
    r"\lor": "\u2228", r"\neg": "\u00ac", r"\ldots": "\u2026",
    r"\cdots": "\u22ef", r"\degree": "\u00b0", r"\circ": "\u00b0",
    r"\neq": "\u2260", r"\approx": "\u2248", r"\equiv": "\u2261",
    r"\mapsto": "\u21a6", r"\implies": "\u21d2", r"\iff": "\u21d4",
    r"\uparrow": "\u2191", r"\downarrow": "\u2193",
    r"\ell": "\u2113", r"\Re": "\u211c", r"\Im": "\u2111",
    r"\{": "{", r"\}": "}", r"\%": "%", r"\_": "_",
}
_SUPERSCRIPT = str.maketrans("0123456789+-=()", "\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079\u207a\u207b\u207c\u207d\u207e")
_SUBSCRIPT = str.maketrans("0123456789+-=()", "\u2080\u2081\u2082\u2083\u2084\u2085\u2086\u2087\u2088\u2089\u208a\u208b\u208c\u208d\u208e")
# A superscript or subscript is a raised or lowered glyph, so an
# integral's limits read as limits instead of as part of the
# integrand: the lower limit sits low, the upper limit high.
# Unicode has a superscript and a subscript form for the digits
# and for many letters (a, b, n, t, x among them). A symbol with
# no such form - infinity, for instance - is wrapped in private
# markers instead: the tokenizer turns it into a raised (or
# lowered) run, smaller and shifted up (or down), so it reads as
# a limit without any caret in the viewport.
_RAISE_START = "\ue000"
_LOWER_START = "\ue001"
_SHIFT_END = "\ue002"
# A raised run is smaller and sits higher; a lowered run is
# smaller and sits lower. Fractions of the line's height.
# The run is 30% of the size it used to be (0.7): small
# enough to read as a limit at the top of an integral.
_SUPER_SCALE = 0.21
_SUPER_RAISE = 0.75
_SUB_SCALE = 0.21
_SUB_LOWER = -0.2
_SUPER_MAP = {
    "0": "\u2070", "1": "\u00b9", "2": "\u00b2", "3": "\u00b3",
    "4": "\u2074", "5": "\u2075", "6": "\u2076", "7": "\u2077",
    "8": "\u2078", "9": "\u2079", "+": "\u207a", "-": "\u207b",
    "=": "\u207c", "(": "\u207d", ")": "\u207e",
    "a": "\u1d43", "b": "\u1d47", "c": "\u1d9c", "d": "\u1d48",
    "e": "\u1d49", "f": "\u1da0", "g": "\u1d4d", "h": "\u02b0",
    "i": "\u2071", "j": "\u02b2", "k": "\u1d4f", "l": "\u02e1",
    "m": "\u1d50", "n": "\u207f", "o": "\u1d52", "p": "\u1d56",
    "r": "\u02b3", "s": "\u02e2", "t": "\u1d57", "u": "\u1d58",
    "v": "\u1d5b", "w": "\u02b7", "x": "\u02e3", "y": "\u02b8",
    "z": "\u1dbb",
    "\u03b1": "\u1d45", "\u03b2": "\u1d5d", "\u03b3": "\u1d5e",
    "\u03b4": "\u1d5f", "\u03b8": "\u1dbf", "\u03c6": "\u1db2",
    "\u03c7": "\u1d61",
}
_SUB_MAP = {
    "0": "\u2080", "1": "\u2081", "2": "\u2082", "3": "\u2083",
    "4": "\u2084", "5": "\u2085", "6": "\u2086", "7": "\u2087",
    "8": "\u2088", "9": "\u2089", "+": "\u208a", "-": "\u208b",
    "=": "\u208c", "(": "\u208d", ")": "\u208e",
    "a": "\u2090", "e": "\u2091", "o": "\u2092", "x": "\u2093",
    "h": "\u2095", "i": "\u1d62", "j": "\u2c7c", "k": "\u2096",
    "l": "\u2097", "m": "\u2098", "n": "\u2099", "p": "\u209a",
    "r": "\u1d63", "s": "\u209b", "t": "\u209c", "u": "\u1d64",
    "v": "\u1d65",
    "\u03b2": "\u1d66", "\u03b3": "\u1d67", "\u03c1": "\u1d68",
    "\u03c6": "\u1d69", "\u03c7": "\u1d6a",
}
# A raised or lowered limit touches the character it
# belongs to: no gap between them. An upper limit that
# follows a lower limit (the infinity above the zero of an
# integral) is pulled back toward the integral sign by the
# whole lower limit's width, so it sits directly against the
# integral sign, above the lower limit, the way KaTeX stacks
# them.
_LIMIT_GAP = 0.0
# The start point of a state diagram is a small dot: 20% of
# the circle it would otherwise be, the way Mermaid draws it.
_START_SCALE = 0.2
_SCRIPT_CHARS = frozenset(_SUPER_MAP.values()) | frozenset(_SUB_MAP.values())


def _trailing_script_width(text: str, height: float, font: str,
                           bold: bool, italic: bool) -> float:
    """The width of the run of raised or lowered characters at
    the end of ``text`` (the lower limit of an integral, for
    instance), or 0 when it ends in ordinary text."""
    i = len(text)
    while i > 0 and text[i - 1] in _SCRIPT_CHARS:
        i -= 1
    if i >= len(text):
        return 0.0
    return _measure_width(text[i:], height, font, bold, italic)


def _script_text(text: str, mapping: dict, start: str) -> str:
    """Translate ``text`` through a super/subscript map, one
    character at a time. A character with a raised or lowered
    form takes it; one without - infinity, for instance - is
    wrapped in the private markers, so the tokenizer turns it
    into a raised (or lowered) run instead of leaving a caret
    or an underscore in the viewport. A nested ^ or _ inside
    the group is redundant - the whole group is already a
    script - so it is dropped and its character translated."""
    out = []
    for c in text:
        if c in ("^", "_"):
            continue
        if c in mapping:
            out.append(mapping[c])
        else:
            out.append(start + c + _SHIFT_END)
    return "".join(out)


def _latex_to_text(source: str) -> str:
    """Convert common KaTeX/LaTeX notation to readable Unicode text.

    This is a text-only fallback for the native 3D Text tool, not a
    full TeX layout engine: fractions, matrices and aligned equations
    are kept in a compact linear notation.
    """
    value = (source or "").strip()
    value = re.sub(r"\\(?:displaystyle|textstyle|scriptstyle|scriptscriptstyle|left|right|big|Big|bigg|Bigg)\b\s*", "", value)
    # Font/operator wrappers are semantic styling in TeX; keep their content.
    for wrapper in ("mathrm", "mathbf", "mathit", "boldsymbol", "operatorname", "text", "textrm", "textbf", "mathsf", "mathtt"):
        value = re.sub(r"\\" + wrapper + r"\s*\{([^{}]*)\}", r"\1", value)
    value = re.sub(r"\\(?:limits|nolimits)\b", "", value)
    # One nested brace level covers common forms such as
    # \frac{a_1+b_2}{\sqrt{x}} without requiring a TeX engine.
    group = r"((?:[^{}]|\{[^{}]*\})*)"
    def fraction(match):
        numerator = _latex_to_text(match.group(1))
        denominator = _latex_to_text(match.group(2))
        return f"({numerator})/({denominator})"
    value = re.sub(r"\\(?:dfrac|frac)\s*\{" + group + r"\}\s*\{" + group + r"\}", fraction, value)
    def root(match):
        return "\u221a(" + _latex_to_text(match.group(1)) + ")"
    value = re.sub(r"\\sqrt\s*\[([^]]+)\]\s*\{" + group + r"\}",
                   lambda m: "\u221a[" + m.group(1) + "](" + _latex_to_text(m.group(2)) + ")", value)
    value = re.sub(r"\\sqrt\s*\{" + group + r"\}", root, value)
    value = re.sub(r"\\mathbb\s*\{?N\}?", "\u2115", value)
    value = re.sub(r"\\mathbb\s*\{?Z\}?", "\u2124", value)
    value = re.sub(r"\\mathbb\s*\{?Q\}?", "\u211a", value)
    value = re.sub(r"\\mathbb\s*\{?R\}?", "\u211d", value)
    value = re.sub(r"\\mathbb\s*\{?C\}?", "\u2102", value)
    for command, symbol in sorted(_MATH_SYMBOLS.items(), key=lambda x: -len(x[0])):
        value = value.replace(command, symbol)
    # Superscripts and subscripts: an integral's limits, an
    # exponent, an index. A braced group translates every
    # character that has a raised or lowered form; a single
    # character after ^ or _ does the same. A limit with no such
    # form - ^\u221e, for instance - is wrapped in private
    # markers, so it renders as a raised run (smaller, shifted
    # up) instead of showing a caret in the viewport.
    value = re.sub(r"\^\{([^{}]+)\}",
                   lambda m: _script_text(m.group(1), _SUPER_MAP, _RAISE_START), value)
    value = re.sub(r"_\{([^{}]+)\}",
                   lambda m: _script_text(m.group(1), _SUB_MAP, _LOWER_START), value)
    value = re.sub(r"\^([0-9A-Za-z+\-=()\u03b1-\u03c9])",
                   lambda m: _script_text(m.group(1), _SUPER_MAP, _RAISE_START), value)
    value = re.sub(r"_([0-9A-Za-z+\-=()\u03b1-\u03c9])",
                   lambda m: _script_text(m.group(1), _SUB_MAP, _LOWER_START), value)
    # A caret or underscore in front of a symbol with no raised
    # or lowered form (infinity, a set, an operator) is wrapped
    # the same way: ^\u221e becomes a raised \u221e, not ^\u221e.
    value = re.sub(r"\^([^\s\^_])",
                   lambda m: _script_text(m.group(1), _SUPER_MAP, _RAISE_START), value)
    value = re.sub(r"_([^\s\^_])",
                   lambda m: _script_text(m.group(1), _SUB_MAP, _LOWER_START), value)
    value = value.replace(r"\,", " ").replace(r"\;", " ").replace(r"\!", "")
    value = value.replace(r"\quad", "   ").replace(r"\qquad", "     ")
    value = value.replace("\\\\", "  ").replace("&", " ")
    value = re.sub(r"\\([A-Za-z]+)", r"\1", value)
    value = value.replace("{", "(").replace("}", ")")
    value = re.sub(r"\s+", " ", value).strip()
    return value


def _extract_inline_math(text: str) -> tuple[str, bool]:
    """Replace inline/display TeX spans with readable Unicode notation."""
    found = False
    def repl(match):
        nonlocal found
        found = True
        return _latex_to_text(match.group(1))
    # Longest delimiter first: otherwise $$...$$ is mistaken for $...$.
    text = re.sub(r"(?<!\\)\$\$(.+?)\$\$", repl, text, flags=re.S)
    text = re.sub(r"(?<!\\)\$([^$\n]+)\$", repl, text)
    text = re.sub(r"\\\((.+?)\\\)", repl, text)
    text = re.sub(r"\\\[(.+?)\\\]", repl, text, flags=re.S)
    return text, found




def _parse_mermaid_sequence(body: list[str]) -> dict:
    """A sequence diagram as a model: participants in order of
    first appearance, and events (messages, notes, unsupported
    lines) in source order.

    A note's text is kept as a list of lines: a ``<br/>`` in the
    source is already a line break by the time this runs (the
    Markdown pass turns it into one), and a note body that
    continues on the next source line is another line of the
    same note, so the note's box shows the lines as written.
    """
    participants = []
    events = []
    for line in body:
        m = re.match(r"^(?:participant|actor)\s+([\w.-]+)(?:\s+as\s+(.+))?$", line, re.I)
        if m:
            name = m.group(1)
            label = m.group(2) or name
            if name not in [x[0] for x in participants]:
                participants.append((name, label))
            continue
        n = re.match(r"^Note\s+(left|right|over)\s+of\s+([\w., ]+)\s*:\s*(.*)$", line, re.I)
        if n:
            events.append({"kind": "note", "side": n.group(1).lower(),
                           "who": n.group(2).strip(),
                           "lines": [n.group(3).strip()]})
            continue
        m = re.match(r"^([A-Za-z0-9_.]+)\s*(-->>|->>|--x|-x|-->|->)\s*([A-Za-z0-9_.]+)\s*:\s*(.*)$", line)
        if m:
            a, arrow, b, label = m.groups()
            for name in (a, b):
                if name not in [x[0] for x in participants]:
                    participants.append((name, name))
            events.append({"kind": "message", "from": a, "arrow": arrow,
                           "to": b, "label": label})
            continue
        # Mermaid note bodies may continue on following source lines.
        # As before, a continuation joins the last note seen, even
        # when a message came between the note and this line.
        if events and not re.match(
                r"^(?:Note|participant|actor)\b", line, re.I):
            for ev in reversed(events):
                if ev["kind"] == "note":
                    ev["lines"].append(line.strip())
                    break
            else:
                events.append({"kind": "unsupported",
                               "text": f"[unsupported] {line}"})
            continue
        # Unknown sequence syntax is kept visible as a diagnostic.
        events.append({"kind": "unsupported", "text": f"[unsupported] {line}"})
    return {"type": "sequence", "participants": participants,
            "events": events}


def _parse_mermaid_flowchart(header: str, body: list[str]) -> dict:
    """A flowchart as a model: nodes (id -> (label, shape)) in
    first-appearance order, and edges (from, to, label,
    connector) in source order. ``direction`` is LR, RL, TB,
    TD or BT. Shapes are the markers the old text rows used:
    ``[ ]`` rectangle, ``(( ))`` circle, ``{ }`` rhombus,
    ``( )`` round rectangle, ``[[ ]]`` subroutine."""
    direction = re.search(r"\b(TB|TD|BT|LR|RL)\b", header, re.I).group(1).upper()
    nodes = {}
    edges = []

    def node_token(token):
        token = token.strip()
        m = re.match(r"^([\w.-]+)(.*)$", token)
        if not m:
            return token, token, "[ ]"
        ident, suffix = m.group(1), m.group(2).strip()
        label, shape = ident, "[ ]"
        patterns = [
            (r"^\[\[(.*?)\]\]$", "[[ ]]"),
            (r"^\(\((.*?)\)\)$", "(( ))"),
            (r"^\{(.*?)\}$", "{ }"),
            (r"^\((.*?)\)$", "( )"),
            (r"^\[(.*?)\]$", "[ ]"),
        ]
        for pattern, marker in patterns:
            found = re.match(pattern, suffix)
            if found:
                label, shape = found.group(1).strip(), marker
                break
        nodes[ident] = (label, shape)
        return ident, label, shape

    for line in body:
        # Capture node declarations on either side of an edge first;
        # doing this independently avoids losing labels to edge tokenization.
        for nm in re.finditer(r"([A-Za-z0-9_.-]+)(\[\[[^]]+\]\]|\(\([^)]*\)\)|\([^)]*\)|\{[^}]*\}|\[[^]]*\])", line):
            ident, shape_text = nm.groups()
            if shape_text.startswith("(("):
                label, shape = shape_text[2:-2], "(( ))"
            elif shape_text.startswith("[["):
                label, shape = shape_text[2:-2], "[[ ]]"
            elif shape_text.startswith("{"):
                label, shape = shape_text[1:-1], "{ }"
            elif shape_text.startswith("("):
                label, shape = shape_text[1:-1], "( )"
            else:
                label, shape = shape_text[1:-1], "[ ]"
            nodes[ident] = (label.strip(), shape)
        # Split a simple Mermaid edge expression while retaining its label.
        m = re.match(r"^(.*?)\s*(--\s*(.*?)\s*-->|==>|-->|---|-.+?->|--o|--x)\s*(.*?)$", line)
        if m:
            left, connector, edge_label, right = m.groups()
            a = re.match(r"^([A-Za-z0-9_.-]+)", left.strip()).group(1)
            b = re.match(r"^([A-Za-z0-9_.-]+)", right.strip()).group(1)
            if a not in nodes:
                node_token(left)
            if b not in nodes:
                node_token(right)
            edges.append((a, b, (edge_label or "").strip(), connector.strip()))
        else:
            node_token(line)
    return {"type": "flowchart", "direction": direction,
            "nodes": nodes, "edges": edges}


def _parse_mermaid_class(body: list[str]) -> dict:
    """A class diagram as a model: classes in order of first
    appearance, each with its members, and relationships in
    source order. A ``class Name { ... }`` block collects its
    members; a ``class Name`` line alone declares the class;
    a relationship line (``A <|-- B``, ``A *-- B`` and the
    other Mermaid operators) records its two ends, its
    operator and its optional label."""
    classes: dict[str, list[str]] = {}
    relations: list[tuple] = []
    current_class = None
    for raw in body:
        line = (raw or "").strip()
        if not line or line.startswith(("%%", "classDef", "style ")):
            continue
        if line == "}":
            current_class = None
            continue
        cm = re.match(r"^class\s+([\w.$-]+)(?:\s*\{(.*)\s*\})?\s*(\{)?$", line, re.I)
        if cm:
            current_class = cm.group(1) if cm.group(3) else None
            members = cm.group(2)
            classes.setdefault(cm.group(1), [])
            if members:
                classes[cm.group(1)].extend(
                    x.strip() for x in members.split(";") if x.strip())
            continue
        if current_class:
            classes.setdefault(current_class, []).append(line.rstrip(";"))
            continue
        # A member shorthand: ``ClassName : member`` adds the
        # member to that class without opening a block.
        mm = re.match(r"^([\w.$-]+)\s*:\s*(.+)$", line)
        if mm and not re.match(r"^(?:class|note)\b", line, re.I):
            classes.setdefault(mm.group(1), []).append(mm.group(2).rstrip(";"))
            continue
        rm = re.match(r"^([\w.$-]+)\s*(<-->|<\|--|--\|>|\.\.\|>|\*--|--\*|o--|--o|<\.\.|\.\.>|-->|\.\.|--)\s*([\w.$-]+)(?:\s*:\s*(.*))?$", line)
        if rm:
            relations.append((rm.group(1), rm.group(2).strip(),
                              rm.group(3), rm.group(4)))
            classes.setdefault(rm.group(1), [])
            classes.setdefault(rm.group(3), [])
            continue
    return {"type": "class", "classes": classes, "relations": relations}


def _parse_kanban(body: list[str]) -> dict:
    """A Kanban board as a model: columns in order, each with
    its cards. A ``## Column`` heading starts a column; a
    ``- Card`` line (optionally ``- [ ]`` or ``- [x]``) is a
    card in the current column. A card before any heading goes
    in a column of its own. The board is versioned in Markdown:
    editing the file moves the cards in the viewport."""
    columns: list[tuple] = []
    current = None
    for raw in body:
        line = (raw or "").strip()
        if not line:
            continue
        hm = re.match(r"^#{1,3}\s+(.+)$", line)
        if hm:
            current = (hm.group(1).strip(), [])
            columns.append(current)
            continue
        cm = re.match(r"^[-*]\s+(?:\[([ xX])\]\s+)?(.+)$", line)
        if cm:
            if current is None:
                current = ("", [])
                columns.append(current)
            done = cm.group(1) is not None and cm.group(1).lower() == "x"
            current[1].append((cm.group(2).strip(), done))
            continue
    return {"type": "kanban", "columns": columns}


def _parse_mermaid_state(body: list[str]) -> dict:
    """A state diagram as a flowchart model, so it draws with
    the flowchart layout: a state is a round-rectangle node, the
    ``[*]`` start and end are circles, and a transition is a
    labelled edge. Both spellings of the header parse; a state
    with a description (``State : text``) keeps its name as
    the label."""
    nodes: dict[str, tuple] = {}
    edges: list[tuple] = []
    order: list[str] = []

    def add_state(name):
        if name not in nodes:
            if name == "[*]":
                nodes[name] = ("", "(( ))")
            else:
                nodes[name] = (name, "( )")
            order.append(name)

    for raw in body:
        line = (raw or "").strip()
        if not line or line.startswith("%%"):
            continue
        if line == "}":
            continue
        dm = re.match(r"^([\w.*\[\]$-]+)\s*:\s*(.+)$", line)
        if dm and "-->" not in line:
            add_state(dm.group(1))
            continue
        tm = re.match(r"^([\w.*\[\]$-]+)\s*-->\s*([\w.*\[\]$-]+)(?:\s*:\s*(.*))?$", line)
        if tm:
            add_state(tm.group(1))
            add_state(tm.group(2))
            edges.append((tm.group(1), tm.group(2),
                          (tm.group(3) or "").strip(), "-->"))
            continue
        nm = re.match(r"^state\s+\"([^\"]+)\"\s+as\s+([\w$-]+)$", line, re.I)
        if nm:
            add_state(nm.group(2))
            nodes[nm.group(2)] = (nm.group(1), "( )")
            continue
        nm = re.match(r"^state\s+([\w$-]+)(?:\s*\{)?$", line, re.I)
        if nm:
            add_state(nm.group(1))
            continue
    # The start circle's label is empty; give it a word so the
    # anchor row is a readable state name, not a lone dot.
    if "[*]" in nodes and not nodes["[*]"][0]:
        nodes["[*]"] = ("Start", "(( ))")
    return {"type": "flowchart", "direction": "TD",
            "nodes": nodes, "edges": edges, "start_node": "[*]"}


def _parse_mermaid_er(body: list[str]) -> dict:
    """An entity-relationship diagram as a class model, so it
    draws with the class layout: an entity is a box with its
    name in bold at the top and its attributes below, and a
    relationship is a line between two boxes with its label.
    ``A ||--o{ B : has`` and the other cardinality operators
    read as plain links (the cardinality marks are a later
    refinement); an ``ENTITY { ... }`` block collects its
    attributes, and ``ENTITY : attribute`` adds one."""
    entities: dict[str, list[str]] = {}
    relations: list[tuple] = []
    current = None
    for raw in body:
        line = (raw or "").strip()
        if not line or line.startswith("%%"):
            continue
        if line == "}":
            current = None
            continue
        em = re.match(r"^([\w$-]+)\s*\{$", line)
        if em:
            current = em.group(1)
            entities.setdefault(current, [])
            continue
        if current:
            entities.setdefault(current, []).append(line.rstrip(";"))
            continue
        rm = re.match(r"^([\w$-]+)\s*([|o}{]+--[|o}{]+)\s*([\w$-]+)(?:\s*:\s*(.*))?$", line)
        if rm:
            relations.append((rm.group(1), rm.group(2),
                              rm.group(3), rm.group(4)))
            entities.setdefault(rm.group(1), [])
            entities.setdefault(rm.group(3), [])
            continue
        am = re.match(r"^([\w$-]+)\s*:\s*(.+)$", line)
        if am:
            entities.setdefault(am.group(1), []).append(am.group(2).rstrip(";"))
            continue
    return {"type": "class", "classes": entities, "relations": relations}


def _parse_mermaid(source: list[str]) -> dict | None:
    """A Mermaid block as a model for the graphical render, or
    None when the diagram type has no graphical render yet
    (unknown types keep the text rows)."""
    body = [line.strip() for line in source if line.strip()]
    if not body:
        return None
    header = body[0]
    if header.startswith("sequenceDiagram"):
        return _parse_mermaid_sequence(body[1:])
    if re.match(r"^(?:graph|flowchart)\s+(TB|TD|BT|LR|RL)\b", header, re.I):
        return _parse_mermaid_flowchart(header, body[1:])
    if header.lower().startswith("classdiagram"):
        return _parse_mermaid_class(body[1:])
    if header.lower().startswith("statediagram"):
        return _parse_mermaid_state(body[1:])
    if header.lower().startswith("erdiagram"):
        return _parse_mermaid_er(body[1:])
    return None


def _mermaid_diagram_rows(source: list[str]) -> list[str]:
    """Turn the supported Mermaid subset into isolated 3D diagram rows.

    Mermaid is parsed as a block, never fed back through the Markdown
    paragraph/list parser. Each row is emitted as a separate 3D text
    item; the source syntax is converted to readable diagram notation.
    This is the text fallback: sequence diagrams and flowcharts
    render graphically (see ``_parse_mermaid``), class diagrams
    and unknown types still use these rows.
    """
    body = [line.strip() for line in source if line.strip()]
    if not body:
        return ["[empty Mermaid diagram]"]
    header = body.pop(0)
    if header.startswith("sequenceDiagram"):
        model = _parse_mermaid_sequence(body)
        participants = model["participants"]
        messages = [ev for ev in model["events"] if ev["kind"] == "message"]
        notes = [ev for ev in model["events"] if ev["kind"] == "note"]
        rows = ["UML \u00b7 SEQUENCE DIAGRAM", "Participants: " + "  |  ".join(f"{label} ({name})" for name, label in participants), ""]
        width = max([len(x["from"]) for x in messages] + [5])
        for ev in model["events"]:
            if ev["kind"] == "unsupported":
                rows.append(ev["text"])
                continue
            if ev["kind"] != "message":
                continue
            a, arrow, b, label = ev["from"], ev["arrow"], ev["to"], ev["label"]
            # Mermaid arrow variants: solid/open, async, and lost messages.
            if 'x' in arrow:
                glyph = "\u2500\u2500\u00d7"
            elif arrow.endswith('>>'):
                glyph = "\u2501\u2501\u25b6"
            elif arrow.endswith('>'):
                glyph = "\u2500\u2500\u25b6"
            else:
                glyph = "\u2500\u2500"
            rows.append(f"{a:<{width}} {glyph} {b} : {label}")
        for ev in notes:
            rows.append(f"NOTE {ev['side'].upper()} {ev['who']}: {' '.join(ev['lines'])}")
        return rows

    if header.lower().startswith("classdiagram"):
        model = _parse_mermaid_class(body)
        classes = model["classes"]
        relations = model["relations"]
        rows = ["UML \u00b7 CLASS DIAGRAM", "CLASSES"]
        for name, members in classes.items():
            rows.append(f"  {name}")
            rows.extend(f"    {member}" for member in members)
        rows.append("RELATIONSHIPS")
        for left, relation, right, label in relations:
            rows.append(f"  {left} {relation} {right}" + (f" : {label}" if label else ""))
        return rows

    if re.match(r"^(?:graph|flowchart)\s+(TB|TD|BT|LR|RL)\b", header, re.I):
        model = _parse_mermaid_flowchart(header, body)
        direction = model["direction"]
        nodes = model["nodes"]
        edges = model["edges"]
        rows = [f"UML \u00b7 FLOWCHART ({direction})", "NODES"]
        for ident, (label, shape) in nodes.items():
            rows.append(f"  {shape}  {ident}: {label}")
        rows.append("CONNECTIONS")
        glyph = "\u25b6" if direction in ("LR", "TB", "TD") else "\u25c0"
        for a, b, label, connector in edges:
            if connector == "---":
                arrow = "\u2500\u2500"
            elif connector == "==>":
                arrow = "\u2501\u2501\u25b6" if glyph == "\u25b6" else "\u25c0\u2501\u2501"
            else:
                arrow = "\u2500\u2500\u25b6" if glyph == "\u25b6" else "\u25c0\u2500\u2500"
            rows.append(f"  {a} {arrow} {b}" + (f"  \u00b7 {label}" if label else ""))
        return rows
    return ["[Mermaid diagram type not supported] " + header] + body



def _normalize_math_markdown(source: str) -> str:
    """Convert common Markdown math dialects to readable 3D text.

    The native 3D Text backend cannot display KaTeX HTML/SVG, so TeX is
    converted to a compact Unicode notation before normal Markdown parsing.
    """
    lines = (source or "").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    out = []
    in_fence = False
    fence_char = "`"
    fence_len = 3
    display = False
    display_end = ""
    math_lines = []

    def flush_math():
        nonlocal math_lines
        expr = " ".join(x.strip() for x in math_lines if x.strip())
        if expr:
            out.append(_latex_to_text(expr))
        math_lines = []

    for line in lines:
        stripped = line.strip()
        fm = re.match(r"^(```+|~~~+)\s*([A-Za-z0-9_+.-]*)\s*$", stripped)
        if fm:
            marker, lang = fm.group(1), (fm.group(2) or "").lower()
            if not in_fence:
                in_fence = True
                fence_char, fence_len = marker[0], len(marker)
                if lang in ("math", "katex", "latex", "tex"):
                    display, display_end, math_lines = True, "FENCE", []
                else:
                    out.append(line)
            else:
                if display and display_end == "FENCE":
                    flush_math()
                    display, display_end = False, ""
                else:
                    out.append(line)
                in_fence = False
            continue
        if in_fence:
            if display and display_end == "FENCE":
                math_lines.append(line)
            else:
                out.append(line)
            continue
        if display:
            if ((display_end == "$$" and stripped == "$$")
                    or (display_end == r"\]" and stripped == r"\]")
                    or (display_end.startswith(r"\end{") and stripped == display_end)):
                flush_math()
                display, display_end = False, ""
            else:
                math_lines.append(line)
            continue
        if stripped in ("$$", r"\["):
            display, display_end, math_lines = True, ("$$" if stripped == "$$" else r"\]"), []
            continue
        env_match = re.fullmatch(r"\\begin\{(equation\*?|align\*?|aligned|gather\*?|gathered|multline\*?|split|cases|matrix|pmatrix|bmatrix|vmatrix|Vmatrix)\}", stripped)
        if env_match:
            env = env_match.group(1)
            display, display_end, math_lines = True, r"\end{" + env + "}", []
            continue
        if stripped and not stripped.startswith("    "):
            # Keep inline-code spans literal while decoding math in prose.
            spans = re.split(r"(`[^`]*`)", line)
            for i, span in enumerate(spans):
                if not (span.startswith("`") and span.endswith("`")):
                    spans[i], _ = _extract_inline_math(span)
            line = "".join(spans)
        out.append(line)
    if display and math_lines:
        flush_math()
    return "\n".join(out)


def parse_markdown(text: str) -> list[dict]:
    """Convert Markdown into a list of items for the 3D view.

    Each item: ``{"text", "level", "bold", "italic", "code",
    "strike", "gap_before", "kind", "cells", "segments", "indent",
    "aligns", "quote"}``. ``kind`` is "line", "code", "rule" or
    "table_row"; ``level`` is 0 for body, 1-6 for headings;
    ``quote`` is 0 for a normal line and the quote depth (1, 2,
    ...) for a ``>`` quote. ``segments`` is the line split into
    formatted runs (one dict per run, with "text", "bold",
    "italic", "code", "strike"), so bold and italic apply only
    to the words that are marked. Blank lines become extra space
    before the next item. Table rows carry ``cells`` (one dict
    per cell, with "text", "bold", "italic", "code").
    """
    # Normalize math from common Markdown dialects before ordinary inline parsing.
    text = _normalize_math_markdown(text or "")
    # <br> breaks a line in two; <br/> and <BR> included.
    text = re.sub(r"(?i)<br\s*/?>", "\n", text or "")
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")

    # Front matter, but only when it really looks like YAML: a
    # leading --- whose closing --- comes before any line that is
    # not "key: value". A lone leading --- is a horizontal rule.
    start = 0
    if lines and lines[0].strip() == "---":
        closing = None
        looks_like_yaml = False
        for j in range(1, min(len(lines), 32)):
            stripped_j = lines[j].strip()
            if stripped_j == "---":
                closing = j
                break
            if re.match(r"^[A-Za-z0-9_-]+\s*:", stripped_j):
                looks_like_yaml = True
        if closing is not None and looks_like_yaml:
            start = closing + 1

    out: list[dict] = []
    in_code = False
    pending_blank = False
    i = start
    while i < len(lines):
        raw = lines[i].expandtabs(4)
        stripped = raw.strip()
        i += 1

        # Code fences. Mermaid is consumed as one isolated diagram block;
        # a Kanban board too; ordinary fenced code keeps the existing
        # line-by-line behavior.
        if stripped.startswith("```") or stripped.startswith("~~~"):
            if not in_code:
                fence_lang = stripped[3:].strip().lower()
                if fence_lang == "kanban":
                    kanban_lines = []
                    fence_char = stripped[:3]
                    while i < len(lines):
                        candidate = lines[i].strip()
                        i += 1
                        if candidate.startswith(fence_char):
                            break
                        kanban_lines.append(lines[i - 1].rstrip())
                    model = _parse_kanban(kanban_lines)
                    if model.get("columns"):
                        # One diagram item: the columns and cards
                        # are laid out at sync time from the
                        # anchor's font and size, so the board
                        # follows the picked 3D Text.
                        out.append(_new_item(
                            "", kind="diagram", diagram=model,
                            gap_before=pending_blank))
                        pending_blank = True
                        continue
                    continue
                if fence_lang in ("mermaid", "mmd"):
                    mermaid_lines = []
                    fence_char = stripped[:3]
                    while i < len(lines):
                        candidate = lines[i].strip()
                        i += 1
                        if candidate.startswith(fence_char):
                            break
                        mermaid_lines.append(lines[i - 1].rstrip())
                    model = _parse_mermaid(mermaid_lines)
                    if model is not None:
                        # One diagram item: the layout (boxes,
                        # lifelines, arrows, shapes) is computed at
                        # sync time from the anchor's font and size,
                        # so the diagram follows the picked 3D Text.
                        out.append(_new_item(
                            "", kind="diagram", diagram=model,
                            gap_before=pending_blank))
                        pending_blank = True
                        continue
                    diagram_rows = _mermaid_diagram_rows(mermaid_lines)
                    for row_index, diagram_row in enumerate(diagram_rows):
                        out.append(_new_item(
                            diagram_row, kind="line", code=False,
                            bold=(row_index == 0),
                            segments=[_plain_segment(diagram_row, bold=(row_index == 0))],
                            gap_before=(pending_blank if row_index == 0 else False),
                            diagram=True, diagram_row=row_index,
                            diagram_rows=len(diagram_rows)))
                    pending_blank = True
                    continue
            in_code = not in_code
            continue
        if in_code:
            if not stripped:
                pending_blank = True
                continue
            out.append(_new_item(
                raw.rstrip(), kind="code", code=True,
                segments=[_plain_segment(raw.rstrip(), code=True)],
                gap_before=pending_blank))
            pending_blank = False
            continue

        if not stripped:
            pending_blank = True
            continue

        # Horizontal rule: the length follows the source line.
        if _is_rule(stripped):
            count = len(re.sub(r"\s", "", stripped))
            rule_text = _rule_text(count)
            out.append(_new_item(
                rule_text, kind="rule",
                segments=[_plain_segment(rule_text)],
                gap_before=pending_blank))
            pending_blank = False
            continue

        # Tables: a pipe row, optionally followed by a separator row.
        if _looks_like_table_row(stripped):
            header = False
            aligns = None
            if i < len(lines) and _is_separator_row(lines[i].strip()):
                header = True
                aligns = _separator_alignments(lines[i].strip())
                i += 1
            rows = [(stripped, header, aligns)]
            while i < len(lines) and _looks_like_table_row(lines[i].strip()):
                rows.append((lines[i].strip(), False, aligns))
                i += 1
            for row_text, is_header, row_aligns in rows:
                cells = []
                for cell_raw in _split_table_row(row_text):
                    c_bold, c_italic, c_code, _c_strike = _inline_flags(cell_raw)
                    cells.append({
                        "text": _clean_inline(cell_raw),
                        "bold": bool(c_bold or is_header),
                        "italic": bool(c_italic),
                        "code": bool(c_code),
                    })
                cells = [c for c in cells if c["text"] or len(cells) == 1]
                if not cells:
                    continue
                item = _new_item(" | ".join(c["text"] for c in cells),
                                 kind="table_row", cells=cells,
                                 bold=bool(is_header), aligns=row_aligns,
                                 gap_before=pending_blank)
                pending_blank = False
                out.append(item)
            continue

        # Footnote definition [^1]: text -> "[1] text".
        footnote = re.match(r"^\[\^([^\]]+)\]:\s*(.*)$", stripped)
        if footnote:
            segments = _tokenize_inline(footnote.group(2))
            if segments:
                segments = [_plain_segment(f"[{footnote.group(1)}] ")] + segments
                text = "".join(seg["text"] for seg in segments)
                out.append(_new_item(
                    text, segments=segments,
                    gap_before=pending_blank))
                pending_blank = False
            continue

        level = 0
        indent = (len(raw) - len(raw.lstrip(" "))) // 2
        content = stripped
        prefix = ""
        quote = 0

        heading = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if heading:
            level = len(heading.group(1))
            content = heading.group(2)
        else:
            bullet = re.match(r"^(?:[-*+]\s+|\d+[.)]\s+)(.*)$", stripped)
            if bullet:
                content = bullet.group(1)
                if content.startswith("[ ] "):
                    prefix = "\u2610 "
                    content = content[4:]
                elif content.lower().startswith("[x] "):
                    prefix = "\u2611 "
                    content = content[4:]
                elif re.match(r"^\d+[.)]\s+", stripped):
                    number = re.match(r"^(\d+)[.)]\s+", stripped).group(1)
                    prefix = f"{number}. "
                else:
                    prefix = "\u2022 "
            elif stripped.startswith(">"):
                # A quote is shifted right and backed by a coloured
                # field behind the text, not set in italic: the
                # whole line was turning italic. No chevron mark:
                # the ">>" prefix read as a repeated ">" in the
                # viewport instead of a quote.
                depth = 0
                rest = stripped
                while rest.startswith(">"):
                    depth += 1
                    rest = rest[1:].lstrip()
                content = rest
                quote = depth
                indent = max(indent, depth)

        segments = _tokenize_inline(content)
        if prefix:
            segments = [_plain_segment(prefix)] + segments
        if not segments or not "".join(seg["text"] for seg in segments).strip():
            pending_blank = True
            continue

        width = int(DEFAULT_SETTINGS["wrap_chars"])
        for j, wrapped in enumerate(_wrap_segments(segments, width)):
            text = "".join(seg["text"] for seg in wrapped)
            out.append(_new_item(
                text, level=level,
                bold=bool(level > 0 or all(seg["bold"] for seg in wrapped)),
                italic=bool(all(seg["italic"] for seg in wrapped)),
                code=bool(all(seg["code"] for seg in wrapped)),
                strike=bool(all(seg["strike"] for seg in wrapped)),
                segments=wrapped, indent=indent, quote=quote,
                gap_before=bool(pending_blank and j == 0)))
        pending_blank = False

    # Post-pass: every table row gets its table's column count in
    # ``aligns``; column widths are measured from the font at sync
    # time, not from character counts.
    k = 0
    while k < len(out):
        if out[k]["kind"] != "table_row":
            k += 1
            continue
        j = k
        while j < len(out) and out[j]["kind"] == "table_row":
            j += 1
        ncols = max(len(item["cells"] or []) for item in out[k:j])
        for item in out[k:j]:
            if item["aligns"] is None:
                item["aligns"] = ["left"] * ncols
            while len(item["aligns"]) < ncols:
                item["aligns"].append("left")
        k = j

    return out


# ---------------------------------------------------------------------------
# Existing 3D Texts in the scene
# ---------------------------------------------------------------------------

def _is_text_group(group) -> bool:
    """True for a native 3D Text container: it carries a text3d record."""
    state = getattr(group, "text3d", None)
    return isinstance(state, dict) and "text" in state


def _find_text_groups(scene) -> list:
    """Every native 3D Text group in the scene, top level and nested.

    Letter children carry no text3d record, so only the containers
    come back.
    """
    found = []

    def _walk(groups):
        for group in list(groups or []):
            if _is_text_group(group):
                found.append(group)
            _walk(getattr(group, "children", None) or [])

    _walk(getattr(scene, "groups", None) or [])
    return found


def _contains_group(groups, group) -> bool:
    """Identity membership: ``group in groups`` uses ``==``, and a
    group comparison that walks children would be far too slow on
    a large model. Identity is all a sync ever needs.
    """
    return any(item is group for item in (groups or []))


def _index_of_group(groups, group):
    """Index of a group by identity, or None."""
    for idx, item in enumerate(groups or []):
        if item is group:
            return idx
    return None


def _remove_group(groups, group) -> bool:
    """Remove a group by identity (``list.remove`` uses ``==``)."""
    idx = _index_of_group(groups, group)
    if idx is None:
        return False
    del groups[idx]
    return True


def _anchor_in_scene(anchor, scene) -> bool:
    """Cheap check that the anchor is still in the scene.

    Top-level identity check first (the usual case); only then a
    full walk, so a sync does not walk the whole model every time.
    """
    if anchor is None or scene is None:
        return False
    if _contains_group(getattr(scene, "groups", None), anchor):
        return True
    return _contains_group(_find_text_groups(scene), anchor)


def _anchor_params(group) -> dict:
    """The anchor's own parameters, with safe defaults."""
    state = dict(getattr(group, "text3d", None) or {})
    return {
        "text": str(state.get("text", "") or ""),
        "font": str(state.get("font", "") or ""),
        "bold": bool(state.get("bold", True)),
        "italic": bool(state.get("italic", False)),
        "height": float(state.get("height", 0.25) or 0.25),
        "thickness": float(state.get("thickness", 0.05) or 0.05),
    }


def _anchor_material(group):
    """The anchor's own paint, as a material dict or None.

    A native 3D Text can be painted two ways: the container's
    own material (the usual paint, which every face wearing the
    default material shows), or paint on the letter faces
    themselves (painted by hand, letter by letter). The
    container wins; otherwise the colour of the painted faces,
    when they all agree on one colour. Mixed face paint has no
    single material to carry over, so it reads as no paint.
    """
    try:
        mat = getattr(group, "material", None)
        if isinstance(mat, dict) and mat:
            return dict(mat)
    except Exception:
        pass
    try:
        colours = []
        for child in getattr(group, "children", None) or []:
            mesh = getattr(child, "mesh", None)
            if mesh is None:
                continue
            for face in getattr(mesh, "faces", None) or []:
                attrs = getattr(face, "attrs", None) or {}
                colour = attrs.get("color")
                if colour is not None:
                    colours.append(tuple(float(c) for c in list(colour)[:3]))
        if colours and len(set(colours)) == 1:
            return {"color": colours[0]}
    except Exception:
        pass
    return None


def _anchor_measured_thickness(group):
    """The anchor's real extrusion depth, from its letters.

    ``text3d["thickness"]`` is what the 3D Text dialog asked
    for, but the letters can be pushed by hand afterwards, so
    the geometry is the truth: every letter mesh spans y in
    [-thickness, 0], so its y extent is the extrusion. The
    deepest letter wins, in case only some were pushed. Returns
    None when no letter mesh can be measured.
    """
    try:
        deepest = None
        for child in getattr(group, "children", None) or []:
            mesh = getattr(child, "mesh", None)
            if mesh is None or not getattr(mesh, "faces", None):
                continue
            y_min = getattr(mesh, "y_min", None)
            y_max = getattr(mesh, "y_max", None)
            if y_min is None or y_max is None:
                verts = getattr(mesh, "vertices", None) or []
                if not verts:
                    continue
                ys = [float(v.position.y()) for v in verts]
                y_min, y_max = min(ys), max(ys)
            depth = float(y_max) - float(y_min)
            if deepest is None or depth > deepest:
                deepest = depth
        return deepest
    except Exception:
        return None


def _item_height(item: dict, body_height: float) -> float:
    """A Markdown item's height, scaled from the anchor height.

    A diagram item is one body line tall in the stack: its first
    text element sits on the anchor's baseline like any other
    line, and the rest of the diagram hangs below it - the room
    for that is the gap below the item (see ``_diagram_below``
    and ``_item_zs``), not its height, so a diagram does not
    push a tall empty gap above itself.
    """
    if item["kind"] == "table_row":
        return float(body_height)
    if item["kind"] == "rule":
        # The row a rule sits in: half a body line of space, so
        # the bar does not crowd the lines around it.
        return float(body_height) * 0.5
    return float(body_height) * HEADING_HEIGHTS.get(item["level"], 1.0)


def _diagram_below(item: dict) -> float:
    """How far a diagram item reaches below its base (the
    anchor's baseline), set by the layout; 0 for every other
    item. The stacking leaves at least this much room below
    the item, so the diagram's lifelines, messages and bottom
    boxes do not run into the next line."""
    if item.get("kind") != "diagram":
        return 0.0
    return float(item.get("diagram_below", 0.0) or 0.0)


def _diagram_above(item: dict) -> float:
    """How far a diagram item reaches above its base (the
    anchor's baseline), set by the layout; 0 for every other
    item. A flowchart reaches above its first node (its circle
    sits above it), so the stacking must leave room for that
    reach before the diagram, or the diagrams cross."""
    if item.get("kind") != "diagram":
        return 0.0
    return float(item.get("diagram_above", 0.0) or 0.0)


def _element_top(el: dict) -> float:
    """The highest point of a diagram element, above the
    diagram's baseline (z = 0). Text and shapes reach their
    height above their baseline; a line reaches half its
    thickness past its higher end; an arrowhead or cross
    reaches half its size past its centre; a fill reaches its
    top edge."""
    kind = el.get("kind")
    if kind in ("text", "shape"):
        return float(el.get("z", 0.0)) + float(el.get("height", 0.0))
    if kind == "line":
        return (max(float(el.get("z0", 0.0)), float(el.get("z1", 0.0)))
                + float(el.get("thick", 0.0)) / 2.0)
    if kind in ("arrow", "cross"):
        return float(el.get("z", 0.0)) + float(el.get("size", 0.0)) / 2.0
    if kind == "fill":
        return float(el.get("z", 0.0)) + float(el.get("h", 0.0))
    return 0.0


_RULE_DASH_CACHE: dict = {}


def _rule_dash_metrics(body_height: float, font: str) -> tuple:
    """(glyph height, rendered width of one dash) for a rule bar.

    A text made only of dashes would scale its stroke to the full
    requested height (the 3D Text tool scales a text to its own
    glyph extent, and a dash's extent IS its stroke), so a rule
    drawn at body height comes out as tall as a lowercase "m".
    The bar is drawn at 1/20 of the dash stroke measured from the
    font against a full line's extent, and one dash is that tall
    times the dash's own width over its stroke.
    """
    key = (float(body_height), font or "")
    cached = _RULE_DASH_CACHE.get(key)
    if cached is not None:
        return cached
    height = float(body_height) * 0.12 / 20.0
    aspect = 12.5
    try:
        from PySide6.QtGui import QFont, QFontMetricsF
        qfont = QFont(font or "")
        qfont.setPointSizeF(100.0)
        metrics = QFontMetricsF(qfont)
        rect = metrics.boundingRect("\u2014")
        stroke = float(rect.height())
        line = float(metrics.capHeight()) + float(metrics.descent())
        width = float(rect.width())
        if stroke > 0 and line > 0:
            height = float(body_height) * stroke / line / 20.0
        if stroke > 0 and width > 0:
            aspect = width / stroke
    except Exception:
        pass
    out = (height, height * aspect)
    _RULE_DASH_CACHE[key] = out
    return out


def _rule_glyph_height(body_height: float, font: str) -> float:
    """How tall the rule's dashes are drawn: 1/20 of the dash
    stroke measured from the font against a full line's extent."""
    return _rule_dash_metrics(body_height, font)[0]


def _bar_scales(target: float, thick: float, body_height: float,
                font: str) -> tuple:
    """(create height, x stretch, z stretch) for a bar ``target``
    wide and ``thick`` tall.

    A bar is ONE em dash. It is created at the anchor's body
    height - a normal size the 3D Text tool renders accurately -
    and then stretched along the text to ``target`` and thinned to
    ``thick`` by the placement matrix. Creating the dash at the
    rule's thin height directly does NOT work: the tool does not
    render a glyph that small at its requested size, so the dash
    comes out far wider than measured and the bar overshoots its
    length by an order of magnitude - in the real program the
    diagram's diagonal lines crossed the whole model. Creating it
    at body height and thinning it with the matrix keeps the exact
    thin height and the exact length, because the matrix scale has
    no minimum size.
    """
    _t, dash_width = _rule_dash_metrics(body_height, font)
    if (body_height <= 0 or _t <= 0 or dash_width <= 0
            or target <= 0 or thick <= 0):
        return (float(body_height), 1.0, 1.0)
    aspect = dash_width / _t
    width_at_body = float(body_height) * aspect
    if width_at_body <= 0:
        return (float(body_height), 1.0, 1.0)
    return (float(body_height),
            float(target) / width_at_body,
            float(thick) / float(body_height))


def _bar_scale(target: float, body_height: float, font: str) -> float:
    """How much one em dash must be stretched to make a bar
    ``target`` wide, at the rule's thin height.

    A bar is a single dash, not a row of dashes: one letter
    stretched along the text reads as one solid bar, instead of
    many little bars joined together. This is the stretch for a
    dash created at the rule's thin height; see ``_bar_scales``
    for the stretch used when the dash is created at body height
    and thinned by the matrix instead.
    """
    _height, dash_width = _rule_dash_metrics(body_height, font)
    if dash_width <= 0 or target <= 0:
        return 1.0
    return float(target) / dash_width


_FIELD_BLOCK_CACHE: dict = {}


def _field_block_metrics(height: float, font: str) -> tuple:
    """(height, rendered width of one full block) for a quote field.

    The field is one full-block glyph stretched behind the quote.
    The block fills its em square, so it is about as wide as it
    is tall; the real aspect comes from the font.
    """
    key = (float(height), font or "")
    cached = _FIELD_BLOCK_CACHE.get(key)
    if cached is not None:
        return cached
    aspect = 1.0
    try:
        from PySide6.QtGui import QFont, QFontMetricsF
        qfont = QFont(font or "")
        qfont.setPointSizeF(100.0)
        metrics = QFontMetricsF(qfont)
        rect = metrics.boundingRect("\u2588")
        if float(rect.height()) > 0 and float(rect.width()) > 0:
            aspect = float(rect.width()) / float(rect.height())
    except Exception:
        pass
    out = (float(height), float(height) * aspect)
    _FIELD_BLOCK_CACHE[key] = out
    return out


def _item_glyph_height(item: dict, base: dict) -> float:
    """The height the item's letters are drawn at. A rule's bar is
    far thinner than the row it sits in."""
    if item["kind"] == "rule":
        return _rule_glyph_height(base["height"], base["font"])
    return _item_height(item, base["height"])


# ---------------------------------------------------------------------------
# Mermaid diagrams: a real graphical render, not text rows
# ---------------------------------------------------------------------------
#
# A ```mermaid block becomes one "diagram" item, and the layout
# below turns its model into elements in the diagram's own frame:
# the origin is the anchor's baseline (the first text element's
# left edge), +x runs along the text and +z up from the baseline.
# The first element is always a text element - the first
# participant's name, or the first node's label - so the anchor
# rebuild takes it and the rest of the diagram hangs off the
# anchor's frame.
#
# Elements are plain dicts, one per group the diagram needs:
#   text:  {"kind": "text", "text", "x", "z", "height", "bold", "font"}
#          x is the left edge of the text's baseline, z the baseline.
#   line:  {"kind": "line", "x0", "z0", "x1", "z1", "thick", "dashed"}
#          a thin bar from (x0, z0) to (x1, z1); dashed splits it
#          into short dashes. One dash, turned, is the bar.
#   shape: {"kind": "shape", "glyph", "x", "z", "height", "x_scale"}
#          one glyph (a circle, a rhombus, a round rectangle) whose
#          bounding box starts at (x, z) and is "height" tall and
#          "height * x_scale" wide.
#   arrow: {"kind": "arrow", "glyph", "x", "z", "angle", "size"}
#          an arrowhead glyph whose TIP sits at (x, z), turned by
#          "angle" (degrees, about the depth axis) to point along
#          the line it ends. "glyph" is "\u25b6" (filled) or
#          "\u25b7" (open); a lost message ends in "\u00d7" instead,
#          which is a "text" element, centred on the line's end.
#   cross: {"kind": "cross", "x", "z", "size"}
#          a "\u00d7" centred on (x, z), the end of a lost message.
#
# The layout stores the elements on the item ("diagram_elements")
# and how far the diagram reaches below its baseline
# ("diagram_below", a positive depth), so the stacking below can
# leave room for it.

_GLYPH_METRICS_CACHE: dict = {}


def _glyph_metrics(glyph: str, height: float, font: str,
                   fallback_aspect: float = 1.0) -> tuple:
    """(height, rendered width) of one glyph, measured from the
    font when Qt is there, else the fallback aspect. The quote
    field's block uses the same shape through
    ``_field_block_metrics``."""
    key = (glyph, float(height), font or "", float(fallback_aspect))
    cached = _GLYPH_METRICS_CACHE.get(key)
    if cached is not None:
        return cached
    aspect = float(fallback_aspect)
    try:
        from PySide6.QtGui import QFont, QFontMetricsF
        qfont = QFont(font or "")
        qfont.setPointSizeF(100.0)
        metrics = QFontMetricsF(qfont)
        rect = metrics.boundingRect(glyph)
        if float(rect.height()) > 0 and float(rect.width()) > 0:
            aspect = float(rect.width()) / float(rect.height())
    except Exception:
        pass
    out = (float(height), float(height) * aspect)
    _GLYPH_METRICS_CACHE[key] = out
    return out


def _angle_deg(dx: float, dz: float) -> float:
    """Turn (degrees, about the depth axis) that points +X along
    the direction (dx, dz) in the text's plane. A positive angle
    turns +X toward -Z (down), so a line going up needs a
    negative angle; the rotation in ``_place_group`` is
    right-handed about +Y, which maps +X to (cos, 0, -sin)."""
    if abs(dx) < 1e-12 and abs(dz) < 1e-12:
        return 0.0
    return math.degrees(math.atan2(-dz, dx))


def _line_elements(x0: float, z0: float, x1: float, z1: float,
                   thick: float, dashed: bool = False,
                   dash: float = 0.0, gap: float = 0.0) -> list:
    """A line as one "line" element, or as short dashes when
    ``dashed``. A solid line is a single dash; a dashed one is
    three equal dashes with two gaps when no dash/gap is given
    (a message line), or dashes of ``dash`` with gaps of ``gap``
    fitted evenly along the line (a lifeline)."""
    length = math.hypot(x1 - x0, z1 - z0)
    if length <= 1e-9:
        return []
    if not dashed:
        return [{"kind": "line", "x0": float(x0), "z0": float(z0),
                 "x1": float(x1), "z1": float(z1),
                 "thick": float(thick), "dashed": False}]
    if dash > 0 and gap > 0:
        step = dash + gap
        count = max(1, int(round(length / step)))
        dash_len = (length - (count - 1) * gap) / count if count > 1 else length
        if dash_len <= 0:
            dash_len = dash
    else:
        count = 3
        dash_len = length * 0.25
        gap = length * 0.125
    ux, uz = (x1 - x0) / length, (z1 - z0) / length
    out = []
    at = 0.0
    for _ in range(count):
        seg = min(dash_len, length - at)
        if seg <= 1e-9:
            break
        out.append({"kind": "line",
                    "x0": float(x0 + ux * at), "z0": float(z0 + uz * at),
                    "x1": float(x0 + ux * (at + seg)),
                    "z1": float(z0 + uz * (at + seg)),
                    "thick": float(thick), "dashed": True})
        at += seg + gap
    return out


def _box_elements(x0: float, z0: float, x1: float, z1: float,
                  thick: float, fill: bool = True) -> list:
    """A rectangle as four thin lines (top, bottom, left, right)
    plus, unless ``fill`` is False, a fill element covering its
    interior: a face behind the text, so the box reads as a
    solid field like a Mermaid node instead of a hollow frame.
    (x0, z0) is the bottom-left corner, (x1, z1) the top-right
    one. The fill comes first, so the border lines and the
    label sit on top of it."""
    out = []
    if fill:
        out.append({"kind": "fill", "x": float(x0), "z": float(z0),
                    "w": float(x1 - x0), "h": float(z1 - z0)})
    out.extend([
        {"kind": "line", "x0": float(x0), "z0": float(z1),
         "x1": float(x1), "z1": float(z1),
         "thick": float(thick), "dashed": False},
        {"kind": "line", "x0": float(x0), "z0": float(z0),
         "x1": float(x1), "z1": float(z0),
         "thick": float(thick), "dashed": False},
        {"kind": "line", "x0": float(x0), "z0": float(z0),
         "x1": float(x0), "z1": float(z1),
         "thick": float(thick), "dashed": False},
        {"kind": "line", "x0": float(x1), "z0": float(z0),
         "x1": float(x1), "z1": float(z1),
         "thick": float(thick), "dashed": False},
    ])
    return out


def _layout_sequence(model: dict, base: dict) -> tuple:
    """Elements and depth below the baseline for a sequence
    diagram, in the diagram's own frame.

    Participants stand in columns, each with a box at the top
    and one at the bottom and a dashed lifeline between them.
    A message is a horizontal line from one lifeline to another
    with its label centred above it and an arrowhead (or a
    cross, for a lost message) at the far end. A note is a box
    beside the participant it belongs to, holding its lines.
    Columns are spaced so the longest message label fits
    between two boxes, the way Mermaid spaces them.
    """
    body_h = float(base["height"])
    font = base["font"]
    thick = _rule_glyph_height(body_h, font)
    pad_x = 0.4 * body_h
    pad_y = 0.2 * body_h
    col_gap = 1.0 * body_h
    arrow_size = 0.6 * body_h
    row_h = 1.6 * body_h
    life_dash = 0.8 * body_h
    life_gap = 0.4 * body_h

    def width(text):
        return _measure_width(text, body_h, font, False, False)

    participants = list(model.get("participants") or [])
    events = list(model.get("events") or [])
    if not participants:
        participants = [("?", "?")]
    box_w = {}
    for name, label in participants:
        box_w[name] = width(label) + 2.0 * pad_x
    box_h = body_h + 2.0 * pad_y
    max_label = 0.0
    for ev in events:
        if ev["kind"] == "message":
            max_label = max(max_label, width(ev.get("label", "")))
        elif ev["kind"] == "note":
            for line in ev.get("lines") or []:
                max_label = max(max_label, width(line))
    max_box = max(box_w.values())
    pitch = max(max_box + col_gap, max_label + max_box + col_gap)
    # Column centres: the first participant's label starts at
    # x = 0 (the anchor's baseline), so its centre is half its
    # label wide; every further column is one pitch further right.
    col_x = {}
    for i, (name, label) in enumerate(participants):
        if i == 0:
            col_x[name] = width(label) / 2.0
        else:
            col_x[name] = col_x[participants[i - 1][0]] + pitch

    elements = []

    def text_el(text, x, z, bold=False, height=None):
        # A label that rides an arrow is half the size of the
        # other texts, so it reads as a caption and does not
        # crowd the nodes it sits between.
        return {"kind": "text", "text": text, "x": float(x),
                "z": float(z),
                "height": float(height if height is not None else body_h),
                "bold": bool(bold), "font": font}

    # The first element is the first participant's label: the
    # anchor rebuild takes it, so it must come first and be text.
    first_name, first_label = participants[0]
    elements.append(text_el(first_label, 0.0, 0.0))
    # Top boxes, one per participant, around their labels.
    for name, label in participants:
        cx = col_x[name]
        left = cx - box_w[name] / 2.0
        right = cx + box_w[name] / 2.0
        top = body_h + pad_y
        bottom = -pad_y
        elements.extend(_box_elements(left, bottom, right, top, thick))
        if name != first_name:
            elements.append(text_el(label, left + pad_x, 0.0))
    # Event rows, stacked below the top boxes.
    cursor = -pad_y
    lifeline_top = -pad_y
    for ev in events:
        if ev["kind"] == "message":
            row_top = cursor
            label = ev.get("label", "")
            a, b = ev.get("from", ""), ev.get("to", "")
            xa = col_x.get(a, col_x[first_name])
            xb = col_x.get(b, col_x[first_name])
            arrow_z = row_top - body_h - 0.35 * body_h
            label_z = row_top - body_h
            if label:
                _lh = body_h * 0.5
                elements.append(text_el(label,
                                        (xa + xb) / 2.0 - _measure_width(label, _lh, font, False, False) / 2.0,
                                        label_z, height=_lh))
            arrow = ev.get("arrow", "->")
            dashed = arrow.startswith("--")
            # The line runs lifeline to lifeline; the arrowhead
            # (or cross) sits at the far end, on the target's line.
            head_w = arrow_size
            if xb >= xa:
                line_end = xb - head_w if 'x' not in arrow else xb
            else:
                line_end = xb + head_w if 'x' not in arrow else xb
            elements.extend(_line_elements(xa, arrow_z, line_end, arrow_z,
                                           thick, dashed=dashed))
            if 'x' in arrow:
                elements.append({"kind": "cross", "x": float(xb),
                                 "z": float(arrow_z), "size": arrow_size})
            else:
                glyph = "\u25b7" if arrow.endswith(">>") else "\u25b6"
                angle = _angle_deg(xb - xa, 0.0)
                elements.append({"kind": "arrow", "glyph": glyph,
                                 "x": float(xb), "z": float(arrow_z),
                                 "angle": angle, "size": arrow_size})
            cursor = row_top - row_h
        elif ev["kind"] == "note":
            row_top = cursor
            lines = [line for line in (ev.get("lines") or []) if line]
            if not lines:
                lines = [""]
            note_w = max(width(line) for line in lines) + 2.0 * pad_x
            note_h = len(lines) * body_h + 2.0 * pad_y
            who = [w.strip() for w in (ev.get("who", "") or "").split(",")
                   if w.strip()]
            side = ev.get("side", "right")
            if side == "over" and len(who) >= 2:
                lefts = [col_x.get(n, col_x[first_name]) - box_w.get(n, max_box) / 2.0
                         for n in who if n in col_x]
                rights = [col_x.get(n, col_x[first_name]) + box_w.get(n, max_box) / 2.0
                          for n in who if n in col_x]
                span_left = min(lefts) if lefts else col_x[first_name]
                span_right = max(rights) if rights else col_x[first_name]
                span = span_right - span_left
                if note_w > span:
                    left = (span_left + span_right) / 2.0 - note_w / 2.0
                else:
                    left = span_left
            elif side == "left":
                anchor_name = who[0] if who else first_name
                right = (col_x.get(anchor_name, col_x[first_name])
                         - box_w.get(anchor_name, max_box) / 2.0
                         - 0.5 * body_h)
                left = right - note_w
            else:
                anchor_name = who[0] if who else first_name
                left = (col_x.get(anchor_name, col_x[first_name])
                        + box_w.get(anchor_name, max_box) / 2.0
                        + 0.5 * body_h)
            top = row_top
            bottom = row_top - note_h
            elements.extend(_box_elements(left, bottom, left + note_w, top, thick))
            for j, line in enumerate(lines):
                elements.append(text_el(line, left + pad_x,
                                        top - pad_y - (j + 1) * body_h))
            cursor = row_top - (note_h + 0.4 * body_h)
        else:
            row_top = cursor
            elements.append(text_el(ev.get("text", ""), 0.0, row_top - body_h))
            cursor = row_top - body_h
    # Bottom boxes, under the last row, and the lifelines that
    # run from the top boxes down to them.
    bottom_top = cursor - 0.4 * body_h
    bottom_bottom = bottom_top - box_h
    for name, label in participants:
        cx = col_x[name]
        left = cx - box_w[name] / 2.0
        right = cx + box_w[name] / 2.0
        elements.extend(_box_elements(left, bottom_bottom, right, bottom_top, thick))
        elements.append(text_el(label, left + pad_x, bottom_bottom + pad_y))
    for name, _label in participants:
        cx = col_x[name]
        elements.extend(_line_elements(cx, lifeline_top, cx, bottom_top,
                                       thick, dashed=True,
                                       dash=life_dash, gap=life_gap))
    below = -bottom_bottom + 0.15 * body_h
    return elements, below


def _flowchart_edge_style(connector: str) -> tuple:
    """(dashed, thick, end) for a flowchart connector: ``end`` is
    "arrow", "none", "circle" or "cross"."""
    conn = (connector or "").strip()
    if conn == "---":
        return False, False, "none"
    if conn == "==>":
        return False, True, "arrow"
    if conn.startswith("-."):
        return True, False, "arrow"
    if conn.endswith("--o"):
        return False, False, "circle"
    if conn.endswith("--x"):
        return False, False, "cross"
    return False, False, "arrow"


def _layout_flowchart(model: dict, base: dict) -> tuple:
    """Elements and depth below the baseline for a flowchart, in
    the diagram's own frame.

    Nodes sit in ranks (longest path from a source) along the
    diagram's direction, centred on the first node's rank, and
    edges run from one node's edge centre to the next's, with
    an arrowhead at the far end and the label above the middle.
    A rectangle is four thin lines, a round rectangle one
    stretched rounded square, a circle one circle glyph, a
    rhombus one stretched diamond, a subroutine a double
    rectangle. The first node's label is the first element, so
    the anchor rebuild takes it.
    """
    body_h = float(base["height"])
    font = base["font"]
    thick = _rule_glyph_height(body_h, font)
    pad_x = 0.4 * body_h
    pad_y = 0.2 * body_h
    h_gap = 2.0 * body_h
    # A state diagram spaces its cards half as far again
    # vertically as a flowchart does, so the states spread out
    # down the page instead of crowding in a row.
    is_state = bool(model.get("start_node"))
    v_gap = 3.0 * body_h if is_state else 2.0 * body_h
    arrow_size = 0.6 * body_h

    def width(text):
        return _measure_width(text, body_h, font, False, False)

    def width_at(text, height):
        return _measure_width(text, height, font, False, False)

    nodes = dict(model.get("nodes") or {})
    edges = list(model.get("edges") or [])
    direction = (model.get("direction") or "LR").upper()
    if not nodes:
        return [], 0.0
    # Node sizes, by shape. The start point of a state diagram
    # is a small dot: 20% of the circle it would otherwise be,
    # the way Mermaid draws it, with its word beside it.
    start_id = model.get("start_node")
    node_w = {}
    node_h = {}
    for ident, (label, shape) in nodes.items():
        lw = width(label)
        if shape == "(( ))":
            d = max(lw, body_h) + 2.0 * pad_x
            if ident == start_id:
                d = d * _START_SCALE
            node_w[ident] = d
            node_h[ident] = d
        elif shape == "{ }":
            node_w[ident] = lw + 2.0 * pad_x + 0.5 * body_h
            # A decision diamond is wide because its label is
            # wide; give it height to match, or it comes out
            # flattened: at least half as tall as it is wide.
            node_h[ident] = max(body_h + 2.0 * pad_y,
                                0.5 * node_w[ident])
        else:
            node_w[ident] = lw + 2.0 * pad_x
            node_h[ident] = body_h + 2.0 * pad_y
    # Ranks: longest path from a source, topological order.
    # The start point is the anchor at the top: the edge back
    # to it (Done --> [*]) does not pull it down the ranks.
    preds = {n: [] for n in nodes}
    succs = {n: [] for n in nodes}
    for a, b, _label, _conn in edges:
        if a in nodes and b in nodes and a != b:
            if b == start_id:
                continue
            succs[a].append(b)
            preds[b].append(a)
    rank = {n: 0 for n in nodes}
    in_deg = {n: len(preds[n]) for n in nodes}
    queue = [n for n in nodes if in_deg[n] == 0]
    seen = set()
    while queue:
        n = queue.pop(0)
        seen.add(n)
        for s in succs[n]:
            rank[s] = max(rank[s], rank[n] + 1)
            in_deg[s] -= 1
            if in_deg[s] == 0:
                queue.append(s)
    for n in nodes:
        if n not in seen:
            rank[n] = max([rank[p] + 1 for p in preds[n]] or [0])
    by_rank = {}
    for n in nodes:
        by_rank.setdefault(rank[n], []).append(n)
    max_rank = max(rank.values()) if rank else 0
    # Centres, in the diagram's frame. The first node (first
    # appearance) is the anchor: its label starts at x = 0 with
    # its baseline at z = 0, so its centre is half its label
    # wide and half a body height up. The start point of a state
    # diagram is the exception: it is a small dot, and the dot
    # sits immediately left of its word, so its centre is half
    # its own (small) width left of the word's start.
    first = next(iter(nodes))
    if first == start_id:
        first_cx = -node_w[first] / 2.0
    else:
        first_cx = width(nodes[first][0]) / 2.0
    first_cz = body_h / 2.0
    primary_lr = direction in ("LR", "RL")
    rank_sign = 1.0 if direction in ("LR", "BT") else -1.0
    centres = {}
    if primary_lr:
        # x by rank, z centred within each rank.
        xs = {0: first_cx}
        for r in range(1, max_rank + 1):
            prev_w = max(node_w[n] for n in by_rank.get(r - 1, [first]))
            this_w = max(node_w[n] for n in by_rank.get(r, [first]))
            xs[r] = xs[r - 1] + rank_sign * (prev_w / 2.0 + this_w / 2.0 + h_gap)
        for r, members in by_rank.items():
            pitch = max(node_h[n] for n in members) + v_gap
            for s, n in enumerate(members):
                centres[n] = (xs[r],
                              first_cz + ((len(members) - 1) / 2.0 - s) * pitch)
    else:
        # z by rank (down for TD/TB, up for BT), x centred.
        zs = {0: first_cz}
        for r in range(1, max_rank + 1):
            prev_h = max(node_h[n] for n in by_rank.get(r - 1, [first]))
            this_h = max(node_h[n] for n in by_rank.get(r, [first]))
            zs[r] = zs[r - 1] + rank_sign * (prev_h / 2.0 + this_h / 2.0 + v_gap)
        for r, members in by_rank.items():
            pitch = max(node_w[n] for n in members) + h_gap
            for s, n in enumerate(members):
                centres[n] = (first_cx + (s - (len(members) - 1) / 2.0) * pitch,
                              zs[r])

    elements = []

    def text_el(text, x, z, bold=False, height=None):
        # A label that rides an arrow is half the size of the
        # other texts, so it reads as a caption and does not
        # crowd the nodes it sits between.
        return {"kind": "text", "text": text, "x": float(x),
                "z": float(z),
                "height": float(height if height is not None else body_h),
                "bold": bool(bold), "font": font}

    def node_elements(ident):
        label, shape = nodes[ident]
        cx, cz = centres[ident]
        w, h = node_w[ident], node_h[ident]
        lw = width(label)
        left, right = cx - w / 2.0, cx + w / 2.0
        top, bottom = cz + h / 2.0, cz - h / 2.0
        out = []
        if shape == "(( ))":
            out.append({"kind": "shape", "glyph": "\u25cb",
                        "x": left, "z": bottom, "height": h, "x_scale": 1.0})
        elif shape == "{ }":
            out.append({"kind": "shape", "glyph": "\u25c7",
                        "x": left, "z": bottom, "height": h,
                        "x_scale": w / h if h > 0 else 1.0})
        elif shape == "( )":
            out.append({"kind": "shape", "glyph": "\u25a2",
                        "x": left, "z": bottom, "height": h,
                        "x_scale": w / h if h > 0 else 1.0})
        elif shape == "[[ ]]":
            out.append({"kind": "shape", "glyph": "\u25a2",
                        "x": left, "z": bottom, "height": h,
                        "x_scale": w / h if h > 0 else 1.0})
            inset = 0.12 * body_h
            out.extend(_box_elements(left + inset, bottom + inset,
                                     right - inset, top - inset, thick,
                                     fill=False))
        else:
            out.extend(_box_elements(left, bottom, right, top, thick))
        out.append(text_el(label, cx - lw / 2.0, cz - body_h / 2.0))
        return out

    # The first node's label first: the anchor rebuild takes it.
    first_label = nodes[first][0]
    elements.append(text_el(first_label, 0.0, 0.0))
    for ident in nodes:
        if ident == first:
            # Its label is already the first element; only its
            # shape goes here, so the anchor row is not doubled.
            label, shape = nodes[ident]
            cx, cz = centres[ident]
            w, h = node_w[ident], node_h[ident]
            left, right = cx - w / 2.0, cx + w / 2.0
            top, bottom = cz + h / 2.0, cz - h / 2.0
            if shape == "(( ))":
                elements.append({"kind": "shape", "glyph": "\u25cb",
                                 "x": left, "z": bottom, "height": h,
                                 "x_scale": 1.0})
            elif shape == "{ }":
                elements.append({"kind": "shape", "glyph": "\u25c7",
                                 "x": left, "z": bottom, "height": h,
                                 "x_scale": w / h if h > 0 else 1.0})
            elif shape in ("( )", "[[ ]]"):
                elements.append({"kind": "shape", "glyph": "\u25a2",
                                 "x": left, "z": bottom, "height": h,
                                 "x_scale": w / h if h > 0 else 1.0})
                if shape == "[[ ]]":
                    inset = 0.12 * body_h
                    elements.extend(_box_elements(
                        left + inset, bottom + inset,
                        right - inset, top - inset, thick, fill=False))
            else:
                elements.extend(_box_elements(left, bottom, right, top, thick))
        else:
            elements.extend(node_elements(ident))
    # Edges, from one node's edge centre to the next's.
    for a, b, label, connector in edges:
        if a not in centres or b not in centres:
            continue
        ax, az = centres[a]
        bx, bz = centres[b]
        aw, ah = node_w[a], node_h[a]
        bw, bh = node_w[b], node_h[b]
        if primary_lr:
            if bx >= ax:
                sx, sz = ax + aw / 2.0, az
                ex, ez = bx - bw / 2.0, bz
            else:
                sx, sz = ax - aw / 2.0, az
                ex, ez = bx + bw / 2.0, bz
        else:
            if bz <= az:
                sx, sz = ax, az - ah / 2.0
                ex, ez = bx, bz + bh / 2.0
            else:
                sx, sz = ax, az + ah / 2.0
                ex, ez = bx, bz - bh / 2.0
        dashed, thick_line, end = _flowchart_edge_style(connector)
        line_thick = thick * 2.0 if thick_line else thick
        if end in ("arrow", "circle", "cross"):
            # The line stops at the end mark's near side.
            dx, dz = ex - sx, ez - sz
            length = math.hypot(dx, dz)
            if length > 1e-9:
                ux, uz = dx / length, dz / length
                back = arrow_size if end == "arrow" else 0.35 * body_h
                ex2, ez2 = ex - ux * back, ez - uz * back
            else:
                ex2, ez2 = ex, ez
        else:
            ex2, ez2 = ex, ez
        elements.extend(_line_elements(sx, sz, ex2, ez2, line_thick,
                                       dashed=dashed))
        if end == "arrow":
            angle = _angle_deg(ex - sx, ez - sz)
            elements.append({"kind": "arrow", "glyph": "\u25b6",
                             "x": float(ex), "z": float(ez),
                             "angle": angle, "size": arrow_size})
        elif end == "circle":
            _ch, cw = _glyph_metrics("\u25cb", 0.35 * body_h, font, 1.0)
            elements.append({"kind": "shape", "glyph": "\u25cb",
                             "x": float(ex - cw / 2.0),
                             "z": float(ez - 0.35 * body_h / 2.0),
                             "height": 0.35 * body_h, "x_scale": 1.0})
        elif end == "cross":
            elements.append({"kind": "cross", "x": float(ex),
                             "z": float(ez), "size": 0.35 * body_h})
        if label:
            mx, mz = (sx + ex) / 2.0, (sz + ez) / 2.0
            _lh = body_h * 0.5
            elements.append(text_el(label,
                                    mx - _measure_width(label, _lh, font, False, False) / 2.0,
                                    mz + 0.35 * body_h, height=_lh))
    # How far the diagram reaches below its baseline: the lowest
    # node bottom, plus breathing room.
    lowest = min(centres[n][1] - node_h[n] / 2.0 for n in nodes)
    below = -lowest + 0.15 * body_h if lowest < 0 else 0.0
    return elements, below


def _layout_class(model: dict, base: dict) -> tuple:
    """Elements and depth below the baseline for a class diagram,
    in the diagram's own frame.

    A class is a box: its name in bold at the top, its members
    on their own lines below, a divider between the two when it
    has members, and a fill behind the whole box. Classes sit
    in ranks (longest path from a source) top to bottom, so a
    superclass sits above its subclasses, with room between
    the ranks, and relationships run as elbows from one box's
    edge to the next's - out of one box, across, then into the
    next - so the long runs are vertical, with a filled triangle
    at the end the operator points to (inheritance points at
    the superclass, association at the other class) and the
    label above the middle. The first class's name is the first
    element, so the anchor rebuild takes it.
    """
    body_h = float(base["height"])
    font = base["font"]
    thick = _rule_glyph_height(body_h, font)
    pad_x = 0.4 * body_h
    pad_y = 0.2 * body_h
    h_gap = 2.0 * body_h
    v_gap = 4.0 * body_h
    arrow_size = 0.6 * body_h

    def width(text):
        return _measure_width(text, body_h, font, False, False)

    classes = dict(model.get("classes") or {})
    relations = list(model.get("relations") or [])
    if not classes:
        return [], 0.0
    # A class box is wide enough for its longest line and tall
    # enough for its name plus one line per member.
    box_w = {}
    box_h = {}
    for name, members in classes.items():
        longest = max([width(name)] +
                      [width(m) for m in members] + [0.0])
        box_w[name] = longest + 2.0 * pad_x
        box_h[name] = (1.0 + len(members)) * body_h + 2.0 * pad_y
    # Ranks: longest path from a source, top to bottom. The
    # left end of a relationship comes first (a superclass above
    # its subclass, a whole above its part), whatever the
    # operator's arrow direction is.
    preds = {n: [] for n in classes}
    succs = {n: [] for n in classes}
    for left, _op, right, _label in relations:
        if left in classes and right in classes and left != right:
            succs[left].append(right)
            preds[right].append(left)
    rank = {n: 0 for n in classes}
    in_deg = {n: len(preds[n]) for n in classes}
    queue = [n for n in classes if in_deg[n] == 0]
    seen = set()
    while queue:
        n = queue.pop(0)
        seen.add(n)
        for s in succs[n]:
            rank[s] = max(rank[s], rank[n] + 1)
            in_deg[s] -= 1
            if in_deg[s] == 0:
                queue.append(s)
    for n in classes:
        if n not in seen:
            rank[n] = max([rank[p] + 1 for p in preds[n]] or [0])
    max_rank = max(rank.values()) if rank else 0
    by_rank = {}
    for n in classes:
        by_rank.setdefault(rank[n], []).append(n)
    # Centres, top to bottom. The first class is the anchor: its
    # name starts at x = 0 with its baseline at z = 0, and the
    # name sits in the top compartment of its box, so the box
    # is centred on that: its left edge one padding left of the
    # name, its top one padding plus a body height above the
    # name's baseline. A box centred on the name alone would
    # push the name outside it whenever a member is wider.
    first = next(iter(classes))
    first_cx = box_w[first] / 2.0 - pad_x
    first_cz = pad_y + body_h - box_h[first] / 2.0
    zs = {0: first_cz}
    for r in range(1, max_rank + 1):
        prev_h = max(box_h[n] for n in by_rank.get(r - 1, [first]))
        this_h = max(box_h[n] for n in by_rank.get(r, [first]))
        zs[r] = zs[r - 1] - (prev_h / 2.0 + this_h / 2.0 + v_gap)
    centres = {}
    for r, members in by_rank.items():
        pitch = max(box_w[n] for n in members) + h_gap
        for s, n in enumerate(members):
            if r == 0:
                # The first rank starts at the anchor: the first
                # class sits at first_cx (its name is the anchor
                # at x = 0), and the rest of the rank runs right
                # from it. Centring the rank would push the first
                # class left and its name outside its box.
                centres[n] = (first_cx + s * pitch, zs[r])
            else:
                centres[n] = (first_cx + (s - (len(members) - 1) / 2.0) * pitch,
                              zs[r])

    elements = []

    def text_el(text, x, z, bold=False, height=None):
        # A label that rides an arrow is half the size of the
        # other texts, so it reads as a caption and does not
        # crowd the nodes it sits between.
        return {"kind": "text", "text": text, "x": float(x),
                "z": float(z),
                "height": float(height if height is not None else body_h),
                "bold": bool(bold), "font": font}

    def class_elements(name):
        members = classes[name]
        cx, cz = centres[name]
        w, h = box_w[name], box_h[name]
        left, right = cx - w / 2.0, cx + w / 2.0
        top, bottom = cz + h / 2.0, cz - h / 2.0
        out = []
        out.extend(_box_elements(left, bottom, right, top, thick))
        if members:
            # A divider under the name compartment.
            div_z = top - pad_y - body_h
            out.append({"kind": "line", "x0": float(left), "z0": float(div_z),
                        "x1": float(right), "z1": float(div_z),
                        "thick": float(thick), "dashed": False})
        # The name, bold, at the top; members below it, one per
        # line, left-aligned in the box.
        out.append(text_el(name, left + pad_x,
                           top - pad_y - body_h, bold=True))
        for i, member in enumerate(members):
            out.append(text_el(member, left + pad_x,
                               top - pad_y - body_h * (2.0 + i)))
        return out

    # The first class's name first: the anchor rebuild takes it.
    elements.append(text_el(first, 0.0, 0.0, bold=True))
    for name in classes:
        if name == first:
            # Its name is already the first element; only its
            # box and members go here, so the anchor row is not
            # doubled. The name text is skipped by matching it.
            members = classes[name]
            cx, cz = centres[name]
            w, h = box_w[name], box_h[name]
            left, right = cx - w / 2.0, cx + w / 2.0
            top, bottom = cz + h / 2.0, cz - h / 2.0
            elements.extend(_box_elements(left, bottom, right, top, thick))
            if members:
                div_z = top - pad_y - body_h
                elements.append({"kind": "line", "x0": float(left),
                                 "z0": float(div_z), "x1": float(right),
                                 "z1": float(div_z),
                                 "thick": float(thick), "dashed": False})
                for i, member in enumerate(members):
                    elements.append(text_el(member, left + pad_x,
                                            top - pad_y - body_h * (2.0 + i)))
        else:
            elements.extend(class_elements(name))
    # Relationships, from one box's edge to the next's. The
    # arrowhead sits at the end the operator points to: the
    # superclass for inheritance, the other class for an
    # association or a dependency. The line stops at the
    # arrowhead's near side, at whichever end that is.
    for left, op, right, label in relations:
        if left not in centres or right not in centres:
            continue
        ax, az = centres[left]
        bx, bz = centres[right]
        aw, ah = box_w[left], box_h[left]
        bw, bh = box_w[right], box_h[right]
        if bz <= az:
            sx, sz = ax, az - ah / 2.0
            ex, ez = bx, bz + bh / 2.0
        else:
            sx, sz = ax, az + ah / 2.0
            ex, ez = bx, bz - bh / 2.0
        if op in ("<|--", "<.."):
            # The arrow points at the left class: the near end.
            arrow_ends = ["start"]
            dashed = op == "<.."
        elif op in ("-->", "..>", "--|>", "..|>"):
            # The arrow points at the right class: the far end.
            arrow_ends = ["end"]
            dashed = op in ("..>", "--|>", "..|>")
        elif op == "<-->":
            # An arrow at both ends.
            arrow_ends = ["start", "end"]
            dashed = False
        else:
            # Composition, aggregation and plain links carry no
            # arrowhead (the diamond is a later refinement).
            arrow_ends = []
            dashed = op == ".."
        # The line runs as an elbow, not a diagonal: out of the
        # first box, across, then into the second box, so the
        # long runs are vertical. The vertical gap between the
        # ranks is larger to give the elbow room.
        mid_z = (sz + ez) / 2.0
        if abs(sx - ex) < 1e-9:
            route = [(sx, sz), (ex, ez)]
        else:
            route = [(sx, sz), (sx, mid_z), (ex, mid_z), (ex, ez)]
        if len(route) < 2:
            continue
        # The arrowheads point along the segment that reaches
        # them: the first segment for the start, the last for
        # the end.
        if "start" in arrow_ends:
            (ax0, az0), (ax1, az1) = route[0], route[1]
            elements.append({"kind": "arrow", "glyph": "\u25b6",
                             "x": float(sx), "z": float(sz),
                             "angle": _angle_deg(ax0 - ax1, az0 - az1),
                             "size": arrow_size})
        if "end" in arrow_ends:
            (ax0, az0), (ax1, az1) = route[-2], route[-1]
            elements.append({"kind": "arrow", "glyph": "\u25b6",
                             "x": float(ex), "z": float(ez),
                             "angle": _angle_deg(ax1 - ax0, az1 - az0),
                             "size": arrow_size})
        # Trim the route at the ends that carry an arrowhead, so
        # the line stops at the arrowhead's near side.
        if "start" in arrow_ends:
            (x0, z0), (x1, z1) = route[0], route[1]
            seg_len = math.hypot(x1 - x0, z1 - z0)
            if seg_len > 1e-9:
                route[0] = (x0 + (x1 - x0) / seg_len * arrow_size,
                            z0 + (z1 - z0) / seg_len * arrow_size)
        if "end" in arrow_ends:
            (x0, z0), (x1, z1) = route[-2], route[-1]
            seg_len = math.hypot(x1 - x0, z1 - z0)
            if seg_len > 1e-9:
                route[-1] = (x1 - (x1 - x0) / seg_len * arrow_size,
                             z1 - (z1 - z0) / seg_len * arrow_size)
        for (x0, z0), (x1, z1) in zip(route, route[1:]):
            if math.hypot(x1 - x0, z1 - z0) <= 1e-9:
                continue
            elements.extend(_line_elements(x0, z0, x1, z1, thick,
                                           dashed=dashed))
        if label:
            mx, mz = (sx + ex) / 2.0, (sz + ez) / 2.0
            _lh = body_h * 0.5
            elements.append(text_el(label,
                                    mx - _measure_width(label, _lh, font, False, False) / 2.0,
                                    mz + 0.35 * body_h, height=_lh))
    # How far the diagram reaches below its baseline: the lowest
    # box bottom, plus breathing room.
    lowest = min(centres[n][1] - box_h[n] / 2.0 for n in classes)
    below = -lowest + 0.15 * body_h if lowest < 0 else 0.0
    return elements, below


def _layout_kanban(model: dict, base: dict) -> tuple:
    """Elements and depth below the baseline for a Kanban board,
    in the diagram's own frame.

    Columns stand side by side, left to right. A column is its
    title in bold at the top and its cards stacked below it,
    each card a filled field with a border and its text inside.
    A done card wears a strike line, the way struck Markdown
    does. The first column's title is the first element, so the
    anchor rebuild takes it. The board is versioned in Markdown:
    editing the file moves the cards.
    """
    body_h = float(base["height"])
    font = base["font"]
    thick = _rule_glyph_height(body_h, font)
    pad_x = 0.4 * body_h
    pad_y = 0.25 * body_h
    col_gap = 1.5 * body_h
    title_gap = 0.5 * body_h
    card_gap = 0.3 * body_h
    card_h = body_h + 2.0 * pad_y

    def width(text):
        return _measure_width(text, body_h, font, False, False)

    columns = list(model.get("columns") or [])
    if not columns:
        return [], 0.0
    # A column is wide enough for its title and its widest card.
    col_w = []
    for title, cards in columns:
        widest = max([width(title)] +
                     [width(text) for text, _done in cards] + [0.0])
        col_w.append(widest + 2.0 * pad_x)
    # Column left edges, left to right. The first column's title
    # starts at x = 0 (the anchor), so its left edge sits one
    # padding to the left of it.
    col_x = [-pad_x]
    for j in range(1, len(columns)):
        col_x.append(col_x[j - 1] + col_w[j - 1] + col_gap)

    elements = []

    def text_el(text, x, z, bold=False, height=None):
        # A label that rides an arrow is half the size of the
        # other texts, so it reads as a caption and does not
        # crowd the nodes it sits between.
        return {"kind": "text", "text": text, "x": float(x),
                "z": float(z),
                "height": float(height if height is not None else body_h),
                "bold": bool(bold), "font": font}

    def struck(text):
        return "".join(ch + "\u0336" if ch != " " else ch for ch in text)

    first_title = columns[0][0]
    elements.append(text_el(first_title, 0.0, 0.0, bold=True))
    lowest = 0.0
    for j, (title, cards) in enumerate(columns):
        left = col_x[j]
        right = left + col_w[j]
        if j > 0:
            elements.append(text_el(title, left + pad_x, 0.0, bold=True))
        top = -title_gap
        for card_text, done in cards:
            bottom = top - card_h
            elements.extend(_box_elements(left, bottom, right, top, thick))
            shown = struck(card_text) if done else card_text
            elements.append(text_el(shown, left + pad_x,
                                    bottom + pad_y))
            lowest = min(lowest, bottom)
            top = bottom - card_gap
    below = -lowest + 0.15 * body_h if lowest < 0 else 0.0
    return elements, below


def _layout_diagram(item: dict, base: dict) -> None:
    """Compute a diagram item's elements and depth below its
    baseline, and store them on the item. Runs once per sync;
    a missing layout is computed on demand by
    ``_item_group_specs`` too, so a direct call still works."""
    if item.get("kind") != "diagram":
        return
    if item.get("diagram_elements") is not None:
        return
    model = item.get("diagram") or {}
    if model.get("type") == "sequence":
        elements, below = _layout_sequence(model, base)
    elif model.get("type") == "flowchart":
        elements, below = _layout_flowchart(model, base)
    elif model.get("type") == "class":
        elements, below = _layout_class(model, base)
    elif model.get("type") == "kanban":
        elements, below = _layout_kanban(model, base)
    else:
        elements, below = [], 0.0
    item["diagram_elements"] = elements
    item["diagram_below"] = float(below)
    # How far the diagram reaches above its baseline: its top
    # element's top. The stacking uses it to leave room before
    # the diagram, so a diagram that rises above its first
    # line (a flowchart's circle) does not cross the item above.
    item["diagram_above"] = max(
        (_element_top(el) for el in elements), default=0.0)


def _layout_diagrams(items: list[dict], base: dict) -> None:
    """Lay out every diagram item in the document, before the
    rules are sized: a diagram's width counts toward the longest
    line, so the bars are sized from the whole document."""
    for item in items:
        _layout_diagram(item, base)


def _rounded_rect_points(x: float, z: float, w: float, h: float,
                         radius: float, seg: int = 3) -> list:
    """Points of a rounded-rectangle outline, closed: four
    straight runs joined by quarter-circle arcs."""
    r = max(0.0, min(float(radius), w / 2.0, h / 2.0))
    if r <= 1e-9:
        return [(x, z), (x + w, z), (x + w, z + h), (x, z + h)]
    pts = [(x + r, z), (x + w - r, z)]
    corners = [((x + w - r, z + r), -90.0),
               ((x + w - r, z + h - r), 0.0),
               ((x + r, z + h - r), 90.0),
               ((x + r, z + r), 180.0)]
    for (ccx, ccz), start in corners:
        for i in range(1, seg + 1):
            a = math.radians(start + 90.0 * i / seg)
            pts.append((ccx + r * math.cos(a), ccz + r * math.sin(a)))
        if start == -90.0:
            pts.append((x + w, z + h - r))
        elif start == 0.0:
            pts.append((x + w - r, z + h))
        elif start == 90.0:
            pts.append((x, z + h - r))
        else:
            pts.append((x + r, z))
    return pts


def _segment_face(x0: float, z0: float, x1: float, z1: float,
                  thick: float) -> list | None:
    """A segment as a thin filled rectangle, ``thick`` tall:
    the segment's ends offset sideways by half the thickness.
    Returns None for a degenerate segment."""
    length = math.hypot(x1 - x0, z1 - z0)
    if length <= 1e-9 or thick <= 1e-9:
        return None
    ux, uz = (x1 - x0) / length, (z1 - z0) / length
    px, pz = -uz * thick / 2.0, ux * thick / 2.0
    return [(x0 + px, z0 + pz), (x1 + px, z1 + pz),
            (x1 - px, z1 - pz), (x0 - px, z0 - pz)]


def _diagram_native_geometry(el: dict, base: dict) -> tuple:
    """A diagram element as native geometry, in the diagram's
    own coordinates (x along the text, z up from the baseline).

    Returns ``(edges, faces)``: edges are ``((x0, z0), (x1, z1))``
    pairs and faces are closed loops of ``(x, z)`` points. A line
    is a thin filled rectangle, as tall as the bar under a # /
    ## title (half the rule's height): a pure edge is too thin
    to read, and a face is a visible strip with exact endpoints,
    so its length cannot drift. A thick line (``==>``) is the
    same rectangle at its own thickness. A circle, a rhombus and
    a round rectangle are filled faces - the hollow outline
    completed, the way Mermaid's node symbols are filled - and
    the mesh's boundary edges are the outline. An arrowhead is
    a filled triangle (or its outline when open, so -> and ->>
    stay distinct), and a cross is two thin rectangles. Text
    elements have no native geometry: their labels stay 3D Text.
    """
    kind = el.get("kind")
    gh = _rule_glyph_height(base["height"], base["font"])
    line_h = gh * 0.5
    if kind == "line":
        x0, z0 = float(el["x0"]), float(el["z0"])
        x1, z1 = float(el["x1"]), float(el["z1"])
        thick = float(el["thick"])
        if thick > 1.5 * gh:
            loop = _segment_face(x0, z0, x1, z1, thick)
        else:
            loop = _segment_face(x0, z0, x1, z1, line_h)
        return ([], [loop] if loop is not None else [])
    if kind == "fill":
        x, z = float(el["x"]), float(el["z"])
        w, h = float(el["w"]), float(el["h"])
        if w <= 1e-9 or h <= 1e-9:
            return ([], [])
        # A solid rectangle, clockwise in (x, z) so its normal
        # points out of the text plane, like the line faces.
        loop = [(x, z + h), (x + w, z + h), (x + w, z), (x, z)]
        return ([], [loop])
    if kind == "shape":
        x, z = float(el["x"]), float(el["z"])
        h = float(el["height"])
        w = h * float(el.get("x_scale", 1.0))
        if w <= 1e-9 or h <= 1e-9:
            return ([], [])
        cx, cz = x + w / 2.0, z + h / 2.0
        glyph = el.get("glyph", "")
        if glyph == "\u25cb":
            # A circle inscribed in its box, filled. The points
            # run clockwise in (x, z) so the face's normal
            # points out of the text plane, like the line faces.
            r = min(w, h) / 2.0
            n = 24
            pts = [(cx + r * math.cos(2.0 * math.pi * i / n),
                    cz + r * math.sin(2.0 * math.pi * i / n))
                   for i in range(n)]
            return ([], [list(reversed(pts))])
        if glyph == "\u25c7":
            # A rhombus, filled: top, right, bottom, left.
            pts = [(cx, z + h), (x + w, cz), (cx, z), (x, cz)]
            return ([], [pts])
        # A round rectangle (and a subroutine's outer box), filled.
        # The outline points run counter-clockwise, so reverse
        # them for a normal out of the text plane.
        pts = _rounded_rect_points(x, z, w, h, min(w, h) * 0.2)
        return ([], [list(reversed(pts))])
    if kind == "arrow":
        size = float(el["size"])
        if size <= 1e-9:
            return ([], [])
        angle = math.radians(float(el["angle"]))
        # The arrow points along its angle: _angle_deg maps a
        # direction (dx, dz) to atan2(-dz, dx), so the direction
        # back from an angle is (cos, -sin).
        dx, dz = math.cos(angle), -math.sin(angle)
        px, pz = math.sin(angle), math.cos(angle)
        tip = (float(el["x"]), float(el["z"]))
        length = 0.9 * size
        bx, bz = tip[0] - dx * length, tip[1] - dz * length
        hw = size / 2.0
        c1 = (bx + px * hw, bz + pz * hw)
        c2 = (bx - px * hw, bz - pz * hw)
        # Every arrowhead is one filled triangle face, clockwise
        # in (x, z) so its normal points out of the text plane.
        # An open head (->>) used to be three outline edges; it
        # is filled now, like the boxes, so -> and ->> share the
        # same solid head and only the line's dash sets them apart.
        return ([], [[tip, c2, c1]])
    if kind == "cross":
        size = float(el["size"])
        if size <= 1e-9:
            return ([], [])
        s = 0.45 * size
        x, z = float(el["x"]), float(el["z"])
        faces = []
        for (ax0, az0, ax1, az1) in ((x - s, z - s, x + s, z + s),
                                     (x - s, z + s, x + s, z - s)):
            loop = _segment_face(ax0, az0, ax1, az1, line_h)
            if loop is not None:
                faces.append(loop)
        return ([], faces)
    return ([], [])


def _diagram_element_specs(elements: list, base: dict,
                           line_number: int) -> list:
    """A diagram's elements as group specs.

    Text stays 3D Text: a label is a text group, as before, in
    the anchor's colour. A line, a shape, an arrowhead or a
    cross is NATIVE geometry instead: its spec's first element
    is a ``{"native": ...}`` dict carrying its edges and faces
    in the diagram's own coordinates, and ``_make_native_group``
    builds a Group whose mesh holds them, at world positions
    from the anchor's frame. A line is a thin filled rectangle,
    a shape a filled face, and an arrowhead a real triangle. The
    native geometry is painted the diagram's face colour (the
    user's Faces choice, or the default light grey), not the
    anchor's colour: it is the diagram's drawing, not its text.
    The spec's local_x and z_off are 0 for native geometry: the
    coordinates are already in the item's own frame, and the
    item's height is applied when the group is built.
    """
    paint = base.get("material")
    grey = base.get("face_material") or dict(QUOTE_FIELD_MATERIAL)
    specs = []
    for idx, el in enumerate(elements):
        name = f"{PREFIX} L{line_number:02d} D{idx + 1:02d}: "
        kind = el.get("kind")
        if kind == "text":
            specs.append(({
                "text": el["text"],
                "font": el.get("font") or base["font"],
                "bold": bool(el.get("bold")),
                "italic": False,
                "height": float(el["height"]),
                "thickness": base["thickness"],
            }, float(el["x"]), name + el["text"][:24], float(el["z"]),
                1.0, 0.0, paint))
        elif kind in ("line", "shape", "arrow", "cross", "fill"):
            edges, faces = _diagram_native_geometry(el, base)
            if not edges and not faces:
                continue
            label = {"line": "bar", "shape": "shape",
                     "arrow": "arrow", "cross": "cross",
                     "fill": "fill"}[kind]
            params = {"native": True, "edges": edges, "faces": faces}
            # Every diagram face sits at the base of the text's
            # extrusion - just behind the letters' back face, so
            # the labels read on top of it instead of being
            # covered by it. Positive y is BEHIND the text (the
            # quote's field sits at a positive offset too); a
            # negative offset would put the face in front of the
            # letters and hide them. How far behind is the
            # user's Faces distance (0 joins the face to the
            # text's back face); a field sits a little deeper
            # still, so the border lines read on top of it.
            gap = float(base.get("face_distance", 0.005) or 0.0)
            if kind == "fill":
                params["y"] = float(base["thickness"]) + gap + 0.005
            else:
                params["y"] = float(base["thickness"]) + gap
            specs.append((params,
                          0.0, name + label, 0.0, 1.0, 0.0, grey))
    return specs


def _item_zs(items: list[dict], base: dict, anchor_z: float,
             first_height: float, first_below: float = 0.0) -> list[float]:
    """Base Z of every item after the first, stacked below the anchor.

    The gap under the anchor is set by the FIRST item's height, so
    a tall heading gets breathing room instead of crowding the
    line below it. A diagram item reaches below its base, so the
    gap under it (and under the anchor, when the diagram IS the
    first item) is the larger of the usual gap and the diagram's
    depth below its baseline (``first_below`` / ``diagram_below``).
    A diagram also reaches ABOVE its base - a flowchart's circle
    sits above its first node - so the gap before a diagram
    leaves room for that reach, and a full line gap of clear
    space is left between two diagrams, so they read as
    separate blocks instead of crossing.
    """
    gap_factor = float(DEFAULT_SETTINGS["line_gap_factor"])
    zs = []
    cursor_z = float(anchor_z) - max(float(first_height) * gap_factor,
                                     float(first_below))
    prev_below = float(first_below)
    for item in items:
        if item.get("gap_before"):
            cursor_z -= 0.15
        height = _item_height(item, base["height"])
        above = _diagram_above(item)
        if above > height:
            # The diagram's top rises above its own height:
            # lower it by the excess so its top sits where a
            # plain line's top would sit, below the item above.
            cursor_z -= (above - height)
            if prev_below > 0.0:
                # The item above is a diagram too: leave a full
                # line gap of clear space between the two.
                cursor_z -= height * gap_factor
        cursor_z -= height
        zs.append(cursor_z)
        cursor_z -= max(height * gap_factor, _diagram_below(item))
        prev_below = _diagram_below(item)
    return zs


def _table_for(items: list[dict], index: int) -> list[dict]:
    """The consecutive table rows an item belongs to, for column
    widths: a column is as wide as its widest cell in the table."""
    start = index
    while start > 0 and items[start - 1]["kind"] == "table_row":
        start -= 1
    end = index
    while end + 1 < len(items) and items[end + 1]["kind"] == "table_row":
        end += 1
    return items[start:end + 1]


def _table_offsets(item: dict, base: dict, height: float,
                   table_rows: list[dict]) -> list[float]:
    """X offset of each cell in a table row, from the row's left edge.

    Column widths are measured from the actual font, widest cell
    in the table wins, with a clear gap between columns.
    """
    cells = item.get("cells") or []
    aligns = item.get("aligns") or []
    gap = max(0.3, float(height) * 0.75)
    col_widths = []
    for ci in range(len(cells)):
        widest = 0.0
        for row in table_rows:
            row_cells = row.get("cells") or []
            if ci >= len(row_cells):
                continue
            cell = row_cells[ci]
            font = CODE_FONT if cell.get("code") else base["font"]
            widest = max(widest, _measure_width(
                cell["text"], height, font,
                bool(cell.get("bold")), bool(cell.get("italic"))))
        col_widths.append(widest)
    offsets = []
    cursor = 0.0
    for ci, cell in enumerate(cells):
        align = aligns[ci] if ci < len(aligns) else "left"
        font = CODE_FONT if cell.get("code") else base["font"]
        cell_w = _measure_width(cell["text"], height, font,
                                bool(cell.get("bold")),
                                bool(cell.get("italic")))
        col_w = col_widths[ci] if ci < len(col_widths) else cell_w
        if align == "center":
            offsets.append(cursor + max(0.0, (col_w - cell_w) / 2.0))
        elif align == "right":
            offsets.append(cursor + max(0.0, col_w - cell_w))
        else:
            offsets.append(cursor)
        cursor += col_w + gap
    return offsets


def _table_width(item: dict, base: dict, height: float,
                 table_rows: list[dict]) -> float:
    """The table's full width: the farthest cell end in the whole
    table, not just this row's cells. A bar under a row spans the
    table, so it reaches past the farthest word in the table,
    whichever row that word sits in. Each row is measured with
    its own offsets, since alignment shifts cells within their
    column - the header's centred "City" must not lend its
    offset to "Cuiaba" below it."""
    width = 0.0
    for row in table_rows:
        offsets = _table_offsets(row, base, height, table_rows)
        for ci, cell in enumerate(row.get("cells") or []):
            font = CODE_FONT if cell.get("code") else base["font"]
            cell_w = _measure_width(
                cell["text"], height, font,
                bool(cell.get("bold") or row.get("bold")),
                bool(cell.get("italic")))
            width = max(width, offsets[ci] + cell_w)
    return width


def _matrix_translation(matrix):
    """(x, y, z) translation of a QMatrix4x4, or (0, 0, 0)."""
    if matrix is None:
        return (0.0, 0.0, 0.0)
    try:
        col = matrix.column(3)
        return (float(col.x()), float(col.y()), float(col.z()))
    except Exception:
        pass
    try:
        data = matrix.data()
        return (float(data[12]), float(data[13]), float(data[14]))
    except Exception:
        return (0.0, 0.0, 0.0)


def _group_frame(group):
    """The container's own world frame, or None.

    ``core.group.group_frame`` is that frame (``xform * axes``);
    fall back to the container's ``xform`` alone. A text
    container is an instance, so Move/Rotate/Scale compose into
    ``xform`` and the letters' matrices are in the container's
    coordinates.
    """
    try:
        from core.group import group_frame as _group_frame_fn
        return _group_frame_fn(group)
    except Exception:
        pass
    return getattr(group, "xform", None)


def _world_frame(group, letter_frame):
    """A letter frame in the container's coordinates -> world.

    ``core.text3d.text_frame`` reads the first LETTER's matrix,
    which is in the container's coordinates. The text as drawn
    sits at the container's frame composed with that letter
    frame, so that is the frame the siblings must sit in - using
    the letter frame alone would drop a moved (sunk) reference
    text's offset and drag every other line back to the world
    origin plane.
    """
    if letter_frame is None:
        return None
    container = _group_frame(group)
    if container is None or QMatrix4x4 is None:
        return letter_frame
    try:
        return QMatrix4x4(container) * QMatrix4x4(letter_frame)
    except Exception:
        return letter_frame


def _place_group(group, frame, anchor_pos, local_x: float,
                 local_z: float, x_scale: float = 1.0,
                 local_y: float = 0.0, rot_y: float = 0.0,
                 z_scale: float = 1.0) -> None:
    """Position a 3D Text group by translating its letter children.

    ``local_x`` runs along the text and ``local_z`` up from the
    anchor's base, in the ANCHOR's WORLD frame: when the anchor
    sits on a slope or a wall, or was itself moved, its siblings
    stack along its own direction and at its own depth instead of
    the world axes. With no frame, the placement is a plain world
    translation from the anchor's position. ``local_y`` runs
    along the text's depth: positive is BEHIND the text (past
    its back face), where a quote's coloured field sits.

    Only the letter children get the matrix. That is what
    ``core.text3d.rebuild_text_group`` uses as the position
    reference (``text_frame`` reads the matrix of the first
    letter), so also setting the container matrix would risk
    applying the translation twice.

    ``x_scale`` stretches a letter along the text, after it is
    placed: a bar is one dash stretched this way, so it reads as
    one solid bar. The scale is the last factor in the matrix,
    so it stretches the letter without moving where it starts.

    ``z_scale`` thins a letter in the text's up direction, by the
    same matrix: a bar's dash is created at body height (a normal
    size the tool renders accurately) and thinned to the rule's
    thin height this way, instead of being created at that thin
    height directly, which the tool does not render at its
    requested size. ``z_scale`` is 1 for every group that is not
    a bar.

    ``rot_y`` turns a letter in the text's own plane, about its
    depth axis, in degrees: a diagram line is one dash turned
    this way, so a vertical or diagonal line is the same
    stretched dash as a horizontal bar, only turned. The turn
    sits between the translation and the stretch, so the dash
    is stretched along its own length first, then turned, then
    placed - the bar starts where it should and only grows
    along its own direction. A positive angle turns +X toward
    -Z (down); use ``_angle_deg`` to get the angle for a
    direction.
    """
    if QMatrix4x4 is None:
        return
    if frame is not None:
        matrix = QMatrix4x4(frame)
        matrix.translate(float(local_x), float(local_y), float(local_z))
    else:
        matrix = QMatrix4x4()
        matrix.translate(float(anchor_pos[0] + local_x),
                         float(anchor_pos[1] + local_y),
                         float(anchor_pos[2] + local_z))
    if rot_y:
        try:
            matrix.rotate(float(rot_y), 0.0, 1.0, 0.0)
        except Exception:
            pass
    if x_scale != 1.0 or z_scale != 1.0:
        matrix.scale(float(x_scale), 1.0, float(z_scale))
    for kid in list(getattr(group, "children", None) or []):
        try:
            kid.xform = QMatrix4x4(matrix)
        except Exception:
            pass


def _make_group(params: dict, name: str, frame, anchor_pos,
                local_x: float, local_z: float, x_scale: float = 1.0,
                local_y: float = 0.0, material: dict | None = None,
                rot_y: float = 0.0, z_scale: float = 1.0):
    """One 3D Text group from parameters, placed at
    (``local_x``, ``local_y``, ``local_z``) from the anchor's
    frame, with its letters stretched by ``x_scale`` along the
    text (a bar) and turned by ``rot_y`` in the text's plane
    (a diagram line), and thinned by ``z_scale`` in the text's
    up direction (a bar's dash is created at body height and
    thinned to the rule's thin height this way). ``material``
    paints the container itself (``Group.material``), so a
    quote's field shows its colour; it is set only when the
    group accepts it, so an older IngeTrazo without that slot
    still gets the field, unpainted."""
    helpers = _text3d()
    make_text_group = helpers["make_text_group"]
    text_params = helpers["text_params"]
    if make_text_group is None:
        raise RuntimeError(
            "core.text3d is not available in this IngeTrazo version. "
            "Target: 0.6.4.2."
        )
    if text_params is not None:
        built = text_params(params["text"], params["font"],
                            params["bold"], params["italic"],
                            params["height"], params["thickness"])
    else:
        built = dict(params)
    group = make_text_group(built)
    if group is None:
        return None
    group.name = name
    if material is not None:
        try:
            group.material = dict(material)
        except Exception:
            pass
    _place_group(group, frame, anchor_pos, float(local_x), float(local_z),
                 float(x_scale), float(local_y), float(rot_y),
                 float(z_scale))
    return group


def _make_native_group(native_params: dict, name: str, frame,
                       local_z: float, material: dict | None = None):
    """One group of native geometry from a diagram element.

    ``native_params`` carries ``edges`` and ``faces`` in the
    diagram's own coordinates (x along the text, z up from the
    item's baseline), and an optional ``y`` offset out of the
    text plane: a fill sits just behind the text's back face,
    so its label reads on top of it. They are turned into world
    positions through the anchor's frame, at the item's height
    (``local_z``), and put in the group's own mesh as a classic
    group (``xform`` left unset, so the mesh is in world
    coordinates). A degenerate edge - endpoints closer than the
    mesh's weld tolerance - is skipped instead of failing the
    whole group. ``material`` paints the container itself, as
    for a text group."""
    helpers = _native()
    Mesh = helpers["Mesh"]
    Group = helpers["Group"]
    if Mesh is None or Group is None:
        raise RuntimeError(
            "core.mesh / core.group are not available in this "
            "IngeTrazo version. Target: 0.6.4.2."
        )
    y_off = float(native_params.get("y", 0.0) or 0.0)
    mesh = Mesh()
    for (x0, z0), (x1, z1) in native_params.get("edges") or []:
        try:
            mesh.add_edge(
                _map_point(frame, float(x0), y_off, float(local_z) + float(z0)),
                _map_point(frame, float(x1), y_off, float(local_z) + float(z1)))
        except Exception:
            pass
    for loop in native_params.get("faces") or []:
        try:
            mesh.add_face([_map_point(frame, float(x), y_off,
                                      float(local_z) + float(z))
                           for (x, z) in loop])
        except Exception:
            pass
    group = Group(mesh, name=name)
    if material is not None:
        try:
            group.material = dict(material)
        except Exception:
            pass
    return group


def _trailing_limit_width(segments: list, si: int, glyph_height: float,
                          font: str, bold: bool, italic: bool) -> float:
    """The width of the limit cluster between a raised or
    lowered run and the character it belongs to: the trailing
    raised or lowered characters of the run before it, and any
    raised or lowered run before that, back to the base
    character. For an integral from minus infinity to infinity
    the upper infinity follows the lower one, so the cluster is
    the lower infinity plus the subscript minus, and the upper
    infinity is pulled back by the whole cluster to reach the
    integral sign."""
    total = 0.0
    j = si - 1
    while j >= 0:
        seg = segments[j]
        scale = float(seg.get("scale", 1.0) or 1.0)
        if scale != 1.0:
            # A raised or lowered run: its whole rendered width
            # is part of the limit cluster.
            seg_h = glyph_height * scale
            total += _measure_width(seg.get("text", ""), seg_h,
                                    font, bold, italic)
            j -= 1
            continue
        # A normal run: only its trailing raised or lowered
        # characters are part of the cluster.
        text = seg.get("text", "")
        trail = _trailing_script_width(text, glyph_height, font,
                                       bold, italic)
        if trail <= 0.0:
            break
        total += trail
        # If the whole run is raised or lowered characters,
        # keep walking back; otherwise the base character is
        # in this run, so stop.
        if text and all(ch in _SCRIPT_CHARS for ch in text):
            j -= 1
            continue
        break
    return total


def _item_group_specs(item: dict, base: dict, line_number: int,
                      table_rows: list[dict] | None = None) -> list:
    """``(params, local_x, name, z_off, x_scale, local_y,
    material)`` for each group an item needs, with an optional
    eighth element ``rot_y`` (degrees, 0 when absent) and an
    optional ninth element ``z_scale`` (1 when absent): a rule's
    bar carries the thinning that takes its dash from body
    height to the rule's thin height there; every other text
    group leaves them out and stays unturned and unthinned.
    A diagram's line, shape, arrowhead or cross is NATIVE
    geometry instead: its ``params`` is a ``{"native": ...}``
    dict carrying its edges and faces, with local_x and z_off
    0 (the coordinates are already in the item's own frame).
    Readers take ``spec[:7]`` and read ``spec[7]`` and
    ``spec[8]`` only when they are there, so the older 7-tuples
    keep working unchanged.

    A table row is one group per cell, side by side. A normal line
    is one group per formatted run, so **bold** is bold only where
    it is marked and *italic* only where it is marked, with plain
    text staying plain. A heading makes all its runs bold. A rule's
    bar is drawn thin and centred in its row (``z_off``), since the
    row is far taller than the bar. A ``#`` / ``##`` title also
    carries a short bar under it (``bar_scale``, set by the
    sync), sitting in the gap below the title, unless a rule
    follows it; that bar is half the height of the other bars.
    A ``>`` quote carries a coloured field behind its text: one
    full block stretched to cover the line, sitting just behind
    the letters (``local_y`` past the back face) and painted by
    its own material (``material``).

    A bar is ONE dash stretched along the text (``x_scale``), not
    a row of dashes: one letter, one solid bar. The stretch is
    the last factor in the letter's matrix, so the bar starts
    where it should and only grows longer.
    """
    height = _item_height(item, base["height"])
    glyph_height = _item_glyph_height(item, base)
    z_off = (height - glyph_height) / 2.0 if item["kind"] == "rule" else 0.0
    # The anchor's own paint: every line the plugin creates
    # wears it, so the block reads as the same text. The quote's
    # field keeps its own grey instead (see below).
    paint = base.get("material")
    if item["kind"] == "diagram":
        # A Mermaid diagram: the layout (computed at sync time,
        # or on demand here) is its groups. The first element is
        # a text element - the first participant's name, or the
        # first node's label - so the anchor rebuild takes it.
        _layout_diagram(item, base)
        return _diagram_element_specs(
            item.get("diagram_elements") or [], base, line_number)
    if item["kind"] == "table_row":
        offsets = _table_offsets(item, base, height, table_rows or [item])
        specs = []
        for ci, cell in enumerate(item.get("cells") or []):
            params = {
                "text": cell["text"],
                "font": CODE_FONT if cell.get("code") else base["font"],
                "bold": bool(cell.get("bold") or item.get("bold")),
                "italic": bool(cell.get("italic")),
                "height": height,
                "thickness": base["thickness"],
            }
            specs.append((params, offsets[ci],
                          f"{PREFIX} L{line_number:02d} C{ci + 1:02d}: "
                          f"{cell['text'][:24]}", 0.0, 1.0, 0.0, paint))
        # A bar under the row, the way a rendered Markdown table
        # shows its row lines: from the start of the first column
        # to a bit beyond the farthest cell in the table, sitting
        # in the gap below the row. One dash, stretched. The dash
        # is created at body height and thinned by the matrix (see
        # _bar_scales): creating it at the bar's thin height
        # directly does not render at its requested size.
        bar_height = _rule_glyph_height(base["height"], base["font"])
        bar_target = ((_table_width(item, base, height, table_rows or [item])
                       + 0.5 * height) * BAR_LENGTH_FRACTION)
        bar_scale = _bar_scale(bar_target, base["height"], base["font"])
        bar_z = bar_height / base["height"] if base["height"] > 0 else 1.0
        gap = height * float(DEFAULT_SETTINGS["line_gap_factor"])
        specs.append(({
            "text": "\u2014",
            "font": base["font"],
            "bold": False,
            "italic": False,
            "height": base["height"],
            "thickness": base["thickness"],
        }, 0.0, f"{PREFIX} L{line_number:02d} B: bar",
            -(gap / 2.0) - bar_height / 2.0, bar_scale * bar_z, 0.0, paint,
            0.0, bar_z))
        return specs
    specs = []
    local_x = float(item.get("indent", 0)) * height * 0.6
    for si, seg in enumerate(item.get("segments") or []):
        # A raised or lowered run (a math limit with no Unicode
        # raised form, infinity for instance) is smaller and
        # shifted up or down, so it reads as a limit. It is
        # created at body height and shrunk by the matrix (the
        # same way a rule's bar is thinned): creating a glyph
        # at a small height directly does not render at its
        # requested size - a lone infinity comes out giant.
        # Its height is the scale, its baseline the shift, both
        # fractions of the line's height; the width it takes is
        # measured at the shrunk height, so the next run starts
        # where the shrunk glyph ends.
        size_scale = float(seg.get("scale", 1.0) or 1.0)
        seg_height = glyph_height * size_scale
        seg_zoff = z_off + float(seg.get("vshift", 0.0) or 0.0) * glyph_height
        params = {
            "text": seg["text"],
            "font": CODE_FONT if seg.get("code") else base["font"],
            "bold": bool(seg.get("bold") or item["level"] > 0),
            "italic": bool(seg.get("italic")),
            "height": glyph_height,
            "thickness": base["thickness"],
        }
        name = (f"{PREFIX} L{line_number:02d}: {seg['text'][:24]}"
                if len(item.get("segments") or []) == 1
                else f"{PREFIX} L{line_number:02d} S{si + 1:02d}: "
                     f"{seg['text'][:24]}")
        if item["kind"] == "rule":
            # The rule's bar is one dash, stretched. The dash is
            # created at body height and thinned by the matrix (see
            # _bar_scales): creating it at the bar's thin height
            # directly does not render at its requested size.
            # The anchor rebuild (first item) only takes the
            # params, so it gets the thin height back there - see
            # _first_item_params.
            bar_h = _rule_glyph_height(base["height"], base["font"])
            bar_z = bar_h / base["height"] if base["height"] > 0 else 1.0
            params["height"] = base["height"]
            seg_scale = float(item.get("bar_scale", 1.0)) * bar_z
            specs.append((params, local_x, name, z_off, seg_scale, 0.0,
                          paint, 0.0, bar_z))
        else:
            run_x = local_x
            if size_scale != 1.0 and si > 0:
                # A limit touches the character it belongs
                # to: no gap between them. When it follows a
                # lower limit (the infinity above the zero of an
                # integral), pull it back by the whole limit
                # cluster - the lower limit and any raised or
                # lowered run before it - so it sits directly
                # against the integral sign, above the lower
                # limit. The next run still starts where this
                # one would have ended, so the line keeps its
                # spacing.
                segs = item.get("segments") or []
                trail = _trailing_limit_width(
                    segs, si, glyph_height, params["font"],
                    params["bold"], params["italic"])
                run_w = _measure_width(seg["text"], seg_height,
                                       params["font"], params["bold"],
                                       params["italic"])
                pull = trail - _LIMIT_GAP * run_w
                if pull > 0.0:
                    run_x = local_x - pull
            if size_scale != 1.0:
                # A raised or lowered run: created at body height
                # and shrunk by the matrix in both directions, so
                # it keeps its shape at the smaller size.
                specs.append((params, run_x, name, seg_zoff,
                              size_scale, 0.0, paint, 0.0, size_scale))
            else:
                specs.append((params, run_x, name, seg_zoff, 1.0, 0.0, paint))
        local_x += _measure_width(seg["text"], seg_height, params["font"],
                                  params["bold"], params["italic"])
    if item.get("bar_scale") and item["kind"] == "line":
        # The short bar under a # / ## title, in the gap below it.
        # Half the height of the other bars: the same dash drawn
        # at half the rule height, so it is stretched twice as far
        # to keep the same length. The dash is created at body
        # height and thinned by the matrix (see _bar_scales).
        bar_height = _rule_glyph_height(base["height"], base["font"]) * 0.5
        bar_z = bar_height / base["height"] if base["height"] > 0 else 1.0
        gap = height * float(DEFAULT_SETTINGS["line_gap_factor"])
        specs.append(({
            "text": "\u2014",
            "font": base["font"],
            "bold": False,
            "italic": False,
            "height": base["height"],
            "thickness": base["thickness"],
        }, 0.0, f"{PREFIX} L{line_number:02d} B: bar",
            -(gap / 2.0) - bar_height / 2.0,
            float(item["bar_scale"]) * 2.0 * bar_z, 0.0, paint, 0.0, bar_z))
    if item.get("quote"):
        # The coloured field behind a quote: one full block,
        # stretched to cover the text (from the row's start to a
        # little past its end), sitting just behind the letters -
        # past the back face, so it shows through the gaps between
        # them instead of fighting their faces. It wears the
        # diagram's face colour (the user's Faces choice, or the
        # default light grey): the quote's field and the
        # diagram's faces are the same kind of field.
        _block_h, block_width = _field_block_metrics(
            glyph_height, base["font"])
        target = local_x + 0.15 * height
        field_scale = target / block_width if block_width > 0 else 1.0
        field_mat = (base.get("face_material")
                     or dict(QUOTE_FIELD_MATERIAL))
        specs.append(({
            "text": "\u2588",
            "font": base["font"],
            "bold": False,
            "italic": False,
            "height": glyph_height,
            "thickness": base["thickness"],
        }, 0.0, f"{PREFIX} L{line_number:02d} F: field",
            0.0, field_scale,
            float(base["thickness"])
            + float(base.get("face_distance", 0.005) or 0.0), field_mat))
    if (item["kind"] == "rule" and line_number == 1
            and float(item.get("bar_scale", 1.0)) > 1.0):
        # The rule IS the anchor row: the anchor itself carries
        # the first dash, and the stretched bar continues from
        # where it ends, so the row reads as one bar. The anchor's
        # own letters are never stretched - their matrix is the
        # frame the other lines are placed in. The continuation
        # dash is created at body height and thinned by the matrix
        # (see _bar_scales), like every other bar.
        _glyph_h, dash_width = _rule_dash_metrics(
            base["height"], base["font"])
        bar_height = _rule_glyph_height(base["height"], base["font"])
        bar_z = bar_height / base["height"] if base["height"] > 0 else 1.0
        specs.append(({
            "text": "\u2014",
            "font": base["font"],
            "bold": False,
            "italic": False,
            "height": base["height"],
            "thickness": base["thickness"],
        }, dash_width, f"{PREFIX} L{line_number:02d} B: bar",
            z_off, (float(item["bar_scale"]) - 1.0) * bar_z, 0.0, paint,
            0.0, bar_z))
    return specs


def _item_visual_width(item: dict, base: dict, line_number: int,
                        table_rows: list[dict] | None = None) -> float:
    """How wide an item renders: the farthest right edge of its
    groups, from their positions and their font-measured widths.
    A quote's field is left out: it is sized FROM the text, so
    counting it would feed its own width back into the measure.
    A stretched group (a bar, a diagram line) counts at its
    stretched length, and a turned group at its turned extent:
    a dash turned by ``rot_y`` is ``w * |cos| + h * |sin|`` wide,
    where ``w`` is its stretched width and ``h`` its height."""
    width = 0.0
    for spec in _item_group_specs(item, base, line_number, table_rows):
        params, local_x, name, _z_off, x_scale, _local_y, _material = spec[:7]
        if isinstance(params, dict) and params.get("native"):
            # Native geometry has no text width: a diagram is a
            # picture, and its width must not stretch the text's
            # bars (diagrams are skipped by _stretch_rules too).
            continue
        rot_y = float(spec[7]) if len(spec) > 7 else 0.0
        z_scale = float(spec[8]) if len(spec) > 8 else 1.0
        if " F: field" in name:
            continue
        glyph_w = _measure_width(
            params["text"], params["height"], params["font"],
            params["bold"], params["italic"]) * float(x_scale)
        if rot_y:
            angle = math.radians(rot_y)
            # A bar's height is its created height thinned by
            # z_scale, so a turned bar's extent uses the thin
            # height, not the height it was created at.
            extent = (glyph_w * abs(math.cos(angle))
                      + float(params["height"]) * z_scale
                      * abs(math.sin(angle)))
        else:
            extent = glyph_w
        width = max(width, float(local_x) + extent)
    return width


def _stretch_rules(items: list[dict], base: dict) -> None:
    """Size every bar from the document: short, 5% of the longest
    rendered line for a rule (or a bar under a title), 5% of the
    table's width for a table bar.

    A rule drawn from its source dashes alone is only a few
    dashes wide at the bar's thin height, so it reads as a
    sliver - and a rule under a title is easy to miss entirely.
    A bar as long as the longest line, on the other hand, is far
    too long. Bars are 5% of the longest line instead.

    A bar is ONE dash stretched to its length (``bar_scale``),
    not a row of dashes joined together: one letter, one solid
    bar.

    Titles get a bar too: ``#`` and ``##`` draw a short bar
    under them, the way a rendered Markdown page underlines its
    main titles - unless the next item is already a rule, which
    is the bar under that title.
    """
    longest = 0.0
    for idx, item in enumerate(items):
        if item["kind"] in ("rule", "diagram"):
            # A rule is sized FROM the longest line, so it must
            # not feed back into it; a diagram is a picture, not
            # a line of text, so its width must not stretch the
            # text's bars either.
            continue
        table_rows = (_table_for(items, idx)
                      if item["kind"] == "table_row" else None)
        longest = max(longest, _item_visual_width(
            item, base, idx + 1, table_rows))
    if longest <= 0:
        return
    bar_scale = _bar_scale(
        longest * BAR_LENGTH_FRACTION, base["height"], base["font"])
    for idx, item in enumerate(items):
        if item["kind"] == "rule":
            item["text"] = "\u2014"
            item["segments"] = [_plain_segment(item["text"])]
            item["bar_scale"] = bar_scale
        elif item["kind"] == "line" and item.get("level") in (1, 2):
            # A bar under the title, unless a rule follows it.
            if idx + 1 >= len(items) or items[idx + 1]["kind"] != "rule":
                item["bar_scale"] = bar_scale


def _build_item_groups(item: dict, base: dict, frame, anchor_pos,
                       local_z: float, line_number: int,
                       table_rows: list[dict] | None = None,
                       skip_first: bool = False) -> list:
    """Groups for one Markdown item, at ``local_z`` from the
    anchor's base. When the item is the anchor row, ``skip_first``
    leaves the first group out - the anchor itself carries it."""
    groups = []
    specs = _item_group_specs(item, base, line_number, table_rows)
    for si, spec in enumerate(specs):
        if skip_first and si == 0:
            continue
        params, local_x, name, z_off, x_scale, local_y, material = spec[:7]
        if isinstance(params, dict) and params.get("native"):
            # Native geometry: its coordinates are already in the
            # item's own frame, so the item's height is the only
            # offset it needs.
            group = _make_native_group(params, name, frame,
                                       local_z + z_off, material)
            if group is not None:
                groups.append(group)
            continue
        rot_y = float(spec[7]) if len(spec) > 7 else 0.0
        z_scale = float(spec[8]) if len(spec) > 8 else 1.0
        group = _make_group(params, name, frame, anchor_pos,
                            local_x, local_z + z_off, x_scale,
                            local_y, material, rot_y, z_scale)
        if group is not None:
            groups.append(group)
    return groups


def _find_sibling_groups(scene) -> list:
    """This plugin's sibling groups in the scene, in line order."""
    found = []
    for group in list(getattr(scene, "groups", []) or []):
        name = getattr(group, "name", "") or ""
        if name.startswith(PREFIX + " "):
            found.append(group)

    def _key(group):
        name = getattr(group, "name", "") or ""
        m = re.match(r"MD3D L(\d+)", name)
        if not m:
            return (999, 999)
        line = int(m.group(1))
        sub = re.search(r" [CS](\d+):", name)
        if sub:
            return (line, int(sub.group(1)))
        sub = re.search(r" D(\d+):", name)
        if sub:
            return (line, int(sub.group(1)))
        if " B: bar" in name:
            return (line, 90)
        if " F: field" in name:
            return (line, 91)
        return (line, 0)

    found.sort(key=_key)
    return found


def _make_anchor_command(anchor, new_anchor_children, new_anchor_state,
                          old_anchor_children, old_anchor_state,
                          old_siblings, new_siblings, old_sibling_indices=None):
    """Build the one-undo-step command for one sync.

    It swaps the anchor's letters in place (the native edit) and
    swaps the sibling groups below it. It remembers both sides,
    so Ctrl+Z restores the anchor text and the old siblings.
    """
    Base = _command_class()

    class ReplaceAnchorBlockCommand(Base):
        """Sync one Markdown block onto its anchor text group."""

        def __init__(self):
            self.anchor = anchor
            self.new_anchor_children = list(new_anchor_children)
            self.new_anchor_state = dict(new_anchor_state)
            self.old_anchor_children = list(old_anchor_children)
            self.old_anchor_state = dict(old_anchor_state)
            self.old_siblings = list(old_siblings)
            self.new_siblings = list(new_siblings)
            self.old_sibling_indices = (
                list(old_sibling_indices) if old_sibling_indices is not None
                else list(range(len(self.old_siblings)))
            )

        def do(self, scene):
            self.anchor.children = list(self.new_anchor_children)
            self.anchor.text3d = dict(self.new_anchor_state)
            for group in self.old_siblings:
                if _contains_group(scene.groups, group):
                    _remove_group(scene.groups, group)
                try:
                    scene.selection.discard(group)
                except Exception:
                    pass
            for group in self.new_siblings:
                if not _contains_group(scene.groups, group):
                    scene.groups.append(group)
            scene.version += 1

        def undo(self, scene):
            self.anchor.children = list(self.old_anchor_children)
            self.anchor.text3d = dict(self.old_anchor_state)
            for group in self.new_siblings:
                if _contains_group(scene.groups, group):
                    _remove_group(scene.groups, group)
                try:
                    scene.selection.discard(group)
                except Exception:
                    pass
            for idx, group in sorted(zip(self.old_sibling_indices,
                                         self.old_siblings)):
                if not _contains_group(scene.groups, group):
                    pos = min(max(int(idx), 0), len(scene.groups))
                    scene.groups.insert(pos, group)
            scene.version += 1

    return ReplaceAnchorBlockCommand()


# ---------------------------------------------------------------------------
# Panel widget (used in the side tray, and inside the fallback dialog)
# ---------------------------------------------------------------------------

def _copy_item(item: dict) -> dict:
    """A copy of a parsed item, deep enough to compare later."""
    out = dict(item)
    if item.get("cells") is not None:
        out["cells"] = [dict(cell) for cell in item["cells"]]
    if item.get("segments") is not None:
        out["segments"] = [dict(seg) for seg in item["segments"]]
    if item.get("aligns") is not None:
        out["aligns"] = list(item["aligns"])
    if item.get("diagram") is not None:
        # A real deep copy: the model holds tuples, and a
        # JSON round-trip would turn them into lists, which
        # would never compare equal to a fresh parse.
        out["diagram"] = copy.deepcopy(item["diagram"])
    if item.get("diagram_elements") is not None:
        out["diagram_elements"] = copy.deepcopy(item["diagram_elements"])
    return out


def _item_group_positions(item: dict, base: dict, line_number: int,
                          table_rows: list[dict] | None = None) -> list:
    """``(local_x, z_off, x_scale, local_y, material, rot_y,
    z_scale)`` of each group an item needs, in order. ``rot_y``
    is 0 for every group that is not turned, and ``z_scale`` is 1
    for every group that is not a bar."""
    out = []
    for spec in _item_group_specs(item, base, line_number, table_rows):
        _params, local_x, _name, z_off, x_scale, local_y, material = spec[:7]
        rot_y = float(spec[7]) if len(spec) > 7 else 0.0
        z_scale = float(spec[8]) if len(spec) > 8 else 1.0
        out.append((local_x, z_off, x_scale, local_y, material, rot_y,
                    z_scale))
    return out


class Markdown3DWidget(QWidget):
    """Markdown editor + 3D Text selector.

    This one widget is the whole plugin interface. It lives in the
    side tray as a panel; the fallback dialog below only hosts it.
    """

    def __init__(self, viewport, app=None, parent=None):
        super().__init__(parent)
        self._viewport = viewport
        self._app = app
        self._dock = None
        self._anchor = None
        self._candidates = []
        self._siblings = []
        self._item_groups = []
        self._first_extra_groups = []
        self._last_items = []
        self._last_base = None
        self._base_params = None
        self._last_written_anchor = None
        self._last_anchor_frame = None
        self.source_path = ""
        self._last_fingerprint = ""
        self._last_file_sig = None
        self._syncing = False
        self._setting_text = False
        self._writing_file = False
        # The user's own choices for the created text: None means
        # "follow the anchor". They are set by the color and
        # extruded controls below, and picking a new anchor clears
        # them, so the controls start again from that text.
        self._color_override = None
        self._thickness_override = None
        # The user's own choice for the diagram's faces (the
        # fields, lines and shapes): None means the default
        # light grey. It is not an anchor property, so picking
        # a new anchor does not clear it.
        self._face_override = None
        # How far behind the text's back face the faces sit.
        # 0 joins a face to the back face; the default keeps a
        # small gap. It is not an anchor property either.
        self._face_distance = 0.005
        self._updating_controls = False
        # The colour this plugin last painted on the anchor's
        # container. The repaint check must not mistake our own
        # painting for a native repaint by the user.
        self._last_painted_material = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        # --- 3D Text selector ---
        target_box = QGroupBox("3D Text in the model (pick the anchor)")
        target_layout = QVBoxLayout(target_box)
        target_layout.addWidget(QLabel(
            "Create a 3D Text with the native tool first, then click it here. "
            "Font, size, thickness and position come from that text."))
        self.text_list = QListWidget()
        self.text_list.itemClicked.connect(self._on_candidate_clicked)
        target_layout.addWidget(self.text_list)
        target_buttons = QHBoxLayout()
        self.refresh_btn = QPushButton("Refresh list")
        self.refresh_btn.clicked.connect(self._refresh_candidates)
        self.use_selected_btn = QPushButton("Use selected in viewport")
        self.use_selected_btn.clicked.connect(self._use_viewport_selection)
        target_buttons.addWidget(self.refresh_btn)
        target_buttons.addWidget(self.use_selected_btn)
        target_layout.addLayout(target_buttons)
        self.anchor_label = QLabel("No 3D Text picked yet.")
        self.anchor_label.setWordWrap(True)
        target_layout.addWidget(self.anchor_label)
        layout.addWidget(target_box)

        # --- color and extruded of the created text ---
        # The anchor's own paint and depth are the starting
        # point; the user can set them directly here instead.
        # Picking a 3D Text sets both controls from that text.
        style_box = QGroupBox("Color and extruded of the created text")
        style_layout = QVBoxLayout(style_box)
        style_row = QHBoxLayout()
        style_row.addWidget(QLabel("Color:"))
        self.colour_btn = QPushButton("Choose...")
        self.colour_btn.clicked.connect(self._choose_colour)
        style_row.addWidget(self.colour_btn)
        self.extruded_label = QLabel("Extruded:")
        style_row.addWidget(self.extruded_label)
        self.thickness_spin = QDoubleSpinBox()
        self.thickness_spin.setRange(0.0, 1.0)
        self.thickness_spin.setSingleStep(0.01)
        self.thickness_spin.setDecimals(3)
        self.thickness_spin.setValue(0.05)
        self.thickness_spin.valueChanged.connect(self._on_thickness_changed)
        style_row.addWidget(self.thickness_spin)
        style_layout.addLayout(style_row)
        face_row = QHBoxLayout()
        face_row.addWidget(QLabel("Faces:"))
        self.face_btn = QPushButton("Choose...")
        self.face_btn.clicked.connect(self._choose_face_colour)
        face_row.addWidget(self.face_btn)
        face_row.addWidget(QLabel("Distance:"))
        self.face_distance_spin = QDoubleSpinBox()
        self.face_distance_spin.setRange(0.0, 0.1)
        self.face_distance_spin.setSingleStep(0.001)
        self.face_distance_spin.setDecimals(3)
        self.face_distance_spin.setValue(0.005)
        self.face_distance_spin.valueChanged.connect(
            self._on_face_distance_changed)
        face_row.addWidget(self.face_distance_spin)
        face_row.addWidget(QLabel(
            "The colour of the diagram's faces and how far behind "
            "the text they sit (0 joins them to the text)."))
        face_row.addStretch(1)
        style_layout.addLayout(face_row)
        style_layout.addWidget(QLabel(
            "The color and the extruded depth apply to every line "
            "the plugin creates. Picking a 3D Text above sets both "
            "from that text."))
        layout.addWidget(style_box)

        # --- file ---
        file_box = QGroupBox("Markdown file")
        file_layout = QVBoxLayout(file_box)
        self.path_edit = QLineEdit()
        self.path_edit.setReadOnly(True)
        self.path_edit.setPlaceholderText("No file linked")
        file_layout.addWidget(self.path_edit)
        file_buttons = QHBoxLayout()
        self.open_btn = QPushButton("Open .md...")
        self.open_btn.clicked.connect(self.open_file)
        self.reload_btn = QPushButton("Reload")
        self.reload_btn.clicked.connect(self._reload_file)
        file_buttons.addWidget(self.open_btn)
        file_buttons.addWidget(self.reload_btn)
        file_layout.addLayout(file_buttons)
        layout.addWidget(file_box)

        # --- editor ---
        layout.addWidget(QLabel("Markdown (edit here - the 3D follows)"))
        self.editor = QPlainTextEdit()
        self.editor.setPlaceholderText(
            "# Block title\n\nOne line of text.\n\n- list item\n- another item"
        )
        self.editor.textChanged.connect(self._on_editor_text_changed)
        layout.addWidget(self.editor, 1)

        # --- options ---
        self.auto_sync_check = QCheckBox("Sync automatically")
        self.auto_sync_check.setChecked(True)
        self.auto_sync_check.stateChanged.connect(self._on_settings_changed)
        layout.addWidget(self.auto_sync_check)
        self.save_file_check = QCheckBox("Save to the .md file when editing here")
        self.save_file_check.setChecked(True)
        layout.addWidget(self.save_file_check)
        # Direct apply is the default: routing a sync through the
        # history copies the scene state for undo, and on a large
        # model that copy alone took almost 10 minutes in an earlier version.
        self.undo_check = QCheckBox("Undoable sync (slower on large models)")
        self.undo_check.setChecked(False)
        layout.addWidget(self.undo_check)

        # --- actions ---
        actions = QHBoxLayout()
        self.sync_btn = QPushButton("Sync now")
        self.sync_btn.clicked.connect(lambda: self._sync(force=True))
        self.remove_btn = QPushButton("Remove extra lines")
        self.remove_btn.clicked.connect(self._remove_extra_lines)
        actions.addWidget(self.sync_btn)
        actions.addWidget(self.remove_btn)
        layout.addLayout(actions)

        self.status_label = QLabel(
            "Pick a 3D Text above, then open a .md file or write in the editor.")
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)

        # --- external file watch + debounce ---
        # Debounce is 1200 ms: a sync rebuilds letter geometry, so
        # it must wait for a real pause in typing, not fire on
        # every keystroke.
        self._debounce = None
        self._watcher = None
        self._poll_timer = None
        if QTimer is not None:
            self._debounce = QTimer(self)
            self._debounce.setSingleShot(True)
            self._debounce.setInterval(1200)
            self._debounce.timeout.connect(self._sync_from_editor)
            self._poll_timer = QTimer(self)
            self._poll_timer.setInterval(5000)
            self._poll_timer.timeout.connect(self._check_external_file)
            self._poll_timer.start()
        if QFileSystemWatcher is not None:
            try:
                self._watcher = QFileSystemWatcher(self)
                self._watcher.fileChanged.connect(self._on_watched_file_changed)
            except Exception:
                self._watcher = None

        # No candidate walk here: the panel is created while the
        # main window is being built, and walking the model then
        # would slow startup. The list is filled the first time
        # the panel is brought forward (set_viewport) or when
        # "Refresh list" is clicked.

    def set_viewport(self, viewport):
        """Point the panel at the viewport that just activated it."""
        self._viewport = viewport
        if not self._candidates:
            self._refresh_candidates()

    # -- helpers ---------------------------------------------------------
    def _status(self, message: str) -> None:
        try:
            self.status_label.setText(message)
        except Exception:
            pass

    def _viewport_and_scene(self):
        viewport = self._viewport
        if viewport is None and self._app is not None:
            viewport = getattr(self._app, "viewport", None)
        scene = None
        try:
            scene = getattr(viewport, "scene", None)
        except Exception:
            scene = None
        if scene is None and self._app is not None:
            try:
                scene = getattr(self._app, "scene", None)
            except Exception:
                scene = None
        return viewport, scene

    def _notify(self, viewport) -> None:
        try:
            notify = getattr(viewport, "notify_scene_changed", None)
            if callable(notify):
                notify()
        except Exception:
            pass
        try:
            viewport.update()
        except Exception:
            pass

    def _reset_sync_state(self) -> None:
        # Only the per-item state is cleared, so the next sync
        # rebuilds every line. The base is NOT cleared: it is the
        # pick-time snapshot of the anchor, and the last write is
        # what tells our own writes apart from a native restyle.
        # Clearing them after a color or extruded change would
        # make the next sync re-read the anchor's current state -
        # which our own override already changed - and the change
        # would be undone at once.
        self._last_items = []
        self._last_base = None
        self._last_anchor_frame = None
        self._item_groups = []
        self._first_extra_groups = []

    # -- color and extruded controls -----------------------------------
    def _material_rgb(self, material):
        """The (r, g, b) floats of a material, or None."""
        if not isinstance(material, dict):
            return None
        colour = material.get("color")
        if colour is None:
            return None
        try:
            return tuple(float(c) for c in list(colour)[:3])
        except Exception:
            return None

    def _show_colour(self, material) -> None:
        """Paint the color button with the effective color."""
        rgb = self._material_rgb(material)
        try:
            if rgb is None:
                self.colour_btn.setText("Choose... (default)")
                self.colour_btn.setStyleSheet("")
            else:
                r, g, b = (max(0, min(255, int(round(c * 255)))) for c in rgb)
                self.colour_btn.setText(
                    f"Color ({r}, {g}, {b})")
                self.colour_btn.setStyleSheet(
                    f"background-color: rgb({r}, {g}, {b});")
        except Exception:
            pass

    def _show_face_colour(self, material) -> None:
        """Paint the faces button with the effective face color."""
        rgb = self._material_rgb(material)
        try:
            if rgb is None:
                self.face_btn.setText("Choose... (default)")
                self.face_btn.setStyleSheet("")
            else:
                r, g, b = (max(0, min(255, int(round(c * 255)))) for c in rgb)
                self.face_btn.setText(
                    f"Faces ({r}, {g}, {b})")
                self.face_btn.setStyleSheet(
                    f"background-color: rgb({r}, {g}, {b});")
        except Exception:
            pass

    def _effective_face_material(self):
        """The colour the diagram's faces will wear: the user's
        choice, or the default light grey."""
        if self._face_override is not None:
            return dict(self._face_override)
        return dict(QUOTE_FIELD_MATERIAL)

    def _effective_material(self):
        """The color the created text will wear: the user's
        choice, or the anchor's own paint."""
        if self._color_override is not None:
            return dict(self._color_override)
        if self._base_params is not None:
            return self._base_params.get("material")
        return None

    def _effective_thickness(self):
        """The extruded depth the created text will have: the user's
        choice, or the anchor's own depth."""
        if self._thickness_override is not None:
            return float(self._thickness_override)
        if self._base_params is not None:
            return float(self._base_params.get("thickness", 0.05))
        return 0.05

    def _refresh_style_controls(self) -> None:
        """Show the effective color and extruded depth in the controls,
        without turning the update itself into a user choice."""
        self._updating_controls = True
        try:
            self._show_colour(self._effective_material())
            self._show_face_colour(self._effective_face_material())
            try:
                self.thickness_spin.setValue(self._effective_thickness())
            except Exception:
                pass
        finally:
            self._updating_controls = False

    def _choose_colour(self) -> None:
        if QColorDialog is None or QColor is None:
            self._status("Color picker is not available in this version.")
            return
        current = QColor(255, 255, 255)
        rgb = self._material_rgb(self._effective_material())
        if rgb is not None:
            current = QColor(*(max(0, min(255, int(round(c * 255))))
                               for c in rgb))
        try:
            picked = QColorDialog.getColor(current, self, "Text colour")
        except Exception:
            return
        if picked is None or not picked.isValid():
            return
        self._set_colour_override(
            (picked.redF(), picked.greenF(), picked.blueF()))

    def _set_colour_override(self, rgb) -> None:
        """The user picked a colour: every created line wears it
        from the next sync on. The existing lines are rebuilt, so
        a colour change repaints the whole block."""
        self._color_override = {"color": tuple(float(c) for c in rgb)}
        self._refresh_style_controls()
        self._reset_sync_state()
        self._status("Color set. Sync now to repaint the created lines.")

    def _choose_face_colour(self) -> None:
        if QColorDialog is None or QColor is None:
            self._status("Color picker is not available in this version.")
            return
        current = QColor(255, 255, 255)
        rgb = self._material_rgb(self._effective_face_material())
        if rgb is not None:
            current = QColor(*(max(0, min(255, int(round(c * 255))))
                               for c in rgb))
        try:
            picked = QColorDialog.getColor(current, self, "Faces colour")
        except Exception:
            return
        if picked is None or not picked.isValid():
            return
        self._set_face_override(
            (picked.redF(), picked.greenF(), picked.blueF()))

    def _set_face_override(self, rgb) -> None:
        """The user picked a colour for the diagram's faces: the
        fields, lines, shapes and arrowheads wear it from the
        next sync on. The existing diagram is rebuilt, so a
        colour change repaints it."""
        self._face_override = {"color": tuple(float(c) for c in rgb)}
        self._refresh_style_controls()
        self._reset_sync_state()
        self._status("Faces color set. Sync now to repaint the diagrams.")

    def _on_thickness_changed(self, value) -> None:
        if self._updating_controls:
            return
        try:
            self._thickness_override = float(value)
        except Exception:
            return
        self._reset_sync_state()
        self._status("Extruded depth set. Sync now to rebuild at that depth.")

    def _on_face_distance_changed(self, value) -> None:
        if self._updating_controls:
            return
        try:
            self._face_distance = float(value)
        except Exception:
            return
        self._reset_sync_state()
        self._status("Face distance set. Sync now to move the faces.")

    # -- 3D Text selector --------------------------------------------------
    def _refresh_candidates(self) -> None:
        _viewport, scene = self._viewport_and_scene()
        if scene is None:
            return
        self._candidates = _find_text_groups(scene)
        try:
            self.text_list.clear()
        except Exception:
            pass
        for group in self._candidates:
            params = _anchor_params(group)
            # No unit is shown: the unit depends on the user's
            # system settings, so a fixed "m" would be wrong.
            label = (f"{params['text'][:40] or '(empty text)'}  -  "
                     f"{params['height']:.2f}, "
                     f"{params['font'] or 'default font'}")
            try:
                self.text_list.addItem(QListWidgetItem(label))
            except Exception:
                pass
        if self._anchor is not None and not _contains_group(
                self._candidates, self._anchor):
            self._anchor = None
            self._reset_sync_state()
            self._update_anchor_label()
            self._status("The picked 3D Text is gone from the model. Pick another one.")

    def _on_candidate_clicked(self, *_args) -> None:
        try:
            row = self.text_list.currentRow()
        except Exception:
            return
        if row is None or row < 0 or row >= len(self._candidates):
            return
        self._set_anchor(self._candidates[row])

    def _use_viewport_selection(self) -> None:
        _viewport, scene = self._viewport_and_scene()
        if scene is None:
            self._status("No document open in IngeTrazo.")
            return
        for group in list(getattr(scene, "selection", None) or []):
            if _is_text_group(group):
                self._refresh_candidates()
                if group in self._candidates:
                    try:
                        self.text_list.setCurrentRow(self._candidates.index(group))
                    except Exception:
                        pass
                self._set_anchor(group)
                return
        self._status("Select a 3D Text in the viewport first, then click this button.")

    def _set_anchor(self, group) -> None:
        self._anchor = group
        self._last_fingerprint = ""
        self._last_painted_material = None
        # Picking a text sets the color and extruded controls
        # from it: the user's earlier choices do not carry over
        # to a new anchor.
        self._color_override = None
        self._thickness_override = None
        self._reset_sync_state()
        # The anchor's own font/height/thickness at pick time. This
        # is the base for every item, and it must be remembered:
        # after a sync the anchor's record holds the FIRST ITEM's
        # height (a heading is 2x), so reading the base back from
        # the anchor would make every later sync bigger.
        # Color and extruded depth are picked up the same way: the
        # anchor's own paint, and the letters' real depth (the
        # record's thickness is only what the dialog asked for -
        # the letters may have been pushed deeper by hand).
        self._base_params = _anchor_params(group)
        measured = _anchor_measured_thickness(group)
        if measured is not None and measured > 1e-9:
            self._base_params["thickness"] = measured
        material = _anchor_material(group)
        if material is not None:
            self._base_params["material"] = material
        self._refresh_style_controls()
        self._update_anchor_label()
        self._status("Anchor picked. Open a .md file or write Markdown, then Sync now.")

    def _update_anchor_label(self) -> None:
        if self._anchor is None:
            text = "No 3D Text picked yet."
        else:
            params = _anchor_params(self._anchor)
            base = self._base_params or {}
            thick = float(base.get("thickness", params["thickness"]))
            colour = ", color default"
            mat = base.get("material")
            if isinstance(mat, dict) and mat.get("color") is not None:
                c = list(mat["color"])[:3]
                colour = ", color ({:.2f}, {:.2f}, {:.2f})".format(
                    float(c[0]), float(c[1]), float(c[2]))
            elif isinstance(mat, dict) and mat:
                colour = ", painted"
            if self._color_override is not None:
                colour += " (set here)"
            if self._thickness_override is not None:
                thick = float(self._thickness_override)
                colour += ", extruded set here"
            text = (f"Anchor: \"{params['text'][:40]}\" - "
                    f"font {params['font'] or 'default'}, "
                    f"height {params['height']:.2f}, "
                    f"thickness {thick:.2f}{colour}. "
                    f"First Markdown item replaces this text; further items go below it.")
        try:
            self.anchor_label.setText(text)
        except Exception:
            pass

    # -- file ------------------------------------------------------------
    def _file_signature(self, path):
        try:
            st = os.stat(path)
            return (st.st_mtime_ns, st.st_size)
        except Exception:
            return None

    def open_file(self) -> None:
        if QFileDialog is None:
            self._status("File dialog unavailable in this version.")
            return
        path, _ = QFileDialog.getOpenFileName(
            self, "Open Markdown", "", "Markdown (*.md *.markdown);;All (*)")
        if not path:
            return
        self._link_file(path)

    def _link_file(self, path: str) -> None:
        try:
            text = Path(path).read_text(encoding="utf-8")
        except Exception as exc:
            self._status(f"Could not read {path}: {exc}")
            return
        self.source_path = str(path)
        self.path_edit.setText(str(path))
        self._last_file_sig = self._file_signature(path)
        if self._watcher is not None:
            try:
                if self._watcher.files():
                    self._watcher.removePaths(list(self._watcher.files()))
                self._watcher.addPath(str(path))
            except Exception:
                pass
        self._setting_text = True
        try:
            self.editor.setPlainText(text)
        finally:
            self._setting_text = False
        self._sync(force=True, write_back=False)
        self._status(f"Linked: {Path(path).name} - edit here or in the file.")

    def _reload_file(self) -> None:
        if not self.source_path:
            self._status("No file linked.")
            return
        self._last_file_sig = None
        self._check_external_file()

    def _on_watched_file_changed(self, path: str) -> None:
        # Editors that save by replacing the file drop it from the
        # watcher; the 5 s polling covers that case.
        if self._watcher is not None and path:
            try:
                if path not in list(self._watcher.files()) and os.path.isfile(path):
                    self._watcher.addPath(path)
            except Exception:
                pass
        self._check_external_file()

    def _check_external_file(self) -> None:
        if not self.source_path or self._writing_file:
            return
        if not os.path.isfile(self.source_path):
            return
        sig = self._file_signature(self.source_path)
        if sig is None or sig == self._last_file_sig:
            return
        self._last_file_sig = sig
        try:
            text = Path(self.source_path).read_text(encoding="utf-8")
        except Exception as exc:
            self._status(f"File changed, but I could not re-read it: {exc}")
            return
        if text == self.editor.toPlainText():
            return
        self._setting_text = True
        try:
            self.editor.setPlainText(text)
        finally:
            self._setting_text = False
        self._sync(force=True, write_back=False)
        self._status(f"External file changed - 3D updated ({time.strftime('%H:%M:%S')}).")

    def _write_file(self, text: str) -> None:
        if not self.source_path:
            return
        self._writing_file = True
        try:
            Path(self.source_path).write_text(text, encoding="utf-8")
            self._last_file_sig = self._file_signature(self.source_path)
        except Exception as exc:
            self._status(f"Could not save to the .md file: {exc}")
        finally:
            self._writing_file = False

    # -- editing / sync --------------------------------------------------
    def _on_editor_text_changed(self) -> None:
        if self._setting_text:
            return
        if not self.auto_sync_check.isChecked():
            self._status('Auto-sync is off - use "Sync now".')
            return
        if self._debounce is not None:
            self._debounce.start()

    def _on_settings_changed(self, *_args) -> None:
        if not self.auto_sync_check.isChecked():
            return
        if self._debounce is not None:
            self._debounce.start()

    def _sync_from_editor(self) -> None:
        self._sync(write_back=True)

    def _apply_command(self, viewport, scene, command):
        """Apply a sync command, directly by default.

        Returns ``(applied, via_history, reason)``. Routing through
        the history copies the scene state so Ctrl+Z can undo the
        sync, and on a large model that copy alone took almost 10
        minutes in an earlier version, so it only happens when "Undoable sync" is
        ticked. Otherwise the command is applied directly and the
        panel says Ctrl+Z will not undo it.
        """
        use_history = False
        try:
            use_history = bool(self.undo_check.isChecked())
        except Exception:
            use_history = False
        history = getattr(viewport, "history", None)
        if use_history and history is not None and hasattr(history, "execute"):
            try:
                ok = history.execute(command)
            except Exception as exc:
                command.do(scene)
                self._notify(viewport)
                return (True, False, f"history failed ({exc})")
            if ok:
                self._notify(viewport)
                return (True, True, "")
            reason = (getattr(history, "last_error", None)
                      or getattr(history, "last_rejected", None)
                      or "refused")
            command.do(scene)
            self._notify(viewport)
            return (True, False, f"history refused ({reason})")
        command.do(scene)
        self._notify(viewport)
        return (True, False, "undo off")

    def _first_item_params(self, item: dict, base: dict,
                           table_rows: list[dict] | None = None) -> dict:
        """Parameters for the anchor, from the first Markdown item:
        its first group (first cell of a table row, first formatted
        run of a line). A rule's dash is created at body height
        and thinned by the matrix for its sibling groups, but the
        anchor rebuild takes only the params - no matrix thinning
        - so a rule as the first item gets its thin height back
        here, and the anchor carries one thin dash."""
        specs = _item_group_specs(item, base, 1, table_rows)
        if specs:
            params = dict(specs[0][0])
            if item["kind"] == "rule":
                params["height"] = _rule_glyph_height(
                    base["height"], base["font"])
            return params
        return {
            "text": item["text"],
            "font": base["font"],
            "bold": bool(item["bold"] or item["level"] > 0),
            "italic": bool(item["italic"]),
            "height": _item_height(item, base["height"]),
            "thickness": base["thickness"],
        }

    def _sync(self, force: bool = False, write_back: bool = False) -> None:
        if self._syncing:
            return
        if self._anchor is None:
            self._status("Pick a 3D Text in the list above first.")
            return
        text = self.editor.toPlainText()
        fingerprint = hashlib.sha256(text.encode("utf-8")).hexdigest()
        if not force and fingerprint == self._last_fingerprint:
            return

        viewport, scene = self._viewport_and_scene()
        if scene is None or viewport is None:
            self._status("No document open in IngeTrazo.")
            return
        if not _anchor_in_scene(self._anchor, scene):
            self._anchor = None
            self._reset_sync_state()
            self._update_anchor_label()
            self._status("The picked 3D Text is gone from the model. Pick another one.")
            return

        self._syncing = True
        try:
            phases = {}
            t_start = time.perf_counter()
            helpers = _text3d()
            rebuild = helpers["rebuild_text_group"]
            text_state = helpers["text_state"]
            text_frame = helpers["text_frame"]
            if rebuild is None or text_state is None:
                self._status("core.text3d rebuild is not available in this IngeTrazo version.")
                return
            # Base parameters: the anchor's own font/height/thickness
            # as picked, NOT as last written. After a sync the
            # anchor's record holds the first item's height, so
            # reading it back here would grow every sync. Only a
            # native restyle - font/height/thickness different from
            # both the picked base and what this plugin last wrote -
            # updates the base.
            current = _anchor_params(self._anchor)
            # The letters' real depth, not just the record: the
            # anchor may have been pushed deeper by hand.
            measured = _anchor_measured_thickness(self._anchor)
            if measured is not None and measured > 1e-9:
                current["thickness"] = measured
            if self._base_params is None:
                self._base_params = current
            base = dict(self._base_params)
            written = self._last_written_anchor
            if written is not None and (current["font"], current["height"],
                                        current["thickness"]) == (
                                            written["font"], written["height"],
                                            written["thickness"]):
                pass  # our own write; keep the picked base
            elif (current["font"], current["height"],
                  current["thickness"]) != (base["font"], base["height"],
                                            base["thickness"]):
                base = {"text": current["text"], "font": current["font"],
                        "bold": current["bold"], "italic": current["italic"],
                        "height": current["height"],
                        "thickness": current["thickness"]}
                if "material" in self._base_params:
                    base["material"] = dict(self._base_params["material"])
                self._base_params = dict(base)
            # A native repaint: the anchor's paint changed since
            # pick time to something neither the picked base nor
            # the last sync's painting set, so the change is the
            # user's. The base follows it, and the rebuild below
            # repaints every line the plugin created.
            current_mat = _anchor_material(self._anchor)
            if (current_mat != base.get("material")
                    and current_mat != self._last_painted_material):
                if current_mat is None:
                    base.pop("material", None)
                else:
                    base["material"] = dict(current_mat)
                self._base_params = dict(base)
            # The user's own controls win over the anchor: a colour
            # or extrusion set here is what the created text wears,
            # whatever the anchor is now.
            if self._color_override is not None:
                base["material"] = dict(self._color_override)
            if self._thickness_override is not None:
                base["thickness"] = float(self._thickness_override)
            # The diagram's faces wear the user's face colour, or
            # the default light grey: it is not an anchor property.
            base["face_material"] = self._effective_face_material()
            # How far behind the text's back face the faces sit.
            base["face_distance"] = float(self._face_distance)
            t_parse = time.perf_counter()
            items = parse_markdown(text)
            phases["parse"] = time.perf_counter() - t_parse
            if not items:
                self._status("Markdown is empty - nothing to sync.")
                return

            # Rules and table bars are sized from the document:
            # bars are short, 5% of the longest line or of the
            # table, and # / ## titles get a bar too (see
            # _stretch_rules). Diagrams are laid out first, so
            # their width counts toward the longest line.
            _layout_diagrams(items, base)
            _stretch_rules(items, base)

            # The anchor's WORLD frame: the letter frame
            # (``text_frame``) is in the container's coordinates, and
            # the container's own ``xform`` is where a moved - sunk,
            # for example - reference text actually sits. Using the
            # letter frame alone would drag every other line back to
            # the world origin plane.
            letter_frame = (text_frame(self._anchor)
                            if text_frame is not None else None)
            frame = _world_frame(self._anchor, letter_frame)
            ax, ay, az = _matrix_translation(frame)
            anchor_frame = (ax, ay, az)
            anchor_pos = anchor_frame
            base_changed = self._last_base is not None and self._last_base != base
            anchor_moved = (self._last_anchor_frame is not None
                            and self._last_anchor_frame != anchor_frame)
            first_changed = (not self._last_items
                             or self._last_items[0] != items[0]
                             or base_changed)
            first_height = _item_height(items[0], base["height"])
            first_table = (_table_for(items, 0)
                           if items[0]["kind"] == "table_row" else None)

            # First item: rebuild the anchor in place, the native way,
            # but only when it actually changed.
            old_anchor_children = list(getattr(self._anchor, "children", None) or [])
            old_anchor_state = dict(getattr(self._anchor, "text3d", None) or {})
            t_rebuild = time.perf_counter()
            if first_changed:
                first_params = self._first_item_params(items[0], base, first_table)
                try:
                    new_anchor_children = rebuild(self._anchor, first_params)
                except Exception as exc:
                    self._status(f"Could not rebuild the anchor text: {exc}")
                    return
                if not new_anchor_children:
                    self._status("The first item produced no letters (empty text or missing glyphs).")
                    return
                new_anchor_state = text_state(first_params, new_anchor_children)
            else:
                new_anchor_children = old_anchor_children
                new_anchor_state = old_anchor_state
            phases["rebuild"] = time.perf_counter() - t_rebuild

            # The frame the siblings sit in: the anchor's WORLD frame
            # AFTER the rebuild, taken from the new letters themselves.
            # Rebuilding a text can shift its letter frame in Y (the
            # native ``rebuild_text_group`` keeps the back face where
            # it was for texts laid out the older way), so placing the
            # siblings in the pre-rebuild frame would sink the title
            # one thickness behind - or in front of - the rest of the
            # block. The new letters carry the frame they were laid
            # out in, composed with the container, so they are the
            # reference.
            sibling_frame = frame
            if first_changed and new_anchor_children:
                try:
                    kid_frame = getattr(new_anchor_children[0], "xform", None)
                    if kid_frame is not None:
                        sibling_frame = _world_frame(self._anchor, kid_frame) or frame
                except Exception:
                    pass

            t_build = time.perf_counter()
            old_siblings = _find_sibling_groups(scene)
            old_indices = []
            for g in old_siblings:
                idx = _index_of_group(scene.groups, g)
                if idx is not None:
                    old_indices.append(idx)

            # The first item's extra groups sit on the anchor row:
            # the further cells of a table row, or the further
            # formatted runs of a mixed line.
            first_extra = []
            first_item = items[0]
            first_specs = _item_group_specs(first_item, base, 1, first_table)
            if len(first_specs) > 1:
                positions = _item_group_positions(first_item, base, 1, first_table)
                reuse_first = (not first_changed and not base_changed
                               and not (anchor_moved
                                        and first_item.get("kind") == "diagram")
                               and self._first_extra_groups
                               and all(_contains_group(old_siblings, g)
                                       for g in self._first_extra_groups))
                if reuse_first:
                    first_extra = list(self._first_extra_groups)
                    if anchor_moved:
                        for group, (local_x, z_off, x_scale, local_y,
                                    _material, rot_y, z_scale) in zip(
                                first_extra, positions[1:]):
                            _place_group(group, sibling_frame, anchor_pos,
                                         local_x, 0.0 + z_off, x_scale,
                                         local_y, rot_y, z_scale)
                else:
                    try:
                        first_extra = _build_item_groups(
                            first_item, base, sibling_frame, anchor_pos, 0.0, 1,
                            first_table, skip_first=True)
                    except RuntimeError as exc:
                        self._status(str(exc))
                        return
                    except Exception as exc:
                        self._status(f"Could not build the first row: {exc}")
                        return

            # Further items: reuse the groups of unchanged items,
            # rebuild only the ones that changed (or moved with the
            # anchor, which only repositions them - no new geometry).
            first_below = float(items[0].get("diagram_below", 0.0) or 0.0)
            zs = _item_zs(items[1:], base, az, first_height, first_below)
            new_item_groups = []
            new_siblings = list(first_extra)
            try:
                for i, item in enumerate(items[1:]):
                    table_rows = (_table_for(items, i + 1)
                                  if item["kind"] == "table_row" else None)
                    positions = _item_group_positions(
                        item, base, i + 2, table_rows)
                    local_z = zs[i] - az
                    reuse = (not base_changed
                             and not (anchor_moved
                                      and item.get("kind") == "diagram")
                             and i < len(self._item_groups)
                             and i + 1 < len(self._last_items)
                             and self._last_items[i + 1] == item
                             and self._item_groups[i]
                             and all(_contains_group(old_siblings, g)
                                     for g in self._item_groups[i]))
                    if reuse:
                        groups = list(self._item_groups[i])
                        if anchor_moved:
                            for group, (local_x, z_off, x_scale, local_y,
                                        _material, rot_y, z_scale) in zip(
                                    groups, positions):
                                _place_group(group, sibling_frame, anchor_pos,
                                             local_x, local_z + z_off, x_scale,
                                             local_y, rot_y, z_scale)
                    else:
                        groups = _build_item_groups(
                            item, base, sibling_frame, anchor_pos, local_z, i + 2,
                            table_rows)
                    new_item_groups.append(groups)
                    new_siblings.extend(groups)
            except RuntimeError as exc:
                self._status(str(exc))
                return
            except Exception as exc:
                self._status(f"Could not build the extra items: {exc}")
                return
            phases["build"] = time.perf_counter() - t_build

            command = _make_anchor_command(
                self._anchor, new_anchor_children, new_anchor_state,
                old_anchor_children, old_anchor_state,
                old_siblings, new_siblings, old_indices)
            # The anchor is the first line too: when the created
            # text wears a colour, the anchor's own container is
            # painted the same way, so the first line does not
            # stand out from the rest. (The command above rebuilds
            # the letters; it does not touch the container's paint.)
            if base.get("material") is not None:
                try:
                    self._anchor.material = dict(base["material"])
                    self._last_painted_material = dict(base["material"])
                except Exception:
                    pass
            t_apply = time.perf_counter()
            _applied, via_history, reason = self._apply_command(
                viewport, scene, command)
            phases["apply"] = time.perf_counter() - t_apply
            self._siblings = list(new_siblings)
            self._item_groups = new_item_groups
            self._first_extra_groups = list(first_extra)
            self._last_items = [_copy_item(item) for item in items]
            self._last_base = dict(base)
            self._last_written_anchor = {
                "font": new_anchor_state.get("font", ""),
                "height": new_anchor_state.get("height", 0.25),
                "thickness": new_anchor_state.get("thickness", 0.05),
            }
            self._last_anchor_frame = (
                _matrix_translation(sibling_frame)
                if sibling_frame is not None else anchor_frame)
            self._last_fingerprint = fingerprint
            if write_back and self.save_file_check.isChecked() and self.source_path:
                self._write_file(text)
            if via_history:
                undo_note = "Ctrl+Z undoes this sync."
            else:
                undo_note = (f"Applied directly ({reason}); "
                             "Ctrl+Z will not undo it.")
            total = time.perf_counter() - t_start
            slowest = max(phases, key=phases.get) if phases else "apply"
            timing_note = (f" in {total:.1f} s "
                           f"(slowest: {slowest} {phases.get(slowest, 0.0):.1f} s).")
            if len(items) == 1:
                self._status(
                    f"Synced 1 item into the picked 3D Text "
                    f"at {time.strftime('%H:%M:%S')}. {undo_note}{timing_note}")
            else:
                self._status(
                    f"Synced {len(items)} item(s): 1 in the picked 3D Text "
                    f"+ {len(new_siblings)} group(s) below it "
                    f"at {time.strftime('%H:%M:%S')}. {undo_note}{timing_note}")
        finally:
            self._syncing = False

    def _remove_extra_lines(self) -> None:
        viewport, scene = self._viewport_and_scene()
        if scene is None or viewport is None:
            self._status("No document open in IngeTrazo.")
            return
        old_siblings = _find_sibling_groups(scene)
        if not old_siblings:
            self._status("No extra lines to remove.")
            return
        old_indices = []
        for g in old_siblings:
            idx = _index_of_group(scene.groups, g)
            if idx is not None:
                old_indices.append(idx)
        anchor = self._anchor
        if anchor is None:
            for group in old_siblings:
                _remove_group(scene.groups, group)
            scene.version += 1
            self._notify(viewport)
            self._siblings = []
            self._item_groups = []
            self._first_extra_groups = []
            self._last_items = []
            self._last_fingerprint = ""
            self._status(f"{len(old_siblings)} extra line(s) removed.")
            return
        command = _make_anchor_command(
            anchor, list(getattr(anchor, "children", None) or []),
            dict(getattr(anchor, "text3d", None) or {}),
            list(getattr(anchor, "children", None) or []),
            dict(getattr(anchor, "text3d", None) or {}),
            old_siblings, [], old_indices)
        self._apply_command(viewport, scene, command)
        self._siblings = []
        self._item_groups = []
        self._first_extra_groups = []
        self._last_items = [_copy_item(self._last_items[0])] if self._last_items else []
        self._last_fingerprint = ""
        self._status(f"{len(old_siblings)} extra line(s) removed. The anchor text stays.")


# ---------------------------------------------------------------------------
# Fallback dialog (only when the tray panel cannot be created)
# ---------------------------------------------------------------------------

class Markdown3DDialog(QDialog):
    """Floating dialog hosting the same panel widget.

    Used only when the side-tray panel could not be created, so
    the plugin still works.
    """

    def __init__(self, viewport, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Markdown 3D - IngeTrazo 0.6.4.2")
        try:
            self.setModal(False)
        except Exception:
            pass
        try:
            self.resize(520, 680)
        except Exception:
            pass
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.widget = Markdown3DWidget(viewport, parent=self)
        layout.addWidget(self.widget)

    def set_viewport(self, viewport):
        self.widget.set_viewport(viewport)

    def closeEvent(self, event):
        """Clear the module-level reference so a new dialog can open."""
        global _DIALOG
        _DIALOG = None
        try:
            super().closeEvent(event)
        except Exception:
            pass


# ---------------------------------------------------------------------------
# Registration in IngeTrazo
# ---------------------------------------------------------------------------

_APP = None
_PANEL = None
_DIALOG = None


def setup(app):
    """Create the side-tray panel. Never raises: a panel failure
    must not stop the plugin from loading - the menu entry falls
    back to the dialog.
    """
    global _APP, _PANEL
    _APP = app
    try:
        viewport = getattr(app, "viewport", None)
        widget = Markdown3DWidget(viewport, app=app)
        _PANEL = widget
        try:
            dock = app.add_panel("Markdown 3D", widget, name="markdown_3d")
            widget._dock = dock
        except Exception:
            widget._dock = None
        return widget
    except Exception:
        _PANEL = None
        return None


class Markdown3DTool(Tool):
    """Extensions menu entry: brings the Markdown 3D panel forward,
    or opens its dialog when the panel is unavailable."""

    name = "Markdown 3D"
    description = "Sync Markdown onto an existing 3D Text."
    uses_snap = False
    allow_inferences = False

    def on_activate(self, viewport):
        # Panel first: it lives in the side tray and stays there.
        if _PANEL is not None:
            try:
                if _APP is not None and getattr(_PANEL, "_dock", None) is not None:
                    _APP.show_panel(_PANEL._dock)
            except Exception:
                pass
            try:
                _PANEL.set_viewport(viewport)
                _PANEL.show()
                _PANEL.raise_()
            except Exception:
                pass
            try:
                viewport.flash_status("Markdown 3D panel opened.", 3000)
            except Exception:
                pass
            return
        # Fallback: the same controls in a floating dialog.
        global _DIALOG
        try:
            parent = viewport.window() if hasattr(viewport, "window") else None
        except Exception:
            parent = None
        if _DIALOG is not None:
            try:
                _DIALOG.set_viewport(viewport)
                _DIALOG.show()
                _DIALOG.raise_()
                _DIALOG.activateWindow()
                return
            except Exception:
                _DIALOG = None
        dialog = Markdown3DDialog(viewport, parent=parent)
        _DIALOG = dialog
        dialog.show()
        dialog.raise_()
        dialog.activateWindow()
        try:
            viewport.flash_status("Markdown 3D dialog opened.", 3000)
        except Exception:
            pass

    def on_deactivate(self, viewport):
        pass
