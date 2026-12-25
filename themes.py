"""12 temas visuales modernos para LQO en PySide6 (clásicos, pastel y metálicos)."""
from typing import Any

TEMAS_LQO: dict[str, dict[str, Any]] = {
    "pizarron": {
        "nombre": "Pizarrón oscuro",
        "bg": "#0e1a19", "panel": "#132422", "panel2": "#182e2c", "canvas": "#122120",
        "grid": "#213c39", "border": "#284945", "text": "#ecfdf5", "muted": "#94b5b0",
        "accent": "#10b981", "accent_text": "#6ee7b7", "bond": "#e6f2ef", "dark": True,
    },
    "laboratorio": {
        "nombre": "Laboratorio claro",
        "bg": "#f1f5f9", "panel": "#ffffff", "panel2": "#f8fafc", "canvas": "#fdfefe",
        "grid": "#e2e8f0", "border": "#cbd5e1", "text": "#0f172a", "muted": "#475569",
        "accent": "#0284c7", "accent_text": "#0369a1", "bond": "#0f172a", "dark": False,
    },
    "neon": {
        "nombre": "Neón oscuro",
        "bg": "#090414", "panel": "#120926", "panel2": "#1a0e36", "canvas": "#07040e",
        "grid": "#24134a", "border": "#3b1d70", "text": "#f3e8ff", "muted": "#b497d6",
        "accent": "#22c55e", "accent_text": "#4ade80", "bond": "#f0fdf4", "dark": True,
    },
    "cuaderno": {
        "nombre": "Papel de cuaderno",
        "bg": "#f5f0e1", "panel": "#fffdf7", "panel2": "#faf5e6", "canvas": "#fffdf6",
        "grid": "#d8e3e0", "border": "#d6ccb4", "text": "#1f2937", "muted": "#5b6470",
        "accent": "#0f766e", "accent_text": "#0f766e", "bond": "#1f2937", "dark": False,
    },
    "cristal": {
        "nombre": "Cristal pastel",
        "bg": "#eef2ff", "panel": "#ffffff", "panel2": "#f5f7ff", "canvas": "#f8fafc",
        "grid": "#e0e7ff", "border": "#c7d2fe", "text": "#1e1b4b", "muted": "#4f46e5",
        "accent": "#6366f1", "accent_text": "#4338ca", "bond": "#1e1b4b", "dark": False,
    },
    "rosa": {
        "nombre": "Rosa pastel",
        "bg": "#fdf2f8", "panel": "#ffffff", "panel2": "#fff5fa", "canvas": "#fff8fb",
        "grid": "#fce7f3", "border": "#f9a8d4", "text": "#500724", "muted": "#9d174d",
        "accent": "#db2777", "accent_text": "#be185d", "bond": "#4a0422", "dark": False,
    },
    "beige-metalico": {
        "nombre": "Beige metálico",
        "bg": "#18120e", "panel": "#231b15", "panel2": "#2c221a", "canvas": "#1e1712",
        "grid": "#382b22", "border": "#523d2e", "text": "#f5ebe1", "muted": "#cbb29c",
        "accent": "#c08552", "accent_text": "#e2b88f", "bond": "#f5ebe1", "dark": True,
    },
    "azul-metalico": {
        "nombre": "Azul metálico",
        "bg": "#060d18", "panel": "#0b1729", "panel2": "#10213a", "canvas": "#081221",
        "grid": "#173054", "border": "#214375", "text": "#e0f2fe", "muted": "#7dd3fc",
        "accent": "#38bdf8", "accent_text": "#7dd3fc", "bond": "#e0f2fe", "dark": True,
    },
    "rojo-carmesi": {
        "nombre": "Rojo carmesí",
        "bg": "#110408", "panel": "#1d080f", "panel2": "#280b15", "canvas": "#16060b",
        "grid": "#3a101e", "border": "#58162c", "text": "#fff1f2", "muted": "#fda4af",
        "accent": "#fb7185", "accent_text": "#fda4af", "bond": "#ffe4e6", "dark": True,
    },
    "verde-jade": {
        "nombre": "Verde jade",
        "bg": "#04100e", "panel": "#081d1a", "panel2": "#0d2925", "canvas": "#061412",
        "grid": "#133d36", "border": "#1b544b", "text": "#ecfdf5", "muted": "#6ee7b7",
        "accent": "#34d399", "accent_text": "#6ee7b7", "bond": "#ecfdf5", "dark": True,
    },
    "negro-metalico": {
        "nombre": "Negro metálico",
        "bg": "#07080a", "panel": "#101216", "panel2": "#171a20", "canvas": "#0b0c0f",
        "grid": "#1f232b", "border": "#2e3440", "text": "#f3f4f6", "muted": "#9ca3af",
        "accent": "#10b981", "accent_text": "#34d399", "bond": "#f3f4f6", "dark": True,
    },
    "blanco-metalico": {
        "nombre": "Blanco metálico",
        "bg": "#e5e7eb", "panel": "#f9fafb", "panel2": "#f3f4f6", "canvas": "#fdfdfe",
        "grid": "#e2e8f0", "border": "#cbd5e1", "text": "#111827", "muted": "#4b5563",
        "accent": "#475569", "accent_text": "#334155", "bond": "#111827", "dark": False,
    },
}


def generar_qss(tema: dict[str, Any], font_size: int = 10) -> str:
    """Genera la hoja de estilo QSS moderna y legible para toda la app."""
    return f"""
    QMainWindow, QWidget {{
        background-color: {tema['bg']};
        color: {tema['text']};
        font-family: "Segoe UI", "Inter", sans-serif;
        font-size: {font_size}pt;
    }}
    QMenuBar {{
        background-color: {tema['panel']};
        color: {tema['text']};
        border-bottom: 1px solid {tema['border']};
        padding: 2px 6px;
    }}
    QMenuBar::item {{
        background: transparent;
        padding: 5px 10px;
        border-radius: 6px;
    }}
    QMenuBar::item:selected {{
        background-color: {tema['accent']};
        color: #ffffff;
    }}
    QMenu {{
        background-color: {tema['panel']};
        color: {tema['text']};
        border: 1px solid {tema['border']};
        padding: 4px;
    }}
    QMenu::item {{
        padding: 6px 20px 6px 12px;
        border-radius: 5px;
    }}
    QMenu::item:selected {{
        background-color: {tema['accent']};
        color: #ffffff;
    }}
    QFrame#panelCard, QFrame#headerBar, QFrame#nomenclatureCard {{
        background-color: {tema['panel']};
        border: 1px solid {tema['border']};
        border-radius: 12px;
    }}
    QFrame#headerBar {{
        border-radius: 0px;
        border-top: none;
        border-left: none;
        border-right: none;
    }}
    QScrollArea {{
        background: transparent;
        border: none;
    }}
    QPushButton {{
        background-color: {tema['panel2']};
        color: {tema['text']};
        border: 1px solid {tema['border']};
        border-radius: 8px;
        padding: 5px 9px;
        font-weight: 600;
    }}
    QPushButton:hover {{
        border-color: {tema['accent']};
        background-color: {tema['panel']};
    }}
    QPushButton:checked, QPushButton#accentBtn {{
        background-color: {tema['accent']};
        color: #ffffff;
        border-color: {tema['accent']};
    }}
    QLineEdit, QComboBox, QSpinBox, QTextEdit {{
        background-color: {tema['panel2']};
        color: {tema['text']};
        border: 1px solid {tema['border']};
        border-radius: 8px;
        padding: 5px 8px;
        selection-background-color: {tema['accent']};
    }}
    QLineEdit:focus, QComboBox:focus {{
        border: 1px solid {tema['accent']};
    }}
    QComboBox QAbstractItemView {{
        background-color: {tema['panel']};
        color: {tema['text']};
        selection-background-color: {tema['accent']};
        border: 1px solid {tema['border']};
    }}
    QTabWidget::pane {{
        background-color: {tema['panel']};
        border: 1px solid {tema['border']};
        border-radius: 10px;
        top: -1px;
    }}
    QTabBar::tab {{
        background-color: {tema['panel2']};
        color: {tema['muted']};
        border: 1px solid {tema['border']};
        border-bottom: none;
        padding: 7px 10px;
        border-top-left-radius: 8px;
        border-top-right-radius: 8px;
        margin-right: 2px;
        font-weight: 600;
    }}
    QTabBar::tab:selected {{
        background-color: {tema['panel']};
        color: {tema['accent_text']};
        border-color: {tema['accent']};
    }}
    QTableWidget {{
        background-color: {tema['panel2']};
        color: {tema['text']};
        gridline-color: {tema['border']};
        border: 1px solid {tema['border']};
        border-radius: 8px;
    }}
    QHeaderView::section {{
        background-color: {tema['panel']};
        color: {tema['muted']};
        border: none;
        border-bottom: 1px solid {tema['border']};
        padding: 5px;
        font-weight: 700;
    }}
    QStatusBar {{
        background-color: {tema['panel']};
        color: {tema['text']};
        border-top: 1px solid {tema['border']};
        padding: 2px 8px;
    }}
    QLabel#sectionTitle {{
        color: {tema['muted']};
        font-size: {max(font_size - 2, 7)}pt;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.6px;
    }}
    QLabel#iupacTitle {{
        color: {tema['text']};
        font-size: {font_size + 7}pt;
        font-weight: 800;
    }}
    QLabel#chip {{
        background-color: {tema['panel2']};
        border: 1px solid {tema['border']};
        border-radius: 7px;
        padding: 3px 8px;
        font-weight: 600;
    }}
    QScrollBar:vertical {{
        background: transparent;
        width: 8px;
        margin: 2px;
    }}
    QScrollBar::handle:vertical {{
        background: {tema['border']};
        border-radius: 4px;
        min-height: 24px;
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}
    """
