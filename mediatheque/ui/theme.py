"""Mediatheque's look, chosen by edition.json's "look":

    retro    the Windows 98 look (theme_retro.py, with chrome.py and sidebar.py): the owner's copy
    modern   a macOS-style look (theme_modern.py): the editors' copy

Both offer the same things to the rest of the app: apply_theme, make_icon, tool_icon and
ui_font, plus LOOK to tell them apart. The retro module also has its colors and bevel drawing,
which only retro-only parts of the app use.
"""
from __future__ import annotations

from .. import edition

LOOK = edition.LOOK

if LOOK == "modern":
    from .theme_modern import *  # noqa: F401,F403
    from .theme_modern import apply_theme, make_icon, tool_icon, ui_font  # noqa: F401
else:
    from .theme_retro import *  # noqa: F401,F403
    from .theme_retro import apply_theme, make_icon, tool_icon, ui_font  # noqa: F401
