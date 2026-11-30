"""The owner's own Tools menu items: Pack for Another Computer, Pack for Another Editor and Publish
Update. An editor's copy has none of them (this file isn't in the editors' package)."""
from __future__ import annotations

import os
import sys
from pathlib import Path

from PySide6.QtWidgets import QFileDialog, QMessageBox

from ..transfer import editor_zip_name, pack, pack_editor
from ..updates import update_repo
from .widgets import show_in_explorer


def _save_scripts(win) -> None:
    if win.script is not None:
        win.script.save_all()  # every open script project, on disk first


def pack_for_transfer(win) -> None:
    """Tools > Pack for Another Computer: the app and every script project in one zip."""
    name = "Mediatheque for Mac.zip" if sys.platform == "win32" else "Mediatheque transfer.zip"
    start = os.path.join(os.path.expanduser("~"), "Desktop", name)
    path, _ = QFileDialog.getSaveFileName(win, "Pack Mediatheque for another computer", start, "Zip files (*.zip)")
    if not path:
        return
    _save_scripts(win)
    try:
        n = pack(Path(path))
    except OSError as e:
        QMessageBox.warning(win, "Pack for Another Computer", f"Couldn't write the zip:\n\n{e}")
        return
    show_in_explorer(path)
    QMessageBox.information(
        win, "Pack for Another Computer",
        f"Packed Mediatheque and {n} script project{'s' if n != 1 else ''} into\n{path}\n\n"
        "Copy it to the other computer along with each video's project folder (BRoll, Screen Captures, "
        "Project Files…). MAC.md inside the zip says what to do next.")


def pack_for_editor(win) -> None:
    """Tools > Pack for Another Editor: the Downloader, Screenshots and Credits, and none of your data."""
    start = os.path.join(os.path.expanduser("~"), "Desktop", editor_zip_name())
    path, _ = QFileDialog.getSaveFileName(win, "Pack Mediatheque for another editor", start, "Zip files (*.zip)")
    if not path:
        return
    repo = update_repo(win.settings)
    try:
        names = pack_editor(Path(path), repo)
    except (OSError, ValueError) as e:
        QMessageBox.warning(win, "Pack for Another Editor", f"Couldn't make the package:\n\n{e}")
        return
    show_in_explorer(path)
    updates = (f"It updates itself from github.com/{repo} when you publish an update (Tools > Publish Update…)."
               if repo else "Updates aren't set up yet, so this copy won't update itself. Tools > Publish "
               "Update… sets them up; pack again after that.")
    QMessageBox.information(
        win, "Pack for Another Editor",
        f"Packed {len(names)} files into\n{path}\n\nIt has the Downloader, Screenshots and Credits (no Script "
        f"tool, no Suggest) and none of your projects, settings or patron lists. {updates}\n\nSend the editor "
        "the zip and say: unzip it into your home folder, then double-click Mediatheque.command. "
        "EDITOR_SETUP.md inside has the rest.")


def publish_update(win) -> None:
    """Tools > Publish Update…"""
    from .publish_ui import PublishDialog
    _save_scripts(win)
    PublishDialog(win.settings, win).exec()
