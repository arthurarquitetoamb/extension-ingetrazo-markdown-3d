# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Arthur and contributors.
"""Markdown 3D para IngeTrazo — v1.0.

Importa um bloco de notas em Markdown e o espelha na viewport como
Texto 3D nativo, uma linha por grupo.

Como funciona
------------
* Cada linha não vazia do Markdown vira UM grupo de Texto 3D nativo
  (``core.text3d.make_text_group``). O texto fica de pé por padrão:
  largura em +X, altura em +Z, espessura em -Y.
* As linhas são empilhadas de cima para baixo a partir de uma origem
  (X, Y, Z) configurável no painel.
* ``# Título`` fica maior e em negrito, ``##`` um pouco menor, listas
  ganham ``•``, citações ficam em itálico. Formatação inline
  (``**negrito**``, ``*itálico*``, ```código```, ``[texto](url)``)
  é removida para o 3D — o conteúdo permanece.
* Editar o Markdown — no editor do painel ou no arquivo .md externo,
  em outro aplicativo — sincroniza o 3D depois de um pequeno atraso
  (debounce). Cada sincronização é UM passo de desfazer (Ctrl+Z).
* Como as letras são geometria real (Mesh), a exportação nativa do
  IngeTrazo para GLB / glTF / OBJ / STL inclui os textos sem que o
  plugin precise exportar nada. O botão "Exportar GLB..." tenta usar
  o exportador nativo e, se ele não estiver disponível, orienta a
  usar Arquivo > Exportar no IngeTrazo.

Instalação
----------
Copie a pasta ``markdown_3d`` para a pasta de plugins do usuário e
reinicie o IngeTrazo:

* Linux:   ``~/.local/share/ingetrazo/plugins/``
* Windows: ``%APPDATA%\\ingetrazo\\plugins\\``
* ou: Extensões ▸ Abrir pasta de complementos

O painel "Markdown 3D" aparece na bandeja lateral e a ferramenta
"Markdown 3D" aparece no menu Extensões.

Alvo: IngeTrazo 0.6.x, Extension API 2. A API de plugins ainda é
0.x e pode mudar entre versões menores — fixe a versão do IngeTrazo
se for usar isto em produção.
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
    from PySide6.QtGui import QMatrix4x4
    from PySide6.QtWidgets import (
        QCheckBox,
        QDoubleSpinBox,
        QFileDialog,
        QGroupBox,
        QHBoxLayout,
        QLabel,
        QLineEdit,
        QPlainTextEdit,
        QPushButton,
        QVBoxLayout,
        QWidget,
    )
except Exception:  # pragma: no cover - fora do IngeTrazo / testes
    QFileSystemWatcher = None
    Qt = None
    QTimer = None
    QMatrix4x4 = None
    QCheckBox = QDoubleSpinBox = QFileDialog = QGroupBox = None
    QHBoxLayout = QLabel = QLineEdit = QPlainTextEdit = None
    QPushButton = QVBoxLayout = QWidget = object

try:
    from tools.base import Tool
except Exception:  # pragma: no cover
    class Tool:  # tipo: ignore[no-redef]
        name = ""
        description = ""

        def on_activate(self, viewport):
            pass

        def on_deactivate(self, viewport):
            pass

try:
    from core.history import Command
except Exception:  # pragma: no cover
    class Command:  # tipo: ignore[no-redef]
        def do(self, scene):
            pass

        def undo(self, scene):
            pass

try:
    from core.text3d import make_text_group, text_params
except Exception:  # pragma: no cover
    make_text_group = None
    text_params = None


PLUGIN_KEY = "markdown_3d"
PREFIX = "MD3D"

DEFAULT_SETTINGS = {
    "body_height": 0.25,
    "h1_height": 0.50,
    "h2_height": 0.38,
    "h3_height": 0.30,
    "thickness": 0.05,
    "line_gap_factor": 0.35,
    "font": "",
    "bold_headings": True,
    "wrap_chars": 56,
    "origin_x": 0.0,
    "origin_y": 0.0,
    "origin_z": 0.0,
}


# ---------------------------------------------------------------------------
# Markdown -> linhas (stdlib puro, testável sem Qt / sem IngeTrazo)
# ---------------------------------------------------------------------------

def _clean_inline(text: str) -> str:
    """Remove a marcação inline, mantendo só o conteúdo legível."""
    t = (text or "").strip()
    # ![alt](url) -> alt ; [texto](url) -> texto ; [texto][ref] -> texto
    t = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"\[([^\]]+)\]\[[^\]]*\]", r"\1", t)
    t = re.sub(r"`([^`]*)`", r"\1", t)
    t = t.replace("**", "").replace("__", "")
    t = re.sub(r"\*([^*]+)\*", r"\1", t)
    t = re.sub(r"_([^_]+)_", r"\1", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def _wrap_text(text: str, width: int) -> list[str]:
    """Quebra uma linha longa em pedaços, sem cortar palavras."""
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


def parse_markdown(text: str, settings: dict | None = None) -> list[dict]:
    """Converte Markdown em uma lista de linhas para o 3D.

    Cada item: ``{"text", "level", "height", "bold", "italic",
    "gap_before"}``. ``level``: 0 = corpo, 1/2/3 = títulos.
    Linhas vazias viram um espaço extra antes da próxima linha.
    Blocos de código e front matter são ignorados.
    """
    s = dict(DEFAULT_SETTINGS)
    if settings:
        s.update({k: v for k, v in settings.items() if k in s})

    out: list[dict] = []
    in_code = False
    in_front = False
    front_checked = False
    pending_blank = False

    for raw in (text or "").replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        stripped = raw.strip()

        # Front matter (--- ... ---) só no início do arquivo.
        if not front_checked:
            front_checked = True
            if stripped == "---":
                in_front = True
                continue
        elif in_front:
            if stripped == "---":
                in_front = False
            continue

        # Blocos de código ``` / ~~~
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_code = not in_code
            continue
        if in_code:
            continue

        if not stripped:
            pending_blank = True
            continue
        if stripped in ("---", "***", "___", "- - -"):
            continue

        level = 0
        bold = False
        italic = False
        content = stripped

        heading = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if heading:
            level = len(heading.group(1))
            content = heading.group(2)
            bold = bool(s.get("bold_headings", True))
        else:
            bullet = re.match(r"^(?:[-*+]\s+|\d+[.)]\s+)(.*)$", stripped)
            if bullet:
                content = bullet.group(1)
                # - [ ] tarefa / - [x] feita
                if content.startswith("[ ] "):
                    content = "☐ " + content[4:]
                elif content.lower().startswith("[x] "):
                    content = "☑ " + content[4:]
                else:
                    content = "• " + content
            elif stripped.startswith(">"):
                content = stripped.lstrip(">").strip()
                italic = True

        if "**" in content or "__" in content:
            bold = True
        if re.search(r"(^|\s)\*[^*]+\*(\s|$)", content):
            italic = True

        clean = _clean_inline(content)
        if not clean:
            pending_blank = True
            continue

        if level == 1:
            height = float(s["h1_height"])
        elif level == 2:
            height = float(s["h2_height"])
        elif level >= 3:
            height = float(s["h3_height"])
        else:
            height = float(s["body_height"])

        for i, chunk in enumerate(_wrap_text(clean, int(s["wrap_chars"]))):
            out.append({
                "text": chunk,
                "level": level,
                "height": height,
                "bold": bool(bold),
                "italic": bool(italic),
                "gap_before": bool(pending_blank and i == 0),
            })
        pending_blank = False

    return out


# ---------------------------------------------------------------------------
# Linhas -> grupos de Texto 3D
# ---------------------------------------------------------------------------

def _fallback_text_params(text, font="", bold=True, italic=False,
                          height=0.25, thickness=0.05) -> dict:
    return {
        "text": str(text), "font": str(font or ""), "bold": bool(bold),
        "italic": bool(italic), "height": float(height),
        "thickness": float(thickness),
    }


def _place_group(group, x: float, y: float, z: float) -> None:
    """Posiciona um grupo de Texto 3D pela translação das letras.

    Só as letras-filhas recebem a matriz. É o que
    ``core.text3d.rebuild_text_group`` usa como referência de posição
    (``text_frame`` lê a matriz da primeira letra), então definir
    também a matriz do contêiner arriscaria aplicar a translação
    duas vezes.
    """
    if QMatrix4x4 is None:
        return
    matrix = QMatrix4x4()
    matrix.translate(float(x), float(y), float(z))
    for kid in list(getattr(group, "children", None) or []):
        try:
            kid.xform = QMatrix4x4(matrix)
        except Exception:
            pass


def build_groups(lines: list[dict], origin=(0.0, 0.0, 0.0),
                 settings: dict | None = None) -> list:
    """Cria os grupos de Texto 3D, empilhados de cima para baixo."""
    if make_text_group is None:
        raise RuntimeError(
            "core.text3d não está disponível nesta versão do IngeTrazo. "
            "Verifique a versão (alvo: 0.6.x)."
        )
    s = dict(DEFAULT_SETTINGS)
    if settings:
        s.update({k: v for k, v in settings.items() if k in s})

    ox, oy, oz = (float(origin[0]), float(origin[1]), float(origin[2]))
    gap_factor = float(s["line_gap_factor"])

    # Altura total do bloco, para a primeira linha começar no topo.
    total = 0.0
    for line in lines:
        total += float(line["height"])
        total += float(line["height"]) * gap_factor
        if line.get("gap_before"):
            total += 0.15
    if lines:
        total -= float(lines[-1]["height"]) * gap_factor

    groups = []
    cursor_z = oz + total
    for idx, line in enumerate(lines):
        if line.get("gap_before"):
            cursor_z -= 0.15
        cursor_z -= float(line["height"])
        z = cursor_z
        params = (
            text_params(line["text"], s.get("font", ""), bool(line["bold"]),
                        bool(line["italic"]), float(line["height"]),
                        float(s["thickness"]))
            if text_params is not None
            else _fallback_text_params(line["text"], s.get("font", ""),
                                       bool(line["bold"]), bool(line["italic"]),
                                       float(line["height"]),
                                       float(s["thickness"]))
        )
        group = make_text_group(params)
        if group is None:
            continue
        group.name = f"{PREFIX} L{idx + 1:02d}: {line['text'][:24]}"
        _place_group(group, ox, oy, z)
        groups.append(group)
        cursor_z -= float(line["height"]) * gap_factor
    return groups


def _find_md_groups(scene) -> list:
    """Grupos deste plugin na cena, na ordem das linhas."""
    found = []
    for group in list(getattr(scene, "groups", []) or []):
        name = getattr(group, "name", "") or ""
        if name.startswith(PREFIX + " "):
            found.append(group)

    def _key(group):
        m = re.match(r"MD3D L(\d+):", getattr(group, "name", "") or "")
        return int(m.group(1)) if m else 999

    found.sort(key=_key)
    return found


class ReplaceMarkdownGroupsCommand(Command):
    """Troca o bloco Markdown antigo pelo novo em UM passo de desfazer.

    Não usamos ``SnapshotImport`` aqui de propósito: ele só lembra os
    grupos ADICIONADOS — os grupos removidos não voltariam no Ctrl+Z.
    Este comando lembra os dois lados.
    """

    def __init__(self, old_groups, new_groups, old_indices=None):
        self.old_groups = list(old_groups)
        self.new_groups = list(new_groups)
        self.old_indices = (
            list(old_indices) if old_indices is not None
            else list(range(len(self.old_groups)))
        )

    def do(self, scene):
        for group in self.old_groups:
            if group in scene.groups:
                scene.groups.remove(group)
            try:
                scene.selection.discard(group)
            except Exception:
                pass
        for group in self.new_groups:
            if group not in scene.groups:
                scene.groups.append(group)
        scene.version += 1

    def undo(self, scene):
        for group in self.new_groups:
            if group in scene.groups:
                scene.groups.remove(group)
            try:
                scene.selection.discard(group)
            except Exception:
                pass
        for idx, group in sorted(zip(self.old_indices, self.old_groups)):
            if group not in scene.groups:
                pos = min(max(int(idx), 0), len(scene.groups))
                scene.groups.insert(pos, group)
        scene.version += 1



# ---------------------------------------------------------------------------
# Painel lateral
# ---------------------------------------------------------------------------

class MarkdownPanel(QWidget):
    """Editor Markdown + controles, na bandeja lateral do IngeTrazo."""

    def __init__(self, app):
        super().__init__()
        self.app = app
        self.source_path = ""
        self._last_fingerprint = ""
        self._last_file_sig = None
        self._syncing = False
        self._setting_text = False
        self._writing_file = False
        self._loading_ui = False
        self._dock = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(6)

        # --- arquivo ---
        file_box = QGroupBox("Arquivo Markdown")
        file_layout = QVBoxLayout(file_box)
        self.path_edit = QLineEdit()
        self.path_edit.setReadOnly(True)
        self.path_edit.setPlaceholderText("Nenhum arquivo vinculado")
        file_layout.addWidget(self.path_edit)
        file_buttons = QHBoxLayout()
        self.open_btn = QPushButton("Abrir .md…")
        self.open_btn.clicked.connect(self.open_file)
        self.reload_btn = QPushButton("Recarregar")
        self.reload_btn.clicked.connect(self._reload_file)
        file_buttons.addWidget(self.open_btn)
        file_buttons.addWidget(self.reload_btn)
        file_layout.addLayout(file_buttons)
        layout.addWidget(file_box)

        # --- editor ---
        layout.addWidget(QLabel("Markdown (edite aqui — o 3D acompanha)"))
        self.editor = QPlainTextEdit()
        self.editor.setPlaceholderText(
            "# Título do bloco\n\nUma linha de texto.\n\n- item da lista\n- outro item"
        )
        self.editor.textChanged.connect(self._on_editor_text_changed)
        layout.addWidget(self.editor, 1)

        # --- estilo / posição ---
        style_box = QGroupBox("Texto 3D")
        style_layout = QVBoxLayout(style_box)

        def _spin(label, key, minimum, maximum, step, value):
            row = QHBoxLayout()
            row.addWidget(QLabel(label))
            spin = QDoubleSpinBox()
            spin.setRange(minimum, maximum)
            spin.setSingleStep(step)
            spin.setValue(value)
            spin.setSuffix(" m")
            spin.valueChanged.connect(self._on_settings_changed)
            row.addWidget(spin)
            style_layout.addLayout(row)
            return spin

        self.height_spin = _spin("Altura do corpo", "body_height",
                                 0.05, 1.0, 0.05, 0.25)
        self.thickness_spin = _spin("Espessura", "thickness",
                                    0.0, 0.20, 0.01, 0.05)
        self.origin_x_spin = _spin("Origem X", "origin_x",
                                   -100.0, 100.0, 0.5, 0.0)
        self.origin_y_spin = _spin("Origem Y", "origin_y",
                                   -100.0, 100.0, 0.5, 0.0)
        self.origin_z_spin = _spin("Origem Z", "origin_z",
                                   -100.0, 100.0, 0.5, 0.0)
        layout.addWidget(style_box)

        # --- opções ---
        self.auto_sync_check = QCheckBox("Sincronizar automaticamente")
        self.auto_sync_check.setChecked(True)
        self.auto_sync_check.stateChanged.connect(self._on_settings_changed)
        layout.addWidget(self.auto_sync_check)
        self.save_file_check = QCheckBox("Salvar no arquivo .md ao editar aqui")
        self.save_file_check.setChecked(True)
        layout.addWidget(self.save_file_check)

        # --- ações ---
        actions = QHBoxLayout()
        self.sync_btn = QPushButton("Sincronizar agora")
        self.sync_btn.clicked.connect(lambda: self._sync(force=True))
        self.remove_btn = QPushButton("Remover textos 3D")
        self.remove_btn.clicked.connect(self._remove_all)
        actions.addWidget(self.sync_btn)
        actions.addWidget(self.remove_btn)
        layout.addLayout(actions)

        self.export_btn = QPushButton("Exportar GLB…")
        self.export_btn.clicked.connect(self._export_glb)
        layout.addWidget(self.export_btn)

        self.status_label = QLabel("Abra um .md ou escreva no editor.")
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)

        # --- vigilância do arquivo externo + debounce ---
        self._debounce = None
        self._watcher = None
        self._poll_timer = None
        if QTimer is not None:
            self._debounce = QTimer(self)
            self._debounce.setSingleShot(True)
            self._debounce.setInterval(700)
            self._debounce.timeout.connect(self._sync_from_editor)
            self._poll_timer = QTimer(self)
            self._poll_timer.setInterval(2000)
            self._poll_timer.timeout.connect(self._check_external_file)
            self._poll_timer.start()
        if QFileSystemWatcher is not None:
            try:
                self._watcher = QFileSystemWatcher(self)
                self._watcher.fileChanged.connect(self._on_watched_file_changed)
            except Exception:
                self._watcher = None

    # -- helpers ---------------------------------------------------------
    def _status(self, message: str) -> None:
        try:
            self.status_label.setText(message)
        except Exception:
            pass

    def _settings_from_ui(self) -> dict:
        return {
            "body_height": float(self.height_spin.value()),
            "h1_height": float(self.height_spin.value()) * 2.0,
            "h2_height": float(self.height_spin.value()) * 1.5,
            "h3_height": float(self.height_spin.value()) * 1.2,
            "thickness": float(self.thickness_spin.value()),
            "line_gap_factor": float(DEFAULT_SETTINGS["line_gap_factor"]),
            "font": str(DEFAULT_SETTINGS["font"]),
            "bold_headings": True,
            "wrap_chars": int(DEFAULT_SETTINGS["wrap_chars"]),
            "origin_x": float(self.origin_x_spin.value()),
            "origin_y": float(self.origin_y_spin.value()),
            "origin_z": float(self.origin_z_spin.value()),
        }

    def _viewport_and_scene(self):
        try:
            viewport = self.app.viewport
            scene = self.app.scene
            return viewport, scene
        except Exception:
            return None, None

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

    # -- arquivo ---------------------------------------------------------
    def _file_signature(self, path):
        try:
            st = os.stat(path)
            return (st.st_mtime_ns, st.st_size)
        except Exception:
            return None

    def open_file(self) -> None:
        if QFileDialog is None:
            self._status("Diálogo de arquivo indisponível nesta versão.")
            return
        path, _ = QFileDialog.getOpenFileName(
            self, "Abrir Markdown", "", "Markdown (*.md *.markdown);;Todos (*)")
        if not path:
            return
        self._link_file(path)

    def _link_file(self, path: str) -> None:
        try:
            text = Path(path).read_text(encoding="utf-8")
        except Exception as exc:
            self._status(f"Não consegui ler {path}: {exc}")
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
        self._save_document_data()
        self._sync(force=True, write_back=False)
        self._status(f"Vinculado: {Path(path).name} — edite aqui ou no arquivo.")

    def _reload_file(self) -> None:
        if not self.source_path:
            self._status("Nenhum arquivo vinculado.")
            return
        self._last_file_sig = None
        self._check_external_file()

    def _on_watched_file_changed(self, path: str) -> None:
        # Editores que salvam por substituição removem o arquivo do
        # watcher; o polling de 2 s cobre esse caso.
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
            self._status(f"Arquivo mudou, mas não consegui reler: {exc}")
            return
        if text == self.editor.toPlainText():
            return
        self._setting_text = True
        try:
            self.editor.setPlainText(text)
        finally:
            self._setting_text = False
        self._sync(force=True, write_back=False)
        self._status(f"Arquivo externo mudou — 3D atualizado ({time.strftime('%H:%M:%S')}).")

    def _write_file(self, text: str) -> None:
        if not self.source_path:
            return
        self._writing_file = True
        try:
            Path(self.source_path).write_text(text, encoding="utf-8")
            self._last_file_sig = self._file_signature(self.source_path)
        except Exception as exc:
            self._status(f"Não consegui salvar no .md: {exc}")
        finally:
            self._writing_file = False

    def _save_document_data(self) -> None:
        """Guarda vínculo + ajustes no .igz (não o texto em si).

        Chamado só em ações explícitas (abrir arquivo), porque cada
        chamada é um passo de desfazer no documento.
        """
        try:
            settings = self._settings_from_ui()
            self.app.set_document_data({
                "source_path": self.source_path,
                "body_height": settings["body_height"],
                "thickness": settings["thickness"],
                "origin": [settings["origin_x"], settings["origin_y"],
                           settings["origin_z"]],
            })
        except Exception:
            pass

    def refresh_from_document(self) -> None:
        """Outro documento veio para a frente: restaura vínculo/ajustes."""
        try:
            data = self.app.document_data({}) or {}
        except Exception:
            return
        if not isinstance(data, dict) or not data:
            return
        self._loading_ui = True
        try:
            if data.get("body_height") is not None:
                self.height_spin.setValue(float(data["body_height"]))
            if data.get("thickness") is not None:
                self.thickness_spin.setValue(float(data["thickness"]))
            origin = data.get("origin") or [0.0, 0.0, 0.0]
            self.origin_x_spin.setValue(float(origin[0]))
            self.origin_y_spin.setValue(float(origin[1]))
            self.origin_z_spin.setValue(float(origin[2]))
            source = data.get("source_path") or ""
            if source and source != self.source_path:
                if os.path.isfile(source):
                    # Só restaura o vínculo e o texto no painel, sem
                    # sincronizar sozinho: trocar de documento não deve
                    # criar um passo de desfazer nem recriar geometria.
                    try:
                        text = Path(source).read_text(encoding="utf-8")
                    except Exception:
                        text = ""
                    self.source_path = str(source)
                    self.path_edit.setText(str(source))
                    self._last_file_sig = self._file_signature(source)
                    if self._watcher is not None:
                        try:
                            self._watcher.addPath(str(source))
                        except Exception:
                            pass
                    self._setting_text = True
                    try:
                        self.editor.setPlainText(text)
                    finally:
                        self._setting_text = False
                    self._status("Documento reaberto — clique em “Sincronizar agora” para reconstruir o bloco a partir do .md.")
                else:
                    self.source_path = str(source)
                    self.path_edit.setText(str(source))
                    self._status(
                        "Documento reaberto, mas o .md não foi encontrado. "
                        "Os textos 3D já salvos no .igz continuam na cena; "
                        "relink o arquivo para voltar a sincronizar.")
        finally:
            self._loading_ui = False

    # -- edição / sincronização ------------------------------------------
    def _on_editor_text_changed(self) -> None:
        if self._setting_text or self._loading_ui:
            return
        if not self.auto_sync_check.isChecked():
            self._status("Auto-sync desligado — use “Sincronizar agora”.")
            return
        if self._debounce is not None:
            self._debounce.start()

    def _on_settings_changed(self, *_args) -> None:
        if self._loading_ui:
            return
        if not self.auto_sync_check.isChecked():
            return
        if self._debounce is not None:
            self._debounce.start()

    def _sync_from_editor(self) -> None:
        self._sync(write_back=True)

    def _sync(self, force: bool = False, write_back: bool = False) -> None:
        if self._syncing:
            return
        text = self.editor.toPlainText()
        settings = self._settings_from_ui()
        fingerprint = hashlib.sha256(
            (text + "|" + json.dumps(settings, sort_keys=True)).encode("utf-8")
        ).hexdigest()
        if not force and fingerprint == self._last_fingerprint:
            return

        viewport, scene = self._viewport_and_scene()
        if scene is None or viewport is None:
            self._status("Sem documento aberto no IngeTrazo.")
            return

        self._syncing = True
        try:
            lines = parse_markdown(text, settings)
            try:
                new_groups = build_groups(
                    lines,
                    origin=(settings["origin_x"], settings["origin_y"],
                            settings["origin_z"]),
                    settings=settings,
                )
            except RuntimeError as exc:
                self._status(str(exc))
                return
            except Exception as exc:
                self._status(f"Não consegui gerar o Texto 3D: {exc}")
                return

            old_groups = _find_md_groups(scene)
            old_indices = [scene.groups.index(g) for g in old_groups
                           if g in scene.groups]
            command = ReplaceMarkdownGroupsCommand(
                old_groups, new_groups, old_indices)
            history = getattr(viewport, "history", None)
            if history is not None and hasattr(history, "execute"):
                try:
                    history.execute(command)
                except Exception as exc:
                    self._status(f"Não consegui aplicar no modelo: {exc}")
                    return
            else:
                # Sem histórico: aplica direto (sem desfazer).
                command.do(scene)
                self._status("Sincronizado sem histórico de desfazer.")
                return
            self._notify(viewport)
            self._last_fingerprint = fingerprint
            if write_back and self.save_file_check.isChecked() and self.source_path:
                self._write_file(text)
            if not lines:
                self._status("Markdown vazio — textos 3D removidos.")
            else:
                self._status(
                    f"{len(lines)} linha(s) • {len(new_groups)} grupo(s) 3D "
                    f"• atualizado às {time.strftime('%H:%M:%S')}. "
                    "Ctrl+Z desfaz esta sincronização.")
        finally:
            self._syncing = False

    def _remove_all(self) -> None:
        viewport, scene = self._viewport_and_scene()
        if scene is None or viewport is None:
            self._status("Sem documento aberto no IngeTrazo.")
            return
        old_groups = _find_md_groups(scene)
        if not old_groups:
            self._status("Não há textos Markdown 3D na cena.")
            return
        old_indices = [scene.groups.index(g) for g in old_groups
                       if g in scene.groups]
        command = ReplaceMarkdownGroupsCommand(old_groups, [], old_indices)
        history = getattr(viewport, "history", None)
        if history is not None and hasattr(history, "execute"):
            history.execute(command)
        else:
            command.do(scene)
        self._notify(viewport)
        self._last_fingerprint = ""
        self._status(f"{len(old_groups)} grupo(s) 3D removido(s). O Markdown continua no painel.")

    # -- exportação --------------------------------------------------------
    def _export_glb(self) -> None:
        if QFileDialog is None:
            self._status("Diálogo de arquivo indisponível nesta versão.")
            return
        _viewport, scene = self._viewport_and_scene()
        if scene is None:
            self._status("Sem documento aberto no IngeTrazo.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Exportar GLB", "markdown-3d.glb", "GLB (*.glb)")
        if not path:
            return
        try:
            from formats.gltf import save_glb
            save_glb(scene, path)
            self._status(f"GLB exportado: {path}")
        except Exception as exc:
            self._status(
                "Não consegui exportar por aqui "
                f"({exc}). Use a exportação nativa: Arquivo > Exportar > "
                "glTF/GLB — os textos 3D são geometria normal e entram no GLB.")


# ---------------------------------------------------------------------------
# Registro no IngeTrazo
# ---------------------------------------------------------------------------

_APP = None
_PANEL = None


def setup(app):
    """Chamado uma vez, quando a janela principal é construída."""
    global _APP, _PANEL
    _APP = app
    try:
        api_version = getattr(app, "api_version", 2)
        if api_version not in (1, 2):
            print(f"[markdown_3d] API de extensão {api_version} não testada; tentando mesmo assim.")
    except Exception:
        pass

    panel = MarkdownPanel(app)
    _PANEL = panel
    try:
        dock = app.add_panel("Markdown 3D", panel, name="markdown_3d")
        panel._dock = dock
    except Exception as exc:
        panel._status(f"Não consegui criar o painel: {exc}")
    try:
        if hasattr(app, "on_document_changed"):
            app.on_document_changed(panel.refresh_from_document)
    except Exception:
        pass
    return panel


class Markdown3DTool(Tool):
    """Entrada no menu Extensões: traz o painel para a frente."""

    name = "Markdown 3D"
    description = "Importa Markdown como Texto 3D e mantém sincronizado."

    def on_activate(self, viewport):
        panel = _PANEL
        if panel is not None and _APP is not None:
            try:
                if getattr(panel, "_dock", None) is not None:
                    _APP.show_panel(panel._dock)
            except Exception:
                pass
            try:
                panel.show()
                panel.raise_()
            except Exception:
                pass
        else:
            try:
                viewport.flash_status(
                    "Markdown 3D: painel não inicializado. Reinicie o IngeTrazo.",
                    4000,
                )
            except Exception:
                pass

    def on_deactivate(self, viewport):
        pass
