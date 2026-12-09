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
  however many dashes the source line carries. A line of ``===``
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

import hashlib
import json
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
    return [run for run in runs if run["text"]]


def _visible_len(text: str) -> int:
    """Characters that take width: combining marks (the strike
    line U+0336, for example) ride on the letter before them and
    take none."""
    return sum(1 for ch in text
               if not (0x0300 <= ord(ch) <= 0x036F))


def _merge_runs(runs: list[dict]) -> list[dict]:
    """Merge neighbouring runs that share a style, so a line does
    not become one group per word."""
    merged: list[dict] = []
    for run in runs:
        if (merged and merged[-1]["bold"] == run["bold"]
                and merged[-1]["italic"] == run["italic"]
                and merged[-1]["code"] == run["code"]
                and merged[-1]["strike"] == run["strike"]):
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
                        "strike": run["strike"]})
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
        width = float(line.naturalTextWidth())
        metrics = QFontMetricsF(qfont)
        extent = float(metrics.capHeight())
        if any(ch in text for ch in "gjpqyQ"):
            extent += float(metrics.descent())
        if extent <= 0:
            raise ValueError("no font extent")
        return width / extent
    except Exception:
        return _visible_len(text) * (0.85 if bold else 0.8)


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
    return ratio * float(height) * 1.05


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

        # Code fences ``` / ~~~ - lines inside are kept as written.
        if stripped.startswith("```") or stripped.startswith("~~~"):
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
    """A Markdown item's height, scaled from the anchor height."""
    if item["kind"] == "table_row":
        return float(body_height)
    if item["kind"] == "rule":
        # The row a rule sits in: half a body line of space, so
        # the bar does not crowd the lines around it.
        return float(body_height) * 0.5
    return float(body_height) * HEADING_HEIGHTS.get(item["level"], 1.0)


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


def _bar_scale(target: float, body_height: float, font: str) -> float:
    """How much one em dash must be stretched to make a bar
    ``target`` wide, at the rule's thin height.

    A bar is a single dash, not a row of dashes: one letter
    stretched along the text reads as one solid bar, instead of
    many little bars joined together.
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


def _item_zs(items: list[dict], base: dict, anchor_z: float,
             first_height: float) -> list[float]:
    """Base Z of every item after the first, stacked below the anchor.

    The gap under the anchor is set by the FIRST item's height, so
    a tall heading gets breathing room instead of crowding the
    line below it.
    """
    gap_factor = float(DEFAULT_SETTINGS["line_gap_factor"])
    zs = []
    cursor_z = float(anchor_z) - float(first_height) * gap_factor
    for item in items:
        if item.get("gap_before"):
            cursor_z -= 0.15
        height = _item_height(item, base["height"])
        cursor_z -= height
        zs.append(cursor_z)
        cursor_z -= height * gap_factor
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
                 local_y: float = 0.0) -> None:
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
    if x_scale != 1.0:
        matrix.scale(float(x_scale), 1.0, 1.0)
    for kid in list(getattr(group, "children", None) or []):
        try:
            kid.xform = QMatrix4x4(matrix)
        except Exception:
            pass


def _make_group(params: dict, name: str, frame, anchor_pos,
                local_x: float, local_z: float, x_scale: float = 1.0,
                local_y: float = 0.0, material: dict | None = None):
    """One 3D Text group from parameters, placed at
    (``local_x``, ``local_y``, ``local_z``) from the anchor's
    frame, with its letters stretched by ``x_scale`` along the
    text (a bar). ``material`` paints the container itself
    (``Group.material``), so a quote's field shows its colour;
    it is set only when the group accepts it, so an older
    IngeTrazo without that slot still gets the field, unpainted."""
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
                 float(x_scale), float(local_y))
    return group


def _item_group_specs(item: dict, base: dict, line_number: int,
                      table_rows: list[dict] | None = None) -> list:
    """``(params, local_x, name, z_off, x_scale, local_y,
    material)`` for each group an item needs.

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
        # in the gap below the row. One dash, stretched.
        bar_height = _rule_glyph_height(base["height"], base["font"])
        bar_target = ((_table_width(item, base, height, table_rows or [item])
                       + 0.5 * height) * BAR_LENGTH_FRACTION)
        bar_scale = _bar_scale(bar_target, base["height"], base["font"])
        gap = height * float(DEFAULT_SETTINGS["line_gap_factor"])
        specs.append(({
            "text": "\u2014",
            "font": base["font"],
            "bold": False,
            "italic": False,
            "height": bar_height,
            "thickness": base["thickness"],
        }, 0.0, f"{PREFIX} L{line_number:02d} B: bar",
            -(gap / 2.0) - bar_height / 2.0, bar_scale, 0.0, paint))
        return specs
    specs = []
    local_x = float(item.get("indent", 0)) * height * 0.6
    for si, seg in enumerate(item.get("segments") or []):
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
        seg_scale = (float(item.get("bar_scale", 1.0))
                     if item["kind"] == "rule" else 1.0)
        specs.append((params, local_x, name, z_off, seg_scale, 0.0, paint))
        local_x += _measure_width(seg["text"], glyph_height, params["font"],
                                  params["bold"], params["italic"])
    if item.get("bar_scale") and item["kind"] == "line":
        # The short bar under a # / ## title, in the gap below it.
        # Half the height of the other bars: the same dash drawn
        # at half the rule height, so it is stretched twice as far
        # to keep the same length.
        bar_height = _rule_glyph_height(base["height"], base["font"]) * 0.5
        gap = height * float(DEFAULT_SETTINGS["line_gap_factor"])
        specs.append(({
            "text": "\u2014",
            "font": base["font"],
            "bold": False,
            "italic": False,
            "height": bar_height,
            "thickness": base["thickness"],
        }, 0.0, f"{PREFIX} L{line_number:02d} B: bar",
            -(gap / 2.0) - bar_height / 2.0,
            float(item["bar_scale"]) * 2.0, 0.0, paint))
    if item.get("quote"):
        # The coloured field behind a quote: one full block,
        # stretched to cover the text (from the row's start to a
        # little past its end), sitting just behind the letters -
        # past the back face, so it shows through the gaps between
        # them instead of fighting their faces.
        _block_h, block_width = _field_block_metrics(
            glyph_height, base["font"])
        target = local_x + 0.15 * height
        field_scale = target / block_width if block_width > 0 else 1.0
        specs.append(({
            "text": "\u2588",
            "font": base["font"],
            "bold": False,
            "italic": False,
            "height": glyph_height,
            "thickness": base["thickness"],
        }, 0.0, f"{PREFIX} L{line_number:02d} F: field",
            0.0, field_scale,
            float(base["thickness"]) + 0.005, QUOTE_FIELD_MATERIAL))
    if (item["kind"] == "rule" and line_number == 1
            and float(item.get("bar_scale", 1.0)) > 1.0):
        # The rule IS the anchor row: the anchor itself carries
        # the first dash, and the stretched bar continues from
        # where it ends, so the row reads as one bar. The anchor's
        # own letters are never stretched - their matrix is the
        # frame the other lines are placed in.
        _glyph_h, dash_width = _rule_dash_metrics(
            base["height"], base["font"])
        bar_height = _rule_glyph_height(base["height"], base["font"])
        specs.append(({
            "text": "\u2014",
            "font": base["font"],
            "bold": False,
            "italic": False,
            "height": bar_height,
            "thickness": base["thickness"],
        }, dash_width, f"{PREFIX} L{line_number:02d} B: bar",
            z_off, float(item["bar_scale"]) - 1.0, 0.0, paint))
    return specs


def _item_visual_width(item: dict, base: dict, line_number: int,
                        table_rows: list[dict] | None = None) -> float:
    """How wide an item renders: the farthest right edge of its
    groups, from their positions and their font-measured widths.
    A quote's field is left out: it is sized FROM the text, so
    counting it would feed its own width back into the measure."""
    width = 0.0
    for params, local_x, name, _z_off, _x_scale, _local_y, _material in (
            _item_group_specs(item, base, line_number, table_rows)):
        if " F: field" in name:
            continue
        width = max(width, float(local_x) + _measure_width(
            params["text"], params["height"], params["font"],
            params["bold"], params["italic"]))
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
        if item["kind"] == "rule":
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
    for si, (params, local_x, name, z_off, x_scale, local_y,
             material) in enumerate(specs):
        if skip_first and si == 0:
            continue
        group = _make_group(params, name, frame, anchor_pos,
                            local_x, local_z + z_off, x_scale,
                            local_y, material)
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
    return out


def _item_group_positions(item: dict, base: dict, line_number: int,
                          table_rows: list[dict] | None = None) -> list:
    """``(local_x, z_off, x_scale, local_y, material)`` of each
    group an item needs, in order."""
    return [(local_x, z_off, x_scale, local_y, material)
            for _params, local_x, _name, z_off, x_scale, local_y,
            material in
            _item_group_specs(item, base, line_number, table_rows)]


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

    def _on_thickness_changed(self, value) -> None:
        if self._updating_controls:
            return
        try:
            self._thickness_override = float(value)
        except Exception:
            return
        self._reset_sync_state()
        self._status("Extruded depth set. Sync now to rebuild at that depth.")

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
        run of a line)."""
        specs = _item_group_specs(item, base, 1, table_rows)
        if specs:
            return dict(specs[0][0])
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
            t_parse = time.perf_counter()
            items = parse_markdown(text)
            phases["parse"] = time.perf_counter() - t_parse
            if not items:
                self._status("Markdown is empty - nothing to sync.")
                return

            # Rules and table bars are sized from the document:
            # bars are short, 5% of the longest line or of the
            # table, and # / ## titles get a bar too (see
            # _stretch_rules).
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
                               and self._first_extra_groups
                               and all(_contains_group(old_siblings, g)
                                       for g in self._first_extra_groups))
                if reuse_first:
                    first_extra = list(self._first_extra_groups)
                    if anchor_moved:
                        for group, (local_x, z_off, x_scale, local_y,
                                    _material) in zip(
                                first_extra, positions[1:]):
                            _place_group(group, sibling_frame, anchor_pos,
                                         local_x, 0.0 + z_off, x_scale,
                                         local_y)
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
            zs = _item_zs(items[1:], base, az, first_height)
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
                                        _material) in zip(
                                    groups, positions):
                                _place_group(group, sibling_frame, anchor_pos,
                                             local_x, local_z + z_off, x_scale,
                                             local_y)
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
