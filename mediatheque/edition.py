"""Which edition this copy of Mediatheque is.

The owner's copy has everything. An editor's copy has an `edition.json` next to
Mediatheque.command, made by Tools > Pack for Another Editor…:

    {"script": false, "suggest": false, "look": "modern", "updates": "owner/repo"}

    script    False leaves out the Script tool and everything only it uses (its projects,
              the Script Tutorial, Suggest): the copy is the Downloader, Screenshots and
              Credits. The editor's package doesn't even contain those files.
    suggest   False hides Suggest (Claude) everywhere, and the anthropic and keyring
              packages aren't loaded at all. (No Script means no Suggest either.)
    updates   The GitHub repository this copy updates itself from (Help > Check for Updates).
    look      "modern" for the macOS-style look (ui/theme_modern.py), otherwise the retro
              Windows 98 one (ui/theme_retro.py).

With no edition.json (the owner's copy), everything is on and the copy never updates itself.
"""
from __future__ import annotations

import json
import logging
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILE = ROOT / "edition.json"


def _load() -> dict:
    try:
        data = json.loads(FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):
        logging.getLogger("mediatheque").warning("Couldn't read %s; using the full edition", FILE)
        return {}


_data = _load()

EDITOR: bool = FILE.exists()                     # an editor's copy (made by Pack for Another Editor)
SCRIPT: bool = bool(_data.get("script", True))    # the Script tool, its projects and the Script Tutorial
SUGGEST: bool = SCRIPT and bool(_data.get("suggest", True))  # Suggest (Claude) on highlights
UPDATES: str = str(_data.get("updates") or "")    # "owner/repo" on GitHub, or "" for no updates
LOOK: str = "modern" if _data.get("look") == "modern" else "retro"  # how the app looks
