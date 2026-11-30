"""Modern look: macOS-style, minimal (the editors' copy).

The principles, in short:
- The Mac's own window and menu bar (main_window.py), the system font (San Francisco),
  and light or dark mode following the Mac's setting, switching live.
- A Finder-style sidebar: line icons in the accent color, a rounded highlight on the
  current tool.
- Grouped panels, as in System Settings: a light gray window, sections as white rounded
  panels with a small header above each, lists set straight into their panel with hairline
  rows.
- One accent color (system blue), used for the main button on each page and for focus and
  progress. Everything else is quiet: hairline borders, no shadows, no gradients.

Built on Qt's Fusion style plus a style sheet, so it looks the same everywhere and needs no
image files: the few pictures a style sheet needs (dropdown chevrons) are drawn once at start.
"""
from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, QSize, Qt, Signal
from PySide6.QtGui import (
    QColor, QFont, QFontDatabase, QGuiApplication, QIcon, QImage, QLinearGradient, QPainter, QPainterPath,
    QPalette, QPen, QPixmap,
)
from PySide6.QtWidgets import (
    QAbstractButton, QApplication, QButtonGroup, QProxyStyle, QStyle, QStyleFactory, QVBoxLayout, QWidget,
)

IS_MAC = sys.platform == "darwin"

# -- Colors ---------------------------------------------------------------------------------
# macOS's own system colors, light and dark.

LIGHT = {
    "window": "#f5f5f7", "panel": "#ffffff", "sidebar": "#ebebee", "sidebar_line": "#d9d9dd",
    "text": "#1d1d1f", "secondary": "#6e6e73", "tertiary": "#a1a1a6",
    "border": "#e2e2e6", "separator": "#ececef", "field": "#ffffff", "field_border": "#d2d2d7",
    "button": "#ffffff", "button_border": "#d2d2d7", "button_hover": "#f5f5f7", "button_pressed": "#e8e8ed",
    "disabled_text": "#b0b0b5", "selection": "#dcdce1", "hover": "#e2e2e7",
    "accent": "#007aff", "accent_hover": "#0a6fe6", "accent_pressed": "#0062cc", "accent_soft": "#cce4ff",
    "track": "#e5e5ea", "scroll": "#c7c7cc", "tooltip": "#ffffff",
    "green": "#248a3d", "red": "#d70015", "orange": "#c93400", "tip": "#fff8e0",
}
DARK = {
    "window": "#1e1e1e", "panel": "#2a2a2c", "sidebar": "#252527", "sidebar_line": "#38383a",
    "text": "#f5f5f7", "secondary": "#a1a1a6", "tertiary": "#6e6e73",
    "border": "#38383a", "separator": "#3a3a3c", "field": "#1c1c1e", "field_border": "#48484a",
    "button": "#3a3a3c", "button_border": "#48484a", "button_hover": "#444446", "button_pressed": "#505052",
    "disabled_text": "#636366", "selection": "#3a3a3c", "hover": "#323234",
    "accent": "#0a84ff", "accent_hover": "#2491ff", "accent_pressed": "#0070e0", "accent_soft": "#0a3d73",
    "track": "#3a3a3c", "scroll": "#5a5a5e", "tooltip": "#2c2c2e",
    "green": "#30d158", "red": "#ff453a", "orange": "#ff9f0a", "tip": "#3a3524",
}
T: dict[str, str] = dict(LIGHT)  # the colors in use now


def is_dark() -> bool:
    app = QGuiApplication.instance()
    return bool(app) and app.styleHints().colorScheme() == Qt.ColorScheme.Dark


def color(name: str) -> QColor:
    return QColor(T[name])


# -- Type -----------------------------------------------------------------------------------

def _scale() -> float:
    """The rest of the app gives sizes as Windows points around 10. The Mac's own text size is
    13 (San Francisco); Windows' is 9 (Segoe UI)."""
    return 1.3 if IS_MAC else 0.9 if sys.platform == "win32" else 1.0


def ui_font(point_size: float = 10, bold: bool = False) -> QFont:
    if IS_MAC:
        font = QFontDatabase.systemFont(QFontDatabase.GeneralFont)  # San Francisco
    else:
        families = set(QFontDatabase.families())
        font = QFont(next((f for f in ("Segoe UI Variable Text", "Segoe UI", "Inter") if f in families), ""))
    font.setPointSizeF(point_size * _scale())
    font.setWeight(QFont.DemiBold if bold else QFont.Normal)
    return font


def _px(points: float) -> int:
    """A size in the style sheet, in step with the text."""
    return round(points * _scale() * (1 if IS_MAC else 96 / 72 if sys.platform == "win32" else 1.33))


# -- Icons: SF Symbols-style line drawings ---------------------------------------------------------

def draw_glyph(p: QPainter, key: str, r: QRectF, c: QColor) -> None:
    """A tool's icon, drawn in r (square) in color c."""
    p.save()
    p.setRenderHint(QPainter.Antialiasing)
    s = r.width()
    pen = QPen(c, max(1.2, s * 0.085), Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.NoBrush)
    x, y = r.x(), r.y()

    def pt(fx: float, fy: float) -> QPointF:
        return QPointF(x + fx * s, y + fy * s)

    if key == "downloader":  # arrow.down.circle
        p.drawEllipse(QRectF(x + s * 0.06, y + s * 0.06, s * 0.88, s * 0.88))
        p.drawLine(pt(0.5, 0.27), pt(0.5, 0.70))
        path = QPainterPath(pt(0.31, 0.52))
        path.lineTo(pt(0.5, 0.71))
        path.lineTo(pt(0.69, 0.52))
        p.drawPath(path)
    elif key == "screenshots":  # camera.viewfinder
        for (cx, cy, dx, dy) in ((0.08, 0.08, 1, 1), (0.92, 0.08, -1, 1), (0.08, 0.92, 1, -1), (0.92, 0.92, -1, -1)):
            path = QPainterPath(pt(cx, cy + dy * 0.24))
            path.lineTo(pt(cx, cy))
            path.lineTo(pt(cx + dx * 0.24, cy))
            p.drawPath(path)
        p.drawRoundedRect(QRectF(x + s * 0.27, y + s * 0.35, s * 0.46, s * 0.34), s * 0.06, s * 0.06)
        p.drawEllipse(pt(0.5, 0.52), s * 0.085, s * 0.085)
    elif key == "credits":  # list.bullet
        p.setBrush(c)
        for fy in (0.24, 0.5, 0.76):
            p.drawEllipse(pt(0.13, fy), s * 0.055, s * 0.055)
        p.setBrush(Qt.NoBrush)
        for fy in (0.24, 0.5, 0.76):
            p.drawLine(pt(0.34, fy), pt(0.9, fy))
    else:  # "script" and anything else: doc.text
        p.drawRoundedRect(QRectF(x + s * 0.18, y + s * 0.06, s * 0.64, s * 0.88), s * 0.1, s * 0.1)
        for fy in (0.32, 0.5, 0.68):
            p.drawLine(pt(0.33, fy), pt(0.67 if fy < 0.6 else 0.55, fy))
    p.restore()


def tool_icon(key: str) -> QIcon:
    icon = QIcon()
    for size in (16, 18, 32, 36, 54):
        img = QImage(size, size, QImage.Format_ARGB32_Premultiplied)
        img.fill(Qt.transparent)
        p = QPainter(img)
        draw_glyph(p, key, QRectF(1, 1, size - 2, size - 2), color("accent"))
        p.end()
        icon.addPixmap(QPixmap.fromImage(img))
    return icon


def app_image(size: int) -> QImage:
    """Mediatheque's app icon: a blue rounded square (the macOS icon shape and grid) with a
    white play screen. Drawn as an image, so it can be made away from the screen (packing)."""
    img = QImage(size, size, QImage.Format_ARGB32_Premultiplied)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    inset = size * 100 / 1024  # macOS icons sit on an 824-pixel body in a 1024 canvas
    body = QRectF(inset, inset, size - 2 * inset, size - 2 * inset)
    if size >= 64:  # a soft drop shadow, as the Dock draws under every icon
        for i, a in enumerate((18, 12, 7)):
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(0, 0, 0, a))
            off = size * 0.006 * (i + 1)
            p.drawRoundedRect(body.translated(0, size * 0.01 + off), body.width() * 0.225, body.width() * 0.225)
    g = QLinearGradient(body.topLeft(), body.bottomLeft())
    g.setColorAt(0, QColor("#3c9bff"))
    g.setColorAt(1, QColor("#3446d6"))
    p.setPen(Qt.NoPen)
    p.setBrush(g)
    radius = body.width() * 0.225
    p.drawRoundedRect(body, radius, radius)
    w = body.width()
    screen = QRectF(body.x() + w * 0.2, body.y() + w * 0.26, w * 0.6, w * 0.42)
    p.setBrush(QColor("#ffffff"))
    p.drawRoundedRect(screen, w * 0.07, w * 0.07)
    tri = QPainterPath(QPointF(screen.center().x() - w * 0.07, screen.center().y() - w * 0.095))
    tri.lineTo(QPointF(screen.center().x() + w * 0.11, screen.center().y()))
    tri.lineTo(QPointF(screen.center().x() - w * 0.07, screen.center().y() + w * 0.095))
    tri.closeSubpath()
    p.setBrush(g)
    p.drawPath(tri)
    p.setBrush(QColor(255, 255, 255, 235))  # a stand under the screen
    p.drawRoundedRect(QRectF(body.x() + w * 0.36, screen.bottom() + w * 0.07, w * 0.28, w * 0.045),
                      w * 0.02, w * 0.02)
    p.end()
    return img


def make_icon() -> QIcon:
    icon = QIcon()
    for size in (16, 32, 48, 64, 128, 256, 512):
        icon.addPixmap(QPixmap.fromImage(app_image(size)))
    return icon


def write_icns(path: Path) -> None:
    """Mediatheque.icns for the Mac app, written directly (PNG entries), so it can be made on any
    computer, not just with the Mac's iconutil."""
    import struct
    from PySide6.QtCore import QBuffer, QByteArray, QIODevice
    entries = b""
    for kind, size in ((b"icp4", 16), (b"icp5", 32), (b"ic07", 128), (b"ic08", 256), (b"ic09", 512),
                       (b"ic10", 1024), (b"ic11", 32), (b"ic12", 64), (b"ic13", 256), (b"ic14", 512)):
        data = QByteArray()
        buf = QBuffer(data)
        buf.open(QIODevice.WriteOnly)
        app_image(size).save(buf, "PNG")
        png = bytes(data)
        entries += kind + struct.pack(">I", len(png) + 8) + png
    path.write_bytes(b"icns" + struct.pack(">I", len(entries) + 8) + entries)


# -- The sidebar -------------------------------------------------------------------------------

class _SidebarItem(QAbstractButton):
    def __init__(self, key: str, text: str, parent=None):
        super().__init__(parent)
        self.key = key
        self.setText(text)
        self.setCheckable(True)
        self.setFocusPolicy(Qt.NoFocus)
        self.setAttribute(Qt.WA_Hover)
        self.setFixedHeight(_px(23))
        self.setCursor(Qt.ArrowCursor)

    def sizeHint(self) -> QSize:  # noqa: N802
        return QSize(160, _px(23))

    def paintEvent(self, _e) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(0, 1, 0, -1)
        if self.isChecked() or self.isDown():
            p.setPen(Qt.NoPen)
            p.setBrush(color("selection"))
            p.drawRoundedRect(r, 6, 6)
        elif self.underMouse():
            p.setPen(Qt.NoPen)
            p.setBrush(color("hover"))
            p.drawRoundedRect(r, 6, 6)
        g = _px(12.5)
        draw_glyph(p, self.key, QRectF(10, (self.height() - g) / 2, g, g), color("accent"))
        p.setPen(color("text"))
        p.setFont(ui_font(10, bold=self.isChecked()))
        p.drawText(r.adjusted(10 + g + 9, 0, -6, 0), Qt.AlignVCenter | Qt.AlignLeft, self.text())
        p.end()


class Sidebar(QWidget):
    """The tools down the left, as in Finder or Music. Same interface as the retro sidebar."""
    current_changed = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("sidebar")
        self.setFixedWidth(_px(150))
        self._keys: list[str] = []
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(10, 14, 10, 10)
        self._layout.setSpacing(2)
        self._layout.addStretch(1)
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        self._group.idToggled.connect(lambda i, on: on and self.current_changed.emit(i))

    def add_tool(self, icon: QIcon, text: str, key: str = "") -> int:  # noqa: ARG002 (icon: drawn live instead)
        index = len(self._group.buttons())
        item = _SidebarItem(key or text.lower(), text)
        self._group.addButton(item, index)
        self._layout.insertWidget(index, item)
        return index

    def set_current(self, index: int) -> None:
        if button := self._group.button(index):
            button.setChecked(True)

    def paintEvent(self, _e) -> None:  # noqa: N802
        p = QPainter(self)
        p.fillRect(self.rect(), color("sidebar"))
        p.fillRect(self.width() - 1, 0, 1, self.height(), color("sidebar_line"))
        p.end()


# -- The style sheet -------------------------------------------------------------------------

def _chevron(path: Path, c: str, down: bool = True) -> str:
    """A small dropdown chevron, drawn once into the cache, for the style sheet."""
    s = 24
    img = QImage(s, s, QImage.Format_ARGB32_Premultiplied)
    img.fill(Qt.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(QPen(QColor(c), 2.6, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    pp = QPainterPath(QPointF(6, 9 if down else 15))
    pp.lineTo(QPointF(12, 15 if down else 9))
    pp.lineTo(QPointF(18, 9 if down else 15))
    p.drawPath(pp)
    p.end()
    img.save(str(path))
    return path.as_posix()


def _assets() -> dict[str, str]:
    from ..config import data_dir
    folder = data_dir() / "look"
    folder.mkdir(parents=True, exist_ok=True)
    dark = "dark" if is_dark() else "light"
    return {"chevron": _chevron(folder / f"chevron-{dark}.png", T["secondary"]),
            "chevron_on_accent": _chevron(folder / "chevron-white.png", "#ffffff")}


def style_sheet() -> str:
    t = T
    a = _assets()
    radius, field_pad = 6, f"{_px(3)}px {_px(6.5)}px"
    return f"""
QMainWindow, QDialog, QMessageBox, #content {{ background: {t['window']}; }}
QWidget {{ color: {t['text']}; }}
QToolTip {{ background: {t['tooltip']}; color: {t['text']}; border: 1px solid {t['border']}; border-radius: 6px;
            padding: 4px 8px; }}

/* Sections: a header, then a white rounded panel (System Settings) */
QGroupBox {{ font-weight: 600; background: {t['panel']}; border: 1px solid {t['border']}; border-radius: 10px;
             margin-top: {_px(19)}px; padding: {_px(9)}px {_px(8)}px {_px(8)}px {_px(8)}px; }}
QGroupBox::title {{ subcontrol-origin: margin; subcontrol-position: top left; left: 4px; top: 0px;
                    padding: 0px 0px {_px(4)}px 0px; color: {t['text']}; }}
QGroupBox * {{ font-weight: 400; }}  /* only the header is bold */

/* Text fields and dropdowns */
QLineEdit, QComboBox, QPlainTextEdit, QTextEdit, QTextBrowser, QSpinBox {{
    background: {t['field']}; border: 1px solid {t['field_border']}; border-radius: {radius}px;
    padding: {field_pad}; selection-background-color: {t['accent_soft']}; selection-color: {t['text']}; }}
QLineEdit:focus, QComboBox:focus, QPlainTextEdit:focus, QTextEdit:focus {{ border: 1px solid {t['accent']}; }}
QLineEdit:read-only {{ background: {t['window']}; color: {t['secondary']}; }}
QLineEdit:disabled, QComboBox:disabled {{ color: {t['disabled_text']}; background: {t['window']}; }}
QComboBox {{ padding-right: {_px(18)}px; }}
QComboBox::drop-down {{ border: none; width: {_px(18)}px; }}
QComboBox::down-arrow {{ image: url("{a['chevron']}"); width: {_px(8)}px; height: {_px(8)}px; }}
QComboBox QAbstractItemView {{ background: {t['panel']}; border: 1px solid {t['border']}; border-radius: 8px;
    padding: 4px; outline: 0; selection-background-color: {t['accent']}; selection-color: #ffffff; }}

/* Buttons: quiet, one accent button per page */
QPushButton {{ background: {t['button']}; border: 1px solid {t['button_border']}; border-radius: {radius}px;
    padding: {_px(3)}px {_px(11)}px; min-height: {_px(15)}px; }}
QPushButton:hover {{ background: {t['button_hover']}; }}
QPushButton:pressed {{ background: {t['button_pressed']}; }}
QPushButton:disabled {{ color: {t['disabled_text']}; background: {t['window']}; border-color: {t['border']}; }}
QPushButton:default {{ border: 1px solid {t['button_border']}; }}
QPushButton#primary {{ background: {t['accent']}; border: 1px solid {t['accent_pressed']}; color: #ffffff; font-weight: 600; }}
QPushButton#primary:hover {{ background: {t['accent_hover']}; }}
QPushButton#primary:pressed {{ background: {t['accent_pressed']}; }}
QPushButton#primary:disabled {{ background: {t['accent_soft']}; border-color: {t['accent_soft']}; color: #ffffff; }}
QPushButton::menu-indicator {{ image: url("{a['chevron']}"); width: {_px(7)}px; height: {_px(7)}px;
    subcontrol-origin: padding; subcontrol-position: center right; right: {_px(5)}px; }}
QPushButton[menuButton="true"] {{ padding-right: {_px(20)}px; }}

/* Lists sit straight in their panel, rows divided by hairlines */
QScrollArea {{ background: transparent; border: none; }}
QScrollArea > QWidget > QWidget {{ background: transparent; }}
QFrame[frameShape="4"] {{ border: none; background: {t['separator']}; min-height: 1px; max-height: 1px; }}
QProgressBar {{ background: {t['track']}; border: none; border-radius: 3px; min-height: 6px; max-height: 6px; }}
QProgressBar::chunk {{ background: {t['accent']}; border-radius: 3px; }}

QScrollBar:vertical {{ background: transparent; width: 11px; margin: 2px 2px 2px 0px; }}
QScrollBar::handle:vertical {{ background: {t['scroll']}; border-radius: 3px; min-height: 32px; margin: 0px 2px; }}
QScrollBar::handle:vertical:hover {{ margin: 0px 1px; border-radius: 4px; }}
QScrollBar:horizontal {{ background: transparent; height: 11px; margin: 0px 2px 2px 2px; }}
QScrollBar::handle:horizontal {{ background: {t['scroll']}; border-radius: 3px; min-width: 32px; margin: 2px 0px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0px; height: 0px; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: none; }}

/* Menus (on a Mac the menu bar is the system's own; these are right-click and dropdown menus) */
QMenuBar {{ background: {t['window']}; border-bottom: 1px solid {t['separator']}; padding: 2px 4px; }}
QMenuBar::item {{ padding: 3px 8px; border-radius: 5px; background: transparent; }}
QMenuBar::item:selected {{ background: {t['hover']}; }}
QMenu {{ background: {t['panel']}; border: 1px solid {t['border']}; border-radius: 8px; padding: 5px; }}
QMenu::item {{ padding: 4px 22px 4px 12px; border-radius: 5px; }}
QMenu::item:selected {{ background: {t['accent']}; color: #ffffff; }}
QMenu::item:disabled {{ color: {t['disabled_text']}; }}
QMenu::separator {{ height: 1px; background: {t['separator']}; margin: 4px 8px; }}

QStatusBar {{ background: {t['window']}; border-top: 1px solid {t['separator']}; color: {t['secondary']}; }}
QStatusBar::item {{ border: none; }}
QStatusBar QLabel {{ color: {t['secondary']}; font-size: {_px(8.5)}px; }}

QLabel#error {{ color: {t['red']}; }}
QLabel#muted {{ color: {t['secondary']}; }}
QLabel#empty {{ color: {t['tertiary']}; }}
QLabel#jobTitle {{ font-weight: 600; }}
QLabel#statusDone {{ color: {t['green']}; font-weight: 600; }}
QLabel#statusFailed {{ color: {t['red']}; font-weight: 600; }}
QLabel#statusActive {{ color: {t['secondary']}; }}
"""


# -- Applying it ----------------------------------------------------------------------------

def _palette() -> QPalette:
    t = T
    pal = QPalette()
    for role, name in (
        (QPalette.Window, "window"), (QPalette.WindowText, "text"), (QPalette.Base, "field"),
        (QPalette.AlternateBase, "window"), (QPalette.Text, "text"), (QPalette.Button, "button"),
        (QPalette.ButtonText, "text"), (QPalette.Highlight, "accent"), (QPalette.ToolTipBase, "tooltip"),
        (QPalette.ToolTipText, "text"), (QPalette.PlaceholderText, "tertiary"), (QPalette.Link, "accent"),
        (QPalette.Mid, "border"), (QPalette.Midlight, "separator"), (QPalette.Light, "panel"),
        (QPalette.Dark, "field_border"), (QPalette.Shadow, "field_border"),
    ):
        pal.setColor(role, QColor(t[name]))
    pal.setColor(QPalette.HighlightedText, QColor("#ffffff"))
    for role in (QPalette.Text, QPalette.WindowText, QPalette.ButtonText):
        pal.setColor(QPalette.Disabled, role, QColor(t["disabled_text"]))
    return pal


def _apply(app: QApplication) -> None:
    T.clear()
    T.update(DARK if is_dark() else LIGHT)
    app.setPalette(_palette())
    app.setStyleSheet(style_sheet())
    for w in app.topLevelWidgets():
        w.update()


class _Style(QProxyStyle):
    """Fusion, with the Mac's habits: no underlined shortcut letters, no dotted focus frames."""

    def styleHint(self, hint, option=None, widget=None, data=None):  # noqa: N802
        if hint == QStyle.SH_UnderlineShortcut:
            return 0
        return super().styleHint(hint, option, widget, data)


def apply_theme(app: QApplication) -> None:
    app.setStyle(_Style(QStyleFactory.create("Fusion")))
    app.setFont(ui_font())
    if IS_MAC:
        for cls in ("QMenu", "QMenuBar", "QComboMenuItem", "QTipLabel", "QMessageBox", "QAbstractItemView"):
            app.setFont(ui_font(), cls)
    _apply(app)
    # Light or dark, following the Mac's setting, live.
    app.styleHints().colorSchemeChanged.connect(lambda _scheme: _apply(app))
