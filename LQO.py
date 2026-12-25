"""
LQO - Little- Química Orgánica (Windows 10/11, versión todo-en-uno de 1 solo archivo)
ESIQIE · IPN · Creado por: Kevin Ricardo Ramírez
Tecnologías: Python 3.11+, PySide6, RDKit, Pillow.
Sin registro · 100% gratuito · Offline-first (solo PubChem usa internet).
"""
import copy
import ctypes
import json
import math
import random
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

import requests
from PySide6.QtCore import QByteArray, QPointF, QRectF, QSettings, Qt, QTimer, Signal
from PySide6.QtGui import (
    QAction, QBrush, QColor, QFont, QFontMetricsF, QIcon, QKeySequence,
    QPainter, QPainterPath, QPen, QPixmap, QPolygonF, QRadialGradient,
)
from PySide6.QtWidgets import (
    QApplication, QButtonGroup, QCheckBox, QColorDialog, QComboBox, QDialog,
    QDoubleSpinBox, QFileDialog, QFormLayout, QFrame, QGridLayout,
    QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMessageBox,
    QPushButton, QScrollArea, QSlider, QSpinBox, QSplitter,
    QStatusBar, QTableWidget, QTableWidgetItem, QTabWidget,
    QTextBrowser, QVBoxLayout, QWidget,
)
from rdkit import Chem
from rdkit.Chem import AllChem, Descriptors, Draw, rdMolDescriptors


def cargar_mecanismos_extra(carpeta: Path) -> list[dict[str, Any]]:
    """Permite añadir mecanismos extra con archivos .json en lqo/data/mechanisms/."""
    resultados: list[dict[str, Any]] = []
    if not carpeta.exists():
        return resultados
    for archivo in sorted(carpeta.glob("*.json")):
        try:
            contenido = json.loads(archivo.read_text(encoding="utf-8"))
            if isinstance(contenido, list):
                resultados.extend(contenido)
            elif isinstance(contenido, dict):
                resultados.append(contenido)
        except Exception as exc:
            print(f"Aviso: se omitió {archivo.name} ({exc})")
    return resultados


# ==================== 1. TEMAS VISUALES ====================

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

# ==================== 2. MOTOR QUÍMICO RDKIT ====================

"""Núcleo químico real basado en RDKit (sin inventar datos con IA)."""
from dataclasses import dataclass, field
from typing import Optional
import requests
from rdkit import Chem
from rdkit.Chem import AllChem, Descriptors, Draw, rdMolDescriptors

try:
    from rdkit.Chem import inchi as rd_inchi
    TIENE_INCHI = True
except Exception:
    TIENE_INCHI = False

try:
    from rdkit.Chem.Draw import rdMolDraw2D
    TIENE_DRAW2D = True
except Exception:
    rdMolDraw2D = None
    TIENE_DRAW2D = False


# Patrones SMARTS verificados para identificar grupos funcionales reales (sin IA)
PATRONES_GRUPOS: list[tuple[str, str, str]] = [
    ("Ácido carboxílico", "[CX3](=O)[OX2H1]", "-COOH"),
    ("Éster", "[#6][CX3](=O)[OX2H0][#6]", "-COO-"),
    ("Amida", "[NX3][CX3](=[OX1])[#6]", "-CONH-"),
    ("Aldehído", "[CX3H1](=O)[#6,#1]", "-CHO"),
    ("Cetona", "[#6][CX3](=O)[#6]", "C=O"),
    ("Nitrilo", "[NX1]#[CX2]", "-CN"),
    ("Nitro", "[$([NX3](=O)=O),$([NX3+](=O)[O-])][!#8]", "-NO2"),
    ("Ácido sulfónico", "[SX4](=O)(=O)[OX2H1]", "-SO3H"),
    ("Alcohol", "[OX2H][CX4;!$(C([OX2H])[O,S,#7,#15])]", "-OH"),
    ("Fenol", "[OX2H][cX3]:[c]", "Ar-OH"),
    ("Amina", "[NX3;H2,H1;!$(NC=O)]", "-NH2/-NH-"),
    ("Éter", "[OD2]([#6])[#6]", "-O-"),
    ("Tiol", "[SX2H]", "-SH"),
    ("Haluro de alquilo/arilo", "[#6][F,Cl,Br,I]", "-X"),
    ("Alqueno", "[CX3]=[CX3]", "C=C"),
    ("Alquino", "[CX2]#[CX2]", "C≡C"),
    ("Anillo aromático", "a1aaaaa1", "Ar"),
]


@dataclass
class AtomReport:
    idx: int
    simbolo: str
    hibridacion: str
    hidrogenos: int
    carga: int
    aromatico: bool


@dataclass
class ChemSummary:
    valido: bool
    formula: str
    masa_molar: float
    masa_exacta: float
    smiles_canonico: str
    inchi_key: str
    idh: float
    anillos: int
    aromatico: bool
    atomos_pesados: int
    donadores_h: int
    aceptores_h: int
    logp: float
    grupos: list[str] = field(default_factory=list)
    centros_quirales: list[tuple[int, str]] = field(default_factory=list)
    atomos: list[AtomReport] = field(default_factory=list)
    advertencias: list[str] = field(default_factory=list)
    mensaje: str = ""


def _contar_formula(mol: Chem.Mol) -> dict[str, int]:
    conteo: dict[str, int] = {}
    mol_h = Chem.AddHs(mol)
    for a in mol_h.GetAtoms():
        s = a.GetSymbol()
        conteo[s] = conteo.get(s, 0) + 1
    return conteo


def calcular_idh_desde_formula(c: int, h: int, n: int = 0, x: int = 0) -> float:
    return (2 * c + 2 + n - h - x) / 2.0


def calcular_idh_mol(mol: Chem.Mol) -> float:
    conteo = _contar_formula(mol)
    c = conteo.get("C", 0)
    h = conteo.get("H", 0)
    n = conteo.get("N", 0) + conteo.get("P", 0)
    x = conteo.get("F", 0) + conteo.get("Cl", 0) + conteo.get("Br", 0) + conteo.get("I", 0)
    return round(calcular_idh_desde_formula(c, h, n, x), 1)


def _detectar_grupos(mol: Chem.Mol) -> list[str]:
    encontrados: list[str] = []
    for nombre, smarts, etiqueta in PATRONES_GRUPOS:
        patron = Chem.MolFromSmarts(smarts)
        if patron is not None and mol.HasSubstructMatch(patron):
            encontrados.append(f"{nombre} ({etiqueta})")
    return encontrados


def analizar_mol(mol: Optional[Chem.Mol]) -> ChemSummary:
    """Valida un objeto RDKit Mol (sin borrar lo que dibujó el usuario)."""
    if mol is None or mol.GetNumAtoms() == 0:
        return ChemSummary(
            valido=False, formula="—", masa_molar=0.0, masa_exacta=0.0,
            smiles_canonico="", inchi_key="—", idh=0.0, anillos=0,
            aromatico=False, atomos_pesados=0, donadores_h=0, aceptores_h=0,
            logp=0.0, mensaje="Lienzo vacío. Dibuja átomos, enlaces o elige un ejemplo.",
        )

    copia = Chem.Mol(mol)
    advertencias: list[str] = []
    problemas = Chem.DetectChemistryProblems(copia)
    if problemas:
        for p in problemas:
            advertencias.append(f"RDKit: {p.Message()}")
        return ChemSummary(
            valido=False, formula="—", masa_molar=0.0, masa_exacta=0.0,
            smiles_canonico=Chem.MolToSmiles(copia, canonical=False),
            inchi_key="—", idh=0.0, anillos=0, aromatico=False,
            atomos_pesados=copia.GetNumAtoms(), donadores_h=0, aceptores_h=0,
            logp=0.0, advertencias=advertencias,
            mensaje=advertencias[0],
        )

    try:
        Chem.SanitizeMol(copia)
    except Exception as exc:
        msg = f"Error de valencia/estructura: {exc}"
        return ChemSummary(
            valido=False, formula="—", masa_molar=0.0, masa_exacta=0.0,
            smiles_canonico="", inchi_key="—", idh=0.0, anillos=0,
            aromatico=False, atomos_pesados=copia.GetNumAtoms(), donadores_h=0,
            aceptores_h=0, logp=0.0, advertencias=[msg], mensaje=msg,
        )

    try:
        Chem.AssignStereochemistry(copia, cleanIt=True, force=True)
        quirales = Chem.FindMolChiralCenters(copia, includeUnassigned=True)
    except Exception:
        quirales = []

    inchi_key = "—"
    if TIENE_INCHI:
        try:
            inchi_key = rd_inchi.MolToInchiKey(copia)
        except Exception:
            inchi_key = "—"

    anillos = copia.GetRingInfo().NumRings()
    aromatico = any(a.GetIsAromatic() for a in copia.GetAtoms())
    atomos_info = [
        AtomReport(
            idx=a.GetIdx() + 1,
            simbolo=a.GetSymbol(),
            hibridacion=str(a.GetHybridization()).replace("UNSPECIFIED", "—"),
            hidrogenos=a.GetTotalNumHs(),
            carga=a.GetFormalCharge(),
            aromatico=a.GetIsAromatic(),
        )
        for a in copia.GetAtoms()
    ]

    return ChemSummary(
        valido=True,
        formula=rdMolDescriptors.CalcMolFormula(copia),
        masa_molar=round(Descriptors.MolWt(copia), 2),
        masa_exacta=round(Descriptors.ExactMolWt(copia), 4),
        smiles_canonico=Chem.MolToSmiles(copia, canonical=True, isomericSmiles=True),
        inchi_key=inchi_key,
        idh=calcular_idh_mol(copia),
        anillos=anillos,
        aromatico=aromatico,
        atomos_pesados=copia.GetNumHeavyAtoms(),
        donadores_h=rdMolDescriptors.CalcNumHBD(copia),
        aceptores_h=rdMolDescriptors.CalcNumHBA(copia),
        logp=round(Descriptors.MolLogP(copia), 2),
        grupos=_detectar_grupos(copia),
        centros_quirales=quirales,
        atomos=atomos_info,
        advertencias=advertencias,
        mensaje=f"Estructura válida verificada con RDKit ({copia.GetNumHeavyAtoms()} átomos pesados).",
    )


def analizar_smiles(smiles: str) -> ChemSummary:
    if not smiles.strip():
        return analizar_mol(None)
    mol = Chem.MolFromSmiles(smiles.strip(), sanitize=False)
    if mol is None:
        return ChemSummary(
            valido=False, formula="—", masa_molar=0.0, masa_exacta=0.0,
            smiles_canonico=smiles, inchi_key="—", idh=0.0, anillos=0,
            aromatico=False, atomos_pesados=0, donadores_h=0, aceptores_h=0,
            logp=0.0, advertencias=["SMILES inválido."],
            mensaje="No se pudo interpretar la cadena SMILES.",
        )
    return analizar_mol(mol)


def generar_coords_2d(smiles: str) -> Optional[Chem.Mol]:
    """Devuelve una molécula RDKit con coordenadas 2D limpias para dibujar en el lienzo."""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    AllChem.Compute2DCoords(mol)
    return mol


def renderizar_svg_rdkit(mol: Chem.Mol, ancho: int = 380, alto: int = 240, oscuro: bool = True) -> str:
    """Genera un SVG nítido con RDKit para la vista previa oficial."""
    if not TIENE_DRAW2D or rdMolDraw2D is None:
        return ""
    copia = Chem.Mol(mol)
    try:
        Chem.SanitizeMol(copia)
        AllChem.Compute2DCoords(copia)
    except Exception:
        pass
    drawer = rdMolDraw2D.MolDraw2DSVG(ancho, alto)
    opts = drawer.drawOptions()
    opts.addStereoAnnotation = True
    if oscuro:
        try:
            opts.setBackgroundColour((0.06, 0.09, 0.12, 1.0))
            opts.updateAtomPalette({
                6: (0.92, 0.96, 0.95),
                7: (0.38, 0.65, 0.98),
                8: (0.97, 0.44, 0.44),
                9: (0.52, 0.94, 0.67),
                15: (0.98, 0.57, 0.24),
                16: (0.98, 0.80, 0.08),
                17: (0.29, 0.87, 0.50),
                35: (0.85, 0.47, 0.16),
                53: (0.75, 0.52, 0.99),
            })
        except Exception:
            pass
    drawer.DrawMolecule(copia)
    drawer.FinishDrawing()
    return drawer.GetDrawingText()


def consultar_pubchem_por_smiles(smiles: str, timeout: float = 5.0) -> tuple[Optional[str], Optional[str]]:
    """Consulta opcional en línea del nombre IUPAC en PubChem. Falla claro si no hay internet."""
    try:
        url = (
            "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/smiles/"
            f"{requests.utils.quote(smiles, safe='')}/property/IUPACName/JSON"
        )
        r = requests.get(url, timeout=timeout)
        if r.status_code != 200:
            return None, f"PubChem no encontró el compuesto (HTTP {r.status_code})."
        data = r.json()
        nombre = data["PropertyTable"]["Properties"][0].get("IUPACName")
        return nombre, None
    except requests.RequestException:
        return None, "Sin conexión a internet: la consulta a PubChem requiere red."


def exportar_mol_file(mol: Chem.Mol, ruta_salida: str) -> None:
    copia = Chem.Mol(mol)
    Chem.SanitizeMol(copia)
    if copia.GetNumConformers() == 0:
        AllChem.Compute2DCoords(copia)
    Chem.MolToMolFile(copia, ruta_salida)


def importar_mol_file(ruta: str) -> Optional[Chem.Mol]:
    return Chem.MolFromMolFile(ruta, sanitize=False)


_SUB_MAP = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def formatear_formula_unicode(formula: str) -> str:
    """Convierte 'C10H14O' -> 'C₁₀H₁₄O' respetando coeficientes iniciales (ej. '2 H2O' -> '2 H₂O')."""
    if not formula or formula == "—":
        return formula
    out: list[str] = []
    prev_was_elem = False
    for ch in formula:
        if ch.isdigit() and prev_was_elem:
            out.append(ch.translate(_SUB_MAP))
        else:
            out.append(ch)
            if ch.isalpha():
                prev_was_elem = True
            elif ch in (" ", "+", "→", "−", "("):
                prev_was_elem = False
    return "".join(out)


def formatear_formula_html(formula: str) -> str:
    """Convierte 'C10H14O' -> 'C<sub>10</sub>H<sub>14</sub>O' para QLabel / QTextBrowser."""
    if not formula or formula == "—":
        return formula
    res: list[str] = []
    i = 0
    prev_was_elem = False
    while i < len(formula):
        ch = formula[i]
        if ch.isdigit() and prev_was_elem:
            j = i
            while j < len(formula) and formula[j].isdigit():
                j += 1
            res.append(f"<sub>{formula[i:j]}</sub>")
            i = j
            continue
        res.append(ch)
        if ch.isalpha():
            prev_was_elem = True
        elif ch in (" ", "+", "→", "−", "("):
            prev_was_elem = False
        i += 1
    return "".join(res)


def analizar_isomeros(mol: Optional[Chem.Mol]) -> dict[str, object]:
    """Determina de forma determinista con RDKit todos los tipos de isómeros posibles."""
    if mol is None or mol.GetNumAtoms() == 0:
        return {
            "valido": False, "n_quirales": 0, "max_estereo": 0, "n_ez": 0,
            "constitucionales": [], "espaciales": [], "conformacionales": [],
            "tautomeria": [], "resumen": "Dibuja una estructura válida para analizar sus isómeros.",
        }
    try:
        m = Chem.Mol(mol)
        Chem.SanitizeMol(m)
    except Exception:
        return {
            "valido": False, "n_quirales": 0, "max_estereo": 0, "n_ez": 0,
            "constitucionales": [], "espaciales": [], "conformacionales": [],
            "tautomeria": [], "resumen": "Estructura aún incompleta (revisa valencias).",
        }

    formula = rdMolDescriptors.CalcMolFormula(m)
    conteo = _contar_formula(m)
    c_cnt = conteo.get("C", 0)
    o_cnt = conteo.get("O", 0)
    n_cnt = conteo.get("N", 0)
    has_sm = lambda sm: m.HasSubstructMatch(Chem.MolFromSmarts(sm))

    # 1. Isómeros constitucionales (estructurales)
    constitucionales: list[str] = []
    if c_cnt >= 4:
        constitucionales.append("De cadena: es posible reorganizar el esqueleto carbonado (ramificaciones).")
    if c_cnt >= 3 and (has_sm("[OH,Cl,Br,F,I,NH2]") or has_sm("[CX3]=[CX3]") or has_sm("[CX2]#[CX2]")):
        constitucionales.append("De posición: el grupo funcional o insaturación puede ubicarse en otro carbono.")
    if has_sm("[OX2H][CX4]") and c_cnt >= 2:
        constitucionales.append("De función (Alcohol ↔ Éter): misma fórmula molecular, distinto grupo funcional.")
    if has_sm("[CX3](=O)") and c_cnt >= 3:
        constitucionales.append("De función (Aldehído ↔ Cetona): comparten la fórmula CₙH₂ₙO (o equivalente).")
    if has_sm("[CX3](=O)[OX2H1]") and c_cnt >= 2:
        constitucionales.append("De función (Ácido carboxílico ↔ Éster): isómeros funcionales clásicos.")
    if has_sm("c1ccccc1") and len([a for a in m.GetAtoms() if a.GetIsAromatic() and any(nb.GetSymbol() != "C" or not nb.GetIsAromatic() for nb in a.GetNeighbors())]) >= 2:
        constitucionales.append("De posición aromática: isómeros orto (1,2), meta (1,3) y para (1,4).")
    if not constitucionales:
        constitucionales.append(f"Con fórmula {formatear_formula_unicode(formula)} hay conectividad muy limitada para isómeros estructurales.")

    # 2. Isómeros espaciales (estereoisómeros: ópticos R/S y geométricos E/Z o cis/trans)
    espaciales: list[str] = []
    try:
        quirales = Chem.FindMolChiralCenters(m, includeUnassigned=True, useLegacyImplementation=False)
    except Exception:
        quirales = []
    n_q = len(quirales)

    # Dobles enlaces capaces de E/Z (cada C sp² con 2 sustituyentes distintos)
    n_ez = 0
    ri = m.GetRingInfo()
    for b in m.GetBonds():
        if b.GetBondType() == Chem.BondType.DOUBLE and not b.IsInRing():
            a1, a2 = b.GetBeginAtom(), b.GetEndAtom()
            if a1.GetSymbol() == "C" and a2.GetSymbol() == "C":
                # Aproximación determinista con rangos canónicos de sus vecinos (incluyendo H implícitos)
                ranks = list(Chem.CanonicalRankAtoms(m, breakTies=False))
                def _sig(atom, other_idx):
                    sigs = [ranks[nb.GetIdx()] for nb in atom.GetNeighbors() if nb.GetIdx() != other_idx]
                    sigs.extend([-1] * atom.GetTotalNumHs())
                    return sigs
                s1 = _sig(a1, a2.GetIdx())
                s2 = _sig(a2, a1.GetIdx())
                if len(s1) == 2 and len(s2) == 2 and s1[0] != s1[1] and s2[0] != s2[1]:
                    n_ez += 1

    max_est = 2 ** (n_q + n_ez)
    if n_q > 0:
        etq = ", ".join(f"C{idx+1} ({cfg})" for idx, cfg in quirales)
        espaciales.append(f"Isomería óptica (R/S): {n_q} centro(s) quiral(es) detectado(s) [{etq}].")
        espaciales.append(f"Máximo teórico de estereoisómeros ópticos: 2^{n_q} = {2**n_q} ({2**(n_q-1)} par(es) de enantiómeros).")
        if n_q >= 2:
            espaciales.append("Si existe un plano de simetría interno, alguno puede ser compuesto MESO (aquiral).")
    else:
        espaciales.append("Sin centros quirales sp³ detectados (aquiral respecto a R/S).")

    if n_ez > 0:
        espaciales.append(f"Isomería geométrica E/Z: {n_ez} doble(s) enlace(s) C=C capaz(ces) de isomería cis/trans (E/Z).")

    # Ciclos saturados con ≥2 sustituyentes distintos
    for ring in ri.AtomRings():
        if len(ring) >= 3 and all(not m.GetAtomWithIdx(i).GetIsAromatic() for i in ring):
            sub_atoms = [i for i in ring if m.GetAtomWithIdx(i).GetDegree() >= 3]
            if len(sub_atoms) >= 2:
                espaciales.append(f"Isomería cis/trans en ciclo de {len(ring)} miembros ({len(sub_atoms)} vértices sustituidos).")
                break

    # 3. Isómeros conformacionales (rotámeros / silla)
    conformacionales: list[str] = []
    cc_rotables = 0
    for b in m.GetBonds():
        if (b.GetBondType() == Chem.BondType.SINGLE and not b.IsInRing()
                and b.GetBeginAtom().GetSymbol() == "C" and b.GetEndAtom().GetSymbol() == "C"):
            cc_rotables += 1
    if cc_rotables > 0:
        conformacionales.append(f"Rotámeros (Newman): {cc_rotables} enlace(s) simple(s) C–C acíclico(s) con rotación libre (alternada, gauche, anti, eclipsada).")
    if any(len(r) == 6 and all(not m.GetAtomWithIdx(i).GetIsAromatic() for i in r) for r in ri.AtomRings()):
        conformacionales.append("Conformación de ciclohexano: equilibrio silla ↔ bote retorcido ↔ silla invertida (axial ↔ ecuatorial).")
    if not conformacionales:
        conformacionales.append("Estructura rígida (anillo plano o pocos enlaces simples C–C acíclicos).")

    # 4. Tautomería
    tautomeria: list[str] = []
    if has_sm("[CX3](=O)[CX4H1,CX4H2,CX4H3]"):
        tautomeria.append("Tautomería ceto-enólica: posee protón α junto al carbonilo C=O (equilibrio rápido).")
    if has_sm("[CX3](=O)[NX3H1,NX3H2]"):
        tautomeria.append("Tautomería amida ↔ ácido imídico.")
    if not tautomeria:
        tautomeria.append("No se detecta tautomería ceto-enólica ni imínica típica.")

    resumen = (
        f"{formatear_formula_unicode(formula)} · {n_q} quiral(es), {n_ez} E/Z → "
        f"hasta {max_est} estereoisómero(s) espacial(es) · {cc_rotables} enlace(s) C–C rotable(s)."
    )
    return {
        "valido": True, "n_quirales": n_q, "max_estereo": max_est, "n_ez": n_ez,
        "constitucionales": constitucionales, "espaciales": espaciales,
        "conformacionales": conformacionales, "tautomeria": tautomeria,
        "resumen": resumen, "cc_rotables": cc_rotables,
    }

# ==================== 3. BASE CURADA EN ESPAÑOL ====================

"""Datos didácticos curados en español para LQO (sin inventar datos con IA)."""
from typing import Any

# Ejemplos precargados (clave -> dict)
MOLECULAS_CURADAS: list[dict[str, Any]] = [
    {
        "iupac": "3-fenilbutan-2-ol",
        "comun": "Alcohol α-metilbencil metílico",
        "smiles": "CC(O)C(C)c1ccccc1",
        "familia": "Alcohol secundario aromático",
        "pista": "Cadena principal de 4 carbonos con -OH en C2 (mayor prioridad que el fenilo en C3).",
        "nota": "Tiene 2 centros quirales (C2 y C3): presenta 4 estereoisómeros posibles (2 pares de enantiómeros).",
        "ebullicion": "≈ 214 °C",
    },
    {
        "iupac": "propan-2-ona",
        "comun": "Acetona",
        "smiles": "CC(=O)C",
        "familia": "Cetona",
        "pista": "Cadena de 3 carbonos con grupo carbonilo C=O interno.",
        "nota": "Solvente polar aprótico clásico en reacciones SN2.",
        "ebullicion": "56.1 °C",
    },
    {
        "iupac": "metilbenceno",
        "comun": "Tolueno",
        "smiles": "Cc1ccccc1",
        "familia": "Hidrocarburo aromático",
        "pista": "Anillo de benceno con un único sustituyente metilo (-CH3).",
        "nota": "El metilo es activante y orientador orto/para en sustitución electrofílica aromática.",
        "ebullicion": "110.6 °C",
    },
    {
        "iupac": "ácido etanoico",
        "comun": "Ácido acético",
        "smiles": "CC(=O)O",
        "familia": "Ácido carboxílico",
        "pista": "2 carbonos con grupo carboxilo -COOH terminal.",
        "nota": "Forma dímeros por puentes de hidrógeno; pKa ≈ 4.76.",
        "ebullicion": "117.9 °C",
    },
    {
        "iupac": "etanol",
        "comun": "Alcohol etílico",
        "smiles": "CCO",
        "familia": "Alcohol primario",
        "pista": "2 carbonos con un grupo -OH.",
        "nota": "Solvente polar prótico; miscible con agua por puentes de hidrógeno.",
        "ebullicion": "78.4 °C",
    },
    {
        "iupac": "benceno",
        "comun": "Benceno",
        "smiles": "c1ccccc1",
        "familia": "Aromático",
        "pista": "Anillo plano de 6 carbonos conjugados (6 electrones π, regla de Hückel).",
        "nota": "IDH = 4 (1 anillo + 3 enlaces π conjugados).",
        "ebullicion": "80.1 °C",
    },
    {
        "iupac": "fenol",
        "comun": "Ácido fénico / Hidroxibenceno",
        "smiles": "Oc1ccccc1",
        "familia": "Fenol",
        "pista": "Grupo -OH unido directamente a un anillo aromático.",
        "nota": "Mucho más ácido que un alcohol alifático (pKa ≈ 10.0) por resonancia del ion fenóxido.",
        "ebullicion": "181.7 °C",
    },
    {
        "iupac": "anilina",
        "comun": "Fenilamina / Bencenamina",
        "smiles": "Nc1ccccc1",
        "familia": "Amina aromática",
        "pista": "Grupo -NH2 unido directamente al anillo de benceno.",
        "nota": "Menos básica que las aminas alifáticas porque el par libre del N se deslocaliza en el anillo.",
        "ebullicion": "184.1 °C",
    },
    {
        "iupac": "benzaldehído",
        "comun": "Aldehído benzoico",
        "smiles": "O=Cc1ccccc1",
        "familia": "Aldehído aromático",
        "pista": "Grupo -CHO unido a un anillo de benceno.",
        "nota": "Responsable del aroma a almendras amargas; no tiene hidrógenos α.",
        "ebullicion": "178.1 °C",
    },
    {
        "iupac": "ácido benzoico",
        "comun": "Ácido bencenocarboxílico",
        "smiles": "O=C(O)c1ccccc1",
        "familia": "Ácido carboxílico aromático",
        "pista": "Grupo -COOH unido a un anillo de benceno.",
        "nota": "Conservador alimentario común; pKa ≈ 4.20.",
        "ebullicion": "249.2 °C",
    },
    {
        "iupac": "etenilbenceno",
        "comun": "Estireno",
        "smiles": "C=Cc1ccccc1",
        "familia": "Alqueno aromático",
        "pista": "Grupo vinilo (-CH=CH2) conjugado con un anillo de benceno.",
        "nota": "Monómero industrial del poliestireno (PS).",
        "ebullicion": "145.2 °C",
    },
    {
        "iupac": "nitrobenceno",
        "comun": "Esencia de mirbana",
        "smiles": "O=[N+]([O-])c1ccccc1",
        "familia": "Nitrocompuesto aromático",
        "pista": "Grupo -NO2 fuertemente electroatractor sobre benceno.",
        "nota": "Desactivante y orientador meta en SEA.",
        "ebullicion": "210.8 °C",
    },
    {
        "iupac": "ciclohexano",
        "comun": "Hexahidrobenceno",
        "smiles": "C1CCCCC1",
        "familia": "Cicloalcano",
        "pista": "Anillo saturado de 6 carbonos sp³ (sin enlaces dobles).",
        "nota": "Su conformación de silla elimina la tensión angular y torsional.",
        "ebullicion": "80.7 °C",
    },
    {
        "iupac": "piridina",
        "comun": "Azina",
        "smiles": "c1ccncc1",
        "familia": "Heterociclo aromático",
        "pista": "Anillo aromático de 6 miembros con 1 átomo de nitrógeno.",
        "nota": "Base débil (pKa del ácido conjugado ≈ 5.2); su par libre no participa en el sexteto π.",
        "ebullicion": "115.2 °C",
    },
    {
        "iupac": "etanoato de etilo",
        "comun": "Acetato de etilo",
        "smiles": "CCOC(C)=O",
        "familia": "Éster",
        "pista": "Éster derivado de ácido etanoico + etanol.",
        "nota": "Solvente orgánico de baja toxicidad muy usado en extracciones.",
        "ebullicion": "77.1 °C",
    },
    {
        "iupac": "clorobenceno",
        "comun": "Cloruro de fenilo",
        "smiles": "Clc1ccccc1",
        "familia": "Haluro de arilo",
        "pista": "Átomo de cloro unido directamente a benceno.",
        "nota": "Desactivante por efecto inductivo pero orientador orto/para por resonancia.",
        "ebullicion": "131.7 °C",
    },
]

# Índice rápido por SMILES canónico (se completa en tiempo de ejecución con RDKit)
_INDICE_SMILES: dict[str, dict[str, Any]] = {}


def buscar_curada_por_smiles(smiles_canonico: str) -> dict[str, Any] | None:
    if not _INDICE_SMILES:
        try:
            from rdkit import Chem
            for item in MOLECULAS_CURADAS:
                m = Chem.MolFromSmiles(item["smiles"])
                if m is not None:
                    _INDICE_SMILES[Chem.MolToSmiles(m, canonical=True, isomericSmiles=True)] = item
        except Exception:
            for item in MOLECULAS_CURADAS:
                _INDICE_SMILES[item["smiles"]] = item
    return _INDICE_SMILES.get(smiles_canonico)


# Mecanismos didácticos base (extensible vía JSON en lqo/data/mechanisms/)
MECANISMOS_BASE: list[dict[str, Any]] = [
    {
        "nombre": "Sustitución Nucleofílica Bimolecular (SN2)",
        "categoria": "Sustitución",
        "cinetica": "v = k [Sustrato][Nucleófilo]",
        "pasos": [
            "1. El nucleófilo ataca el carbono electrófilo por la cara opuesta (180°) al grupo saliente.",
            "2. Estado de transición concertado trigonal bipiramidal (pentacoordinado).",
            "3. Salida del grupo saliente con inversión total de configuración (Walden).",
        ],
        "condiciones": "Sustrato metílico o 1° · Nucleófilo fuerte · Solvente polar aprótico (DMSO, acetona, DMF).",
        "ejemplo": "CH3CH2Br + HO⁻ → CH3CH2OH + Br⁻",
    },
    {
        "nombre": "Sustitución Nucleofílica Unimolecular (SN1)",
        "categoria": "Sustitución",
        "cinetica": "v = k [Sustrato]",
        "pasos": [
            "1. Ionización lenta: salida del grupo saliente formando un carbocatión plano sp².",
            "2. Posible transposición de hidruro o metilo si genera un carbocatión más estable.",
            "3. Ataque del nucleófilo por ambas caras → mezcla racémica.",
        ],
        "condiciones": "Sustrato 3°, alílico o bencílico · Solvente polar prótico (H2O, MeOH, EtOH).",
        "ejemplo": "(CH3)3CBr + H2O → (CH3)3COH + HBr",
    },
    {
        "nombre": "Eliminación Bimolecular (E2)",
        "categoria": "Eliminación",
        "cinetica": "v = k [Sustrato][Base]",
        "pasos": [
            "1. La base fuerte abstrae un protón β en conformación anti-periplanar (180°) respecto al grupo saliente.",
            "2. Formación concertada del doble enlace π mientras sale el grupo saliente.",
            "3. Base pequeña → producto Zaitsev (más sustituido); base voluminosa (t-BuOK) → Hofmann.",
        ],
        "condiciones": "Base fuerte · Calentamiento · Geometría anti-periplanar obligatoria.",
        "ejemplo": "2-bromobutano + EtO⁻ → but-2-eno (mayoritario)",
    },
    {
        "nombre": "Eliminación Unimolecular (E1)",
        "categoria": "Eliminación",
        "cinetica": "v = k [Sustrato]",
        "pasos": [
            "1. Formación lenta del carbocatión (igual que SN1).",
            "2. Desprotonación de un carbono β por una base débil o solvente.",
            "3. Se favorece el alqueno más sustituido y estable (Zaitsev).",
        ],
        "condiciones": "Sustrato 3° · Base débil · Alta temperatura · Solvente polar prótico.",
        "ejemplo": "(CH3)3COH + H2SO4 (Δ) → isobuteno + H2O",
    },
    {
        "nombre": "Sustitución Electrofílica Aromática (SEA)",
        "categoria": "Aromáticos",
        "cinetica": "2 etapas (complejo σ / arenio)",
        "pasos": [
            "1. Generación del electrófilo fuerte (ej. NO2⁺, Br⁺, RCO⁺).",
            "2. Ataque del anillo aromático al electrófilo (etapa lenta, pierde aromaticidad) → ion arenio.",
            "3. Desprotonación rápida que restaura la aromaticidad del anillo.",
        ],
        "condiciones": "Ácido de Lewis (FeBr3, AlCl3) o mezcla sulfonítrica (HNO3/H2SO4).",
        "ejemplo": "Benceno + HNO3/H2SO4 → Nitrobenceno + H2O",
    },
    {
        "nombre": "Adición Nucleofílica a Carbonilos",
        "categoria": "Carbonilos",
        "cinetica": "Depende de nucleófilo y catálisis",
        "pasos": [
            "1. El nucleófilo ataca al carbono carbonílico electrófilo (δ+) según ángulo de Bürgi-Dunitz (~107°).",
            "2. El enlace π C=O se rompe formando un alcóxido tetraédrico.",
            "3. Protonación del oxígeno para generar el alcohol correspondiente.",
        ],
        "condiciones": "Aldehídos más reactivos que cetonas (menos impedimento estérico y menor donación inductiva).",
        "ejemplo": "Acetona + NaBH4 / H3O⁺ → propan-2-ol",
    },
]

# Tabla de referencia pKa (valores aproximados clásicos de Bruice / Wade)
TABLA_PKA: list[tuple[str, str, str]] = [
    ("HI / HCl / H2SO4", "Ácidos minerales fuertes", "−10 a −7"),
    ("R-SO3H", "Ácidos sulfónicos", "≈ −6.5"),
    ("R-COOH", "Ácidos carboxílicos", "3.8 – 5.0"),
    ("NH4⁺ / R-NH3⁺", "Iones amonio", "9.2 – 11.0"),
    ("Ar-OH", "Fenoles", "≈ 10.0"),
    ("R-SH", "Tioles", "≈ 10.5"),
    ("H2O", "Agua", "15.7"),
    ("R-OH", "Alcoholes", "16 – 18"),
    ("R-CO-CH3", "Cetonas (protón α)", "≈ 20"),
    ("R-C≡C-H", "Alquinos terminales", "≈ 25"),
    ("NH3 / R-NH2", "Amoníaco / Aminas", "36 – 40"),
    ("H2C=CH2", "Alquenos", "≈ 44"),
    ("R-CH3", "Alcanos", "≈ 50"),
]

# Tarjetas didácticas para repaso rápido
FLASHCARDS: list[tuple[str, str]] = [
    ("¿Qué es la regla de Hückel para aromaticidad?", "Anillo cíclico, plano, completamente conjugado y con 4n + 2 electrones π (2, 6, 10, 14…)."),
    ("¿Cuándo gana SN2 frente a SN1?", "Con sustrato metílico o primario, nucleófilo fuerte y solvente polar aprótico (acetona, DMSO, DMF)."),
    ("¿Qué es la inversión de Walden?", "Inversión tridimensional del centro quiral en una reacción SN2 porque el nucleófilo entra a 180° del grupo saliente."),
    ("¿Regla de Zaitsev vs Hofmann en E2?", "Zaitsev da el alqueno más sustituido (base pequeña). Hofmann da el menos sustituido (base voluminosa como t-BuOK)."),
    ("¿Cómo calcular el IDH rápidamente?", "IDH = (2C + 2 + N − H − X) / 2. Cada anillo o enlace π aporta 1 unidad de insaturación."),
    ("¿Por qué el fenol es más ácido que el etanol?", "Porque la base conjugada (fenóxido) estabiliza la carga negativa por resonancia en el anillo aromático."),
    ("¿Banda típica de -OH en IR?", "Banda ancha e intensa alrededor de 3200–3600 cm⁻¹ (estiramiento O–H por puentes de hidrógeno)."),
    ("¿Banda típica de C=O en IR?", "Pico muy intenso y agudo cerca de 1680–1750 cm⁻¹."),
]

# ==================== 3B. 30 MECANISMOS GRÁFICOS ANIMADOS ====================

"""Base gráfica extensa de mecanismos orgánicos con electrones y flechas curvas animadas."""
from typing import Any

# Cada paso tiene:
#  titulo, texto, tipo (reactivos | ts | intermedio | producto)
#  nodos: list[{id, label, x, y, color?, charge?, lp?, rad?, ring?}]  (x,y en espacio 0..100 x 0..100)
#  enlaces: list[{a, b, order (1,2,3,0=parcial), dash?}]
#  flechas: list[{from:[x,y], to:[x,y], ctrl:[x,y], e (2 o 1), color?}]
MECANISMOS_GRAFICOS: list[dict[str, Any]] = [
    {
        "id": "sn2",
        "nombre": "SN2 — Sustitución Nucleofílica Bimolecular",
        "categoria": "Sustitución",
        "cinetica": "v = k [Sustrato][Nu⁻]",
        "condiciones": "Sustrato metílico o 1° · Nucleófilo fuerte · Solvente polar aprótico (acetona, DMSO, DMF).",
        "estereo": "Inversión total de configuración (Walden).",
        "ejemplo": "HO⁻ + CH₃–Br → HO–CH₃ + Br⁻",
        "pasos": [
            {
                "titulo": "1. Ataque dorsal del nucleófilo (concertado)",
                "texto": "El par libre del HO⁻ ataca el C electrófilo (δ+) a 180° del Br mientras el enlace C–Br se rompe.",
                "nodos": [
                    {"id": "nu", "label": "HO", "x": 16, "y": 50, "color": "#ef4444", "charge": "−", "lp": "top,bottom,left"},
                    {"id": "c", "label": "C", "x": 48, "y": 50, "charge": "δ+"},
                    {"id": "h1", "label": "H", "x": 42, "y": 24},
                    {"id": "h2", "label": "H", "x": 42, "y": 76},
                    {"id": "h3", "label": "CH₃", "x": 62, "y": 24},
                    {"id": "lg", "label": "Br", "x": 82, "y": 50, "color": "#b45309", "charge": "δ−", "lp": "top,bottom,right"},
                ],
                "enlaces": [
                    {"a": "c", "b": "h1", "order": 1}, {"a": "c", "b": "h2", "order": 1},
                    {"a": "c", "b": "h3", "order": 1}, {"a": "c", "b": "lg", "order": 1},
                ],
                "flechas": [
                    {"from": [24, 46], "ctrl": [34, 24], "to": [45, 44], "e": 2, "color": "#38bdf8"},
                    {"from": [62, 47], "ctrl": [70, 28], "to": [78, 42], "e": 2, "color": "#fb7185"},
                ],
            },
            {
                "titulo": "2. Estado de transición [‡] (pentacoordinado)",
                "texto": "Los sustituyentes quedan en un plano trigonal; los enlaces O···C y C···Br son parciales (50%).",
                "nodos": [
                    {"id": "nu", "label": "HO", "x": 20, "y": 50, "color": "#ef4444", "charge": "δ−"},
                    {"id": "c", "label": "C", "x": 50, "y": 50},
                    {"id": "h1", "label": "H", "x": 50, "y": 22},
                    {"id": "h2", "label": "H", "x": 50, "y": 78},
                    {"id": "lg", "label": "Br", "x": 80, "y": 50, "color": "#b45309", "charge": "δ−"},
                ],
                "enlaces": [
                    {"a": "nu", "b": "c", "order": 0}, {"a": "c", "b": "lg", "order": 0},
                    {"a": "c", "b": "h1", "order": 1}, {"a": "c", "b": "h2", "order": 1},
                ],
                "flechas": [],
            },
            {
                "titulo": "3. Producto con inversión de Walden",
                "texto": "El alcohol se forma con geometría invertida y el ion Br⁻ sale llevándose el par de electrones.",
                "nodos": [
                    {"id": "nu", "label": "HO", "x": 20, "y": 50, "color": "#ef4444", "lp": "top,bottom"},
                    {"id": "c", "label": "C", "x": 46, "y": 50},
                    {"id": "h1", "label": "H", "x": 58, "y": 24},
                    {"id": "h2", "label": "H", "x": 58, "y": 76},
                    {"id": "lg", "label": "Br", "x": 84, "y": 50, "color": "#b45309", "charge": "−", "lp": "top,bottom,left,right"},
                ],
                "enlaces": [
                    {"a": "nu", "b": "c", "order": 1}, {"a": "c", "b": "h1", "order": 1}, {"a": "c", "b": "h2", "order": 1},
                ],
                "flechas": [],
            },
        ],
    },
    {
        "id": "sn1",
        "nombre": "SN1 — Sustitución Nucleofílica Unimolecular",
        "categoria": "Sustitución",
        "cinetica": "v = k [Sustrato]",
        "condiciones": "Sustrato 3°, alílico o bencílico · Solvente polar prótico (H₂O, MeOH, EtOH).",
        "estereo": "Mezcla racémica (ataque por ambas caras del carbocatión plano).",
        "ejemplo": "(CH₃)₃C–Br + H₂O → (CH₃)₃C–OH + HBr",
        "pasos": [
            {
                "titulo": "1. Ionización lenta (heterólisis)",
                "texto": "El enlace C–Br se rompe hacia el bromo formando un carbocatión terciario estable.",
                "nodos": [
                    {"id": "m1", "label": "CH₃", "x": 22, "y": 26}, {"id": "m2", "label": "CH₃", "x": 22, "y": 74},
                    {"id": "c", "label": "C", "x": 46, "y": 50}, {"id": "m3", "label": "CH₃", "x": 46, "y": 18},
                    {"id": "lg", "label": "Br", "x": 78, "y": 50, "color": "#b45309", "lp": "top,bottom,right"},
                ],
                "enlaces": [
                    {"a": "c", "b": "m1", "order": 1}, {"a": "c", "b": "m2", "order": 1},
                    {"a": "c", "b": "m3", "order": 1}, {"a": "c", "b": "lg", "order": 1},
                ],
                "flechas": [
                    {"from": [60, 48], "ctrl": [67, 26], "to": [75, 42], "e": 2, "color": "#fb7185"},
                ],
            },
            {
                "titulo": "2. Ataque nucleofílico al carbocatión sp²",
                "texto": "El agua (H₂O) dona un par libre al orbital p vacío del carbocatión plano por delante o por detrás.",
                "nodos": [
                    {"id": "nu", "label": "H₂O", "x": 18, "y": 50, "color": "#ef4444", "lp": "top,bottom"},
                    {"id": "c", "label": "C", "x": 52, "y": 50, "charge": "+"},
                    {"id": "m1", "label": "CH₃", "x": 72, "y": 24}, {"id": "m2", "label": "CH₃", "x": 72, "y": 76},
                    {"id": "m3", "label": "CH₃", "x": 82, "y": 50},
                ],
                "enlaces": [
                    {"a": "c", "b": "m1", "order": 1}, {"a": "c", "b": "m2", "order": 1}, {"a": "c", "b": "m3", "order": 1},
                ],
                "flechas": [
                    {"from": [26, 44], "ctrl": [37, 20], "to": [49, 44], "e": 2, "color": "#38bdf8"},
                ],
            },
            {
                "titulo": "3. Desprotonación rápida → alcohol",
                "texto": "Otra molécula de H₂O retira un H⁺ del ion oxonio formando el alcohol terciario neutro.",
                "nodos": [
                    {"id": "b", "label": "H₂O", "x": 14, "y": 28, "color": "#ef4444", "lp": "right"},
                    {"id": "h", "label": "H", "x": 32, "y": 32},
                    {"id": "o", "label": "O", "x": 42, "y": 52, "color": "#ef4444", "charge": "+"},
                    {"id": "c", "label": "C(CH₃)₃", "x": 74, "y": 52},
                ],
                "enlaces": [{"a": "h", "b": "o", "order": 1}, {"a": "o", "b": "c", "order": 1}],
                "flechas": [
                    {"from": [22, 26], "ctrl": [26, 12], "to": [30, 26], "e": 2, "color": "#38bdf8"},
                    {"from": [36, 41], "ctrl": [45, 30], "to": [44, 45], "e": 2, "color": "#fb7185"},
                ],
            },
        ],
    },
    {
        "id": "e2",
        "nombre": "E2 — Eliminación Bimolecular (Zaitsev / Hofmann)",
        "categoria": "Eliminación",
        "cinetica": "v = k [Sustrato][Base]",
        "condiciones": "Base fuerte (EtO⁻ o t-BuOK) · Calor · H β anti-periplanar (180°) al grupo saliente.",
        "estereo": "Estereoespecífica (anti-periplanar). Base pequeña → Zaitsev; voluminosa → Hofmann.",
        "ejemplo": "CH₃–CH(Br)–CH₂–CH₃ + EtO⁻ → CH₃–CH=CH–CH₃ + EtOH + Br⁻",
        "pasos": [
            {
                "titulo": "1. Abstracción concertada del protón β",
                "texto": "3 flechas simultáneas: la base toma H β, los electrones C–H forman el enlace π y Br⁻ sale.",
                "nodos": [
                    {"id": "b", "label": "RO", "x": 14, "y": 24, "color": "#ef4444", "charge": "−", "lp": "bottom,right"},
                    {"id": "h", "label": "H", "x": 36, "y": 24},
                    {"id": "cb", "label": "Cβ", "x": 36, "y": 52},
                    {"id": "ca", "label": "Cα", "x": 64, "y": 52},
                    {"id": "lg", "label": "Br", "x": 64, "y": 80, "color": "#b45309", "lp": "left,right,bottom"},
                ],
                "enlaces": [
                    {"a": "h", "b": "cb", "order": 1}, {"a": "cb", "b": "ca", "order": 1}, {"a": "ca", "b": "lg", "order": 1},
                ],
                "flechas": [
                    {"from": [22, 23], "ctrl": [28, 10], "to": [33, 21], "e": 2, "color": "#38bdf8"},
                    {"from": [36, 36], "ctrl": [50, 32], "to": [50, 48], "e": 2, "color": "#10b981"},
                    {"from": [64, 65], "ctrl": [78, 66], "to": [70, 78], "e": 2, "color": "#fb7185"},
                ],
            },
            {
                "titulo": "2. Alqueno formado + ROH + Br⁻",
                "texto": "Se obtiene el doble enlace C=C en un solo paso sin formar carbocatión.",
                "nodos": [
                    {"id": "cb", "label": "RCH", "x": 28, "y": 50},
                    {"id": "ca", "label": "CHR'", "x": 58, "y": 50},
                    {"id": "lg", "label": "Br", "x": 84, "y": 50, "color": "#b45309", "charge": "−", "lp": "top,bottom,left,right"},
                ],
                "enlaces": [{"a": "cb", "b": "ca", "order": 2}],
                "flechas": [],
            },
        ],
    },
    {
        "id": "e1",
        "nombre": "E1 — Eliminación Unimolecular",
        "categoria": "Eliminación",
        "cinetica": "v = k [Sustrato]",
        "condiciones": "Sustrato 3° · Base débil · Alta temperatura · Solvente polar prótico.",
        "estereo": "Regla de Zaitsev (alqueno más sustituido y estable).",
        "ejemplo": "(CH₃)₃C–OH + H₂SO₄ (Δ) → (CH₃)₂C=CH₂ + H₂O",
        "pasos": [
            {
                "titulo": "1. Formación del carbocatión terciario",
                "texto": "Sale el grupo saliente (ej. H₂O tras protonar -OH) dejando un carbocatión plano sp².",
                "nodos": [
                    {"id": "c", "label": "C", "x": 38, "y": 50},
                    {"id": "m", "label": "(CH₃)₂", "x": 16, "y": 50},
                    {"id": "ch3", "label": "CH₃", "x": 38, "y": 22},
                    {"id": "lg", "label": "OH₂", "x": 76, "y": 50, "color": "#ef4444", "charge": "+"},
                ],
                "enlaces": [
                    {"a": "c", "b": "m", "order": 1}, {"a": "c", "b": "ch3", "order": 1}, {"a": "c", "b": "lg", "order": 1},
                ],
                "flechas": [
                    {"from": [54, 48], "ctrl": [62, 26], "to": [72, 42], "e": 2, "color": "#fb7185"},
                ],
            },
            {
                "titulo": "2. Pérdida de H⁺ β → alqueno Zaitsev",
                "texto": "Una base débil (H₂O o HSO₄⁻) desprotona un carbono vecino formando el doble enlace.",
                "nodos": [
                    {"id": "b", "label": "H₂O", "x": 14, "y": 24, "color": "#ef4444", "lp": "right"},
                    {"id": "h", "label": "H", "x": 36, "y": 24},
                    {"id": "cb", "label": "CH₂", "x": 36, "y": 54},
                    {"id": "ca", "label": "C(CH₃)₂", "x": 68, "y": 54, "charge": "+"},
                ],
                "enlaces": [{"a": "h", "b": "cb", "order": 1}, {"a": "cb", "b": "ca", "order": 1}],
                "flechas": [
                    {"from": [22, 23], "ctrl": [28, 10], "to": [33, 21], "e": 2, "color": "#38bdf8"},
                    {"from": [36, 38], "ctrl": [50, 34], "to": [52, 50], "e": 2, "color": "#10b981"},
                ],
            },
        ],
    },
    {
        "id": "e1cb",
        "nombre": "E1cB — Eliminación por Base Conjugada",
        "categoria": "Eliminación",
        "cinetica": "v = k [Sustrato][Base] (reversible)",
        "condiciones": "Grupo atractor (C=O, NO₂, CN) en posición β · Mal grupo saliente (-OH, -OR).",
        "estereo": "Intermedio carbanión / enolato estabilizado por resonancia.",
        "ejemplo": "β-hidroxicetona + HO⁻ → enona α,β-insaturada + H₂O",
        "pasos": [
            {
                "titulo": "1. Formación del enolato (carbanión estabilizado)",
                "texto": "La base arranca el protón ácido α al carbonilo formando un enolato estabilizado.",
                "nodos": [
                    {"id": "b", "label": "HO", "x": 14, "y": 26, "color": "#ef4444", "charge": "−", "lp": "right"},
                    {"id": "h", "label": "H", "x": 32, "y": 26},
                    {"id": "ca", "label": "CH", "x": 32, "y": 56},
                    {"id": "co", "label": "C=O", "x": 32, "y": 82, "color": "#ef4444"},
                    {"id": "cb", "label": "CH₂", "x": 62, "y": 56},
                    {"id": "oh", "label": "OH", "x": 84, "y": 56, "color": "#ef4444"},
                ],
                "enlaces": [
                    {"a": "h", "b": "ca", "order": 1}, {"a": "ca", "b": "co", "order": 1},
                    {"a": "ca", "b": "cb", "order": 1}, {"a": "cb", "b": "oh", "order": 1},
                ],
                "flechas": [
                    {"from": [20, 26], "ctrl": [25, 14], "to": [29, 23], "e": 2, "color": "#38bdf8"},
                    {"from": [32, 38], "ctrl": [44, 42], "to": [38, 50], "e": 2, "color": "#10b981"},
                ],
            },
            {
                "titulo": "2. Expulsión del grupo saliente (-OH)",
                "texto": "El par libre del carbanión empuja hacia el doble enlace expulsando HO⁻.",
                "nodos": [
                    {"id": "ca", "label": "CH", "x": 28, "y": 52, "charge": "−", "lp": "top"},
                    {"id": "co", "label": "C=O", "x": 28, "y": 80, "color": "#ef4444"},
                    {"id": "cb", "label": "CH₂", "x": 58, "y": 52},
                    {"id": "oh", "label": "OH", "x": 84, "y": 52, "color": "#ef4444"},
                ],
                "enlaces": [
                    {"a": "ca", "b": "co", "order": 1}, {"a": "ca", "b": "cb", "order": 1}, {"a": "cb", "b": "oh", "order": 1},
                ],
                "flechas": [
                    {"from": [28, 42], "ctrl": [43, 28], "to": [45, 48], "e": 2, "color": "#38bdf8"},
                    {"from": [69, 49], "ctrl": [75, 30], "to": [80, 44], "e": 2, "color": "#fb7185"},
                ],
            },
        ],
    },
    {
        "id": "add_hbr",
        "nombre": "Adición de HBr a Alquenos (Markovnikov)",
        "categoria": "Alquenos",
        "cinetica": "2 etapas vía carbocatión más estable",
        "condiciones": "HBr anhidro o acuoso (sin peróxidos).",
        "estereo": "Regioselectiva Markovnikov (H al C menos sustituido, Br al más sustituido).",
        "ejemplo": "CH₃–CH=CH₂ + H–Br → CH₃–CH(Br)–CH₃",
        "pasos": [
            {
                "titulo": "1. Protonación del enlace π",
                "texto": "Los electrones π atacan al H⁺ de H–Br formando el carbocatión más sustituido (secundario).",
                "nodos": [
                    {"id": "c1", "label": "CH₃CH", "x": 24, "y": 56},
                    {"id": "c2", "label": "CH₂", "x": 54, "y": 56},
                    {"id": "h", "label": "H", "x": 44, "y": 24},
                    {"id": "br", "label": "Br", "x": 76, "y": 24, "color": "#b45309"},
                ],
                "enlaces": [{"a": "c1", "b": "c2", "order": 2}, {"a": "h", "b": "br", "order": 1}],
                "flechas": [
                    {"from": [39, 50], "ctrl": [34, 30], "to": [41, 25], "e": 2, "color": "#10b981"},
                    {"from": [59, 23], "ctrl": [65, 10], "to": [73, 19], "e": 2, "color": "#fb7185"},
                ],
            },
            {
                "titulo": "2. Captura por el ion bromuro (Br⁻)",
                "texto": "El Br⁻ ataca al carbocatión formando el 2-bromopropano.",
                "nodos": [
                    {"id": "c1", "label": "CH₃CH", "x": 32, "y": 58, "charge": "+"},
                    {"id": "c2", "label": "CH₃", "x": 68, "y": 58},
                    {"id": "br", "label": "Br", "x": 32, "y": 22, "color": "#b45309", "charge": "−", "lp": "top,left,right"},
                ],
                "enlaces": [{"a": "c1", "b": "c2", "order": 1}],
                "flechas": [
                    {"from": [32, 31], "ctrl": [18, 40], "to": [28, 52], "e": 2, "color": "#38bdf8"},
                ],
            },
        ],
    },
    {
        "id": "bromination",
        "nombre": "Bromación de Alquenos (Ion Bromonio)",
        "categoria": "Alquenos",
        "cinetica": "Estereoespecífica vía ion bromonio cíclico",
        "condiciones": "Br₂ en CH₂Cl₂ o CCl₄ (oscuridad).",
        "estereo": "Adición ANTI estricta (trans en cicloalquenos).",
        "ejemplo": "C=C + Br₂ → dibromuro vecinal (anti)",
        "pasos": [
            {
                "titulo": "1. Formación del ion bromonio cíclico",
                "texto": "El alqueno ataca a Br₂ mientras un par libre del bromo cierra el puente de 3 miembros.",
                "nodos": [
                    {"id": "c1", "label": "C", "x": 30, "y": 60},
                    {"id": "c2", "label": "C", "x": 62, "y": 60},
                    {"id": "b1", "label": "Br", "x": 46, "y": 30, "color": "#b45309", "lp": "left"},
                    {"id": "b2", "label": "Br", "x": 82, "y": 30, "color": "#b45309"},
                ],
                "enlaces": [{"a": "c1", "b": "c2", "order": 2}, {"a": "b1", "b": "b2", "order": 1}],
                "flechas": [
                    {"from": [46, 54], "ctrl": [40, 42], "to": [44, 35], "e": 2, "color": "#10b981"},
                    {"from": [62, 29], "ctrl": [69, 14], "to": [78, 25], "e": 2, "color": "#fb7185"},
                    {"from": [39, 32], "ctrl": [24, 42], "to": [28, 54], "e": 2, "color": "#38bdf8"},
                ],
            },
            {
                "titulo": "2. Apertura ANTI por Br⁻",
                "texto": "El Br⁻ ataca por la cara opuesta al puente bromonio generando el producto anti-dibromado.",
                "nodos": [
                    {"id": "c1", "label": "C", "x": 30, "y": 54},
                    {"id": "c2", "label": "C", "x": 62, "y": 54},
                    {"id": "b1", "label": "Br", "x": 46, "y": 24, "color": "#b45309", "charge": "+"},
                    {"id": "b2", "label": "Br", "x": 76, "y": 82, "color": "#b45309", "charge": "−", "lp": "right,bottom"},
                ],
                "enlaces": [
                    {"a": "c1", "b": "c2", "order": 1}, {"a": "c1", "b": "b1", "order": 1}, {"a": "c2", "b": "b1", "order": 1},
                ],
                "flechas": [
                    {"from": [72, 74], "ctrl": [68, 66], "to": [64, 59], "e": 2, "color": "#38bdf8"},
                    {"from": [54, 36], "ctrl": [42, 42], "to": [44, 29], "e": 2, "color": "#fb7185"},
                ],
            },
        ],
    },
    {
        "id": "hydroboration",
        "nombre": "Hidroboración-Oxidación (Anti-Markovnikov)",
        "categoria": "Alquenos",
        "cinetica": "Concertada syn (BH₃) + oxidación básica",
        "condiciones": "1) BH₃·THF  2) H₂O₂, NaOH / H₂O.",
        "estereo": "Regioselectiva Anti-Markovnikov · Adición SYN.",
        "ejemplo": "CH₃CH=CH₂ → CH₃CH₂CH₂OH",
        "pasos": [
            {
                "titulo": "1. Adición concertada SYN de BH₃",
                "texto": "El boro entra en el C menos impedido y el H en el C más sustituido simultáneamente por la misma cara.",
                "nodos": [
                    {"id": "c1", "label": "RCH", "x": 28, "y": 62},
                    {"id": "c2", "label": "CH₂", "x": 62, "y": 62},
                    {"id": "h", "label": "H", "x": 28, "y": 28},
                    {"id": "b", "label": "BH₂", "x": 62, "y": 28, "color": "#f472b6"},
                ],
                "enlaces": [{"a": "c1", "b": "c2", "order": 2}, {"a": "h", "b": "b", "order": 1}],
                "flechas": [
                    {"from": [50, 56], "ctrl": [56, 44], "to": [60, 35], "e": 2, "color": "#10b981"},
                    {"from": [44, 28], "ctrl": [34, 42], "to": [30, 54], "e": 2, "color": "#38bdf8"},
                ],
            },
            {
                "titulo": "2. Oxidación con H₂O₂ / HO⁻ → alcohol",
                "texto": "El grupo -BH₂ se sustituye por -OH con retención total de configuración.",
                "nodos": [
                    {"id": "c1", "label": "RCH₂", "x": 26, "y": 54},
                    {"id": "c2", "label": "CH₂", "x": 54, "y": 54},
                    {"id": "oh", "label": "OH", "x": 80, "y": 54, "color": "#ef4444", "lp": "top,bottom"},
                ],
                "enlaces": [{"a": "c1", "b": "c2", "order": 1}, {"a": "c2", "b": "oh", "order": 1}],
                "flechas": [],
            },
        ],
    },
    {
        "id": "alkyne_hydration",
        "nombre": "Hidratación de Alquinos (Tautomería Ceto-Enólica)",
        "categoria": "Alquinos",
        "cinetica": "Vía catión vinílico / enol",
        "condiciones": "H₂O, H₂SO₄, HgSO₄.",
        "estereo": "El enol tautomeriza rápidamente a la cetona más estable (Markovnikov).",
        "ejemplo": "R–C≡CH + H₂O → R–CO–CH₃",
        "pasos": [
            {
                "titulo": "1. Formación del enol",
                "texto": "El alquino terminal se hidrata siguiendo Markovnikov generando un alcohol vinílico (enol).",
                "nodos": [
                    {"id": "r", "label": "R–C", "x": 28, "y": 58},
                    {"id": "c2", "label": "CH₂", "x": 62, "y": 58},
                    {"id": "oh", "label": "OH", "x": 28, "y": 24, "color": "#ef4444", "lp": "left,top"},
                ],
                "enlaces": [{"a": "r", "b": "c2", "order": 2}, {"a": "r", "b": "oh", "order": 1}],
                "flechas": [
                    {"from": [28, 34], "ctrl": [18, 42], "to": [26, 49], "e": 2, "color": "#38bdf8"},
                    {"from": [45, 52], "ctrl": [56, 36], "to": [62, 50], "e": 2, "color": "#10b981"},
                ],
            },
            {
                "titulo": "2. Tautomería hacia la cetona",
                "texto": "La cetona es mucho más estable termodinámicamente que el enol (enlace C=O más fuerte).",
                "nodos": [
                    {"id": "r", "label": "R–C", "x": 30, "y": 58},
                    {"id": "c2", "label": "CH₃", "x": 66, "y": 58},
                    {"id": "o", "label": "O", "x": 30, "y": 24, "color": "#ef4444", "lp": "left,right"},
                ],
                "enlaces": [{"a": "r", "b": "c2", "order": 1}, {"a": "r", "b": "o", "order": 2}],
                "flechas": [],
            },
        ],
    },
    {
        "id": "radical_hal",
        "nombre": "Halogenación Radicalaria (1 e⁻ / Flecha Anzuelo)",
        "categoria": "Radicales",
        "cinetica": "Cadena radicalaria (iniciación, propagación, terminación)",
        "condiciones": "Cl₂ o Br₂ con luz UV (hν) o calor (Δ).",
        "estereo": "Br₂ es mucho más selectivo hacia carbonos 3° que Cl₂.",
        "ejemplo": "CH₄ + Cl₂ (hν) → CH₃Cl + HCl",
        "pasos": [
            {
                "titulo": "1. Iniciación (ruptura homolítica)",
                "texto": "Cada átomo de cloro se queda con 1 electrón (flechas de media punta / 1 e⁻).",
                "nodos": [
                    {"id": "c1", "label": "Cl", "x": 28, "y": 50, "color": "#22c55e"},
                    {"id": "c2", "label": "Cl", "x": 72, "y": 50, "color": "#22c55e"},
                ],
                "enlaces": [{"a": "c1", "b": "c2", "order": 1}],
                "flechas": [
                    {"from": [46, 48], "ctrl": [38, 28], "to": [32, 42], "e": 1, "color": "#facc15"},
                    {"from": [54, 48], "ctrl": [62, 28], "to": [68, 42], "e": 1, "color": "#facc15"},
                ],
            },
            {
                "titulo": "2. Propagación (abstracción de H•)",
                "texto": "El radical Cl• abstrae un átomo de hidrógeno formando HCl y el radical alquilo CH₃•.",
                "nodos": [
                    {"id": "cl", "label": "Cl", "x": 18, "y": 50, "color": "#22c55e", "rad": True},
                    {"id": "h", "label": "H", "x": 48, "y": 50},
                    {"id": "ch3", "label": "CH₃", "x": 78, "y": 50},
                ],
                "enlaces": [{"a": "h", "b": "ch3", "order": 1}],
                "flechas": [
                    {"from": [24, 46], "ctrl": [32, 28], "to": [36, 46], "e": 1, "color": "#facc15"},
                    {"from": [58, 46], "ctrl": [48, 28], "to": [41, 46], "e": 1, "color": "#facc15"},
                    {"from": [66, 52], "ctrl": [72, 68], "to": [76, 58], "e": 1, "color": "#fb923c"},
                ],
            },
            {
                "titulo": "3. Terminación (recombinación)",
                "texto": "Dos radicales se encuentran y forman un enlace covalente extinguiendo la cadena.",
                "nodos": [
                    {"id": "m", "label": "CH₃", "x": 28, "y": 50, "rad": True},
                    {"id": "cl", "label": "Cl", "x": 72, "y": 50, "color": "#22c55e", "rad": True},
                ],
                "enlaces": [],
                "flechas": [
                    {"from": [36, 46], "ctrl": [44, 30], "to": [49, 46], "e": 1, "color": "#10b981"},
                    {"from": [64, 46], "ctrl": [56, 30], "to": [51, 46], "e": 1, "color": "#10b981"},
                ],
            },
        ],
    },
    {
        "id": "sea_nitration",
        "nombre": "Sustitución Electrofílica Aromática (Nitración)",
        "categoria": "Aromáticos",
        "cinetica": "2 etapas (complejo σ / ion arenio)",
        "condiciones": "HNO₃ + H₂SO₄ concentrados (genera NO₂⁺).",
        "estereo": "Los activantes orientan orto/para; los desactivantes (salvo halógenos) orientan meta.",
        "ejemplo": "C₆H₆ + NO₂⁺ → C₆H₅NO₂ + H⁺",
        "pasos": [
            {
                "titulo": "1. Ataque del benceno al electrófilo NO₂⁺",
                "texto": "Un par de electrones π del anillo ataca al N de NO₂⁺ formando el ion arenio (pierde aromaticidad).",
                "nodos": [
                    {"id": "ar", "label": "C₆H₆", "x": 30, "y": 54, "color": "#34d399"},
                    {"id": "no2", "label": "NO₂", "x": 72, "y": 32, "color": "#3b82f6", "charge": "+"},
                ],
                "enlaces": [],
                "flechas": [
                    {"from": [40, 48], "ctrl": [52, 24], "to": [64, 31], "e": 2, "color": "#10b981"},
                ],
            },
            {
                "titulo": "2. Desprotonación y recuperación aromática",
                "texto": "La base (HSO₄⁻) retira el protón del carbono sp³; el par de electrones restaura el sexteto aromático.",
                "nodos": [
                    {"id": "b", "label": "HSO₄", "x": 16, "y": 24, "color": "#eab308", "charge": "−", "lp": "right"},
                    {"id": "h", "label": "H", "x": 40, "y": 28},
                    {"id": "ar", "label": "Arenio", "x": 48, "y": 60, "charge": "+"},
                    {"id": "no2", "label": "NO₂", "x": 78, "y": 42, "color": "#3b82f6"},
                ],
                "enlaces": [{"a": "h", "b": "ar", "order": 1}, {"a": "ar", "b": "no2", "order": 1}],
                "flechas": [
                    {"from": [24, 24], "ctrl": [30, 12], "to": [36, 23], "e": 2, "color": "#38bdf8"},
                    {"from": [44, 42], "ctrl": [58, 42], "to": [52, 54], "e": 2, "color": "#10b981"},
                ],
            },
        ],
    },
    {
        "id": "sea_fc",
        "nombre": "Acilación de Friedel-Crafts",
        "categoria": "Aromáticos",
        "cinetica": "Vía catión acilio (R–C≡O⁺) sin transposiciones",
        "condiciones": "RCOCl + AlCl₃ anhidro (1.1 eq).",
        "estereo": "Desactiva el anillo producto, evitando poliacilación.",
        "ejemplo": "Benceno + CH₃COCl / AlCl₃ → Acetofenona",
        "pasos": [
            {
                "titulo": "1. Generación y ataque al ion acilio",
                "texto": "AlCl₃ arranca Cl⁻ produciendo el ion acilio estabilizado por resonancia, atacado por el anillo.",
                "nodos": [
                    {"id": "ar", "label": "Ph", "x": 24, "y": 56, "color": "#34d399"},
                    {"id": "c", "label": "C", "x": 58, "y": 38, "charge": "+"},
                    {"id": "o", "label": "O", "x": 82, "y": 38, "color": "#ef4444"},
                    {"id": "r", "label": "CH₃", "x": 58, "y": 68},
                ],
                "enlaces": [{"a": "c", "b": "o", "order": 3}, {"a": "c", "b": "r", "order": 1}],
                "flechas": [
                    {"from": [34, 50], "ctrl": [44, 26], "to": [54, 34], "e": 2, "color": "#10b981"},
                    {"from": [70, 35], "ctrl": [76, 18], "to": [82, 30], "e": 2, "color": "#fb7185"},
                ],
            },
            {
                "titulo": "2. Arilcetona obtenida (acetofenona)",
                "texto": "Tras desprotonar el complejo σ y agregar H₂O se aísla la cetona aromática.",
                "nodos": [
                    {"id": "ar", "label": "Ph", "x": 26, "y": 56, "color": "#34d399"},
                    {"id": "c", "label": "C", "x": 54, "y": 56},
                    {"id": "o", "label": "O", "x": 54, "y": 24, "color": "#ef4444", "lp": "left,right"},
                    {"id": "r", "label": "CH₃", "x": 82, "y": 56},
                ],
                "enlaces": [{"a": "ar", "b": "c", "order": 1}, {"a": "c", "b": "o", "order": 2}, {"a": "c", "b": "r", "order": 1}],
                "flechas": [],
            },
        ],
    },
    {
        "id": "carbonyl_add",
        "nombre": "Adición Nucleofílica a Carbonilos (NaBH₄ / RMgBr)",
        "categoria": "Carbonilos",
        "cinetica": "Ángulo de ataque Bürgi-Dunitz (~107°)",
        "condiciones": "Aldehídos > cetonas en reactividad (menor impedimento estérico).",
        "estereo": "Genera un alcohol nuevo (si los grupos R₁≠R₂, mezcla racémica).",
        "ejemplo": "R₂C=O + H⁻ (NaBH₄) → R₂CH–OH",
        "pasos": [
            {
                "titulo": "1. Ataque nucleofílico al carbono C=O",
                "texto": "El nucleófilo (H⁻ o R⁻) entra a 107° sobre C=O rompiendo el enlace π hacia el oxígeno.",
                "nodos": [
                    {"id": "nu", "label": "Nu", "x": 18, "y": 64, "color": "#38bdf8", "charge": "−", "lp": "top,left"},
                    {"id": "c", "label": "C", "x": 50, "y": 54, "charge": "δ+"},
                    {"id": "o", "label": "O", "x": 50, "y": 20, "color": "#ef4444", "charge": "δ−", "lp": "left,right"},
                    {"id": "r", "label": "R₁,R₂", "x": 80, "y": 64},
                ],
                "enlaces": [{"a": "c", "b": "o", "order": 2}, {"a": "c", "b": "r", "order": 1}],
                "flechas": [
                    {"from": [26, 58], "ctrl": [34, 42], "to": [46, 52], "e": 2, "color": "#38bdf8"},
                    {"from": [54, 38], "ctrl": [66, 28], "to": [56, 20], "e": 2, "color": "#fb7185"},
                ],
            },
            {
                "titulo": "2. Alcóxido tetraédrico → protonación",
                "texto": "El oxígeno negativo captura un protón del solvente / H₃O⁺ formando el alcohol.",
                "nodos": [
                    {"id": "nu", "label": "Nu", "x": 24, "y": 62, "color": "#38bdf8"},
                    {"id": "c", "label": "C", "x": 50, "y": 54},
                    {"id": "o", "label": "O", "x": 50, "y": 22, "color": "#ef4444", "charge": "−", "lp": "top,left,right"},
                    {"id": "h", "label": "H–OH", "x": 80, "y": 22},
                ],
                "enlaces": [{"a": "nu", "b": "c", "order": 1}, {"a": "c", "b": "o", "order": 1}],
                "flechas": [
                    {"from": [58, 22], "ctrl": [66, 8], "to": [73, 18], "e": 2, "color": "#38bdf8"},
                ],
            },
        ],
    },
    {
        "id": "fischer",
        "nombre": "Esterificación de Fischer (Ácido + Alcohol)",
        "categoria": "Ácidos y Derivados",
        "cinetica": "Equilibrio reversible catalizado por H⁺",
        "condiciones": "RCOOH + R'OH + H₂SO₄ cat. (retirar H₂O desplaza a producto).",
        "estereo": "Mecanismo de adición-eliminación tetraédrico.",
        "ejemplo": "CH₃COOH + EtOH ⇌ CH₃COOEt + H₂O",
        "pasos": [
            {
                "titulo": "1. Activación ácida y ataque del alcohol",
                "texto": "El ácido protona el carbonilo para hacerlo mucho más electrófilo y permite el ataque de R'OH.",
                "nodos": [
                    {"id": "al", "label": "R'OH", "x": 18, "y": 58, "color": "#38bdf8", "lp": "top"},
                    {"id": "c", "label": "C", "x": 52, "y": 52},
                    {"id": "o", "label": "OH", "x": 52, "y": 20, "color": "#ef4444", "charge": "+"},
                    {"id": "oh", "label": "OH", "x": 82, "y": 58, "color": "#ef4444"},
                ],
                "enlaces": [{"a": "c", "b": "o", "order": 2}, {"a": "c", "b": "oh", "order": 1}],
                "flechas": [
                    {"from": [27, 50], "ctrl": [37, 36], "to": [48, 48], "e": 2, "color": "#38bdf8"},
                    {"from": [56, 36], "ctrl": [68, 28], "to": [59, 20], "e": 2, "color": "#fb7185"},
                ],
            },
            {
                "titulo": "2. Expulsión de agua y formación del éster",
                "texto": "Un par libre del -OH regenera el doble enlace C=O expulsando H₂O como buen grupo saliente.",
                "nodos": [
                    {"id": "c", "label": "C", "x": 46, "y": 50},
                    {"id": "o", "label": "OH", "x": 46, "y": 20, "color": "#ef4444", "lp": "left,top"},
                    {"id": "or", "label": "OR'", "x": 20, "y": 64, "color": "#38bdf8"},
                    {"id": "w", "label": "OH₂", "x": 78, "y": 64, "color": "#ef4444", "charge": "+"},
                ],
                "enlaces": [{"a": "c", "b": "o", "order": 1}, {"a": "c", "b": "or", "order": 1}, {"a": "c", "b": "w", "order": 1}],
                "flechas": [
                    {"from": [46, 30], "ctrl": [34, 38], "to": [42, 46], "e": 2, "color": "#10b981"},
                    {"from": [60, 56], "ctrl": [68, 42], "to": [73, 56], "e": 2, "color": "#fb7185"},
                ],
            },
        ],
    },
    {
        "id": "aldol",
        "nombre": "Condensación Aldólica (Enolato)",
        "categoria": "Carbonilos",
        "cinetica": "Formación de nuevo enlace C–C",
        "condiciones": "Base (NaOH / H₂O) · Aldehído o cetona con H α · Calor para deshidratar.",
        "estereo": "Da β-hidroxicarbonilo (aldol) y al calentar, enona α,β-insaturada (E).",
        "ejemplo": "2 CH₃CHO → CH₃CH(OH)CH₂CHO → CH₃CH=CHCHO + H₂O",
        "pasos": [
            {
                "titulo": "1. Ataque del enolato a otro carbonilo",
                "texto": "El carbono α nucleofílico del enolato forma un nuevo enlace C–C atacando al C=O electrófilo.",
                "nodos": [
                    {"id": "en", "label": "CH₂", "x": 24, "y": 54, "charge": "−", "lp": "top"},
                    {"id": "co1", "label": "CHO", "x": 24, "y": 82, "color": "#ef4444"},
                    {"id": "c2", "label": "C", "x": 62, "y": 54, "charge": "δ+"},
                    {"id": "o2", "label": "O", "x": 62, "y": 20, "color": "#ef4444", "lp": "left,right"},
                    {"id": "r2", "label": "R", "x": 84, "y": 64},
                ],
                "enlaces": [{"a": "en", "b": "co1", "order": 1}, {"a": "c2", "b": "o2", "order": 2}, {"a": "c2", "b": "r2", "order": 1}],
                "flechas": [
                    {"from": [32, 48], "ctrl": [46, 30], "to": [58, 48], "e": 2, "color": "#38bdf8"},
                    {"from": [66, 36], "ctrl": [78, 28], "to": [69, 20], "e": 2, "color": "#fb7185"},
                ],
            },
            {
                "titulo": "2. Aldol formado (β-hidroxialdehído)",
                "texto": "Al protonar el alcóxido resulta el aldol; con calor pierde H₂O (vía E1cB) dando la enona.",
                "nodos": [
                    {"id": "c1", "label": "CH₂", "x": 30, "y": 58},
                    {"id": "co1", "label": "CHO", "x": 30, "y": 84, "color": "#ef4444"},
                    {"id": "c2", "label": "CH", "x": 62, "y": 58},
                    {"id": "oh", "label": "OH", "x": 62, "y": 24, "color": "#ef4444", "lp": "left,right"},
                ],
                "enlaces": [{"a": "c1", "b": "co1", "order": 1}, {"a": "c1", "b": "c2", "order": 1}, {"a": "c2", "b": "oh", "order": 1}],
                "flechas": [],
            },
        ],
    },
    {
        "id": "diels_alder",
        "nombre": "Reacción de Diels-Alder [4+2] (Pericíclica)",
        "categoria": "Pericíclicas",
        "cinetica": "Concertada en 1 solo paso (6 e⁻ π aromáticos en el TS)",
        "condiciones": "Dieno conjugado (s-cis) + Dienófilo (con grupos atractores C=O, CN).",
        "estereo": "Estereoespecífica SYN · Regla ENDO preferida.",
        "ejemplo": "1,3-butadieno + eteno → ciclohexeno",
        "pasos": [
            {
                "titulo": "1. Reorganización concertada de 3 pares π",
                "texto": "Las 3 flechas curvas giran simultáneamente formando 2 enlaces σ nuevos y 1 enlace π desplazado.",
                "nodos": [
                    {"id": "d1", "label": "C1", "x": 30, "y": 24},
                    {"id": "d2", "label": "C2", "x": 18, "y": 50},
                    {"id": "d3", "label": "C3", "x": 30, "y": 76},
                    {"id": "e1", "label": "C5", "x": 76, "y": 28, "color": "#38bdf8"},
                    {"id": "e2", "label": "C6", "x": 76, "y": 72, "color": "#38bdf8"},
                ],
                "enlaces": [
                    {"a": "d1", "b": "d2", "order": 2}, {"a": "d2", "b": "d3", "order": 1},
                    {"a": "e1", "b": "e2", "order": 2},
                ],
                "flechas": [
                    {"from": [24, 34], "ctrl": [12, 50], "to": [24, 66], "e": 2, "color": "#10b981"},
                    {"from": [36, 76], "ctrl": [54, 88], "to": [68, 74], "e": 2, "color": "#38bdf8"},
                    {"from": [74, 42], "ctrl": [56, 12], "to": [38, 24], "e": 2, "color": "#fb7185"},
                ],
            },
            {
                "titulo": "2. Ciclohexeno formado (anillo de 6)",
                "texto": "El producto siempre contiene un anillo de ciclohexeno con conservación estereoquímica syn.",
                "nodos": [
                    {"id": "d1", "label": "C1", "x": 36, "y": 22},
                    {"id": "d2", "label": "C2", "x": 20, "y": 50},
                    {"id": "d3", "label": "C3", "x": 36, "y": 78},
                    {"id": "e1", "label": "C5", "x": 70, "y": 22, "color": "#38bdf8"},
                    {"id": "e2", "label": "C6", "x": 70, "y": 78, "color": "#38bdf8"},
                ],
                "enlaces": [
                    {"a": "d1", "b": "d2", "order": 1}, {"a": "d2", "b": "d3", "order": 2},
                    {"a": "d3", "b": "e2", "order": 1}, {"a": "e2", "b": "e1", "order": 1},
                    {"a": "e1", "b": "d1", "order": 1},
                ],
                "flechas": [],
            },
        ],
    },
    {
        "id": "sea_bromacion",
        "nombre": "SEA — Bromación del benceno (Br₂/FeBr₃)",
        "categoria": "Aromáticos",
        "cinetica": "v = k [Benceno][Br₂][FeBr₃]",
        "condiciones": "Br₂ + ácido de Lewis FeBr₃ (o AlBr₃). El benceno NO reacciona con Br₂ solo.",
        "estereo": "Sustitución electrofílica: conserva la aromaticidad al final.",
        "ejemplo": "C₆H₆ + Br₂ —[FeBr₃]→ C₆H₅Br + HBr",
        "pasos": [
            {
                "rol": "Activación del electrófilo",
                "titulo": "1. Polarización de Br₂ por FeBr₃",
                "texto": "FeBr₃ coordina un par libre del bromo, polarizando el enlace Br–Br para generar un fuerte electrófilo.",
                "nodos": [
                    {"id": "b1", "label": "Br", "x": 22, "y": 50, "color": "#b45309", "charge": "δ+", "lp": "top,bottom"},
                    {"id": "b2", "label": "Br", "x": 50, "y": 50, "color": "#b45309", "charge": "+", "lp": "top,bottom"},
                    {"id": "fe", "label": "FeBr₃", "x": 80, "y": 50, "color": "#f59e0b", "charge": "−"},
                ],
                "enlaces": [{"a": "b1", "b": "b2", "order": 1}, {"a": "b2", "b": "fe", "order": 1}],
                "flechas": [{"from": [34, 48], "ctrl": [40, 26], "to": [48, 42], "e": 2, "color": "#fb7185"}],
            },
            {
                "rol": "Etapa lenta (determinante)",
                "titulo": "2. Ataque π al bromo electrófilo → Ion arenio",
                "texto": "Un par π del benceno ataca al Br terminal; se pierde temporalmente la aromaticidad formando el complejo σ (carbocatión arenio).",
                "nodos": [
                    {"id": "c1", "label": "C", "x": 28, "y": 32}, {"id": "c2", "label": "C", "x": 16, "y": 52},
                    {"id": "c3", "label": "C", "x": 28, "y": 72}, {"id": "c4", "label": "C", "x": 48, "y": 72},
                    {"id": "c5", "label": "C", "x": 58, "y": 52}, {"id": "c6", "label": "C", "x": 48, "y": 32},
                    {"id": "b1", "label": "Br⁺", "x": 80, "y": 46, "color": "#b45309"},
                ],
                "enlaces": [
                    {"a": "c1", "b": "c2", "order": 2}, {"a": "c2", "b": "c3", "order": 1},
                    {"a": "c3", "b": "c4", "order": 2}, {"a": "c4", "b": "c5", "order": 1},
                    {"a": "c5", "b": "c6", "order": 2}, {"a": "c6", "b": "c1", "order": 1},
                ],
                "flechas": [{"from": [54, 42], "ctrl": [66, 22], "to": [75, 40], "e": 2, "color": "#38bdf8"}],
            },
            {
                "rol": "Intermedio prioritario (complejo σ)",
                "titulo": "3. Desprotonación y recuperación de aromaticidad",
                "texto": "El ion [FeBr₄]⁻ abstrae el protón del carbono sp³; el par del enlace C–H regenera el sexteto aromático.",
                "nodos": [
                    {"id": "c1", "label": "C", "x": 26, "y": 32}, {"id": "c2", "label": "C", "x": 14, "y": 52},
                    {"id": "c3", "label": "C", "x": 26, "y": 72}, {"id": "c4", "label": "C", "x": 46, "y": 72, "charge": "+"},
                    {"id": "c5", "label": "C", "x": 56, "y": 52}, {"id": "c6", "label": "C", "x": 46, "y": 32},
                    {"id": "br", "label": "Br", "x": 74, "y": 34, "color": "#b45309"},
                    {"id": "h", "label": "H", "x": 72, "y": 66},
                    {"id": "base", "label": "BrFeBr₃⁻", "x": 88, "y": 80, "color": "#f59e0b", "lp": "left"},
                ],
                "enlaces": [
                    {"a": "c1", "b": "c2", "order": 2}, {"a": "c2", "b": "c3", "order": 1},
                    {"a": "c3", "b": "c4", "order": 1}, {"a": "c4", "b": "c5", "order": 1},
                    {"a": "c5", "b": "c6", "order": 1}, {"a": "c6", "b": "c1", "order": 1},
                    {"a": "c5", "b": "br", "order": 1}, {"a": "c5", "b": "h", "order": 1},
                ],
                "flechas": [
                    {"from": [82, 76], "ctrl": [78, 66], "to": [74, 68], "e": 2, "color": "#10b981"},
                    {"from": [64, 59], "ctrl": [56, 72], "to": [50, 62], "e": 2, "color": "#38bdf8"},
                ],
            },
            {
                "rol": "Producto final",
                "titulo": "4. Bromobenceno + HBr + FeBr₃ regenerado",
                "texto": "El catalizador FeBr₃ se recupera intacto. Producto principal aromático estable: bromobenceno.",
                "nodos": [
                    {"id": "c1", "label": "C", "x": 30, "y": 30}, {"id": "c2", "label": "C", "x": 18, "y": 50},
                    {"id": "c3", "label": "C", "x": 30, "y": 70}, {"id": "c4", "label": "C", "x": 50, "y": 70},
                    {"id": "c5", "label": "C", "x": 62, "y": 50}, {"id": "c6", "label": "C", "x": 50, "y": 30},
                    {"id": "br", "label": "Br", "x": 82, "y": 50, "color": "#b45309", "lp": "top,bottom,right"},
                ],
                "enlaces": [
                    {"a": "c1", "b": "c2", "order": 2}, {"a": "c2", "b": "c3", "order": 1},
                    {"a": "c3", "b": "c4", "order": 2}, {"a": "c4", "b": "c5", "order": 1},
                    {"a": "c5", "b": "c6", "order": 2}, {"a": "c6", "b": "c1", "order": 1},
                    {"a": "c5", "b": "br", "order": 1},
                ],
                "flechas": [],
            },
        ],
    },
    {
        "id": "sea_sulfonacion",
        "nombre": "SEA — Sulfonación del benceno (SO₃/H₂SO₄)",
        "categoria": "Aromáticos",
        "cinetica": "Reversible (desulfonación con vapor ácido)",
        "condiciones": "Ácido sulfúrico fumante (óleum: SO₃ en H₂SO₄).",
        "estereo": "Útil como grupo protector bloqueante en síntesis aromática.",
        "ejemplo": "C₆H₆ + SO₃ —[H₂SO₄]→ C₆H₅SO₃H",
        "pasos": [
            {
                "rol": "Etapa lenta",
                "titulo": "1. Ataque del anillo π al azufre de SO₃",
                "texto": "El SO₃ es un electrófilo neutro muy fuerte por el efecto atractor de sus 3 oxígenos.",
                "nodos": [
                    {"id": "ar", "label": "Ph", "x": 22, "y": 50},
                    {"id": "s", "label": "S", "x": 58, "y": 50, "color": "#eab308", "charge": "δ+"},
                    {"id": "o1", "label": "O", "x": 58, "y": 22, "color": "#ef4444"},
                    {"id": "o2", "label": "O", "x": 82, "y": 40, "color": "#ef4444"},
                    {"id": "o3", "label": "O", "x": 82, "y": 66, "color": "#ef4444"},
                ],
                "enlaces": [
                    {"a": "s", "b": "o1", "order": 2}, {"a": "s", "b": "o2", "order": 2}, {"a": "s", "b": "o3", "order": 2},
                ],
                "flechas": [
                    {"from": [30, 48], "ctrl": [42, 26], "to": [52, 44], "e": 2, "color": "#38bdf8"},
                    {"from": [60, 36], "ctrl": [68, 22], "to": [62, 22], "e": 2, "color": "#fb7185"},
                ],
            },
            {
                "rol": "Intermedio prioritario",
                "titulo": "2. Desprotonación y protonación del sulfonato",
                "texto": "HSO₄⁻ recupera el protón aromático y luego el oxígeno del sulfonato se protona a ácido bencenosulfónico.",
                "nodos": [
                    {"id": "ar", "label": "Ar", "x": 24, "y": 52, "charge": "+"},
                    {"id": "h", "label": "H", "x": 24, "y": 78},
                    {"id": "s", "label": "SO₃", "x": 56, "y": 52, "color": "#eab308", "charge": "−"},
                    {"id": "b", "label": "HSO₄⁻", "x": 82, "y": 76, "color": "#38bdf8", "lp": "left"},
                ],
                "enlaces": [{"a": "ar", "b": "s", "order": 1}, {"a": "ar", "b": "h", "order": 1}],
                "flechas": [
                    {"from": [74, 76], "ctrl": [50, 90], "to": [30, 78], "e": 2, "color": "#10b981"},
                    {"from": [24, 68], "ctrl": [12, 60], "to": [20, 56], "e": 2, "color": "#38bdf8"},
                ],
            },
            {
                "rol": "Producto final",
                "titulo": "3. Ácido bencenosulfónico (reversible)",
                "texto": "Al calentar con H₂SO₄ acuoso diluido ocurre la desulfonación inversa regresando a benceno.",
                "nodos": [
                    {"id": "ar", "label": "C₆H₅", "x": 34, "y": 50},
                    {"id": "sg", "label": "SO₃H", "x": 66, "y": 50, "color": "#eab308"},
                ],
                "enlaces": [{"a": "ar", "b": "sg", "order": 1}],
                "flechas": [],
            },
        ],
    },
    {
        "id": "sea_fc_alquilacion",
        "nombre": "SEA — Alquilación de Friedel-Crafts (R–Cl/AlCl₃)",
        "categoria": "Aromáticos",
        "cinetica": "Pasa por carbocatión (posibles transposiciones)",
        "condiciones": "Haluro de alquilo (R–Cl) + AlCl₃. Falla con anillos muy desactivados (–NO₂).",
        "estereo": "Riesgo de polialquilación y transposición 1,2-H o 1,2-CH₃.",
        "ejemplo": "C₆H₆ + (CH₃)₂CHCl —[AlCl₃]→ Cumeno + HCl",
        "pasos": [
            {
                "rol": "Formación del electrófilo",
                "titulo": "1. Generación del carbocatión R⁺",
                "texto": "AlCl₃ arranca el Cl⁻ formando el electrófilo R⁺ (puede transponerse hacia un carbocatión más estable).",
                "nodos": [
                    {"id": "r", "label": "i-Pr", "x": 24, "y": 50, "charge": "δ+"},
                    {"id": "cl", "label": "Cl", "x": 52, "y": 50, "color": "#22c55e", "lp": "top,bottom"},
                    {"id": "al", "label": "AlCl₃", "x": 80, "y": 50, "color": "#f59e0b"},
                ],
                "enlaces": [{"a": "r", "b": "cl", "order": 1}],
                "flechas": [
                    {"from": [60, 48], "ctrl": [68, 28], "to": [75, 44], "e": 2, "color": "#38bdf8"},
                    {"from": [36, 48], "ctrl": [44, 68], "to": [50, 56], "e": 2, "color": "#fb7185"},
                ],
            },
            {
                "rol": "Etapa lenta (intermedio prioritario)",
                "titulo": "2. Ataque del benceno al carbocatión más estable",
                "texto": "En n-propilcloruro ocurre transposición 1,2-hidruro hacia isopropil⁺, por eso el cumeno es el producto mayoritario.",
                "nodos": [
                    {"id": "ph", "label": "C₆H₆", "x": 26, "y": 50},
                    {"id": "r", "label": "CH(CH₃)₂", "x": 66, "y": 50, "charge": "+"},
                ],
                "enlaces": [],
                "flechas": [{"from": [36, 46], "ctrl": [48, 24], "to": [58, 44], "e": 2, "color": "#38bdf8"}],
            },
            {
                "rol": "Producto final",
                "titulo": "3. Pérdida de H⁺ → Alquilbenceno",
                "texto": "AlCl₄⁻ abstrae H⁺ restaurando el anillo aromático y liberando HCl + AlCl₃.",
                "nodos": [
                    {"id": "ph", "label": "C₆H₅", "x": 34, "y": 50},
                    {"id": "r", "label": "CH(CH₃)₂", "x": 68, "y": 50, "color": "#10b981"},
                ],
                "enlaces": [{"a": "ph", "b": "r", "order": 1}],
                "flechas": [],
            },
        ],
    },
    {
        "id": "sea_orientacion",
        "nombre": "SEA — Orientación orto/para vs meta (Resonancia)",
        "categoria": "Aromáticos",
        "cinetica": "Estabilidad comparativa de complejos σ",
        "condiciones": "Grupos donadores (–OH, –NH₂, –OR, –R) → orto/para · Atractores (–NO₂, –CN, –COR) → meta.",
        "estereo": "En orto/para existe una 4ª estructura resonante extra con octeto completo (para –OH/–NH₂).",
        "ejemplo": "Fenol + E⁺ → p- y o-sustituido (producto prioritario)",
        "pasos": [
            {
                "rol": "Intermedio prioritario (orto/para)",
                "titulo": "1. Ataque en posición PARA (estabilizado por –OH)",
                "texto": "La carga + queda directamente sobre el C unido al –OH: el par libre del oxígeno la estabiliza por resonancia (octeto lleno).",
                "nodos": [
                    {"id": "oh", "label": "HO", "x": 18, "y": 50, "color": "#ef4444", "lp": "top,bottom"},
                    {"id": "c1", "label": "C", "x": 36, "y": 50, "charge": "+"},
                    {"id": "c2", "label": "C", "x": 52, "y": 28},
                    {"id": "c3", "label": "C", "x": 52, "y": 72},
                    {"id": "e", "label": "E", "x": 82, "y": 50, "color": "#38bdf8"},
                    {"id": "c4", "label": "C", "x": 68, "y": 50},
                ],
                "enlaces": [
                    {"a": "oh", "b": "c1", "order": 1}, {"a": "c1", "b": "c2", "order": 1},
                    {"a": "c1", "b": "c3", "order": 1}, {"a": "c2", "b": "c4", "order": 2},
                    {"a": "c3", "b": "c4", "order": 1}, {"a": "c4", "b": "e", "order": 1},
                ],
                "flechas": [{"from": [24, 42], "ctrl": [28, 28], "to": [32, 42], "e": 2, "color": "#10b981"}],
            },
            {
                "rol": "Intermedio secundario (meta)",
                "titulo": "2. Ataque en posición META (sin octeto extra)",
                "texto": "Al atacar en meta la carga + NUNCA cae sobre el carbono unido al –OH; energía mucho mayor (producto minoritario).",
                "nodos": [
                    {"id": "oh", "label": "HO", "x": 18, "y": 50, "color": "#ef4444", "lp": "top,bottom"},
                    {"id": "c1", "label": "C", "x": 36, "y": 50},
                    {"id": "c2", "label": "C", "x": 52, "y": 28, "charge": "+"},
                    {"id": "c3", "label": "C", "x": 52, "y": 72},
                    {"id": "e", "label": "E", "x": 76, "y": 28, "color": "#fb7185"},
                ],
                "enlaces": [
                    {"a": "oh", "b": "c1", "order": 1}, {"a": "c1", "b": "c2", "order": 1},
                    {"a": "c1", "b": "c3", "order": 2}, {"a": "c2", "b": "e", "order": 1},
                ],
                "flechas": [],
            },
        ],
    },
    {
        "id": "snar",
        "nombre": "SNA — Sustitución Nucleofílica Aromática (Meisenheimer)",
        "categoria": "Aromáticos",
        "cinetica": "v = k [ArX][Nu⁻] (adición-eliminación)",
        "condiciones": "Anillo con grupo atractor fuerte (–NO₂) en orto o para respecto al halógeno (Cl, F).",
        "estereo": "El fluoruro (F) reacciona más rápido porque estabiliza el ataque inicial (etapa lenta).",
        "ejemplo": "p-cloronitrobenceno + HO⁻ → p-nitrofenol + Cl⁻",
        "pasos": [
            {
                "rol": "Etapa lenta",
                "titulo": "1. Adición del nucleófilo → Complejo de Meisenheimer",
                "texto": "El nucleófilo ataca al carbono con Cl; la carga negativa se deslocaliza hasta el grupo –NO₂ en posición para.",
                "nodos": [
                    {"id": "no2", "label": "NO₂", "x": 14, "y": 50, "color": "#f59e0b"},
                    {"id": "ar", "label": "Ar", "x": 42, "y": 50, "charge": "δ+"},
                    {"id": "cl", "label": "Cl", "x": 66, "y": 26, "color": "#22c55e"},
                    {"id": "oh", "label": "HO⁻", "x": 82, "y": 68, "color": "#ef4444", "lp": "top,left"},
                ],
                "enlaces": [{"a": "no2", "b": "ar", "order": 1}, {"a": "ar", "b": "cl", "order": 1}],
                "flechas": [
                    {"from": [74, 62], "ctrl": [62, 56], "to": [50, 52], "e": 2, "color": "#38bdf8"},
                    {"from": [36, 48], "ctrl": [26, 26], "to": [20, 42], "e": 2, "color": "#fb7185"},
                ],
            },
            {
                "rol": "Intermedio prioritario (Meisenheimer)",
                "titulo": "2. Complejo aniónico estabilizado por resonancia",
                "texto": "El grupo –NO₂ absorbe densidad electrónica en la forma resonante de nitronato.",
                "nodos": [
                    {"id": "no2", "label": "O₂N⁻", "x": 16, "y": 50, "color": "#f59e0b"},
                    {"id": "ar", "label": "Ar", "x": 48, "y": 50},
                    {"id": "cl", "label": "Cl", "x": 74, "y": 26, "color": "#22c55e"},
                    {"id": "oh", "label": "OH", "x": 74, "y": 74, "color": "#ef4444"},
                ],
                "enlaces": [{"a": "no2", "b": "ar", "order": 2}, {"a": "ar", "b": "cl", "order": 1}, {"a": "ar", "b": "oh", "order": 1}],
                "flechas": [
                    {"from": [24, 46], "ctrl": [34, 24], "to": [44, 42], "e": 2, "color": "#10b981"},
                    {"from": [60, 38], "ctrl": [66, 22], "to": [70, 26], "e": 2, "color": "#fb7185"},
                ],
            },
            {
                "rol": "Producto final",
                "titulo": "3. Expulsión de Cl⁻ → p-nitrofenol",
                "texto": "Al restaurarse la aromaticidad el buen grupo saliente (Cl⁻) abandona el anillo.",
                "nodos": [
                    {"id": "no2", "label": "NO₂", "x": 20, "y": 50, "color": "#f59e0b"},
                    {"id": "ar", "label": "Ar", "x": 50, "y": 50},
                    {"id": "oh", "label": "OH", "x": 80, "y": 50, "color": "#ef4444"},
                ],
                "enlaces": [{"a": "no2", "b": "ar", "order": 1}, {"a": "ar", "b": "oh", "order": 1}],
                "flechas": [],
            },
        ],
    },
    {
        "id": "bencino",
        "nombre": "Bencino — Eliminación-Adición aromática",
        "categoria": "Aromáticos",
        "cinetica": "Intermedio arino (triple enlace tenso)",
        "condiciones": "Haluro de arilo sin grupos atractores + base muy fuerte (NaNH₂ / NH₃ líq.).",
        "estereo": "Da mezcla de regioisómeros si el anillo tiene un sustituyente adicional.",
        "ejemplo": "Clorobenceno + NaNH₂/NH₃ → Anilina",
        "pasos": [
            {
                "rol": "Etapa lenta (eliminación)",
                "titulo": "1. Eliminación de HCl → Intermedio bencino",
                "texto": "El amiduro (NH₂⁻) arranca un protón orto al Cl; el par de electrones expulsa Cl⁻ formando un triple enlace en el anillo.",
                "nodos": [
                    {"id": "nh", "label": "NH₂⁻", "x": 16, "y": 32, "color": "#3b82f6", "lp": "right"},
                    {"id": "h", "label": "H", "x": 38, "y": 30},
                    {"id": "c1", "label": "C1", "x": 46, "y": 50},
                    {"id": "c2", "label": "C2", "x": 66, "y": 50},
                    {"id": "cl", "label": "Cl", "x": 84, "y": 50, "color": "#22c55e"},
                ],
                "enlaces": [{"a": "c1", "b": "h", "order": 1}, {"a": "c1", "b": "c2", "order": 2}, {"a": "c2", "b": "cl", "order": 1}],
                "flechas": [
                    {"from": [24, 30], "ctrl": [30, 18], "to": [34, 28], "e": 2, "color": "#10b981"},
                    {"from": [42, 38], "ctrl": [52, 24], "to": [56, 46], "e": 2, "color": "#38bdf8"},
                    {"from": [74, 48], "ctrl": [78, 30], "to": [82, 42], "e": 2, "color": "#fb7185"},
                ],
            },
            {
                "rol": "Intermedio reactivo",
                "titulo": "2. Adición de NH₂⁻ al triple enlace del bencino",
                "texto": "El orbital π perpendicular del bencino es muy reactivo y sufre ataque rápido en C1 o C2.",
                "nodos": [
                    {"id": "nh", "label": "H₂N⁻", "x": 20, "y": 50, "color": "#3b82f6", "lp": "right"},
                    {"id": "c1", "label": "C1", "x": 48, "y": 50},
                    {"id": "c2", "label": "C2", "x": 74, "y": 50},
                ],
                "enlaces": [{"a": "c1", "b": "c2", "order": 3}],
                "flechas": [{"from": [28, 48], "ctrl": [36, 26], "to": [46, 44], "e": 2, "color": "#38bdf8"}],
            },
            {
                "rol": "Producto final",
                "titulo": "3. Protonación con NH₃ → Anilina",
                "texto": "El carbanión arilo abstrae H⁺ del amoníaco regenerando NH₂⁻ y produciendo anilina.",
                "nodos": [
                    {"id": "ph", "label": "C₆H₅", "x": 36, "y": 50},
                    {"id": "nh2", "label": "NH₂", "x": 68, "y": 50, "color": "#3b82f6", "lp": "top"},
                ],
                "enlaces": [{"a": "ph", "b": "nh2", "order": 1}],
                "flechas": [],
            },
        ],
    },
    {
        "id": "radical_hbr",
        "nombre": "Adición radicalaria de HBr (Efecto Kharash)",
        "categoria": "Radicales",
        "cinetica": "Reacción en cadena (iniciación, propagación, terminación)",
        "condiciones": "HBr + peróxidos (ROOR) + calor o luz UV. NO funciona con HCl ni HI.",
        "estereo": "Regioselectividad ANTI-Markovnikov (se forma el radical más estable).",
        "ejemplo": "CH₃CH=CH₂ + HBr —[ROOR]→ CH₃CH₂CH₂Br",
        "pasos": [
            {
                "rol": "Iniciación (1 e⁻)",
                "titulo": "1. Ruptura homolítica del peróxido y generación de Br•",
                "texto": "El enlace débil O–O se rompe con flechas de anzuelo (1 electrón) generando RO• que abstrae H• de HBr.",
                "nodos": [
                    {"id": "ro1", "label": "RO", "x": 24, "y": 50, "color": "#ef4444"},
                    {"id": "ro2", "label": "OR", "x": 54, "y": 50, "color": "#ef4444"},
                    {"id": "br", "label": "Br", "x": 82, "y": 50, "color": "#b45309", "rad": True},
                ],
                "enlaces": [{"a": "ro1", "b": "ro2", "order": 1}],
                "flechas": [
                    {"from": [36, 48], "ctrl": [30, 26], "to": [26, 42], "e": 1, "color": "#fb923c"},
                    {"from": [42, 48], "ctrl": [48, 26], "to": [52, 42], "e": 1, "color": "#fb923c"},
                ],
            },
            {
                "rol": "Intermedio prioritario (propagación)",
                "titulo": "2. Adición de Br• → Radical secundario más estable",
                "texto": "Br• se une al C terminal (C1) para que el electrón desapareado quede en C2 (radical 2° más estable que 1°).",
                "nodos": [
                    {"id": "br", "label": "Br", "x": 18, "y": 50, "color": "#b45309", "rad": True},
                    {"id": "c1", "label": "CH₂", "x": 46, "y": 50},
                    {"id": "c2", "label": "CH", "x": 70, "y": 50, "rad": True},
                    {"id": "r", "label": "CH₃", "x": 88, "y": 32},
                ],
                "enlaces": [{"a": "c1", "b": "c2", "order": 2}, {"a": "c2", "b": "r", "order": 1}],
                "flechas": [
                    {"from": [24, 46], "ctrl": [34, 24], "to": [40, 44], "e": 1, "color": "#fb923c"},
                    {"from": [54, 46], "ctrl": [62, 24], "to": [68, 42], "e": 1, "color": "#38bdf8"},
                ],
            },
            {
                "rol": "Producto final (anti-Markovnikov)",
                "titulo": "3. Abstracción de H• de otra molécula de HBr",
                "texto": "El radical 2° captura un H• formando 1-bromopropano y regenerando Br• para continuar la cadena.",
                "nodos": [
                    {"id": "br", "label": "Br", "x": 20, "y": 50, "color": "#b45309"},
                    {"id": "c1", "label": "CH₂", "x": 44, "y": 50},
                    {"id": "c2", "label": "CH₂", "x": 66, "y": 50},
                    {"id": "c3", "label": "CH₃", "x": 86, "y": 50},
                ],
                "enlaces": [{"a": "br", "b": "c1", "order": 1}, {"a": "c1", "b": "c2", "order": 1}, {"a": "c2", "b": "c3", "order": 1}],
                "flechas": [],
            },
        ],
    },
    {
        "id": "ozonolisis",
        "nombre": "Ozonólisis reductora de alquenos (O₃; Me₂S)",
        "categoria": "Oxidación",
        "cinetica": "Cicloadición 1,3-dipolar → Molozónido → Ozónido",
        "condiciones": "1) O₃ a −78 °C   2) Me₂S (o Zn/H₂O) como reductor suave.",
        "estereo": "Rompe completamente el doble enlace C=C en dos grupos C=O.",
        "ejemplo": "RCH=CHR' —[O₃; Me₂S]→ RCHO + R'CHO",
        "pasos": [
            {
                "rol": "Cicloadición",
                "titulo": "1. Adición de ozono (O₃) al doble enlace",
                "texto": "El ozono forma un anillo inestable de 5 miembros llamado molozónido.",
                "nodos": [
                    {"id": "c1", "label": "C", "x": 32, "y": 64}, {"id": "c2", "label": "C", "x": 68, "y": 64},
                    {"id": "o1", "label": "O⁻", "x": 26, "y": 32, "color": "#ef4444"},
                    {"id": "o2", "label": "O⁺", "x": 50, "y": 20, "color": "#ef4444"},
                    {"id": "o3", "label": "O", "x": 74, "y": 32, "color": "#ef4444"},
                ],
                "enlaces": [{"a": "c1", "b": "c2", "order": 2}, {"a": "o1", "b": "o2", "order": 1}, {"a": "o2", "b": "o3", "order": 2}],
                "flechas": [
                    {"from": [26, 40], "ctrl": [18, 52], "to": [28, 58], "e": 2, "color": "#38bdf8"},
                    {"from": [68, 56], "ctrl": [80, 48], "to": [74, 38], "e": 2, "color": "#10b981"},
                ],
            },
            {
                "rol": "Intermedio (ozónido)",
                "titulo": "2. Reordenamiento a ozónido y ruptura con Me₂S",
                "texto": "El molozónido se reorganiza a ozónido; luego Me₂S reduce el enlace O–O generando dos carbonilos (y DMSO).",
                "nodos": [
                    {"id": "c1", "label": "RCH=O", "x": 26, "y": 50, "color": "#ef4444"},
                    {"id": "c2", "label": "O=CHR'", "x": 74, "y": 50, "color": "#ef4444"},
                    {"id": "s", "label": "Me₂S", "x": 50, "y": 78, "color": "#eab308"},
                ],
                "enlaces": [],
                "flechas": [],
            },
        ],
    },
    {
        "id": "dihidroxilacion_syn",
        "nombre": "Dihidroxilación syn (OsO₄ / H₂O₂)",
        "categoria": "Oxidación",
        "cinetica": "Cicloadición concertada → Éster ósmico cíclico",
        "condiciones": "OsO₄ catalítico + NMO o H₂O₂ (evita exceso de osmio tóxico).",
        "estereo": "Adición estrictamente SYN: produce cis-1,2-dioles en ciclos.",
        "ejemplo": "Ciclohexeno —[OsO₄ / H₂O₂]→ cis-ciclohexano-1,2-diol",
        "pasos": [
            {
                "rol": "Cicloadición syn",
                "titulo": "1. Formación concertada del éster ósmico",
                "texto": "Dos oxígenos del OsO₄ se unen simultáneamente por la MISMA cara del doble enlace C=C.",
                "nodos": [
                    {"id": "c1", "label": "C", "x": 30, "y": 66}, {"id": "c2", "label": "C", "x": 70, "y": 66},
                    {"id": "o1", "label": "O", "x": 30, "y": 36, "color": "#ef4444"},
                    {"id": "o2", "label": "O", "x": 70, "y": 36, "color": "#ef4444"},
                    {"id": "os", "label": "Os", "x": 50, "y": 20, "color": "#a78bfa"},
                ],
                "enlaces": [
                    {"a": "c1", "b": "c2", "order": 2}, {"a": "o1", "b": "os", "order": 2}, {"a": "o2", "b": "os", "order": 2},
                ],
                "flechas": [
                    {"from": [44, 62], "ctrl": [22, 54], "to": [28, 42], "e": 2, "color": "#38bdf8"},
                    {"from": [68, 42], "ctrl": [78, 52], "to": [70, 58], "e": 2, "color": "#10b981"},
                ],
            },
            {
                "rol": "Producto final (cis-diol)",
                "titulo": "2. Hidrólisis del éster ósmico → cis-1,2-diol",
                "texto": "Ambos grupos –OH quedan en el mismo lado (syn / cis) sin romperse los enlaces C–O recién formados.",
                "nodos": [
                    {"id": "c1", "label": "C", "x": 34, "y": 60}, {"id": "c2", "label": "C", "x": 66, "y": 60},
                    {"id": "o1", "label": "OH", "x": 34, "y": 30, "color": "#ef4444"},
                    {"id": "o2", "label": "OH", "x": 66, "y": 30, "color": "#ef4444"},
                ],
                "enlaces": [{"a": "c1", "b": "c2", "order": 1}, {"a": "c1", "b": "o1", "order": 1}, {"a": "c2", "b": "o2", "order": 1}],
                "flechas": [],
            },
        ],
    },
    {
        "id": "epoxidacion",
        "nombre": "Epoxidación de alquenos (mCPBA)",
        "categoria": "Oxidación",
        "cinetica": "Un solo paso concertado (sin carbocatión)",
        "condiciones": "Peroxiácido (mCPBA o ácido peracético) en CH₂Cl₂.",
        "estereo": "Estereoespecífica syn: alqueno cis → epóxido cis.",
        "ejemplo": "Alqueno + mCPBA → Epóxido (oxirano) + ácido m-clorobenzoico",
        "pasos": [
            {
                "rol": "Estado de transición (concertado)",
                "titulo": "1. Transferencia de oxígeno en un solo paso",
                "texto": "El oxígeno terminal electrofílico del peroxiácido se añade simultáneamente a ambos carbonos del doble enlace.",
                "nodos": [
                    {"id": "c1", "label": "C", "x": 28, "y": 66}, {"id": "c2", "label": "C", "x": 72, "y": 66},
                    {"id": "ox", "label": "O", "x": 50, "y": 32, "color": "#ef4444"},
                    {"id": "ac", "label": "ArCOO⁻", "x": 80, "y": 24, "color": "#38bdf8"},
                ],
                "enlaces": [{"a": "c1", "b": "c2", "order": 2}, {"a": "ox", "b": "ac", "order": 0}],
                "flechas": [
                    {"from": [50, 62], "ctrl": [34, 48], "to": [46, 36], "e": 2, "color": "#10b981"},
                    {"from": [56, 34], "ctrl": [66, 48], "to": [68, 58], "e": 2, "color": "#38bdf8"},
                ],
            },
            {
                "rol": "Producto final",
                "titulo": "2. Epóxido (anillo tenso de 3 miembros)",
                "texto": "Excelente sustrato para abrir con nucleófilos (en medio básico o ácido) y obtener alcoholes trans-1,2-sustituidos.",
                "nodos": [
                    {"id": "c1", "label": "C", "x": 32, "y": 64}, {"id": "c2", "label": "C", "x": 68, "y": 64},
                    {"id": "ox", "label": "O", "x": 50, "y": 30, "color": "#ef4444", "lp": "top"},
                ],
                "enlaces": [{"a": "c1", "b": "c2", "order": 1}, {"a": "c1", "b": "ox", "order": 1}, {"a": "c2", "b": "ox", "order": 1}],
                "flechas": [],
            },
        ],
    },
    {
        "id": "saponificacion",
        "nombre": "Hidrólisis básica de éster (Saponificación)",
        "categoria": "Carbonilos",
        "cinetica": "v = k [Éster][OH⁻] (irreversible)",
        "condiciones": "NaOH / H₂O, Δ. La etapa final ácida da el carboxilato estable.",
        "estereo": "Sustitución nucleofílica en grupo acilo (adición–eliminación).",
        "ejemplo": "RCOOR' + NaOH → RCOO⁻Na⁺ + R'OH",
        "pasos": [
            {
                "rol": "Adición nucleofílica",
                "titulo": "1. Ataque de HO⁻ al carbonilo del éster",
                "texto": "El ion hidróxido ataca al carbono C=O formando un intermedio tetraédrico.",
                "nodos": [
                    {"id": "oh", "label": "HO⁻", "x": 18, "y": 64, "color": "#ef4444", "lp": "top,left"},
                    {"id": "c", "label": "C", "x": 48, "y": 54, "charge": "δ+"},
                    {"id": "o", "label": "O", "x": 48, "y": 24, "color": "#ef4444"},
                    {"id": "or", "label": "OR'", "x": 78, "y": 64, "color": "#38bdf8"},
                ],
                "enlaces": [{"a": "c", "b": "o", "order": 2}, {"a": "c", "b": "or", "order": 1}],
                "flechas": [
                    {"from": [26, 62], "ctrl": [34, 46], "to": [44, 54], "e": 2, "color": "#38bdf8"},
                    {"from": [50, 40], "ctrl": [62, 30], "to": [54, 24], "e": 2, "color": "#fb7185"},
                ],
            },
            {
                "rol": "Intermedio tetraédrico → eliminación",
                "titulo": "2. Reconstrucción de C=O y salida de R'O⁻",
                "texto": "El alcóxido (R'O⁻) sale; inmediatamente desprotona al ácido carboxílico formado (fuerza impulsora irreversible).",
                "nodos": [
                    {"id": "oh", "label": "HO", "x": 22, "y": 66, "color": "#ef4444"},
                    {"id": "c", "label": "C", "x": 50, "y": 52},
                    {"id": "o", "label": "O⁻", "x": 50, "y": 22, "color": "#ef4444", "lp": "left,right"},
                    {"id": "or", "label": "OR'", "x": 80, "y": 66, "color": "#38bdf8"},
                ],
                "enlaces": [{"a": "c", "b": "oh", "order": 1}, {"a": "c", "b": "o", "order": 1}, {"a": "c", "b": "or", "order": 1}],
                "flechas": [
                    {"from": [44, 26], "ctrl": [36, 38], "to": [44, 46], "e": 2, "color": "#10b981"},
                    {"from": [60, 58], "ctrl": [68, 42], "to": [74, 58], "e": 2, "color": "#fb7185"},
                ],
            },
            {
                "rol": "Producto final (irreversible)",
                "titulo": "3. Carboxilato estabilizado por resonancia + alcohol",
                "texto": "La desprotonación ácido-base desplaza totalmente el equilibrio hacia los productos.",
                "nodos": [
                    {"id": "coo", "label": "RCOO⁻", "x": 32, "y": 50, "color": "#ef4444"},
                    {"id": "roh", "label": "R'OH", "x": 72, "y": 50, "color": "#38bdf8"},
                ],
                "enlaces": [],
                "flechas": [],
            },
        ],
    },
    {
        "id": "claisen",
        "nombre": "Condensación de Claisen (β-cetoéster)",
        "categoria": "Carbonilos",
        "cinetica": "Enolato de éster + segundo éster → β-cetoéster",
        "condiciones": "1) NaOEt (1 equiv. estequiométrico) en EtOH   2) H₃O⁺.",
        "estereo": "Requiere al menos 2 hidrógenos α en el éster inicial.",
        "ejemplo": "2 EtOAc —[NaOEt; H₃O⁺]→ Acetoacetato de etilo + EtOH",
        "pasos": [
            {
                "rol": "Formación del enolato",
                "titulo": "1. Ataque del enolato de éster al segundo éster",
                "texto": "EtO⁻ forma el enolato nucleofílico, que ataca al carbonilo de otra molécula de éster.",
                "nodos": [
                    {"id": "en", "label": "⁻CH₂CO₂Et", "x": 22, "y": 56, "color": "#38bdf8"},
                    {"id": "c", "label": "C", "x": 62, "y": 52, "charge": "δ+"},
                    {"id": "o", "label": "O", "x": 62, "y": 22, "color": "#ef4444"},
                    {"id": "et", "label": "OEt", "x": 84, "y": 60, "color": "#10b981"},
                ],
                "enlaces": [{"a": "c", "b": "o", "order": 2}, {"a": "c", "b": "et", "order": 1}],
                "flechas": [
                    {"from": [34, 54], "ctrl": [46, 36], "to": [56, 50], "e": 2, "color": "#38bdf8"},
                    {"from": [64, 40], "ctrl": [72, 26], "to": [66, 22], "e": 2, "color": "#fb7185"},
                ],
            },
            {
                "rol": "Producto final",
                "titulo": "2. Expulsión de EtO⁻ y acidificación → β-cetoéster",
                "texto": "La desprotonación del β-cetoéster (pKa ≈ 11) impulsa la reacción; al final se agrega H₃O⁺.",
                "nodos": [
                    {"id": "c1", "label": "CH₃CO", "x": 26, "y": 50, "color": "#ef4444"},
                    {"id": "c2", "label": "CH₂", "x": 52, "y": 50},
                    {"id": "c3", "label": "CO₂Et", "x": 78, "y": 50, "color": "#38bdf8"},
                ],
                "enlaces": [{"a": "c1", "b": "c2", "order": 1}, {"a": "c2", "b": "c3", "order": 1}],
                "flechas": [],
            },
        ],
    },
    {
        "id": "wittig",
        "nombre": "Reacción de Wittig (Alqueno desde C=O)",
        "categoria": "Carbonilos",
        "cinetica": "Cicloadición [2+2] → Oxafosfetano → Alqueno",
        "condiciones": "Aldehído o cetona + iluro de fósforo (Ph₃P=CHR) en THF/éter anhidro.",
        "estereo": "Coloca el doble enlace C=C en la posición EXACTA del carbonilo.",
        "ejemplo": "R₂C=O + Ph₃P⁺–⁻CHR' → R₂C=CHR' + Ph₃P=O",
        "pasos": [
            {
                "rol": "Inicio (iluro nucleofílico)",
                "titulo": "1. Ataque del iluro de fósforo al carbonilo",
                "texto": "El carbono carbaniónico del iluro ataca al C=O formando el anillo tenso de 4 miembros (oxafosfetano).",
                "nodos": [
                    {"id": "c1", "label": "R₂C", "x": 28, "y": 66, "charge": "δ+"},
                    {"id": "o", "label": "O", "x": 28, "y": 30, "color": "#ef4444", "charge": "δ−"},
                    {"id": "c2", "label": "CHR'", "x": 72, "y": 66, "color": "#38bdf8", "charge": "−"},
                    {"id": "p", "label": "Ph₃P⁺", "x": 72, "y": 30, "color": "#f97316"},
                ],
                "enlaces": [{"a": "c1", "b": "o", "order": 2}, {"a": "c2", "b": "p", "order": 1}],
                "flechas": [
                    {"from": [62, 66], "ctrl": [50, 82], "to": [38, 66], "e": 2, "color": "#38bdf8"},
                    {"from": [36, 30], "ctrl": [50, 14], "to": [62, 30], "e": 2, "color": "#fb7185"},
                ],
            },
            {
                "rol": "Producto final (fuerza motriz: Ph₃P=O)",
                "titulo": "2. Descomposición del oxafosfetano → Alqueno",
                "texto": "La enorme estabilidad del enlace P=O impulsa la ruptura hacia el alqueno deseado + óxido de trifenilfosfina.",
                "nodos": [
                    {"id": "c1", "label": "R₂C", "x": 26, "y": 66},
                    {"id": "c2", "label": "CHR'", "x": 74, "y": 66, "color": "#10b981"},
                    {"id": "po", "label": "Ph₃P=O", "x": 50, "y": 28, "color": "#f97316"},
                ],
                "enlaces": [{"a": "c1", "b": "c2", "order": 2}],
                "flechas": [],
            },
        ],
    },
    {
        "id": "reduccion_nabh4",
        "nombre": "Reducción de carbonilo con NaBH₄ / LiAlH₄",
        "categoria": "Carbonilos",
        "cinetica": "Adición nucleofílica de hidruro (Bürgi-Dunitz ~107°)",
        "condiciones": "NaBH₄ (suave, aldehídos/cetonas en MeOH) · LiAlH₄ (fuerte, ésteres/ácidos en THF anhidro).",
        "estereo": "Convierte aldehído → alcohol 1°; cetona → alcohol 2°.",
        "ejemplo": "Acetona + NaBH₄ / MeOH → Propan-2-ol",
        "pasos": [
            {
                "rol": "Etapa lenta",
                "titulo": "1. Transferencia de ion hidruro (H⁻) a 107°",
                "texto": "El enlace B–H dona un par de electrones y un hidrógeno al carbono carbonílico δ+, abriendo el enlace π C=O.",
                "nodos": [
                    {"id": "h", "label": "H⁻", "x": 18, "y": 68, "color": "#38bdf8"},
                    {"id": "bh", "label": "(BH₃)", "x": 18, "y": 42, "color": "#f472b6"},
                    {"id": "c", "label": "C", "x": 52, "y": 54, "charge": "δ+"},
                    {"id": "o", "label": "O", "x": 52, "y": 22, "color": "#ef4444", "charge": "δ−"},
                    {"id": "r1", "label": "R", "x": 78, "y": 66},
                ],
                "enlaces": [{"a": "h", "b": "bh", "order": 1}, {"a": "c", "b": "o", "order": 2}, {"a": "c", "b": "r1", "order": 1}],
                "flechas": [
                    {"from": [26, 66], "ctrl": [36, 48], "to": [46, 56], "e": 2, "color": "#38bdf8"},
                    {"from": [54, 40], "ctrl": [66, 28], "to": [58, 22], "e": 2, "color": "#fb7185"},
                ],
            },
            {
                "rol": "Producto final",
                "titulo": "2. Protonación del alcóxido → Alcohol",
                "texto": "El solvente prótico (MeOH / H₂O) protona el oxígeno negativo generando el alcohol final.",
                "nodos": [
                    {"id": "c", "label": "R₂CH", "x": 38, "y": 52},
                    {"id": "oh", "label": "OH", "x": 68, "y": 52, "color": "#ef4444"},
                ],
                "enlaces": [{"a": "c", "b": "oh", "order": 1}],
                "flechas": [],
            },
        ],
    },
]

# ==================== 3C. PREDICTOR, RETOS DE SÍNTESIS Y TABLAS DE REFERENCIA ====================

"""Retos de síntesis orgánica, prioridad IUPAC, reactivos clave y referencia IR."""
from typing import Any

# 18 retos de síntesis basados en química orgánica clásica (Wade / Bruice / McMurry)
RETOS_SINTESIS: list[dict[str, Any]] = [
    {
        "id": "syn_sn2_etanol",
        "titulo": "De haluro primario a alcohol",
        "dificultad": "Básico",
        "sustrato_nombre": "bromoetano",
        "sustrato_smiles": "CCBr",
        "producto_nombre": "etanol",
        "producto_smiles": "CCO",
        "nombres_aceptados": ["etanol", "alcohol etilico", "alcohol etílico"],
        "mecanismo_correcto": "SN2",
        "opciones_mecanismo": ["SN2", "SN1", "E2", "SEA"],
        "reactivos_correctos": "NaOH / DMSO (polar aprótico)",
        "opciones_reactivos": [
            "NaOH / DMSO (polar aprótico)",
            "t-BuOK / Δ",
            "HNO3 / H2SO4",
            "Br2 / FeBr3",
        ],
        "pista": "Sustrato primario con nucleófilo fuerte en solvente aprótico: ocurre en un solo paso con inversión de configuración.",
        "explicacion": "El ion HO⁻ ataca al C1 por la cara opuesta al bromo (180°) desplazando Br⁻ en un solo estado de transición concertado (SN2).",
        "mec_id": "sn2",
    },
    {
        "id": "syn_sn1_tbuoh",
        "titulo": "Solvólisis de haluro terciario",
        "dificultad": "Básico",
        "sustrato_nombre": "2-bromo-2-metilpropano",
        "sustrato_smiles": "CC(C)(C)Br",
        "producto_nombre": "2-metilpropan-2-ol",
        "producto_smiles": "CC(C)(C)O",
        "nombres_aceptados": ["2-metilpropan-2-ol", "tert-butanol", "terc-butanol", "alcohol terc-butilico", "alcohol terc-butílico"],
        "mecanismo_correcto": "SN1",
        "opciones_mecanismo": ["SN1", "SN2", "E2", "Diels-Alder"],
        "reactivos_correctos": "H2O (solvente polar prótico)",
        "opciones_reactivos": [
            "H2O (solvente polar prótico)",
            "NaBH4 / MeOH",
            "BH3·THF; H2O2/NaOH",
            "AlCl3 / CH3COCl",
        ],
        "pista": "Un sustrato terciario impide el ataque trasero; primero debe salir el grupo saliente formando un carbocatión estable.",
        "explicacion": "En SN1 el bromo se va formando el carbocatión terc-butilo (3°), luego el agua ataca y finalmente se desprotona.",
        "mec_id": "sn1",
    },
    {
        "id": "syn_e2_zaitsev",
        "titulo": "Eliminación hacia el alqueno más sustituido",
        "dificultad": "Intermedio",
        "sustrato_nombre": "2-bromobutano",
        "sustrato_smiles": "CCC(C)Br",
        "producto_nombre": "but-2-eno",
        "producto_smiles": "CC=CC",
        "nombres_aceptados": ["but-2-eno", "2-buteno", "trans-but-2-eno", "cis-but-2-eno"],
        "mecanismo_correcto": "E2",
        "opciones_mecanismo": ["E2", "SN1", "Adición HBr", "SEA"],
        "reactivos_correctos": "NaOEt / EtOH, Δ (base pequeña)",
        "opciones_reactivos": [
            "NaOEt / EtOH, Δ (base pequeña)",
            "t-BuOK / Δ (base voluminosa)",
            "HBr (sin peróxidos)",
            "H2O / H2SO4 frío",
        ],
        "pista": "Una base fuerte y pequeña favorece el alqueno interno más estable (regla de Zaitsev).",
        "explicacion": "El etóxido abstrae un Hβ anti-periplanar en C3 para dar mayoritariamente but-2-eno (más sustituido y termodinámicamente estable).",
        "mec_id": "e2",
    },
    {
        "id": "syn_e2_hofmann",
        "titulo": "Eliminación hacia el alqueno terminal",
        "dificultad": "Intermedio",
        "sustrato_nombre": "2-bromobutano",
        "sustrato_smiles": "CCC(C)Br",
        "producto_nombre": "but-1-eno",
        "producto_smiles": "CCC=C",
        "nombres_aceptados": ["but-1-eno", "1-buteno"],
        "mecanismo_correcto": "E2",
        "opciones_mecanismo": ["E2", "E1", "SN2", "Aldólica"],
        "reactivos_correctos": "t-BuOK / Δ (base voluminosa)",
        "opciones_reactivos": [
            "t-BuOK / Δ (base voluminosa)",
            "NaOEt / EtOH, Δ",
            "HBr / ROOR",
            "NaBH4",
        ],
        "pista": "Cuando la base es muy grande, prefiere abstraer el protón menos impedido (regla de Hofmann).",
        "explicacion": "El terc-butóxido sufre impedimento estérico y toma un protón de C1, formando el alqueno terminal but-1-eno.",
        "mec_id": "e2",
    },
    {
        "id": "syn_markovnikov_hbr",
        "titulo": "Hidrohalogenación regioselectiva",
        "dificultad": "Básico",
        "sustrato_nombre": "propeno",
        "sustrato_smiles": "CC=C",
        "producto_nombre": "2-bromopropano",
        "producto_smiles": "CC(C)Br",
        "nombres_aceptados": ["2-bromopropano", "bromuro de isopropilo"],
        "mecanismo_correcto": "Adición electrofílica (Markovnikov)",
        "opciones_mecanismo": [
            "Adición electrofílica (Markovnikov)",
            "Hidroboración-oxidación",
            "SN2",
            "SEA",
        ],
        "reactivos_correctos": "HBr (sin peróxidos)",
        "opciones_reactivos": [
            "HBr (sin peróxidos)",
            "BH3·THF; H2O2/NaOH",
            "Br2 / CCl4",
            "NaOH / H2O",
        ],
        "pista": "El protón H⁺ se adiciona al carbono menos sustituido para formar el carbocatión secundario más estable.",
        "explicacion": "Regla de Markovnikov: el enlace π ataca a HBr formando el carbocatión isopropilo (2°) que luego captura Br⁻.",
        "mec_id": "add_hbr",
    },
    {
        "id": "syn_hidroboracion",
        "titulo": "Hidratación anti-Markovnikov de alqueno",
        "dificultad": "Intermedio",
        "sustrato_nombre": "propeno",
        "sustrato_smiles": "CC=C",
        "producto_nombre": "propan-1-ol",
        "producto_smiles": "CCCO",
        "nombres_aceptados": ["propan-1-ol", "1-propanol", "alcohol n-propilico", "alcohol propílico", "propanol"],
        "mecanismo_correcto": "Hidroboración-oxidación",
        "opciones_mecanismo": [
            "Hidroboración-oxidación",
            "Adición electrofílica (Markovnikov)",
            "E2",
            "Esterificación de Fischer",
        ],
        "reactivos_correctos": "1) BH3·THF  2) H2O2 / NaOH",
        "opciones_reactivos": [
            "1) BH3·THF  2) H2O2 / NaOH",
            "H2O / H2SO4 (aq)",
            "HBr / CH2Cl2",
            "PCC / CH2Cl2",
        ],
        "pista": "Necesitas colocar el -OH en el carbono terminal (menos sustituido) con adición syn concertada.",
        "explicacion": "El boro se une al carbono menos impedido (C1) sin carbocatión; la oxidación con H2O2/NaOH reemplaza B por OH conservando la posición.",
        "mec_id": "hydroboration",
    },
    {
        "id": "syn_bromacion_trans",
        "titulo": "Dibromación anti de un cicloalqueno",
        "dificultad": "Intermedio",
        "sustrato_nombre": "ciclohexeno",
        "sustrato_smiles": "C1=CCCCC1",
        "producto_nombre": "1,2-dibromociclohexano",
        "producto_smiles": "BrC1CCCCC1Br",
        "nombres_aceptados": ["1,2-dibromociclohexano", "trans-1,2-dibromociclohexano"],
        "mecanismo_correcto": "Bromación (ion bromonio)",
        "opciones_mecanismo": [
            "Bromación (ion bromonio)",
            "Halogenación radicalaria",
            "SN1",
            "SEA",
        ],
        "reactivos_correctos": "Br2 / CH2Cl2 (oscuridad)",
        "opciones_reactivos": [
            "Br2 / CH2Cl2 (oscuridad)",
            "HBr / Et2O",
            "Br2 / FeBr3",
            "NBS / hν",
        ],
        "pista": "Pasa por un intermedio cíclico puenteado de bromo de 3 miembros que obliga a la apertura por el lado opuesto (anti).",
        "explicacion": "El alqueno forma el ion bromonio cíclico; Br⁻ ataca por la cara trasera generando exclusivamente el producto trans-1,2-dibromado.",
        "mec_id": "bromination",
    },
    {
        "id": "syn_sea_nitracion",
        "titulo": "Nitración del anillo aromático",
        "dificultad": "Básico",
        "sustrato_nombre": "benceno",
        "sustrato_smiles": "c1ccccc1",
        "producto_nombre": "nitrobenceno",
        "producto_smiles": "O=[N+]([O-])c1ccccc1",
        "nombres_aceptados": ["nitrobenceno", "esencia de mirbana"],
        "mecanismo_correcto": "SEA (Nitración)",
        "opciones_mecanismo": [
            "SEA (Nitración)",
            "SN2",
            "Adición nucleofílica",
            "E2",
        ],
        "reactivos_correctos": "HNO3 / H2SO4 (mezcla sulfonítrica)",
        "opciones_reactivos": [
            "HNO3 / H2SO4 (mezcla sulfonítrica)",
            "NaNO2 / HCl",
            "CH3COCl / AlCl3",
            "KMnO4 / Δ",
        ],
        "pista": "El ácido sulfúrico protona al nítrico para generar el electrófilo lineal nitronio (NO2⁺).",
        "explicacion": "Sustitución electrofílica aromática: el benceno ataca a NO2⁺ formando el complejo σ (arenio) y luego se desprotona recuperando aromaticidad.",
        "mec_id": "sea_nitration",
    },
    {
        "id": "syn_sea_fc",
        "titulo": "Acilación aromática",
        "dificultad": "Intermedio",
        "sustrato_nombre": "benceno",
        "sustrato_smiles": "c1ccccc1",
        "producto_nombre": "acetofenona",
        "producto_smiles": "CC(=O)c1ccccc1",
        "nombres_aceptados": ["acetofenona", "1-feniletanona", "metil fenil cetona", "feniletanona"],
        "mecanismo_correcto": "Acilación de Friedel-Crafts",
        "opciones_mecanismo": [
            "Acilación de Friedel-Crafts",
            "Esterificación de Fischer",
            "Condensación aldólica",
            "Diels-Alder",
        ],
        "reactivos_correctos": "CH3COCl / AlCl3",
        "opciones_reactivos": [
            "CH3COCl / AlCl3",
            "CH3COOH / H2SO4",
            "HNO3 / H2SO4",
            "NaBH4 / EtOH",
        ],
        "pista": "Un ácido de Lewis abstrae Cl⁻ del cloruro de acilo generando el ion acilio (CH3-C≡O⁺) sin transposiciones.",
        "explicacion": "El ion acilio estabilizado por resonancia es atacado por el benceno y la pérdida de H⁺ devuelve la aromaticidad para dar acetofenona.",
        "mec_id": "sea_fc",
    },
    {
        "id": "syn_fischer",
        "titulo": "Síntesis de un éster aromático/alimentario",
        "dificultad": "Básico",
        "sustrato_nombre": "ácido etanoico",
        "sustrato_smiles": "CC(=O)O",
        "producto_nombre": "etanoato de etilo",
        "producto_smiles": "CCOC(C)=O",
        "nombres_aceptados": ["etanoato de etilo", "acetato de etilo"],
        "mecanismo_correcto": "Esterificación de Fischer",
        "opciones_mecanismo": [
            "Esterificación de Fischer",
            "SN2",
            "Hidroboración-oxidación",
            "Bromación (ion bromonio)",
        ],
        "reactivos_correctos": "EtOH / H2SO4 (cat.), Δ",
        "opciones_reactivos": [
            "EtOH / H2SO4 (cat.), Δ",
            "NaBH4 / H2O",
            "t-BuOK / Δ",
            "Br2 / hν",
        ],
        "pista": "Un ácido carboxílico reacciona con un alcohol en catálisis ácida liberando agua en equilibrio.",
        "explicacion": "La protonación del C=O activa el ácido; el etanol ataca formando un intermedio tetraédrico que tras transferencia de H⁺ pierde H2O y da el éster.",
        "mec_id": "fischer",
    },
    {
        "id": "syn_reduccion_cetona",
        "titulo": "Reducción selectiva de una cetona",
        "dificultad": "Básico",
        "sustrato_nombre": "propan-2-ona",
        "sustrato_smiles": "CC(=O)C",
        "producto_nombre": "propan-2-ol",
        "producto_smiles": "CC(C)O",
        "nombres_aceptados": ["propan-2-ol", "2-propanol", "isopropanol", "alcohol isopropilico", "alcohol isopropílico"],
        "mecanismo_correcto": "Adición nucleofílica a carbonilo",
        "opciones_mecanismo": [
            "Adición nucleofílica a carbonilo",
            "E2",
            "SEA (Nitración)",
            "Halogenación radicalaria",
        ],
        "reactivos_correctos": "NaBH4 / MeOH",
        "opciones_reactivos": [
            "NaBH4 / MeOH",
            "PCC / CH2Cl2",
            "KMnO4 / H2SO4",
            "Br2 / FeBr3",
        ],
        "pista": "Se requiere una fuente suave de ion hidruro (H⁻) que ataque el carbono carbonílico δ+.",
        "explicacion": "El hidruro de NaBH4 ataca al carbono de la acetona (~107°, ángulo de Bürgi-Dunitz) generando un alcóxido que se protona a alcohol secundario.",
        "mec_id": "carbonyl_add",
    },
    {
        "id": "syn_hidratacion_alquino",
        "titulo": "De alquino terminal a cetona",
        "dificultad": "Avanzado",
        "sustrato_nombre": "but-1-ino",
        "sustrato_smiles": "CCC#C",
        "producto_nombre": "butan-2-ona",
        "producto_smiles": "CCC(=O)C",
        "nombres_aceptados": ["butan-2-ona", "2-butanona", "metil etil cetona", "mek"],
        "mecanismo_correcto": "Hidratación de alquino (ceto-enol)",
        "opciones_mecanismo": [
            "Hidratación de alquino (ceto-enol)",
            "Hidroboración-oxidación",
            "E1",
            "Diels-Alder",
        ],
        "reactivos_correctos": "H2O / H2SO4 / HgSO4",
        "opciones_reactivos": [
            "H2O / H2SO4 / HgSO4",
            "NaOH / DMSO",
            "Br2 / CH2Cl2",
            "EtOH / H2SO4",
        ],
        "pista": "Forma primero un enol Markovnikov que se isomeriza rápidamente a la cetona más estable.",
        "explicacion": "La hidratación catalizada por Hg²⁺ genera but-1-en-2-ol (enol), el cual tautomeriza inmediatamente a butan-2-ona.",
        "mec_id": "alkyne_hydration",
    },
    {
        "id": "syn_radicalaria",
        "titulo": "Halogenación de un alcano",
        "dificultad": "Intermedio",
        "sustrato_nombre": "metano",
        "sustrato_smiles": "C",
        "producto_nombre": "clorometano",
        "producto_smiles": "CCl",
        "nombres_aceptados": ["clorometano", "cloruro de metilo"],
        "mecanismo_correcto": "Halogenación radicalaria",
        "opciones_mecanismo": [
            "Halogenación radicalaria",
            "SN2",
            "SEA (Nitración)",
            "E2",
        ],
        "reactivos_correctos": "Cl2 / hν (luz UV o calor)",
        "opciones_reactivos": [
            "Cl2 / hν (luz UV o calor)",
            "HCl / H2O",
            "NaCl / DMSO",
            "Cl2 / FeCl3",
        ],
        "pista": "Los alcanos no tienen grupos funcionales polares; se requiere ruptura homolítica con flechas de anzuelo (1 e⁻).",
        "explicacion": "Consta de iniciación (Cl2 → 2 Cl• con luz UV), propagación en cadena (abstracción de H y captura de Cl) y terminación.",
        "mec_id": "radical_hal",
    },
    {
        "id": "syn_aldolica",
        "titulo": "Formación de enlace C–C entre aldehídos",
        "dificultad": "Avanzado",
        "sustrato_nombre": "etanal",
        "sustrato_smiles": "CC=O",
        "producto_nombre": "3-hidroxibutanal",
        "producto_smiles": "CC(O)CC=O",
        "nombres_aceptados": ["3-hidroxibutanal", "aldol", "beta-hidroxibutanal", "β-hidroxibutanal"],
        "mecanismo_correcto": "Condensación aldólica",
        "opciones_mecanismo": [
            "Condensación aldólica",
            "Diels-Alder",
            "SN1",
            "Esterificación de Fischer",
        ],
        "reactivos_correctos": "NaOH diluido / H2O (frío)",
        "opciones_reactivos": [
            "NaOH diluido / H2O (frío)",
            "H2SO4 / HNO3",
            "NaBH4 / MeOH",
            "Br2 / FeBr3",
        ],
        "pista": "La base desprotona el carbono α formando un enolato nucleofílico que ataca a una segunda molécula de etanal.",
        "explicacion": "El ion enolato de una molécula de etanal ataca al carbonilo de otra para producir el β-hidroxialdehído (aldol).",
        "mec_id": "aldol",
    },
    {
        "id": "syn_diels_alder",
        "titulo": "Cicloadición concertada [4+2]",
        "dificultad": "Avanzado",
        "sustrato_nombre": "1,3-butadieno",
        "sustrato_smiles": "C=CC=C",
        "producto_nombre": "ciclohexeno",
        "producto_smiles": "C1=CCCCC1",
        "nombres_aceptados": ["ciclohexeno"],
        "mecanismo_correcto": "Diels-Alder [4+2]",
        "opciones_mecanismo": [
            "Diels-Alder [4+2]",
            "E2",
            "Adición electrofílica (Markovnikov)",
            "SN2",
        ],
        "reactivos_correctos": "Eteno (CH2=CH2) / Δ (calor)",
        "opciones_reactivos": [
            "Eteno (CH2=CH2) / Δ (calor)",
            "Br2 / CH2Cl2",
            "H2O / H2SO4",
            "NaOH / DMSO",
        ],
        "pista": "Un dieno conjugado s-cis y un dienófilo forman un anillo de 6 miembros en un solo paso pericíclico.",
        "explicacion": "Tres pares de electrones π se reorganizan simultáneamente: se crean 2 enlaces σ nuevos y 1 enlace π desplazado.",
        "mec_id": "diels_alder",
    },
    {
        "id": "syn_oxidacion_bencilica",
        "titulo": "Oxidación lateral de alquilbenceno",
        "dificultad": "Intermedio",
        "sustrato_nombre": "metilbenceno (tolueno)",
        "sustrato_smiles": "Cc1ccccc1",
        "producto_nombre": "ácido benzoico",
        "producto_smiles": "O=C(O)c1ccccc1",
        "nombres_aceptados": ["acido benzoico", "ácido benzoico", "acido bencenocarboxilico", "ácido bencenocarboxílico"],
        "mecanismo_correcto": "Oxidación bencílica",
        "opciones_mecanismo": [
            "Oxidación bencílica",
            "SEA (Nitración)",
            "Esterificación de Fischer",
            "SN1",
        ],
        "reactivos_correctos": "KMnO4 / H2O, Δ; luego H3O⁺",
        "opciones_reactivos": [
            "KMnO4 / H2O, Δ; luego H3O⁺",
            "NaBH4 / MeOH",
            "HBr / CCl4",
            "BH3·THF",
        ],
        "pista": "El carbono bencílico posee al menos un hidrógeno; un oxidante fuerte en caliente lo transforma en -COOH.",
        "explicacion": "KMnO4 en caliente rompe los enlaces C–H bencílicos y oxida la cadena lateral hasta el ion benzoato; la acidificación final da ácido benzoico.",
        "mec_id": "carbonyl_add",
    },
    {
        "id": "syn_oxidacion_alcohol",
        "titulo": "Oxidación suave de alcohol primario a aldehído",
        "dificultad": "Intermedio",
        "sustrato_nombre": "alcohol bencílico",
        "sustrato_smiles": "OCc1ccccc1",
        "producto_nombre": "benzaldehído",
        "producto_smiles": "O=Cc1ccccc1",
        "nombres_aceptados": ["benzaldehido", "benzaldehído", "aldehido benzoico", "aldehído benzoico"],
        "mecanismo_correcto": "Oxidación controlada (anhidra)",
        "opciones_mecanismo": [
            "Oxidación controlada (anhidra)",
            "SN2",
            "E2",
            "Adición de HBr",
        ],
        "reactivos_correctos": "PCC / CH2Cl2 (anhidro)",
        "opciones_reactivos": [
            "PCC / CH2Cl2 (anhidro)",
            "KMnO4 / H2O, Δ",
            "NaBH4 / EtOH",
            "HNO3 / H2SO4",
        ],
        "pista": "En ausencia de agua la oxidación se detiene en el aldehído y no llega a ácido carboxílico.",
        "explicacion": "El clorocromato de piridinio (PCC) en diclorometano anhidro oxida el alcohol primario selectivamente a benzaldehído.",
        "mec_id": "e1cb",
    },
    {
        "id": "syn_e1_deshidratacion",
        "titulo": "Deshidratación ácida de un alcohol terciario",
        "dificultad": "Básico",
        "sustrato_nombre": "2-metilpropan-2-ol",
        "sustrato_smiles": "CC(C)(C)O",
        "producto_nombre": "2-metilpropeno",
        "producto_smiles": "CC(=C)C",
        "nombres_aceptados": ["2-metilpropeno", "isobuteno", "isobutileno"],
        "mecanismo_correcto": "E1",
        "opciones_mecanismo": ["E1", "SN2", "Diels-Alder", "SEA (Nitración)"],
        "reactivos_correctos": "H2SO4 conc. / Δ (calor)",
        "opciones_reactivos": [
            "H2SO4 conc. / Δ (calor)",
            "NaBH4 / MeOH",
            "Cl2 / FeCl3",
            "NaOH / frío",
        ],
        "pista": "El -OH se protona a buen grupo saliente (H2O), sale dando un carbocatión 3° y luego se pierde H⁺.",
        "explicacion": "En medio ácido caliente la eliminación unimolecular E1 convierte el alcohol terciario en el alqueno 2-metilpropeno (isobuteno).",
        "mec_id": "e1",
    },
]

# Prioridad oficial IUPAC (de mayor a menor)
TABLA_PRIORIDAD_IUPAC: list[tuple[str, str, str, str]] = [
    ("1", "Ácido carboxílico", "ácido …-oico", "carboxi-"),
    ("2", "Anhídrido de ácido", "anhídrido …-oico", "—"),
    ("3", "Éster", "…-oato de …-ilo", "alcoxicarbonil-"),
    ("4", "Haluro de acilo", "haluro de …-oílo", "halocarbonil-"),
    ("5", "Amida", "…-amida", "carbamoil-"),
    ("6", "Nitrilo", "…-nitrilo", "ciano-"),
    ("7", "Aldehído", "…-al", "formil- / oxo-"),
    ("8", "Cetona", "…-ona", "oxo-"),
    ("9", "Alcohol", "…-ol", "hidroxi-"),
    ("10", "Tiol", "…-tiol", "mercapto-"),
    ("11", "Amina", "…-amina", "amino-"),
    ("12", "Alqueno / Alquino", "…-eno / …-ino", "—"),
    ("13", "Halogenuros / Nitro / Éter", "(siempre prefijo)", "halo-, nitro-, alcoxi-"),
]

# Reactivos clave de Química Orgánica
TABLA_REACTIVOS: list[tuple[str, str, str]] = [
    ("NaBH4", "Reductor suave", "Reduce aldehídos y cetonas a alcoholes (no afecta ésteres ni ácidos)."),
    ("LiAlH4", "Reductor fuerte", "Reduce aldehídos, cetonas, ésteres, ácidos y amidas (anhidro)."),
    ("PCC / CH2Cl2", "Oxidante selectivo", "Alcohol 1° → aldehído (sin sobreoxidar a ácido)."),
    ("KMnO4 / Δ", "Oxidante enérgico", "Alcohol 1° → ácido carboxílico; alquilbenceno → ácido benzoico."),
    ("BH3·THF; H2O2/NaOH", "Hidroboración", "Alqueno → alcohol anti-Markovnikov con adición syn."),
    ("HBr (sin ROOR)", "Hidrohalogenación", "Alqueno → bromuro de alquilo Markovnikov."),
    ("Br2 / CH2Cl2", "Bromación anti", "Alqueno → dibromuro vecinal trans vía ion bromonio."),
    ("t-BuOK / Δ", "Base voluminosa", "Promueve eliminación E2 hacia el alqueno Hofmann."),
    ("NaOEt / EtOH", "Base fuerte pequeña", "Promueve eliminación E2 hacia el alqueno Zaitsev."),
    ("DMSO / DMF / Acetona", "Solvente aprótico", "Acelera reacciones SN2 al no solvatar al nucleófilo aniónico."),
    ("HNO3 / H2SO4", "Mezcla sulfonítrica", "Genera NO2⁺ para nitración aromática (SEA)."),
    ("RCOCl / AlCl3", "Friedel-Crafts", "Acilación aromática sin transposición de carbocatión."),
    ("OsO4 / H2O2", "Dihidroxilación syn", "Alqueno → cis-1,2-diol."),
    ("O3; Me2S", "Ozonólisis reductora", "Rompe C=C en dos compuestos carbonílicos (aldehído/cetona)."),
    ("mCPBA", "Epoxidación", "Alqueno → epóxido con retención estereoquímica."),
]

# Tabla de referencia rápida IR (cm⁻¹)
TABLA_IR_REF: list[tuple[str, str, str]] = [
    ("3200 – 3600", "O–H (alcohol/fenol)", "Banda ancha y muy intensa (puente de H)."),
    ("2500 – 3300", "O–H (ácido carbox.)", "Muy ancha; se superpone al estiramiento C–H."),
    ("3300 – 3500", "N–H (amina/amida)", "1 banda (2°) o 2 bandas (1°) media/aguda."),
    ("3300 (aguda)", "≡C–H (alquino term.)", "Pico agudo característico."),
    ("3000 – 3100", "=C–H (alqueno/arom.)", "Justo arriba de 3000 cm⁻¹."),
    ("2850 – 2960", "C–H (sp³ alcano)", "Justo debajo de 3000 cm⁻¹."),
    ("2720 y 2820", "C–H (aldehído)", "Doblete de Fermi característico."),
    ("2210 – 2260", "C≡N (nitrilo)", "Aguda e intensa."),
    ("2100 – 2260", "C≡C (alquino)", "Débil o media (ausente si es simétrico)."),
    ("1680 – 1750", "C=O (carbonilo)", "Muy intensa y aguda (diagnóstico principal)."),
    ("1600 y 1475", "C=C aromático", "Par de bandas típicas de anillo bencénico."),
    ("1520 y 1350", "N–O (grupo –NO2)", "Dos bandas intensas (asim. y sim.)."),
    ("1000 – 1300", "C–O (alcohol/éter/éster)", "Estiramiento intenso en zona dactilar."),
]

# Catálogo de sustratos frecuentes para el laboratorio "Reacciones"
SUSTRATOS_REACCION: list[tuple[str, str]] = [
    ("Fenol (bencenol)", "Oc1ccccc1"),
    ("Benceno", "c1ccccc1"),
    ("Tolueno (metilbenceno)", "Cc1ccccc1"),
    ("Anilina", "Nc1ccccc1"),
    ("Clorobenceno", "Clc1ccccc1"),
    ("Nitrobenceno", "O=[N+]([O-])c1ccccc1"),
    ("p-Cloronitrobenceno", "O=[N+]([O-])c1ccc(Cl)cc1"),
    ("Bromoetano", "CCBr"),
    ("2-Bromobutano", "CCC(C)Br"),
    ("2-Bromo-2-metilpropano", "CC(C)(C)Br"),
    ("Propeno", "CC=C"),
    ("Ciclohexeno", "C1=CCCCC1"),
    ("1,3-Butadieno", "C=CC=C"),
    ("But-1-ino", "CCC#C"),
    ("Etanol", "CCO"),
    ("Propan-2-ol", "CC(C)O"),
    ("2-Metilpropan-2-ol", "CC(C)(C)O"),
    ("Alcohol bencílico", "OCc1ccccc1"),
    ("Propan-2-ona (acetona)", "CC(=O)C"),
    ("Etanal (acetaldehído)", "CC=O"),
    ("Benzaldehído", "O=Cc1ccccc1"),
    ("Ácido etanoico (acético)", "CC(=O)O"),
    ("Etanoato de etilo (éster)", "CCOC(C)=O"),
    ("Metano", "C"),
]

# Reactivos y solventes (incluyendo THF explícito como solicitó el usuario)
REACTIVOS_REACCION: list[tuple[str, str]] = [
    ("thf", "THF (tetrahidrofurano — solvente)"),
    ("br2_febr3", "Br₂ / FeBr₃"),
    ("hno3_h2so4", "HNO₃ / H₂SO₄ (nitración)"),
    ("so3_h2so4", "SO₃ / H₂SO₄ (sulfonación)"),
    ("ch3cocl_alcl3", "CH₃COCl / AlCl₃ (Friedel-Crafts)"),
    ("ch3cl_alcl3", "CH₃Cl / AlCl₃ (alquilación F-C)"),
    ("naoh_dmso", "NaOH / DMSO"),
    ("naoh_h2o", "NaOH / H₂O, Δ"),
    ("naoh_dil", "NaOH diluido (frío)"),
    ("h2o", "H₂O (polar prótico)"),
    ("naoet", "NaOEt / EtOH, Δ"),
    ("tbuok", "t-BuOK / Δ (base voluminosa)"),
    ("nanh2", "NaNH₂ / NH₃ (líq.)"),
    ("hbr", "HBr (sin peróxidos)"),
    ("hbr_roor", "HBr / ROOR (peróxidos)"),
    ("br2_dcm", "Br₂ / CH₂Cl₂"),
    ("bh3_thf", "1) BH₃·THF  2) H₂O₂ / NaOH"),
    ("o3_me2s", "1) O₃  2) Me₂S"),
    ("oso4", "OsO₄ / H₂O₂"),
    ("mcpba", "mCPBA / CH₂Cl₂"),
    ("nabh4", "NaBH₄ / MeOH"),
    ("lialh4", "1) LiAlH₄ / THF  2) H₃O⁺"),
    ("pcc", "PCC / CH₂Cl₂ (anhidro)"),
    ("kmno4", "KMnO₄ / H₂O, Δ; H₃O⁺"),
    ("etoh_h2so4", "EtOH / H₂SO₄ (cat.), Δ"),
    ("h2so4_calor", "H₂SO₄ conc. / Δ"),
    ("hgso4", "H₂O / H₂SO₄ / HgSO₄"),
    ("cl2_hv", "Cl₂ / hν (luz UV)"),
    ("eteno_calor", "Eteno (CH₂=CH₂) / Δ"),
    ("wittig", "Ph₃P=CH₂ / THF (Wittig)"),
]

# Mapa exacto curado (smiles_sustrato_canonico, reactivo_key) -> resultado
# Cada entrada: (producto_nombre, producto_smiles, subproductos, mecanismo_nombre, mec_id, explicacion)
_REACCIONES_EXACTAS: dict[tuple[str, str], tuple[str, str, str, str, str, str]] = {
    ("Oc1ccccc1", "naoh_h2o"): ("Fenóxido de sodio (sal)", "[O-]c1ccccc1.[Na+]", "H₂O", "Reacción ácido-base (no sustitución)", "sea_orientacion", "El fenol (pKa ≈ 10) se desprotona fácilmente con NaOH generando ion fenóxido soluble en agua: C₆H₅O⁻Na⁺ + H₂O."),
    ("Oc1ccccc1", "br2_dcm"): ("2,4,6-Tribromofenol", "Oc1c(Br)cc(Br)cc1Br", "3 HBr", "SEA activada (no requiere FeBr₃)", "sea_orientacion", "El –OH es un activante tan fuerte que el fenol reacciona instantáneamente con Br₂ incluso sin ácido de Lewis en posiciones orto y para."),
    ("Oc1ccccc1", "hno3_h2so4"): ("o- y p-Nitrofenol (mayoritario: para)", "O=[N+]([O-])c1ccc(O)cc1", "H₂O", "SEA (Nitración orto/para)", "sea_orientacion", "El grupo –OH orienta orto/para gracias a la 4ª estructura resonante con octeto completo en el complejo σ."),
    ("Oc1ccccc1", "br2_febr3"): ("p-Bromofenol (+ o-bromofenol)", "Oc1ccc(Br)cc1", "HBr", "SEA (Bromación orto/para)", "sea_bromacion", "El –OH es activante y orientador orto/para; el producto para es el prioritario por menor impedimento estérico."),
    ("c1ccccc1", "br2_febr3"): ("Bromobenceno", "Brc1ccccc1", "HBr", "SEA — Bromación", "sea_bromacion", "FeBr₃ polariza Br₂ generando el electrófilo fuerte; luego se restaura la aromaticidad perdiendo H⁺."),
    ("c1ccccc1", "hno3_h2so4"): ("Nitrobenceno", "O=[N+]([O-])c1ccccc1", "H₂O", "SEA — Nitración", "sea_nitration", "La mezcla sulfonítrica genera el ion nitronio (NO₂⁺), atacado por el anillo aromático."),
    ("c1ccccc1", "so3_h2so4"): ("Ácido bencenosulfónico", "O=S(=O)(O)c1ccccc1", "—", "SEA — Sulfonación", "sea_sulfonacion", "SO₃ actúa como electrófilo neutro; reacción reversible útil para bloquear posiciones para."),
    ("c1ccccc1", "ch3cocl_alcl3"): ("Acetofenona (1-feniletanona)", "CC(=O)c1ccccc1", "HCl", "Acilación de Friedel-Crafts", "sea_fc", "AlCl₃ genera el ion acilio (CH₃–C≡O⁺) sin transposiciones; da la cetona aromática."),
    ("c1ccccc1", "ch3cl_alcl3"): ("Tolueno (metilbenceno)", "Cc1ccccc1", "HCl", "Alquilación de Friedel-Crafts", "sea_fc_alquilacion", "Introducción de un grupo metilo; cuidar evitar polialquilación."),
    ("Cc1ccccc1", "kmno4"): ("Ácido benzoico", "O=C(O)c1ccccc1", "MnO₂ + KOH", "Oxidación bencílica lateral", "carbonyl_add", "El carbono bencílico posee H; KMnO₄ en caliente oxida la cadena lateral completa a –COOH."),
    ("Cc1ccccc1", "hno3_h2so4"): ("p-Nitrotolueno (+ orto)", "Cc1ccc([N+](=O)[O-])cc1", "H₂O", "SEA — Nitración orto/para", "sea_orientacion", "El grupo metilo (–CH₃) es activante débil y orientador orto/para por efecto inductivo e hiperconjugación."),
    ("Cc1ccccc1", "br2_febr3"): ("p-Bromotolueno (+ orto)", "Cc1ccc(Br)cc1", "HBr", "SEA — Bromación orto/para", "sea_bromacion", "La sustitución ocurre preferentemente en las posiciones orto y para respecto al metilo."),
    ("Clc1ccccc1", "nanh2"): ("Anilina (vía bencino)", "Nc1ccccc1", "NaCl + NH₃", "Bencino (Eliminación-Adición)", "bencino", "NH₂⁻ abstrae un H orto y expulsa Cl⁻ formando el intermedio bencino, que adiciona NH₂⁻."),
    ("O=[N+]([O-])c1ccc(Cl)cc1", "naoh_h2o"): ("p-Nitrofenol", "Oc1ccc([N+](=O)[O-])cc1", "NaCl", "SNA (complejo de Meisenheimer)", "snar", "El grupo –NO₂ en para estabiliza el anión intermedio permitiendo desplazar Cl⁻."),
    ("CCBr", "naoh_dmso"): ("Etanol", "CCO", "NaBr", "SN2", "sn2", "Sustrato primario + nucleófilo fuerte + solvente polar aprótico (DMSO) = SN2 concertada con inversión."),
    ("CCBr", "naoet"): ("Éter dietílico (principal, SN2)", "CCOCC", "NaBr", "SN2 (Williamson) / E2 menor", "sn2", "Sustrato primario con etóxido da mayoritariamente síntesis de éter de Williamson."),
    ("CCC(C)Br", "naoet"): ("But-2-eno (Zaitsev)", "CC=CC", "NaBr + EtOH", "E2 (Zaitsev)", "e2", "Base fuerte pequeña abstrae Hβ anti-periplanar en C3 formando el alqueno interno más estable."),
    ("CCC(C)Br", "tbuok"): ("But-1-eno (Hofmann)", "CCC=C", "KBr + t-BuOH", "E2 (Hofmann)", "e2", "Base muy voluminosa prefiere el Hβ menos impedido en C1 (alqueno terminal)."),
    ("CC(C)(C)Br", "h2o"): ("2-Metilpropan-2-ol", "CC(C)(C)O", "HBr", "SN1 (solvólisis)", "sn1", "Carbocatión terciario estable atrapado por H₂O."),
    ("CC=C", "hbr"): ("2-Bromopropano (Markovnikov)", "CC(C)Br", "—", "Adición electrofílica (Markovnikov)", "add_hbr", "H⁺ se une a C1 generando el carbocatión 2°, que captura Br⁻."),
    ("CC=C", "hbr_roor"): ("1-Bromopropano (anti-Markovnikov)", "CCCBr", "—", "Adición radicalaria (Kharash)", "radical_hbr", "En presencia de peróxidos el Br• se une a C1 dando el radical secundario más estable."),
    ("CC=C", "bh3_thf"): ("Propan-1-ol (anti-Markovnikov)", "CCCO", "H₃BO₃", "Hidroboración-oxidación", "hydroboration", "Adición syn concertada de B–H seguida de oxidación con H₂O₂/NaOH."),
    ("CC=C", "br2_dcm"): ("1,2-Dibromopropano", "CC(Br)CBr", "—", "Bromación (ion bromonio)", "bromination", "Apertura anti del ion bromonio cíclico."),
    ("CC=C", "mcpba"): ("Óxido de propileno (epóxido)", "CC1CO1", "Ácido m-clorobenzoico", "Epoxidación (Prilezhaev)", "epoxidacion", "Transferencia concertada de oxígeno desde mCPBA."),
    ("C1=CCCCC1", "br2_dcm"): ("trans-1,2-Dibromociclohexano", "BrC1CCCCC1Br", "—", "Bromación anti (ion bromonio)", "bromination", "El ion bromonio bloquea una cara; Br⁻ abre por el lado opuesto (trans)."),
    ("C1=CCCCC1", "oso4"): ("cis-Ciclohexano-1,2-diol", "OC1CCCCC1O", "—", "Dihidroxilación syn", "dihidroxilacion_syn", "Ambos –OH se adicionan por la misma cara vía éster ósmico cíclico."),
    ("C1=CCCCC1", "mcpba"): ("Óxido de ciclohexeno (epóxido)", "C1CCC2OC2C1", "Ácido m-clorobenzoico", "Epoxidación concertada", "epoxidacion", "Forma un anillo oxirano tenso de 3 miembros con retención estereoquímica."),
    ("C1=CCCCC1", "o3_me2s"): ("Hexanodial", "O=CCCCCC=O", "DMSO", "Ozonólisis reductora", "ozonolisis", "El anillo de ciclohexeno se abre generando un dialdehído lineal de 6 carbonos."),
    ("C=CC=C", "eteno_calor"): ("Ciclohexeno", "C1=CCCCC1", "—", "Diels-Alder [4+2]", "diels_alder", "Cicloadición pericíclica concertada entre un dieno s-cis y eteno."),
    ("CCC#C", "hgso4"): ("Butan-2-ona", "CCC(=O)C", "—", "Hidratación de alquino (ceto-enol)", "alkyne_hydration", "Enol Markovnikov que tautomeriza rápidamente a la cetona más estable."),
    ("CC(C)(C)O", "h2so4_calor"): ("2-Metilpropeno (isobuteno)", "CC(=C)C", "H₂O", "E1 (deshidratación ácida)", "e1", "Protonación del –OH, salida de agua → carbocatión 3° → eliminación de H⁺."),
    ("OCc1ccccc1", "pcc"): ("Benzaldehído", "O=Cc1ccccc1", "Cr reducido", "Oxidación controlada (anhidra)", "e1cb", "PCC en CH₂Cl₂ detiene la oxidación en el aldehído sin formar ácido benzoico."),
    ("OCc1ccccc1", "kmno4"): ("Ácido benzoico", "O=C(O)c1ccccc1", "MnO₂", "Oxidación enérgica", "carbonyl_add", "Oxida el alcohol primario completamente hasta ácido carboxílico."),
    ("CCO", "pcc"): ("Etanal (acetaldehído)", "CC=O", "—", "Oxidación selectiva con PCC", "e1cb", "En medio anhidro el alcohol 1° se oxida solo hasta aldehído."),
    ("CCO", "kmno4"): ("Ácido etanoico (acético)", "CC(=O)O", "—", "Oxidación enérgica", "carbonyl_add", "En agua el aldehído intermedio se oxida rápidamente a ácido carboxílico."),
    ("CC(=O)C", "nabh4"): ("Propan-2-ol", "CC(C)O", "Sales de boro", "Reducción con hidruro (NaBH₄)", "reduccion_nabh4", "Ataque nucleofílico de H⁻ al carbono carbonílico seguido de protonación."),
    ("CC(=O)C", "lialh4"): ("Propan-2-ol", "CC(C)O", "Al(OH)₃", "Reducción fuerte con LiAlH₄/THF", "reduccion_nabh4", "LiAlH₄ en THF anhidro reduce la cetona a alcohol secundario."),
    ("CC(=O)C", "wittig"): ("2-Metilpropeno (isobuteno)", "CC(=C)C", "Ph₃P=O", "Reacción de Wittig", "wittig", "El iluro de fósforo reemplaza el oxígeno carbonílico por =CH₂."),
    ("CC=O", "naoh_dil"): ("3-Hidroxibutanal (aldol)", "CC(O)CC=O", "—", "Condensación aldólica", "aldol", "Un enolato α ataca al carbonilo de otra molécula de etanal formando un enlace C–C."),
    ("CC=O", "nabh4"): ("Etanol", "CCO", "—", "Reducción con NaBH₄", "reduccion_nabh4", "Reduce el aldehído a alcohol primario."),
    ("O=Cc1ccccc1", "nabh4"): ("Alcohol bencílico", "OCc1ccccc1", "—", "Reducción con NaBH₄", "reduccion_nabh4", "Ataque de hidruro al carbonilo del benzaldehído."),
    ("CC(=O)O", "etoh_h2so4"): ("Etanoato de etilo", "CCOC(C)=O", "H₂O", "Esterificación de Fischer", "fischer", "Catálisis ácida en equilibrio entre ácido acético y etanol."),
    ("CC(=O)O", "lialh4"): ("Etanol", "CCO", "Al(OH)₃", "Reducción fuerte con LiAlH₄/THF", "reduccion_nabh4", "LiAlH₄ (a diferencia de NaBH₄) sí reduce ácidos carboxílicos a alcoholes 1°."),
    ("CCOC(C)=O", "naoh_h2o"): ("Acetato de sodio + Etanol", "CCO", "CH₃COO⁻Na⁺", "Saponificación (hidrólisis básica)", "saponificacion", "Reacción irreversible de adición–eliminación en acilo."),
    ("CCOC(C)=O", "naoet"): ("Acetoacetato de etilo (β-cetoéster)", "CCOC(=O)CC(C)=O", "EtOH", "Condensación de Claisen", "claisen", "El enolato del éster ataca a un segundo éster seguido de acidificación."),
    ("C", "cl2_hv"): ("Clorometano", "CCl", "HCl", "Halogenación radicalaria", "radical_hal", "Reacción en cadena con flechas de anzuelo (1 e⁻) bajo luz UV."),
}


def predecir_reaccion(sustrato_smiles: str, reactivo_key: str) -> dict[str, Any]:
    """Predictor determinista de reacciones orgánicas (sin datos inventados por IA)."""
    from rdkit import Chem
    mol = Chem.MolFromSmiles(sustrato_smiles) if sustrato_smiles else None
    canon = Chem.MolToSmiles(mol, canonical=True, isomericSmiles=False) if mol is not None else sustrato_smiles

    # 1. Caso especial THF puro (solvente éter cíclico aprótico inerte)
    if reactivo_key == "thf":
        return {
            "ok": True, "sin_reaccion": True,
            "producto_nombre": "Sin reacción directa (THF es solvente inerte)",
            "producto_smiles": canon,
            "subproductos": "—",
            "mecanismo": "Solvente éter cíclico aprótico",
            "mec_id": "",
            "explicacion": (
                "El tetrahidrofurano (THF, C₄H₈O) es un solvente polar aprótico estable que NO reacciona por sí solo "
                "con fenol (bencenol), benceno, alcoholes ni haluros. Se emplea como medio anhidro para disolver reactivos "
                "como LiAlH₄, BH₃·THF (hidroboración), reactivos de Grignard (RMgBr) o iluros de Wittig."
            ),
        }

    # 2. Búsqueda exacta curada
    clave = (canon, reactivo_key)
    if clave in _REACCIONES_EXACTAS:
        p_nom, p_smi, subp, mec_nom, mec_id, exp = _REACCIONES_EXACTAS[clave]
        return {
            "ok": True, "sin_reaccion": False,
            "producto_nombre": p_nom, "producto_smiles": p_smi,
            "subproductos": subp, "mecanismo": mec_nom,
            "mec_id": mec_id, "explicacion": exp,
        }

    # 3. Reglas generales basadas en grupos funcionales reales detectados por RDKit (SMARTS)
    if mol is not None:
        has_sm = lambda sm: mol.HasSubstructMatch(Chem.MolFromSmarts(sm))
        if reactivo_key == "hno3_h2so4" and has_sm("c1ccccc1"):
            orient = "meta" if has_sm("[$([NX3](=O)=O),[CX3](=O),[CX2]#N]") else "orto / para"
            return {
                "ok": True, "sin_reaccion": False,
                "producto_nombre": f"Derivado nitrado en posición {orient}",
                "producto_smiles": canon, "subproductos": "H₂O",
                "mecanismo": f"SEA — Nitración ({orient})", "mec_id": "sea_nitration",
                "explicacion": f"El anillo aromático sufre sustitución electrofílica con NO₂⁺. Según los sustituyentes presentes, la orientación esperada es {orient}.",
            }
        if reactivo_key == "br2_febr3" and has_sm("c1ccccc1"):
            orient = "meta" if has_sm("[$([NX3](=O)=O),[CX3](=O),[CX2]#N]") else "orto / para"
            return {
                "ok": True, "sin_reaccion": False,
                "producto_nombre": f"Arilbromuro (orientación {orient})",
                "producto_smiles": canon, "subproductos": "HBr",
                "mecanismo": f"SEA — Bromación ({orient})", "mec_id": "sea_bromacion",
                "explicacion": f"Br₂ activado por FeBr₃ broma el anillo aromático preferentemente en {orient}.",
            }
        if reactivo_key == "nabh4" and (has_sm("[CX3H1](=O)") or has_sm("[#6][CX3](=O)[#6]")):
            return {
                "ok": True, "sin_reaccion": False,
                "producto_nombre": "Alcohol correspondiente (reducción C=O → CH–OH)",
                "producto_smiles": canon, "subproductos": "Sales de boro",
                "mecanismo": "Reducción nucleofílica con NaBH₄", "mec_id": "reduccion_nabh4",
                "explicacion": "El ion hidruro (H⁻) reduce aldehídos a alcoholes 1° y cetonas a alcoholes 2°.",
            }
        if reactivo_key == "br2_dcm" and has_sm("[CX3]=[CX3]"):
            return {
                "ok": True, "sin_reaccion": False,
                "producto_nombre": "Dibromuro vecinal (adición anti)",
                "producto_smiles": canon, "subproductos": "—",
                "mecanismo": "Bromación vía ion bromonio", "mec_id": "bromination",
                "explicacion": "Los dos átomos de bromo se añaden por caras opuestas del doble enlace C=C.",
            }
        if reactivo_key == "mcpba" and has_sm("[CX3]=[CX3]"):
            return {
                "ok": True, "sin_reaccion": False,
                "producto_nombre": "Epóxido (oxirano) correspondiente",
                "producto_smiles": canon, "subproductos": "Ácido m-clorobenzoico",
                "mecanismo": "Epoxidación concertada", "mec_id": "epoxidacion",
                "explicacion": "Adición estereoespecífica syn de oxígeno sobre el doble enlace C=C.",
            }
        if reactivo_key == "oso4" and has_sm("[CX3]=[CX3]"):
            return {
                "ok": True, "sin_reaccion": False,
                "producto_nombre": "cis-1,2-Diol (glicol syn)",
                "producto_smiles": canon, "subproductos": "—",
                "mecanismo": "Dihidroxilación syn", "mec_id": "dihidroxilacion_syn",
                "explicacion": "Ambos grupos –OH se adicionan simultáneamente por la misma cara del alqueno.",
            }

    return {
        "ok": True, "sin_reaccion": True,
        "producto_nombre": "No ocurre reacción clásica significativa (o no está tabulada)",
        "producto_smiles": canon, "subproductos": "—",
        "mecanismo": "Incompatible / condiciones no suficientes",
        "mec_id": "",
        "explicacion": (
            "Con este par sustrato + reactivo no hay una transformación orgánica clásica directa en la tabla verificada "
            "(Wade / Yurkanis Bruice). Revisa si el sustrato tiene el grupo funcional requerido o prueba un reactivo compatible."
        ),
    }

# ==================== 4. LIENZO 2D INTERACTIVO ====================

"""Lienzo interactivo 2D de estructuras orgánicas para LQO (PySide6 + RDKit)."""
import copy
import math
from dataclasses import dataclass
from typing import Any, Optional
from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import (
    QBrush, QColor, QFont, QFontMetricsF, QPainter, QPainterPath,
    QPen, QPixmap, QPolygonF,
)
from PySide6.QtWidgets import QWidget
from rdkit import Chem
from rdkit.Chem import AllChem

try:
    from PySide6.QtSvg import QSvgGenerator
    TIENE_SVG = True
except Exception:
    TIENE_SVG = False


VALENCIAS_NEUTRAS: dict[str, int] = {
    "H": 1, "C": 4, "N": 3, "O": 2, "F": 1, "Cl": 1, "Br": 1, "I": 1,
    "S": 2, "P": 3, "B": 3, "Si": 4, "Li": 1, "Mg": 2, "Na": 1, "K": 1,
}

COLORES_CPK: dict[str, str] = {
    "C": "#111827", "H": "#94a3b8", "O": "#ef4444", "N": "#3b82f6",
    "Cl": "#22c55e", "Br": "#b45309", "S": "#eab308", "P": "#f97316",
    "F": "#4ade80", "I": "#a855f7", "B": "#f472b6", "Si": "#d97706",
    "Li": "#a78bfa", "Mg": "#14b8a6",
}


@dataclass
class AtomItem:
    id: int
    symbol: str
    x: float
    y: float
    charge: int = 0
    radical: int = 0
    explicit_h: int = 0


@dataclass
class BondItem:
    id: int
    a1: int
    a2: int
    order: int = 1      # 1, 2, 3, 4 (aromático)
    stereo: str = ""    # "", "wedge", "dash", "wavy"


# Definición geométrica de grupos rápidos (relativos al punto de anclaje)
GRUPOS_RAPIDOS: dict[str, list[tuple[str, float, float, list[tuple[int, int, int]]]]] = {
    "-OH": [("O", 0, 0, [])],
    "-NH2": [("N", 0, 0, [])],
    "-SH": [("S", 0, 0, [])],
    "-F": [("F", 0, 0, [])],
    "-Cl": [("Cl", 0, 0, [])],
    "-Br": [("Br", 0, 0, [])],
    "-I": [("I", 0, 0, [])],
    "-COOH": [("C", 0, 0, []), ("O", 0.0, -48, [(0, 1, 2)]), ("O", 44, 24, [(0, 2, 1)])],
    "-CHO": [("C", 0, 0, []), ("O", 0, -48, [(0, 1, 2)])],
    "-CN": [("C", 0, 0, []), ("N", 50, 0, [(0, 1, 3)])],
    "-NO2": [("N", 0, 0, []), ("O", 0, -48, [(0, 1, 2)]), ("O", 44, 24, [(0, 2, 1)])],
    "-OCH3": [("O", 0, 0, []), ("C", 46, -24, [(0, 1, 1)])],
    "-SO3H": [("S", 0, 0, []), ("O", 0, -48, [(0, 1, 2)]), ("O", 0, 48, [(0, 2, 2)]), ("O", 48, 0, [(0, 3, 1)])],
    "Me": [("C", 0, 0, [])],
    "Et": [("C", 0, 0, []), ("C", 46, -26, [(0, 1, 1)])],
    "t-Bu": [("C", 0, 0, []), ("C", 0, -48, [(0, 1, 1)]), ("C", 44, 24, [(0, 2, 1)]), ("C", -44, 24, [(0, 3, 1)])],
    "Ac": [("C", 0, 0, []), ("O", 0, -48, [(0, 1, 2)]), ("C", 46, 22, [(0, 2, 1)])],
}


class ChemCanvas(QWidget):
    """Lienzo interactivo 2D para dibujar y editar moléculas orgánicas en tiempo real."""

    molChanged = Signal()
    statusMessage = Signal(str)

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.setMinimumSize(460, 320)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.StrongFocus)

        self.atoms: list[AtomItem] = []
        self.bonds: list[BondItem] = []
        self._next_atom_id = 1
        self._next_bond_id = 1
        self._undo_stack: list[tuple[list[AtomItem], list[BondItem]]] = []
        self._redo_stack: list[tuple[list[AtomItem], list[BondItem]]] = []

        # Estado de herramientas
        self.tool: str = "draw"          # select, draw, erase, move_mol, ring, group, charge+, charge-, radical
        self.active_element: str = "C"
        self.active_bond_order: int = 1
        self.active_bond_stereo: str = ""
        self.active_ring: str = "benzene"
        self.active_group: str = "-OH"

        # Vista y tema
        self.zoom: float = 1.0
        self.pan_x: float = 0.0
        self.pan_y: float = 0.0
        self.show_grid: bool = True
        self.show_all_h: bool = False
        self.tema: dict[str, Any] = {
            "canvas": "#122120", "grid": "#213c39", "bond": "#e6f2ef",
            "accent": "#10b981", "dark": True, "text": "#ecfdf5", "muted": "#94b5b0",
        }
        self.bg_pixmap: Optional[QPixmap] = None
        self.bg_opacity: float = 0.25

        # Interacción de ratón
        self._hover_atom: Optional[int] = None
        self._hover_bond: Optional[int] = None
        self._drag_atom: Optional[int] = None
        self._drag_mode: str = ""        # "move_atom", "bond_preview", "move_mol", "pan"
        self._last_mouse: QPointF = QPointF()
        self._cursor_world: QPointF = QPointF()
        self._selected_atom: Optional[int] = None
        self._drag_snapshot_saved = False

        # Fórmula flotante
        self._badge_text: str = "C₁₀H₁₄O · 150.22 g/mol"

    # ---------------- Gestión de estado e historial ----------------
    def _push_undo(self) -> None:
        self._undo_stack.append((copy.deepcopy(self.atoms), copy.deepcopy(self.bonds)))
        if len(self._undo_stack) > 60:
            self._undo_stack.pop(0)
        self._redo_stack.clear()

    def undo(self) -> None:
        if not self._undo_stack:
            return
        self._redo_stack.append((copy.deepcopy(self.atoms), copy.deepcopy(self.bonds)))
        self.atoms, self.bonds = self._undo_stack.pop()
        self.update()
        self.molChanged.emit()

    def redo(self) -> None:
        if not self._redo_stack:
            return
        self._undo_stack.append((copy.deepcopy(self.atoms), copy.deepcopy(self.bonds)))
        self.atoms, self.bonds = self._redo_stack.pop()
        self.update()
        self.molChanged.emit()

    def clear_canvas(self) -> None:
        if self.atoms or self.bonds:
            self._push_undo()
        self.atoms = []
        self.bonds = []
        self._selected_atom = None
        self.update()
        self.molChanged.emit()

    def set_badge(self, text: str) -> None:
        self._badge_text = text
        self.update()

    def set_theme(self, tema: dict[str, Any]) -> None:
        self.tema = tema
        self.update()

    def set_background_image(self, path: Optional[str], opacity: float = 0.25) -> None:
        if path:
            pix = QPixmap(path)
            self.bg_pixmap = pix if not pix.isNull() else None
        else:
            self.bg_pixmap = None
        self.bg_opacity = max(0.0, min(1.0, opacity))
        self.update()

    # ---------------- Conversión coordenadas ----------------
    def _to_world(self, pos: QPointF) -> QPointF:
        cx, cy = self.width() / 2.0, self.height() / 2.0
        return QPointF((pos.x() - cx - self.pan_x) / self.zoom, (pos.y() - cy - self.pan_y) / self.zoom)

    def _to_screen(self, x: float, y: float) -> QPointF:
        cx, cy = self.width() / 2.0, self.height() / 2.0
        return QPointF(cx + self.pan_x + x * self.zoom, cy + self.pan_y + y * self.zoom)

    def _atom_by_id(self, aid: int) -> Optional[AtomItem]:
        for a in self.atoms:
            if a.id == aid:
                return a
        return None

    def _find_atom_at(self, wx: float, wy: float, tol: float = 18.0) -> Optional[AtomItem]:
        tol_w = tol / max(self.zoom, 0.3)
        mejor = None
        mejor_d = tol_w
        for a in self.atoms:
            d = math.hypot(a.x - wx, a.y - wy)
            if d < mejor_d:
                mejor_d = d
                mejor = a
        return mejor

    def _find_bond_at(self, wx: float, wy: float, tol: float = 11.0) -> Optional[BondItem]:
        tol_w = tol / max(self.zoom, 0.3)
        mejor = None
        mejor_d = tol_w
        for b in self.bonds:
            a1, a2 = self._atom_by_id(b.a1), self._atom_by_id(b.a2)
            if not a1 or not a2:
                continue
            dx, dy = a2.x - a1.x, a2.y - a1.y
            l2 = dx * dx + dy * dy
            if l2 == 0:
                continue
            t = max(0.0, min(1.0, ((wx - a1.x) * dx + (wy - a1.y) * dy) / l2))
            px, py = a1.x + t * dx, a1.y + t * dy
            d = math.hypot(wx - px, wy - py)
            if d < mejor_d:
                mejor_d = d
                mejor = b
        return mejor

    def _bond_between(self, id1: int, id2: int) -> Optional[BondItem]:
        for b in self.bonds:
            if (b.a1 == id1 and b.a2 == id2) or (b.a1 == id2 and b.a2 == id1):
                return b
        return None

    # ---------------- Transformaciones ----------------
    def center_view(self) -> None:
        if not self.atoms:
            self.pan_x = 0.0
            self.pan_y = 0.0
            self.zoom = 1.0
            self.update()
            return
        xs = [a.x for a in self.atoms]
        ys = [a.y for a in self.atoms]
        mx, my = (min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0
        for a in self.atoms:
            a.x -= mx
            a.y -= my
        span_x = max(max(xs) - min(xs), 80.0)
        span_y = max(max(ys) - min(ys), 80.0)
        fit_z = min((self.width() * 0.68) / span_x, (self.height() * 0.66) / span_y)
        self.zoom = max(0.55, min(1.85, fit_z))
        self.pan_x = 0.0
        self.pan_y = 0.0
        self.update()

    def rotate_molecule(self, degrees: float = 30.0) -> None:
        if not self.atoms:
            return
        self._push_undo()
        rad = math.radians(degrees)
        cx = sum(a.x for a in self.atoms) / len(self.atoms)
        cy = sum(a.y for a in self.atoms) / len(self.atoms)
        c, s = math.cos(rad), math.sin(rad)
        for a in self.atoms:
            dx, dy = a.x - cx, a.y - cy
            a.x = cx + dx * c - dy * s
            a.y = cy + dx * s + dy * c
        self.update()
        self.molChanged.emit()

    def mirror_molecule(self, horizontal: bool = True) -> None:
        if not self.atoms:
            return
        self._push_undo()
        cx = sum(a.x for a in self.atoms) / len(self.atoms)
        cy = sum(a.y for a in self.atoms) / len(self.atoms)
        for a in self.atoms:
            if horizontal:
                a.x = 2 * cx - a.x
            else:
                a.y = 2 * cy - a.y
        self.update()
        self.molChanged.emit()

    def adjust_zoom(self, factor: float) -> None:
        self.zoom = max(0.35, min(3.2, self.zoom * factor))
        self.update()

    # ---------------- Creación de átomos, enlaces, anillos y grupos ----------------
    def _add_atom(self, symbol: str, x: float, y: float, charge: int = 0, explicit_h: int = 0) -> AtomItem:
        a = AtomItem(id=self._next_atom_id, symbol=symbol, x=x, y=y, charge=charge, explicit_h=explicit_h)
        self._next_atom_id += 1
        self.atoms.append(a)
        return a

    def _add_bond(self, a1: int, a2: int, order: int = 1, stereo: str = "") -> BondItem:
        existing = self._bond_between(a1, a2)
        if existing:
            existing.order = order
            existing.stereo = stereo
            return existing
        b = BondItem(id=self._next_bond_id, a1=a1, a2=a2, order=order, stereo=stereo)
        self._next_bond_id += 1
        self.bonds.append(b)
        return b

    def _stamp_ring(self, wx: float, wy: float, anchor: Optional[AtomItem] = None) -> None:
        self._push_undo()
        ring = self.active_ring
        r_len = 52.0
        if ring == "naphthalene":
            # Dos anillos fusionados de 6 miembros aromáticos
            ids = []
            for i in range(6):
                ang = math.radians(i * 60 - 90)
                ids.append(self._add_atom("C", wx + r_len * math.cos(ang), wy + r_len * math.sin(ang)).id)
            for i in range(6):
                self._add_bond(ids[i], ids[(i + 1) % 6], order=4)
            cx2 = wx + r_len * math.sqrt(3)
            right_ids = [ids[1], ids[2]]
            extra = []
            for ang_deg in (90, 30, -30, -90):
                ang = math.radians(ang_deg)
                extra.append(self._add_atom("C", cx2 + r_len * math.cos(ang), wy + r_len * math.sin(ang)).id)
            self._add_bond(ids[2], extra[0], order=4)
            self._add_bond(extra[0], extra[1], order=4)
            self._add_bond(extra[1], extra[2], order=4)
            self._add_bond(extra[2], extra[3], order=4)
            self._add_bond(extra[3], ids[1], order=4)
            if anchor is not None:
                self._add_bond(anchor.id, ids[4], order=1)
            self.update()
            self.molChanged.emit()
            return

        mapa = {
            "cyclopropane": (3, ["C"] * 3, False),
            "cyclobutane": (4, ["C"] * 4, False),
            "cyclopentane": (5, ["C"] * 5, False),
            "cyclohexane": (6, ["C"] * 6, False),
            "cycloheptane": (7, ["C"] * 7, False),
            "benzene": (6, ["C"] * 6, True),
            "pyridine": (6, ["N", "C", "C", "C", "C", "C"], True),
            "pyrrole": (5, ["N", "C", "C", "C", "C"], True),
            "furan": (5, ["O", "C", "C", "C", "C"], True),
            "thiophene": (5, ["S", "C", "C", "C", "C"], True),
        }
        n, symbols, aromatic = mapa.get(ring, (6, ["C"] * 6, True))
        radius = r_len / (2 * math.sin(math.pi / n))
        cx, cy = (wx + radius, wy) if anchor is not None else (wx, wy)
        ids = []
        for i in range(n):
            if anchor is not None and i == 0 and symbols[0] == "C":
                ids.append(anchor.id)
                continue
            ang = math.radians((360.0 / n) * i + (180.0 if anchor is not None else -90.0))
            ex_h = 1 if (ring == "pyrrole" and i == 0) else 0
            ids.append(self._add_atom(symbols[i], cx + radius * math.cos(ang), cy + radius * math.sin(ang), explicit_h=ex_h).id)
        for i in range(n):
            self._add_bond(ids[i], ids[(i + 1) % n], order=4 if aromatic else 1)
        if anchor is not None and ids[0] != anchor.id:
            self._add_bond(anchor.id, ids[0], order=1)
        self.update()
        self.molChanged.emit()

    def _stamp_group(self, wx: float, wy: float, anchor: Optional[AtomItem] = None) -> None:
        self._push_undo()
        if self.active_group == "Ph":
            self.active_ring = "benzene"
            self._stamp_ring(wx, wy, anchor=anchor)
            return
        spec = GRUPOS_RAPIDOS.get(self.active_group, [("O", 0, 0, [])])
        ox, oy = (anchor.x + 54, anchor.y - 24) if anchor else (wx, wy)
        created = []
        for sym, dx, dy, _ in spec:
            created.append(self._add_atom(sym, ox + dx, oy + dy))
        for _, _, _, rels in spec:
            for i1, i2, order in rels:
                self._add_bond(created[i1].id, created[i2].id, order=order)
        if anchor and created:
            self._add_bond(anchor.id, created[0].id, order=1)
        self.update()
        self.molChanged.emit()

    # ---------------- Conversión a/desde RDKit ----------------
    def to_rdkit_mol(self) -> Optional[Chem.Mol]:
        if not self.atoms:
            return None
        rw = Chem.RWMol()
        id_to_idx: dict[int, int] = {}
        for a in self.atoms:
            at = Chem.Atom(a.symbol)
            if a.charge:
                at.SetFormalCharge(a.charge)
            if a.radical:
                at.SetNumRadicalElectrons(a.radical)
            if a.explicit_h:
                at.SetNumExplicitHs(a.explicit_h)
            idx = rw.AddAtom(at)
            id_to_idx[a.id] = idx
        btype_map = {
            1: Chem.BondType.SINGLE,
            2: Chem.BondType.DOUBLE,
            3: Chem.BondType.TRIPLE,
            4: Chem.BondType.AROMATIC,
        }
        for b in self.bonds:
            if b.a1 in id_to_idx and b.a2 in id_to_idx and b.a1 != b.a2:
                i1, i2 = id_to_idx[b.a1], id_to_idx[b.a2]
                if rw.GetBondBetweenAtoms(i1, i2) is None:
                    rw.AddBond(i1, i2, btype_map.get(b.order, Chem.BondType.SINGLE))
        mol = rw.GetMol()
        conf = Chem.Conformer(mol.GetNumAtoms())
        for a in self.atoms:
            conf.SetAtomPosition(id_to_idx[a.id], (a.x / 52.0, -a.y / 52.0, 0.0))
        mol.AddConformer(conf, assignId=True)
        return mol

    def load_from_rdkit_mol(self, mol: Chem.Mol, push_undo: bool = True) -> None:
        if mol is None:
            return
        if push_undo and self.atoms:
            self._push_undo()
        copia = Chem.Mol(mol)
        if copia.GetNumConformers() == 0:
            AllChem.Compute2DCoords(copia)
        conf = copia.GetConformer()
        self.atoms = []
        self.bonds = []
        self._next_atom_id = 1
        self._next_bond_id = 1
        escala = 54.0
        idx_map: dict[int, int] = {}
        for a in copia.GetAtoms():
            pos = conf.GetAtomPosition(a.GetIdx())
            ai = self._add_atom(a.GetSymbol(), pos.x * escala, -pos.y * escala, a.GetFormalCharge())
            ai.radical = a.GetNumRadicalElectrons()
            idx_map[a.GetIdx()] = ai.id
        for b in copia.GetBonds():
            bt = b.GetBondType()
            order = 4 if bt == Chem.BondType.AROMATIC or b.GetIsAromatic() else (
                3 if bt == Chem.BondType.TRIPLE else (2 if bt == Chem.BondType.DOUBLE else 1)
            )
            self._add_bond(idx_map[b.GetBeginAtomIdx()], idx_map[b.GetEndAtomIdx()], order=order)
        self.center_view()
        self.molChanged.emit()

    def load_from_smiles(self, smiles: str) -> bool:
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            self.statusMessage.emit("No se pudo interpretar el SMILES.")
            return False
        AllChem.Compute2DCoords(mol)
        self.load_from_rdkit_mol(mol)
        return True

    def clean_2d_rdkit(self) -> None:
        mol = self.to_rdkit_mol()
        if mol is None:
            return
        try:
            Chem.SanitizeMol(mol)
            AllChem.Compute2DCoords(mol)
            self.load_from_rdkit_mol(mol)
            self.statusMessage.emit("Estructura ordenada en 2D con RDKit.")
        except Exception as exc:
            self.statusMessage.emit(f"No se pudo reordenar: {exc}")

    # ---------------- Exportación ----------------
    def export_png(self, ruta: str) -> bool:
        pix = QPixmap(self.size() * 2)
        pix.setDevicePixelRatio(2.0)
        self.render(pix)
        return pix.save(ruta, "PNG")

    def export_svg(self, ruta: str) -> bool:
        if not TIENE_SVG:
            return False
        gen = QSvgGenerator()
        gen.setFileName(ruta)
        gen.setSize(self.size())
        gen.setViewBox(QRectF(0, 0, self.width(), self.height()))
        gen.setTitle("LQO - Estructura Química")
        painter = QPainter(gen)
        self._paint_scene(painter, draw_ui_overlay=False)
        painter.end()
        return True

    # ---------------- Serialización .lqo ----------------
    def to_dict(self) -> dict[str, Any]:
        return {
            "atoms": [a.__dict__ for a in self.atoms],
            "bonds": [b.__dict__ for b in self.bonds],
        }

    def load_dict(self, data: dict[str, Any]) -> None:
        self._push_undo()
        self.atoms = [AtomItem(**a) for a in data.get("atoms", [])]
        self.bonds = [BondItem(**b) for b in data.get("bonds", [])]
        self._next_atom_id = max([a.id for a in self.atoms], default=0) + 1
        self._next_bond_id = max([b.id for b in self.bonds], default=0) + 1
        self.center_view()
        self.molChanged.emit()

    # ---------------- Hidrógenos implícitos ----------------
    def _implicit_h_count(self, atom: AtomItem) -> int:
        if atom.symbol == "H":
            return 0
        val = VALENCIAS_NEUTRAS.get(atom.symbol, 0)
        if val == 0:
            return 0
        bond_sum = 0.0
        for b in self.bonds:
            if b.a1 == atom.id or b.a2 == atom.id:
                bond_sum += 1.5 if b.order == 4 else float(b.order)
        # En anillos aromáticos de 6 carbonos el aporte es 3 -> 1 H implícito
        if atom.symbol == "C" and any((b.a1 == atom.id or b.a2 == atom.id) and b.order == 4 for b in self.bonds):
            used = round(bond_sum)
        else:
            used = int(round(bond_sum))
        target = val + (atom.charge if atom.symbol in ("N", "P") else -abs(atom.charge) if atom.charge else 0)
        if atom.symbol == "C":
            target = 4 - abs(atom.charge)
        if atom.symbol == "O":
            target = 2 + atom.charge
        return max(0, target - used - atom.radical)

    # ---------------- Eventos de ratón y teclado ----------------
    def wheelEvent(self, event) -> None:
        factor = 1.12 if event.angleDelta().y() > 0 else 1 / 1.12
        self.adjust_zoom(factor)

    def keyPressEvent(self, event) -> None:
        if event.key() == Qt.Key_Delete and self._selected_atom is not None:
            self._delete_atom(self._selected_atom)
            self._selected_atom = None

    def _delete_atom(self, aid: int) -> None:
        self._push_undo()
        self.atoms = [a for a in self.atoms if a.id != aid]
        self.bonds = [b for b in self.bonds if b.a1 != aid and b.a2 != aid]
        self.update()
        self.molChanged.emit()

    def _delete_bond(self, bid: int) -> None:
        self._push_undo()
        self.bonds = [b for b in self.bonds if b.id != bid]
        self.update()
        self.molChanged.emit()

    def mousePressEvent(self, event) -> None:
        self.setFocus()
        w = self._to_world(event.position())
        self._last_mouse = event.position()
        self._cursor_world = w
        self._drag_snapshot_saved = False

        if event.button() == Qt.MiddleButton or event.button() == Qt.RightButton:
            self._drag_mode = "pan"
            return

        atom = self._find_atom_at(w.x(), w.y())
        bond = self._find_bond_at(w.x(), w.y()) if atom is None else None

        if self.tool == "erase":
            if atom:
                self._delete_atom(atom.id)
            elif bond:
                self._delete_bond(bond.id)
            return

        if self.tool == "move_mol":
            self._drag_mode = "move_mol"
            return

        if self.tool in ("charge+", "charge-", "radical"):
            if atom:
                self._push_undo()
                if self.tool == "charge+":
                    atom.charge += 1
                elif self.tool == "charge-":
                    atom.charge -= 1
                else:
                    atom.radical = 0 if atom.radical else 1
                self.update()
                self.molChanged.emit()
            return

        if self.tool == "ring":
            self._stamp_ring(atom.x if atom else w.x(), atom.y if atom else w.y(), anchor=atom)
            return

        if self.tool == "group":
            self._stamp_group(atom.x if atom else w.x(), atom.y if atom else w.y(), anchor=atom)
            return

        if self.tool == "select":
            if atom:
                self._selected_atom = atom.id
                self._drag_atom = atom.id
                self._drag_mode = "move_atom"
            else:
                self._selected_atom = None
                self._drag_mode = "pan"
            self.update()
            return

        # Herramienta de dibujo
        if atom:
            self._selected_atom = atom.id
            self._drag_atom = atom.id
            self._drag_mode = "bond_preview"
        elif bond:
            self._push_undo()
            if self.active_bond_stereo:
                bond.stereo = "" if bond.stereo == self.active_bond_stereo else self.active_bond_stereo
            elif bond.order != self.active_bond_order:
                bond.order = self.active_bond_order
                bond.stereo = ""
            else:
                bond.order = 1 if bond.order >= 3 else bond.order + 1
            self.update()
            self.molChanged.emit()
        else:
            self._push_undo()
            nuevo = self._add_atom(self.active_element, w.x(), w.y())
            self._selected_atom = nuevo.id
            self._drag_atom = nuevo.id
            self._drag_mode = "bond_preview"
            self.update()
            self.molChanged.emit()

    def mouseMoveEvent(self, event) -> None:
        w = self._to_world(event.position())
        self._cursor_world = w
        dx = event.position().x() - self._last_mouse.x()
        dy = event.position().y() - self._last_mouse.y()
        self._last_mouse = event.position()

        if self._drag_mode == "pan":
            self.pan_x += dx
            self.pan_y += dy
            self.update()
            return

        if self._drag_mode == "move_mol" and self.atoms:
            if not self._drag_snapshot_saved:
                self._push_undo()
                self._drag_snapshot_saved = True
            for a in self.atoms:
                a.x += dx / self.zoom
                a.y += dy / self.zoom
            self.update()
            return

        if self._drag_mode == "move_atom" and self._drag_atom is not None:
            a = self._atom_by_id(self._drag_atom)
            if a:
                if not self._drag_snapshot_saved:
                    self._push_undo()
                    self._drag_snapshot_saved = True
                a.x = w.x()
                a.y = w.y()
                self.update()
            return

        atom = self._find_atom_at(w.x(), w.y())
        bond = self._find_bond_at(w.x(), w.y()) if atom is None else None
        self._hover_atom = atom.id if atom else None
        self._hover_bond = bond.id if bond else None
        self.update()

    def mouseReleaseEvent(self, event) -> None:
        if self._drag_mode == "bond_preview" and self._drag_atom is not None:
            start = self._atom_by_id(self._drag_atom)
            w = self._to_world(event.position())
            if start:
                dist = math.hypot(w.x() - start.x, w.y() - start.y)
                if dist > 18:
                    target = self._find_atom_at(w.x(), w.y())
                    if target and target.id != start.id:
                        self._push_undo()
                        self._add_bond(start.id, target.id, self.active_bond_order, self.active_bond_stereo)
                    elif target is None:
                        self._push_undo()
                        ang = math.atan2(w.y() - start.y, w.x() - start.x)
                        nx = start.x + 54 * math.cos(ang)
                        ny = start.y + 54 * math.sin(ang)
                        nuevo = self._add_atom(self.active_element, nx, ny)
                        self._add_bond(start.id, nuevo.id, self.active_bond_order, self.active_bond_stereo)
                        self._selected_atom = nuevo.id
                    self.molChanged.emit()
                elif event.button() == Qt.LeftButton and self.active_element != start.symbol:
                    self._push_undo()
                    start.symbol = self.active_element
                    self.molChanged.emit()
        self._drag_mode = ""
        self._drag_atom = None
        self.update()

    # ---------------- Renderizado ----------------
    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.TextAntialiasing)
        self._paint_scene(painter, draw_ui_overlay=True)
        painter.end()

    def _paint_scene(self, painter: QPainter, draw_ui_overlay: bool = True) -> None:
        rect = self.rect()
        bg_color = QColor(self.tema.get("canvas", "#122120"))
        painter.fillRect(rect, bg_color)

        if self.bg_pixmap and not self.bg_pixmap.isNull():
            painter.save()
            painter.setOpacity(self.bg_opacity)
            scaled = self.bg_pixmap.scaled(rect.size(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
            painter.drawPixmap((rect.width() - scaled.width()) // 2, (rect.height() - scaled.height()) // 2, scaled)
            painter.restore()

        # Cuadrícula suave
        if self.show_grid:
            step = max(18, int(32 * self.zoom))
            grid_pen = QPen(QColor(self.tema.get("grid", "#213c39")), 1)
            painter.setPen(grid_pen)
            ox = int((rect.width() / 2 + self.pan_x) % step)
            oy = int((rect.height() / 2 + self.pan_y) % step)
            for x in range(ox, rect.width(), step):
                painter.drawLine(x, 0, x, rect.height())
            for y in range(oy, rect.height(), step):
                painter.drawLine(0, y, rect.width(), y)

        bond_color = QColor(self.tema.get("bond", "#e6f2ef"))
        accent = QColor(self.tema.get("accent", "#10b981"))

        # Dibujar enlaces
        for b in self.bonds:
            a1, a2 = self._atom_by_id(b.a1), self._atom_by_id(b.a2)
            if not a1 or not a2:
                continue
            p1 = self._to_screen(a1.x, a1.y)
            p2 = self._to_screen(a2.x, a2.y)
            dx, dy = p2.x() - p1.x(), p2.y() - p1.y()
            dist = math.hypot(dx, dy)
            if dist < 1:
                continue
            ux, uy = dx / dist, dy / dist
            nx, ny = -uy, ux
            col = accent if (b.id == self._hover_bond and draw_ui_overlay) else bond_color
            width = max(1.8, 2.2 * self.zoom)

            if b.stereo == "wedge":
                poly = QPolygonF([
                    p1,
                    QPointF(p2.x() + nx * 6.0 * self.zoom, p2.y() + ny * 6.0 * self.zoom),
                    QPointF(p2.x() - nx * 6.0 * self.zoom, p2.y() - ny * 6.0 * self.zoom),
                ])
                painter.setBrush(QBrush(col))
                painter.setPen(Qt.NoPen)
                painter.drawPolygon(poly)
            elif b.stereo == "dash":
                painter.setPen(QPen(col, max(1.4, 1.8 * self.zoom)))
                pasos = 6
                for i in range(1, pasos + 1):
                    t = i / pasos
                    half = 5.5 * self.zoom * t
                    cx, cy = p1.x() + dx * t, p1.y() + dy * t
                    painter.drawLine(QPointF(cx + nx * half, cy + ny * half), QPointF(cx - nx * half, cy - ny * half))
            elif b.stereo == "wavy":
                path = QPainterPath(p1)
                pasos = 10
                for i in range(1, pasos + 1):
                    t = i / pasos
                    amp = (4.5 * self.zoom) * (1 if i % 2 else -1) * (0 if i == pasos else 1)
                    path.lineTo(p1.x() + dx * t + nx * amp, p1.y() + dy * t + ny * amp)
                painter.setBrush(Qt.NoBrush)
                painter.setPen(QPen(col, width))
                painter.drawPath(path)
            elif b.order == 2:
                off = 3.4 * self.zoom
                painter.setPen(QPen(col, width))
                painter.drawLine(QPointF(p1.x() + nx * off, p1.y() + ny * off), QPointF(p2.x() + nx * off, p2.y() + ny * off))
                painter.drawLine(QPointF(p1.x() - nx * off, p1.y() - ny * off), QPointF(p2.x() - nx * off, p2.y() - ny * off))
            elif b.order == 3:
                off = 4.6 * self.zoom
                painter.setPen(QPen(col, width * 0.9))
                painter.drawLine(p1, p2)
                painter.drawLine(QPointF(p1.x() + nx * off, p1.y() + ny * off), QPointF(p2.x() + nx * off, p2.y() + ny * off))
                painter.drawLine(QPointF(p1.x() - nx * off, p1.y() - ny * off), QPointF(p2.x() - nx * off, p2.y() - ny * off))
            elif b.order == 4:
                painter.setPen(QPen(col, width))
                painter.drawLine(p1, p2)
                # Orientar la línea punteada hacia el interior del anillo aromático
                nbr_pts = []
                for ob in self.bonds:
                    if ob.id != b.id and ob.order == 4:
                        if ob.a1 == a1.id or ob.a1 == a2.id:
                            oa = self._atom_by_id(ob.a2)
                            if oa:
                                nbr_pts.append(self._to_screen(oa.x, oa.y))
                        elif ob.a2 == a1.id or ob.a2 == a2.id:
                            oa = self._atom_by_id(ob.a1)
                            if oa:
                                nbr_pts.append(self._to_screen(oa.x, oa.y))
                side = 1.0
                if nbr_pts:
                    mid_x = (p1.x() + p2.x()) / 2.0
                    mid_y = (p1.y() + p2.y()) / 2.0
                    cx_n = sum(pt.x() for pt in nbr_pts) / len(nbr_pts)
                    cy_n = sum(pt.y() for pt in nbr_pts) / len(nbr_pts)
                    if (cx_n - mid_x) * nx + (cy_n - mid_y) * ny < 0:
                        side = -1.0
                dash_pen = QPen(col, width * 0.85, Qt.DashLine)
                painter.setPen(dash_pen)
                off = 4.6 * self.zoom * side
                s1 = QPointF(p1.x() + dx * 0.16 + nx * off, p1.y() + dy * 0.16 + ny * off)
                s2 = QPointF(p1.x() + dx * 0.84 + nx * off, p1.y() + dy * 0.84 + ny * off)
                painter.drawLine(s1, s2)
            else:
                painter.setPen(QPen(col, width, Qt.SolidLine, Qt.RoundCap))
                painter.drawLine(p1, p2)

        # Vista previa de enlace al arrastrar
        if draw_ui_overlay and self._drag_mode == "bond_preview" and self._drag_atom is not None:
            start = self._atom_by_id(self._drag_atom)
            if start:
                p1 = self._to_screen(start.x, start.y)
                p2 = self._to_screen(self._cursor_world.x(), self._cursor_world.y())
                painter.setPen(QPen(accent, 2.0, Qt.DashLine))
                painter.drawLine(p1, p2)

        # Dibujar átomos y etiquetas
        font = QFont("Segoe UI", max(9, int(13 * self.zoom)), QFont.Bold)
        small_font = QFont("Segoe UI", max(7, int(9.5 * self.zoom)), QFont.Bold)
        painter.setFont(font)
        fm = QFontMetricsF(font)
        oscuro = bool(self.tema.get("dark", True))

        for a in self.atoms:
            p = self._to_screen(a.x, a.y)
            grado = sum(1 for b in self.bonds if b.a1 == a.id or b.a2 == a.id)
            es_carbono_vertice = (a.symbol == "C" and grado > 0 and a.charge == 0 and a.radical == 0 and not self.show_all_h)

            if draw_ui_overlay and (a.id == self._hover_atom or a.id == self._selected_atom):
                painter.setBrush(QColor(accent.red(), accent.green(), accent.blue(), 65))
                painter.setPen(QPen(accent, 1.5))
                r = 14.0 * self.zoom
                painter.drawEllipse(p, r, r)

            if es_carbono_vertice:
                continue

            h_cnt = self._implicit_h_count(a) if a.symbol != "H" else 0
            texto = a.symbol
            if h_cnt == 1:
                texto += "H"
            elif h_cnt > 1:
                texto += "H" + str(h_cnt).translate(str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉"))

            tw = fm.horizontalAdvance(texto) + 8
            th = fm.height() + 2
            halo = QRectF(p.x() - tw / 2, p.y() - th / 2, tw, th)
            painter.setBrush(bg_color)
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(halo, 5, 5)

            if a.symbol == "C":
                atom_col = QColor("#e6f2ef" if oscuro else "#111827")
            else:
                atom_col = QColor(COLORES_CPK.get(a.symbol, "#f8fafc" if oscuro else "#0f172a"))
            painter.setFont(font)
            painter.setPen(atom_col)
            painter.drawText(halo, Qt.AlignCenter, texto)

            if a.charge != 0:
                signo = "+" if a.charge > 0 else "−"
                carga_txt = f"{abs(a.charge) if abs(a.charge) > 1 else ''}{signo}"
                painter.setFont(small_font)
                painter.setPen(QColor("#facc15" if a.charge > 0 else "#38bdf8"))
                painter.drawText(QPointF(p.x() + tw / 2 - 2, p.y() - th / 3), carga_txt)

            if a.radical:
                painter.setBrush(QColor("#fb923c"))
                painter.setPen(Qt.NoPen)
                painter.drawEllipse(QPointF(p.x() + tw / 2 + 1, p.y() + 2), 3.0 * self.zoom, 3.0 * self.zoom)

        # Insignia flotante inferior derecha con fórmula y masa molar
        if draw_ui_overlay and self._badge_text:
            badge_font = QFont("Consolas", 10, QFont.Bold)
            painter.setFont(badge_font)
            bfm = QFontMetricsF(badge_font)
            bw = bfm.horizontalAdvance(self._badge_text) + 22
            bh = 28
            brect = QRectF(rect.width() - bw - 14, rect.height() - bh - 12, bw, bh)
            painter.setBrush(QColor(10, 18, 17, 210) if oscuro else QColor(255, 255, 255, 230))
            painter.setPen(QPen(accent, 1.2))
            painter.drawRoundedRect(brect, 10, 10)
            painter.setPen(QColor(self.tema.get("text", "#ecfdf5")))
            painter.drawText(brect, Qt.AlignCenter, self._badge_text)

        # Texto guía si el lienzo está vacío
        if draw_ui_overlay and not self.atoms:
            hint_font = QFont("Segoe UI", 12, QFont.Medium)
            painter.setFont(hint_font)
            painter.setPen(QColor(self.tema.get("muted", "#94b5b0")))
            painter.drawText(rect, Qt.AlignCenter, "Haz clic o arrastra aquí para dibujar · O elige un anillo o ejemplo a la izquierda")

# ==================== 4B. WIDGETS 3D, NEWMAN Y MECANISMOS ====================

"""Widgets animados 2D/3D para LQO en PySide6 (Mecanismos, Vista 3D y Newman/Silla)."""
import math
from typing import Any, Optional
from PySide6.QtCore import QPointF, QRectF, Qt, QTimer, Signal
from PySide6.QtGui import (
    QBrush, QColor, QFont, QFontMetricsF, QPainter, QPainterPath,
    QPen, QPixmap, QPolygonF, QRadialGradient,
)
from PySide6.QtWidgets import QWidget
from rdkit import Chem
from rdkit.Chem import AllChem, Descriptors, rdMolDescriptors


RADIOS_VDW: dict[str, float] = {
    "H": 0.24, "C": 0.42, "N": 0.40, "O": 0.38, "F": 0.35,
    "Cl": 0.48, "Br": 0.54, "I": 0.60, "S": 0.50, "P": 0.49,
    "B": 0.40, "Si": 0.52,
}

COLORES_3D: dict[str, str] = {
    "H": "#e2e8f0", "C": "#475569", "N": "#3b82f6", "O": "#ef4444",
    "F": "#4ade80", "Cl": "#22c55e", "Br": "#b45309", "I": "#9333ea",
    "S": "#eab308", "P": "#f97316", "B": "#f472b6", "Si": "#d97706",
    "Li": "#a78bfa", "Mg": "#14b8a6",
}


class MechanismWidget(QWidget):
    """Lienzo animado que dibuja cada paso de un mecanismo con electrones y flechas curvas."""

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.setMinimumHeight(235)
        self.step_data: dict[str, Any] = {}
        self.tema: dict[str, Any] = {"canvas": "#0d1a19", "bond": "#e6f2ef", "text": "#ecfdf5", "muted": "#94b5b0", "accent": "#10b981", "dark": True}
        self._phase: float = 0.0
        self._timer = QTimer(self)
        self._timer.setInterval(45)
        self._timer.timeout.connect(self._tick)
        self._timer.start()

    def set_theme(self, tema: dict[str, Any]) -> None:
        self.tema = tema
        self.update()

    def set_step(self, step: dict[str, Any]) -> None:
        self.step_data = step or {}
        self._phase = 0.0
        self.update()

    def _tick(self) -> None:
        if self.isVisible():
            self._phase = (self._phase + 0.025) % 1.0
            self.update()

    def _pt(self, x: float, y: float, r: QRectF) -> QPointF:
        return QPointF(r.left() + r.width() * (x / 100.0), r.top() + r.height() * (y / 100.0))

    def _bezier_pt(self, p0: QPointF, p1: QPointF, p2: QPointF, t: float) -> QPointF:
        u = 1.0 - t
        return QPointF(
            u * u * p0.x() + 2 * u * t * p1.x() + t * t * p2.x(),
            u * u * p0.y() + 2 * u * t * p1.y() + t * t * p2.y(),
        )

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.TextAntialiasing)

        rect = self.rect()
        bg = QColor(self.tema.get("canvas", "#0d1a19"))
        border = QColor(self.tema.get("border", "#284945"))
        p.fillRect(rect, bg)
        p.setPen(QPen(border, 1))
        p.drawRoundedRect(rect.adjusted(1, 1, -1, -1), 10, 10)

        area = QRectF(18, 18, max(80, rect.width() - 36), max(80, rect.height() - 36))
        if not self.step_data:
            p.setPen(QColor(self.tema.get("muted", "#94b5b0")))
            p.drawText(rect, Qt.AlignCenter, "Selecciona un mecanismo para ver la animación.")
            p.end()
            return

        nodes = {n["id"]: n for n in self.step_data.get("nodos", [])}
        bond_col = QColor(self.tema.get("bond", "#e6f2ef"))
        dark = bool(self.tema.get("dark", True))

        # 1. Enlaces (simples, dobles, triples o parciales punteados)
        for en in self.step_data.get("enlaces", []):
            n1 = nodes.get(en.get("a"))
            n2 = nodes.get(en.get("b"))
            if not n1 or not n2:
                continue
            p1 = self._pt(n1["x"], n1["y"], area)
            p2 = self._pt(n2["x"], n2["y"], area)
            dx, dy = p2.x() - p1.x(), p2.y() - p1.y()
            d = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / d, dx / d
            order = int(en.get("order", 1))
            if order == 0:
                p.setPen(QPen(QColor("#facc15"), 2.2, Qt.DashLine))
                p.drawLine(p1, p2)
            elif order == 2:
                p.setPen(QPen(bond_col, 2.3))
                off = 3.2
                p.drawLine(QPointF(p1.x() + nx * off, p1.y() + ny * off), QPointF(p2.x() + nx * off, p2.y() + ny * off))
                p.drawLine(QPointF(p1.x() - nx * off, p1.y() - ny * off), QPointF(p2.x() - nx * off, p2.y() - ny * off))
            elif order == 3:
                p.setPen(QPen(bond_col, 2.0))
                off = 4.2
                p.drawLine(p1, p2)
                p.drawLine(QPointF(p1.x() + nx * off, p1.y() + ny * off), QPointF(p2.x() + nx * off, p2.y() + ny * off))
                p.drawLine(QPointF(p1.x() - nx * off, p1.y() - ny * off), QPointF(p2.x() - nx * off, p2.y() - ny * off))
            else:
                p.setPen(QPen(bond_col, 2.5, Qt.SolidLine, Qt.RoundCap))
                p.drawLine(p1, p2)

        # 2. Flechas curvas de electrones animadas (2 e⁻ punta completa, 1 e⁻ media punta / anzuelo)
        for fl in self.step_data.get("flechas", []):
            p0 = self._pt(fl["from"][0], fl["from"][1], area)
            pc = self._pt(fl["ctrl"][0], fl["ctrl"][1], area)
            p2 = self._pt(fl["to"][0], fl["to"][1], area)
            col = QColor(fl.get("color", "#38bdf8"))
            is_one_e = int(fl.get("e", 2)) == 1

            # Trazo guía suave
            guide = QPainterPath(p0)
            guide.quadTo(pc, p2)
            p.setBrush(Qt.NoBrush)
            p.setPen(QPen(QColor(col.red(), col.green(), col.blue(), 80), 2.0, Qt.DashLine))
            p.drawPath(guide)

            # Trazo animado hasta t_end
            t_end = min(1.0, 0.28 + 0.72 * self._phase)
            anim_path = QPainterPath(p0)
            steps = 22
            prev = p0
            for i in range(1, steps + 1):
                tt = t_end * (i / steps)
                cur = self._bezier_pt(p0, pc, p2, tt)
                anim_path.lineTo(cur)
                if i == steps - 1:
                    prev = cur
            p.setPen(QPen(col, 2.6, Qt.SolidLine, Qt.RoundCap))
            p.drawPath(anim_path)

            # Cabeza de flecha en la punta actual
            tip = self._bezier_pt(p0, pc, p2, t_end)
            ang = math.atan2(tip.y() - prev.y(), tip.x() - prev.x())
            head_len = 9.5
            p.setBrush(col)
            p.setPen(QPen(col, 2.0))
            if is_one_e:
                # Media punta (anzuelo / 1 electrón)
                wing = QPointF(tip.x() - head_len * math.cos(ang - 0.55), tip.y() - head_len * math.sin(ang - 0.55))
                p.drawLine(tip, wing)
            else:
                # Punta completa (2 electrones)
                w1 = QPointF(tip.x() - head_len * math.cos(ang - 0.45), tip.y() - head_len * math.sin(ang - 0.45))
                w2 = QPointF(tip.x() - head_len * math.cos(ang + 0.45), tip.y() - head_len * math.sin(ang + 0.45))
                p.drawPolygon(QPolygonF([tip, w1, w2]))

            # Electrón(es) brillante(s) viajando por la flecha
            glow_pt = self._bezier_pt(p0, pc, p2, self._phase)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(col.red(), col.green(), col.blue(), 110))
            p.drawEllipse(glow_pt, 6.5, 6.5)
            p.setBrush(QColor("#ffffff"))
            p.drawEllipse(glow_pt, 2.8, 2.8)

        # 3. Nodos (átomos, grupos, cargas, pares libres y radicales)
        font = QFont("Segoe UI", 11, QFont.Bold)
        sfont = QFont("Segoe UI", 8, QFont.Bold)
        p.setFont(font)
        fm = QFontMetricsF(font)
        for n in self.step_data.get("nodos", []):
            pt = self._pt(n["x"], n["y"], area)
            label = str(n.get("label", ""))
            tw = fm.horizontalAdvance(label) + 12
            th = fm.height() + 4
            box = QRectF(pt.x() - tw / 2, pt.y() - th / 2, tw, th)
            p.setBrush(bg)
            p.setPen(Qt.NoPen)
            p.drawRoundedRect(box, 6, 6)

            col_hex = n.get("color")
            if col_hex:
                acol = QColor(col_hex)
            else:
                acol = QColor("#e6f2ef" if dark else "#0f172a")
            p.setFont(font)
            p.setPen(acol)
            p.drawText(box, Qt.AlignCenter, label)

            # Carga formal / parcial
            chg = n.get("charge")
            if chg:
                p.setFont(sfont)
                p.setPen(QColor("#facc15" if "+" in chg else "#38bdf8"))
                p.drawText(QPointF(box.right() - 2, box.top() + 5), chg)

            # Pares libres (••)
            lp = str(n.get("lp", ""))
            if lp:
                p.setBrush(QColor("#38bdf8"))
                p.setPen(Qt.NoPen)
                for side in lp.split(","):
                    side = side.strip()
                    if side == "top":
                        p.drawEllipse(QPointF(pt.x() - 3.5, box.top() - 4), 2.1, 2.1)
                        p.drawEllipse(QPointF(pt.x() + 3.5, box.top() - 4), 2.1, 2.1)
                    elif side == "bottom":
                        p.drawEllipse(QPointF(pt.x() - 3.5, box.bottom() + 4), 2.1, 2.1)
                        p.drawEllipse(QPointF(pt.x() + 3.5, box.bottom() + 4), 2.1, 2.1)
                    elif side == "left":
                        p.drawEllipse(QPointF(box.left() - 4, pt.y() - 3.5), 2.1, 2.1)
                        p.drawEllipse(QPointF(box.left() - 4, pt.y() + 3.5), 2.1, 2.1)
                    elif side == "right":
                        p.drawEllipse(QPointF(box.right() + 4, pt.y() - 3.5), 2.1, 2.1)
                        p.drawEllipse(QPointF(box.right() + 4, pt.y() + 3.5), 2.1, 2.1)

            # Electrón desapareado (radical •)
            if n.get("rad"):
                p.setBrush(QColor("#fb923c"))
                p.setPen(Qt.NoPen)
                p.drawEllipse(QPointF(box.right() + 4, pt.y()), 3.2, 3.2)

        # Leyenda discreta de flechas en esquina inferior izquierda
        p.setFont(QFont("Segoe UI", 8))
        p.setPen(QColor(self.tema.get("muted", "#94b5b0")))
        p.drawText(QPointF(10, rect.height() - 8), "●● par libre   ▲ 2 e⁻ (flecha llena)   ¬ 1 e⁻ (anzuelo radical)")
        p.end()


class Molecule3DWidget(QWidget):
    """Vista 3D interactiva usando conformeros reales de RDKit (ETKDGv3 + MMFF) y sombreado 3D."""

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.setMinimumHeight(250)
        self.atoms_3d: list[tuple[str, float, float, float]] = []
        self.bonds_3d: list[tuple[int, int, int]] = []
        self.yaw = 0.55
        self.pitch = 0.35
        self.zoom_3d = 1.0
        self.style_mode = "ball_stick"  # ball_stick | spheres | sticks
        self.show_h = True
        self.auto_rotate = True
        self._last_pos = QPointF()
        self._dragging = False
        self.tema: dict[str, Any] = {"canvas": "#0d1a19", "border": "#284945", "text": "#ecfdf5", "muted": "#94b5b0", "accent": "#10b981", "dark": True}

        self._timer = QTimer(self)
        self._timer.setInterval(40)
        self._timer.timeout.connect(self._spin_tick)
        self._timer.start()

    def set_theme(self, tema: dict[str, Any]) -> None:
        self.tema = tema
        self.update()

    def reset_view(self) -> None:
        self.yaw = 0.55
        self.pitch = 0.35
        self.zoom_3d = 1.0
        self.update()

    def _spin_tick(self) -> None:
        if self.auto_rotate and not self._dragging and self.isVisible() and self.atoms_3d:
            self.yaw += 0.018
            self.update()

    def set_molecule(self, mol: Optional[Chem.Mol]) -> None:
        self.atoms_3d = []
        self.bonds_3d = []
        if mol is None or mol.GetNumAtoms() == 0:
            self.update()
            return
        try:
            copia = Chem.Mol(mol)
            Chem.SanitizeMol(copia)
            mol_h = Chem.AddHs(copia)
            params = AllChem.ETKDGv3()
            params.randomSeed = 42
            ok = AllChem.EmbedMolecule(mol_h, params)
            if ok != 0:
                AllChem.EmbedMolecule(mol_h, useRandomCoords=True, randomSeed=42)
            try:
                AllChem.MMFFOptimizeMolecule(mol_h, maxIters=200)
            except Exception:
                pass
            conf = mol_h.GetConformer()
            pts = []
            for a in mol_h.GetAtoms():
                pos = conf.GetAtomPosition(a.GetIdx())
                pts.append((a.GetSymbol(), pos.x, pos.y, pos.z))
            cx = sum(p[1] for p in pts) / len(pts)
            cy = sum(p[2] for p in pts) / len(pts)
            cz = sum(p[3] for p in pts) / len(pts)
            self.atoms_3d = [(s, x - cx, y - cy, z - cz) for s, x, y, z in pts]
            for b in mol_h.GetBonds():
                bt = b.GetBondType()
                order = 3 if bt == Chem.BondType.TRIPLE else (2 if bt == Chem.BondType.DOUBLE else 1)
                self.bonds_3d.append((b.GetBeginAtomIdx(), b.GetEndAtomIdx(), order))
        except Exception:
            self.atoms_3d = []
            self.bonds_3d = []
        self.update()

    def _project(self, x: float, y: float, z: float, scale: float, cx: float, cy: float) -> tuple[float, float, float]:
        cyaw, syaw = math.cos(self.yaw), math.sin(self.yaw)
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)
        x1 = x * cyaw + z * syaw
        z1 = -x * syaw + z * cyaw
        y2 = y * cp - z1 * sp
        z2 = y * sp + z1 * cp
        persp = 7.5 / (7.5 + z2 * 0.45)
        return cx + x1 * scale * persp, cy - y2 * scale * persp, z2

    def mousePressEvent(self, event) -> None:
        self._dragging = True
        self._last_pos = event.position()

    def mouseMoveEvent(self, event) -> None:
        if self._dragging:
            dx = event.position().x() - self._last_pos.x()
            dy = event.position().y() - self._last_pos.y()
            self._last_pos = event.position()
            self.yaw += dx * 0.012
            self.pitch += dy * 0.012
            self.update()

    def mouseReleaseEvent(self, event) -> None:
        self._dragging = False

    def wheelEvent(self, event) -> None:
        factor = 1.1 if event.angleDelta().y() > 0 else 1 / 1.1
        self.zoom_3d = max(0.45, min(2.6, self.zoom_3d * factor))
        self.update()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        rect = self.rect()
        bg = QColor(self.tema.get("canvas", "#0d1a19"))
        p.fillRect(rect, bg)
        p.setPen(QPen(QColor(self.tema.get("border", "#284945")), 1))
        p.drawRoundedRect(rect.adjusted(1, 1, -1, -1), 10, 10)

        if not self.atoms_3d:
            p.setPen(QColor(self.tema.get("muted", "#94b5b0")))
            p.drawText(rect, Qt.AlignCenter, "Dibuja una estructura válida para generar su vista 3D (RDKit).")
            p.end()
            return

        max_r = max((math.hypot(x, y, z) for _, x, y, z in self.atoms_3d), default=1.0) or 1.0
        scale = (min(rect.width(), rect.height()) * 0.36 / max_r) * self.zoom_3d
        cx, cy = rect.width() / 2.0, rect.height() / 2.0

        projected = []
        for idx, (sym, x, y, z) in enumerate(self.atoms_3d):
            sx, sy, sz = self._project(x, y, z, scale, cx, cy)
            projected.append((idx, sym, sx, sy, sz))

        draw_items: list[tuple[float, str, Any]] = []
        for i1, i2, order in self.bonds_3d:
            s1, s2 = self.atoms_3d[i1][0], self.atoms_3d[i2][0]
            if not self.show_h and (s1 == "H" or s2 == "H"):
                continue
            p1, p2 = projected[i1], projected[i2]
            avg_z = (p1[4] + p2[4]) / 2.0
            if self.style_mode != "spheres":
                draw_items.append((avg_z, "bond", (p1, p2, order)))

        for idx, sym, sx, sy, sz in projected:
            if not self.show_h and sym == "H":
                continue
            draw_items.append((sz, "atom", (sym, sx, sy, sz)))

        # Orden Z: del fondo al frente
        draw_items.sort(key=lambda it: it[0], reverse=True)

        for _, kind, payload in draw_items:
            if kind == "bond":
                p1, p2, order = payload
                x1, y1 = p1[2], p1[3]
                x2, y2 = p2[2], p2[3]
                dx, dy = x2 - x1, y2 - y1
                d = math.hypot(dx, dy) or 1.0
                nx, ny = -dy / d, dx / d
                bcol = QColor("#cbd5e1" if bool(self.tema.get("dark", True)) else "#475569")
                pen_w = max(2.2, 4.5 * self.zoom_3d)
                p.setPen(QPen(bcol, pen_w, Qt.SolidLine, Qt.RoundCap))
                if order == 2:
                    off = 3.2 * self.zoom_3d
                    p.drawLine(QPointF(x1 + nx * off, y1 + ny * off), QPointF(x2 + nx * off, y2 + ny * off))
                    p.drawLine(QPointF(x1 - nx * off, y1 - ny * off), QPointF(x2 - nx * off, y2 - ny * off))
                elif order == 3:
                    off = 4.2 * self.zoom_3d
                    p.drawLine(QPointF(x1, y1), QPointF(x2, y2))
                    p.drawLine(QPointF(x1 + nx * off, y1 + ny * off), QPointF(x2 + nx * off, y2 + ny * off))
                    p.drawLine(QPointF(x1 - nx * off, y1 - ny * off), QPointF(x2 - nx * off, y2 - ny * off))
                else:
                    p.drawLine(QPointF(x1, y1), QPointF(x2, y2))
            else:
                sym, sx, sy, sz = payload
                base_r = RADIOS_VDW.get(sym, 0.42)
                if self.style_mode == "spheres":
                    rad = max(8.0, base_r * 1.45 * scale * 0.85)
                elif self.style_mode == "sticks":
                    rad = max(3.5, base_r * 0.30 * scale)
                else:
                    rad = max(5.5, base_r * 0.72 * scale)
                c_base = QColor(COLORES_3D.get(sym, "#94a3b8"))
                grad = QRadialGradient(sx - rad * 0.32, sy - rad * 0.32, rad * 1.25)
                grad.setColorAt(0.0, c_base.lighter(175))
                grad.setColorAt(0.55, c_base)
                grad.setColorAt(1.0, c_base.darker(190))
                p.setBrush(QBrush(grad))
                p.setPen(Qt.NoPen)
                p.drawEllipse(QPointF(sx, sy), rad, rad)

        p.setFont(QFont("Segoe UI", 8))
        p.setPen(QColor(self.tema.get("muted", "#94b5b0")))
        p.drawText(QPointF(10, rect.height() - 8), "Arrastra para rotar · Rueda para zoom (RDKit ETKDGv3 + MMFF)")
        p.end()


_NW_SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def _format_newman_group(mol: Chem.Mol, start_idx: int, exclude_idx: int) -> str:
    """Devuelve una etiqueta corta y química del sustituyente unido al carbono de Newman."""
    a = mol.GetAtomWithIdx(start_idx)
    sym = a.GetSymbol()
    if sym == "H":
        return "H"
    if sym == "O":
        n_h = a.GetTotalNumHs()
        if n_h >= 1:
            return "OH"
        others = [nb for nb in a.GetNeighbors() if nb.GetIdx() != exclude_idx]
        if others and others[0].GetSymbol() == "C" and others[0].GetTotalNumHs() == 3:
            return "OCH₃"
        return "OR"
    if sym == "N":
        n_h = a.GetTotalNumHs()
        others = [nb for nb in a.GetNeighbors() if nb.GetIdx() != exclude_idx]
        if len(others) == 2 and all(nb.GetSymbol() == "O" for nb in others):
            return "NO₂"
        return "NH₂" if n_h == 2 else ("NHR" if n_h == 1 else "NR₂")
    if sym == "S":
        return "SH" if a.GetTotalNumHs() >= 1 else "SR"
    if sym in ("F", "Cl", "Br", "I"):
        return sym
    if sym == "C":
        if a.GetIsAromatic():
            # Contar si es fenilo sin sustituyentes
            ring_info = mol.GetRingInfo()
            for r in ring_info.AtomRings():
                if start_idx in r and len(r) == 6 and all(mol.GetAtomWithIdx(i).GetIsAromatic() for i in r):
                    ext = 0
                    for i in r:
                        for nb in mol.GetAtomWithIdx(i).GetNeighbors():
                            if nb.GetIdx() not in r and nb.GetSymbol() != "H":
                                ext += 1
                    return "Ph" if ext <= 1 else "Ar"
            return "Ar"
        others = [nb for nb in a.GetNeighbors() if nb.GetIdx() != exclude_idx]
        # Grupos carbonilo / nitrilo
        if any(nb.GetSymbol() == "O" and mol.GetBondBetweenAtoms(start_idx, nb.GetIdx()).GetBondType() == Chem.BondType.DOUBLE for nb in others):
            if any(nb.GetSymbol() == "O" and mol.GetBondBetweenAtoms(start_idx, nb.GetIdx()).GetBondType() == Chem.BondType.SINGLE for nb in others):
                return "COOH"
            if a.GetTotalNumHs() >= 1:
                return "CHO"
            return "COR"
        if any(nb.GetSymbol() == "N" and mol.GetBondBetweenAtoms(start_idx, nb.GetIdx()).GetBondType() == Chem.BondType.TRIPLE for nb in others):
            return "CN"
        # Alquilos pequeños (BFS limitado para etiqueta legible)
        visited = {exclude_idx, start_idx}
        stack = [start_idx]
        c_cnt = 1
        while stack and c_cnt < 10:
            cur = stack.pop()
            for nb in mol.GetAtomWithIdx(cur).GetNeighbors():
                nid = nb.GetIdx()
                if nid not in visited:
                    visited.add(nid)
                    if nb.GetSymbol() == "C":
                        c_cnt += 1
                        stack.append(nid)
        if not others:
            return "CH₃"
        if c_cnt == 2 and all(nb.GetSymbol() == "C" for nb in others):
            return "Et"
        if c_cnt == 3 and len(others) == 2 and all(nb.GetSymbol() == "C" for nb in others):
            return "i-Pr"
        if c_cnt == 4 and len(others) == 3 and all(nb.GetSymbol() == "C" for nb in others):
            return "t-Bu"
        if c_cnt == 1 and any(nb.GetSymbol() == "O" for nb in others):
            return "CH₂OH"
        if c_cnt <= 3:
            return f"C{c_cnt}H{2*c_cnt+1}".translate(_NW_SUB)
        return "R"
    return sym


def _extract_three_groups(mol: Chem.Mol, c_idx: int, other_idx: int) -> list[str]:
    atom = mol.GetAtomWithIdx(c_idx)
    groups = [_format_newman_group(mol, nb.GetIdx(), c_idx) for nb in atom.GetNeighbors() if nb.GetIdx() != other_idx]
    while len(groups) < 3:
        groups.append("H")
    return groups[:3]


def list_newman_bonds(mol: Optional[Chem.Mol]) -> list[tuple[int, str]]:
    """Lista los enlaces simples C–C acíclicos válidos para proyección de Newman."""
    if mol is None or mol.GetNumAtoms() < 2:
        return []
    try:
        m = Chem.Mol(mol)
        Chem.SanitizeMol(m)
    except Exception:
        return []
    out: list[tuple[int, str]] = []
    for b in m.GetBonds():
        if b.GetBondType() != Chem.BondType.SINGLE or b.IsInRing():
            continue
        a1, a2 = b.GetBeginAtom(), b.GetEndAtom()
        if a1.GetSymbol() != "C" or a2.GetSymbol() != "C":
            continue
        if a1.GetHybridization() != Chem.HybridizationType.SP3 or a2.GetHybridization() != Chem.HybridizationType.SP3:
            continue
        fg = _extract_three_groups(m, a1.GetIdx(), a2.GetIdx())
        rg = _extract_three_groups(m, a2.GetIdx(), a1.GetIdx())
        lbl = f"C{a1.GetIdx()+1}–C{a2.GetIdx()+1} ({', '.join(fg)} | {', '.join(rg)})"
        out.append((b.GetIdx(), lbl))
    return out


class NewmanWidget(QWidget):
    """Proyección de Newman animada con curva de energía y vista Silla de ciclohexano."""

    angleChanged = Signal(int)

    PRESETS = {
        "3-Fenilbutan-2-ol": (["OH", "CH₃", "H"], ["Ph", "CH₃", "H"], "butano"),
        "Butano (CH₃–CH₂–CH₂–CH₃)": (["CH₃", "H", "H"], ["CH₃", "H", "H"], "butano"),
        "Etano (CH₃–CH₃)": (["H", "H", "H"], ["H", "H", "H"], "etano"),
        "2-Metilbutano": (["CH₃", "CH₃", "H"], ["CH₃", "H", "H"], "butano"),
        "2-Clorobutano": (["Cl", "CH₃", "H"], ["CH₃", "H", "H"], "butano"),
        "1,2-Dibromoetano": (["Br", "H", "H"], ["Br", "H", "H"], "butano"),
        "Etilenglicol (HOCH₂–CH₂OH)": (["OH", "H", "H"], ["OH", "H", "H"], "butano"),
    }

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.setMinimumHeight(310)
        self.angle_deg: float = 180.0
        self.front_groups: list[str] = ["OH", "CH₃", "H"]
        self.rear_groups: list[str] = ["Ph", "CH₃", "H"]
        self.energy_profile: str = "butano"
        self.detected_title: str = ""
        self.chair_mode: bool = False
        self.chair_flip: float = 0.0   # 0..1
        self.flip_dir: int = 1
        self.animating: bool = False
        self.tema: dict[str, Any] = {"canvas": "#0d1a19", "border": "#284945", "bond": "#e6f2ef", "text": "#ecfdf5", "muted": "#94b5b0", "accent": "#10b981", "dark": True}

        self._timer = QTimer(self)
        self._timer.setInterval(40)
        self._timer.timeout.connect(self._tick)
        self._timer.start()

    def set_theme(self, tema: dict[str, Any]) -> None:
        self.tema = tema
        self.update()

    def set_preset(self, name: str) -> None:
        if name in self.PRESETS:
            f, r, prof = self.PRESETS[name]
            self.front_groups = list(f)
            self.rear_groups = list(r)
            self.energy_profile = prof
            self.detected_title = ""
            self.update()

    def detect_from_mol(self, mol: Optional[Chem.Mol], bond_idx: Optional[int] = None) -> tuple[bool, str]:
        """Detecta automáticamente los sustituyentes de un enlace simple C–C sp³–sp³ desde RDKit."""
        bonds = list_newman_bonds(mol)
        if not bonds or mol is None:
            return False, "No hay enlaces simples C(sp³)–C(sp³) acíclicos en la estructura actual."
        try:
            m = Chem.Mol(mol)
            Chem.SanitizeMol(m)
        except Exception:
            return False, "Estructura aún incompleta (revisa valencias)."
        chosen_idx = bond_idx if (bond_idx is not None and any(bi == bond_idx for bi, _ in bonds)) else bonds[0][0]
        b = m.GetBondWithIdx(chosen_idx)
        i1, i2 = b.GetBeginAtomIdx(), b.GetEndAtomIdx()
        fg = _extract_three_groups(m, i1, i2)
        rg = _extract_three_groups(m, i2, i1)
        self.front_groups = fg
        self.rear_groups = rg
        all_h = all(x == "H" for x in fg) or all(x == "H" for x in rg)
        self.energy_profile = "etano" if all_h else "butano"
        self.chair_mode = False
        self.detected_title = f"Detectado del dibujo: enlace C{i1+1}–C{i2+1}"
        self.update()
        return True, f"C{i1+1}–C{i2+1}: frente ({', '.join(fg)}) · atrás ({', '.join(rg)})"

    def _tick(self) -> None:
        if not self.animating or not self.isVisible():
            return
        if self.chair_mode:
            self.chair_flip += 0.04 * self.flip_dir
            if self.chair_flip >= 1.0:
                self.chair_flip = 1.0
                self.flip_dir = -1
            elif self.chair_flip <= 0.0:
                self.chair_flip = 0.0
                self.flip_dir = 1
        else:
            self.angle_deg = (self.angle_deg + 2.0) % 360.0
            self.angleChanged.emit(int(round(self.angle_deg)))
        self.update()

    def _energy(self, deg: float) -> float:
        rad = math.radians(deg)
        if self.energy_profile == "etano":
            return 6.0 * (1.0 + math.cos(3.0 * rad))
        # Perfil tipo butano (0° máx ~19 kJ/mol, 60°/300° gauche ~3.8, 120°/240° eclips. ~16, 180° anti 0)
        return 7.5 * (1.0 + math.cos(3.0 * rad)) + 2.2 * (1.0 + math.cos(rad))

    def _conf_label(self, deg: float) -> str:
        d = deg % 360.0
        if self.energy_profile == "etano":
            if min(abs(d % 120), 120 - abs(d % 120)) < 15:
                return "Eclipsada (≈ 12 kJ/mol)"
            return "Alternada (0 kJ/mol · mínima energía)"
        if d < 15 or d > 345:
            return "Totalmente eclipsada (≈ 19 kJ/mol)"
        if 165 < d < 195:
            return "Anti (0 kJ/mol · más estable)"
        if (45 < d < 75) or (285 < d < 315):
            return "Gauche (≈ 3.8 kJ/mol)"
        if (105 < d < 135) or (225 < d < 255):
            return "Eclipsada (≈ 16 kJ/mol)"
        return "Conformación intermedia"

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        rect = self.rect()
        bg = QColor(self.tema.get("canvas", "#0d1a19"))
        bond = QColor(self.tema.get("bond", "#e6f2ef"))
        accent = QColor(self.tema.get("accent", "#10b981"))
        muted = QColor(self.tema.get("muted", "#94b5b0"))
        p.fillRect(rect, bg)
        p.setPen(QPen(QColor(self.tema.get("border", "#284945")), 1))
        p.drawRoundedRect(rect.adjusted(1, 1, -1, -1), 10, 10)

        if self.chair_mode:
            self._paint_chair(p, rect, bond, accent, muted)
            p.end()
            return

        # 1) Proyección de Newman arriba
        if self.detected_title:
            p.setFont(QFont("Segoe UI", 8, QFont.Bold))
            p.setPen(accent)
            p.drawText(QRectF(10, 6, rect.width() - 20, 16), Qt.AlignCenter, self.detected_title)
        cx = rect.width() / 2.0
        cy = min(rect.height() * 0.38, 126.0) if self.detected_title else min(rect.height() * 0.36, 118.0)
        r_circle = min(rect.width(), rect.height()) * 0.145
        r_circle = max(30.0, min(50.0, r_circle))
        r_rear = r_circle * 1.65
        r_front = r_circle * 1.50

        # Enlaces del carbono trasero (salen del borde del círculo)
        rear_pen = QPen(QColor("#38bdf8"), 2.6, Qt.SolidLine, Qt.RoundCap)
        p.setFont(QFont("Segoe UI", 9, QFont.Bold))
        for i, grp in enumerate(self.rear_groups):
            ang = math.radians(-90 + i * 120 + self.angle_deg)
            p1 = QPointF(cx + r_circle * math.cos(ang), cy + r_circle * math.sin(ang))
            p2 = QPointF(cx + r_rear * math.cos(ang), cy + r_rear * math.sin(ang))
            p.setPen(rear_pen)
            p.drawLine(p1, p2)
            lp = QPointF(cx + (r_rear + 17) * math.cos(ang), cy + (r_rear + 17) * math.sin(ang))
            p.setPen(QColor("#38bdf8"))
            p.drawText(QRectF(lp.x() - 20, lp.y() - 10, 40, 20), Qt.AlignCenter, grp)

        # Círculo (carbono trasero)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(bond, 2.6))
        p.drawEllipse(QPointF(cx, cy), r_circle, r_circle)

        # Enlaces del carbono frontal (salen del centro)
        front_pen = QPen(bond, 3.0, Qt.SolidLine, Qt.RoundCap)
        for i, grp in enumerate(self.front_groups):
            ang = math.radians(-90 + i * 120)
            p2 = QPointF(cx + r_front * math.cos(ang), cy + r_front * math.sin(ang))
            p.setPen(front_pen)
            p.drawLine(QPointF(cx, cy), p2)
            lp = QPointF(cx + (r_front + 17) * math.cos(ang), cy + (r_front + 17) * math.sin(ang))
            p.setPen(QColor(self.tema.get("text", "#ecfdf5")))
            p.drawText(QRectF(lp.x() - 20, lp.y() - 10, 40, 20), Qt.AlignCenter, grp)

        p.setBrush(accent)
        p.setPen(Qt.NoPen)
        p.drawEllipse(QPointF(cx, cy), 4.5, 4.5)

        # 2) Etiqueta conformacional + ángulo diedro
        info_y = cy + r_rear + 32
        p.setFont(QFont("Segoe UI", 9, QFont.Bold))
        p.setPen(QColor(self.tema.get("text", "#ecfdf5")))
        p.drawText(QRectF(10, info_y, rect.width() - 20, 20), Qt.AlignCenter, f"θ = {int(round(self.angle_deg))}° · {self._conf_label(self.angle_deg)}")

        # 3) Curva de energía potencial E vs θ abajo
        gx, gy = 34.0, info_y + 28
        gw, gh = max(120.0, rect.width() - 56.0), max(55.0, rect.height() - gy - 26.0)
        p.setPen(QPen(muted, 1.0))
        p.drawLine(QPointF(gx, gy + gh), QPointF(gx + gw, gy + gh))
        p.drawLine(QPointF(gx, gy), QPointF(gx, gy + gh))

        max_e = 21.0
        path = QPainterPath()
        for deg in range(0, 361, 4):
            ex = gx + (deg / 360.0) * gw
            ey = gy + gh - (self._energy(deg) / max_e) * (gh - 6)
            if deg == 0:
                path.moveTo(ex, ey)
            else:
                path.lineTo(ex, ey)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(accent, 2.2))
        p.drawPath(path)

        # Punto activo en la curva
        px = gx + ((self.angle_deg % 360.0) / 360.0) * gw
        py = gy + gh - (self._energy(self.angle_deg) / max_e) * (gh - 6)
        p.setBrush(QColor("#facc15"))
        p.setPen(QPen(QColor("#111827"), 1.2))
        p.drawEllipse(QPointF(px, py), 5.5, 5.5)

        p.setFont(QFont("Segoe UI", 7))
        p.setPen(muted)
        for deg in (0, 60, 120, 180, 240, 300, 360):
            tx = gx + (deg / 360.0) * gw
            p.drawText(QRectF(tx - 14, gy + gh + 2, 28, 14), Qt.AlignCenter, f"{deg}°")
        p.end()

    def _paint_chair(self, p: QPainter, rect: QRectF, bond: QColor, accent: QColor, muted: QColor) -> None:
        cx, cy = rect.width() / 2.0, rect.height() / 2.0 - 8
        t = self.chair_flip   # 0 = silla 1, 1 = silla 2 (invertida)
        s = min(rect.width(), rect.height()) * 0.24
        dy_flip = (t - 0.5) * 2.0   # -1 a +1

        pts = [
            QPointF(cx - s * 1.1, cy - s * 0.25 * dy_flip),   # C1 (izquierda)
            QPointF(cx - s * 0.45, cy - s * 0.55 * dy_flip),  # C2
            QPointF(cx + s * 0.55, cy - s * 0.35 * dy_flip),  # C3
            QPointF(cx + s * 1.1, cy + s * 0.25 * dy_flip),   # C4 (derecha)
            QPointF(cx + s * 0.45, cy + s * 0.55 * dy_flip),  # C5
            QPointF(cx - s * 0.55, cy + s * 0.35 * dy_flip),  # C6
        ]

        # Enlaces del anillo silla
        p.setPen(QPen(bond, 3.0, Qt.SolidLine, Qt.RoundCap))
        for i in range(6):
            p.drawLine(pts[i], pts[(i + 1) % 6])

        # Sustituyentes axial (rojo/ámbar) y ecuatorial (esmeralda)
        ax_col = QColor("#fb7185")
        eq_col = accent
        up_flag = dy_flip < 0  # en C1 alterna axial arriba/abajo al invertir silla
        c1_ax_end = QPointF(pts[0].x(), pts[0].y() + (-46 if up_flag else 46))
        c1_eq_end = QPointF(pts[0].x() - 42, pts[0].y() + (16 if up_flag else -16))
        p.setPen(QPen(ax_col if up_flag else eq_col, 2.4))
        p.drawLine(pts[0], c1_ax_end)
        p.setPen(QPen(eq_col if up_flag else ax_col, 2.4))
        p.drawLine(pts[0], c1_eq_end)

        p.setFont(QFont("Segoe UI", 9, QFont.Bold))
        p.setPen(ax_col if up_flag else eq_col)
        p.drawText(QRectF(c1_ax_end.x() - 28, c1_ax_end.y() - 10, 56, 20), Qt.AlignCenter, "CH₃ ax." if up_flag else "CH₃ ec.")
        p.setPen(eq_col if up_flag else ax_col)
        p.drawText(QRectF(c1_eq_end.x() - 28, c1_eq_end.y() - 10, 56, 20), Qt.AlignCenter, "H")

        p.setFont(QFont("Segoe UI", 9, QFont.Bold))
        p.setPen(QColor(self.tema.get("text", "#ecfdf5")))
        estado = "Silla 1 (CH₃ ecuatorial más estable)" if dy_flip > 0 else ("Silla 2 (CH₃ axial · tensión 1,3-diaxial)" if dy_flip < -0.2 else "Intermedio bote / retorcido")
        p.drawText(QRectF(10, rect.height() - 46, rect.width() - 20, 22), Qt.AlignCenter, estado)
        p.setFont(QFont("Segoe UI", 8))
        p.setPen(muted)
        p.drawText(QRectF(10, rect.height() - 24, rect.width() - 20, 18), Qt.AlignCenter, "Interconversión silla ↔ silla (ring-flip animado)")


class ProjectionsWidget(QWidget):
    """Proyecciones estereoquímicas interactivas: Fischer (con espejo R/S), Caballete y Haworth."""

    FISCHER_PRESETS: dict[str, dict[str, Any]] = {
        "D-Gliceraldehído (R)": {
            "top": "CHO", "bottom": "CH₂OH",
            "rows": [("H", "OH")],
            "nota": "C2 es (R); –OH a la derecha en el último centro quiral → serie D.",
        },
        "L-Gliceraldehído (S)": {
            "top": "CHO", "bottom": "CH₂OH",
            "rows": [("OH", "H")],
            "nota": "Enantiómero espejo del D-gliceraldehído; –OH a la izquierda → serie L.",
        },
        "L-Alanina (S)": {
            "top": "COOH", "bottom": "CH₃",
            "rows": [("H₂N", "H")],
            "nota": "Aminoácido natural L: –NH₂ a la izquierda en proyección de Fischer.",
        },
        "Ácido (2R,3S)-tartárico (meso)": {
            "top": "COOH", "bottom": "COOH",
            "rows": [("H", "OH"), ("H", "OH")],
            "nota": "Posee plano de simetría interno → compuesto meso (aquiral).",
        },
        "D-Glucosa (cadena abierta)": {
            "top": "CHO", "bottom": "CH₂OH",
            "rows": [("H", "OH"), ("OH", "H"), ("H", "OH"), ("H", "OH")],
            "nota": "Aldohexosa clásica (4 centros quirales, C5 con –OH a la derecha → D).",
        },
    }

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.setMinimumHeight(295)
        self.mode: str = "fischer"  # fischer | caballete | haworth
        self.fischer_key: str = "D-Gliceraldehído (R)"
        self.inverted: bool = False
        self.sawhorse_eclipsed: bool = False
        self.haworth_beta: bool = True
        self.tema: dict[str, Any] = {
            "canvas": "#0d1a19", "border": "#284945", "bond": "#e6f2ef",
            "text": "#ecfdf5", "muted": "#94b5b0", "accent": "#10b981", "dark": True,
        }

    def set_theme(self, tema: dict[str, Any]) -> None:
        self.tema = tema
        self.update()

    def set_mode(self, mode: str) -> None:
        self.mode = mode
        self.update()

    def set_fischer_preset(self, key: str) -> None:
        if key in self.FISCHER_PRESETS:
            self.fischer_key = key
            self.inverted = False
            self.update()

    def toggle_invert(self) -> None:
        self.inverted = not self.inverted
        self.sawhorse_eclipsed = not self.sawhorse_eclipsed
        self.haworth_beta = not self.haworth_beta
        self.update()

    def _color_grp(self, txt: str, bond: QColor) -> QColor:
        if "OH" in txt or "O" == txt:
            return QColor("#fb7185")
        if "N" in txt:
            return QColor("#60a5fa")
        if "CHO" in txt or "COOH" in txt:
            return QColor("#facc15")
        return bond

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.TextAntialiasing)
        rect = self.rect()
        bg = QColor(self.tema.get("canvas", "#0d1a19"))
        bond = QColor(self.tema.get("bond", "#e6f2ef"))
        accent = QColor(self.tema.get("accent", "#10b981"))
        muted = QColor(self.tema.get("muted", "#94b5b0"))
        p.fillRect(rect, bg)
        p.setPen(QPen(QColor(self.tema.get("border", "#284945")), 1))
        p.drawRoundedRect(rect.adjusted(1, 1, -1, -1), 10, 10)

        if self.mode == "fischer":
            self._paint_fischer(p, rect, bond, accent, muted)
        elif self.mode == "caballete":
            self._paint_caballete(p, rect, bond, accent, muted)
        else:
            self._paint_haworth(p, rect, bond, accent, muted)
        p.end()

    def _paint_fischer(self, p: QPainter, rect: QRectF, bond: QColor, accent: QColor, muted: QColor) -> None:
        data = self.FISCHER_PRESETS[self.fischer_key]
        rows = data["rows"]
        n = len(rows)
        cx = rect.width() / 2.0
        top_y = 44.0
        bot_y = max(top_y + 110.0, rect.height() - 78.0)
        step = (bot_y - top_y) / (n + 1)

        # Título
        titulo = self.fischer_key + (" [ESPEJO / ENANTIÓMERO]" if self.inverted else "")
        p.setFont(QFont("Segoe UI", 9, QFont.Bold))
        p.setPen(accent)
        p.drawText(QRectF(10, 10, rect.width() - 20, 22), Qt.AlignCenter, titulo)

        # Eje vertical (hacia atrás del plano)
        p.setPen(QPen(bond, 2.5, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(QPointF(cx, top_y + 10), QPointF(cx, bot_y - 10))

        # Grupos superior e inferior
        p.setFont(QFont("Segoe UI", 10, QFont.Bold))
        p.setPen(self._color_grp(data["top"], bond))
        p.drawText(QRectF(cx - 55, top_y - 14, 110, 22), Qt.AlignCenter, data["top"])
        p.setPen(self._color_grp(data["bottom"], bond))
        p.drawText(QRectF(cx - 55, bot_y - 8, 110, 22), Qt.AlignCenter, data["bottom"])

        # Cruces horizontales (salen hacia el espectador)
        arm = min(74.0, rect.width() * 0.22)
        for i, (left_g, right_g) in enumerate(rows):
            if self.inverted:
                left_g, right_g = right_g, left_g
            yy = top_y + step * (i + 1)
            # Cuñas sutiles para recordar que los brazos horizontales salen hacia ti
            p.setPen(QPen(bond, 3.0, Qt.SolidLine, Qt.RoundCap))
            p.drawLine(QPointF(cx - arm, yy), QPointF(cx + arm, yy))
            p.setBrush(accent)
            p.setPen(Qt.NoPen)
            p.drawEllipse(QPointF(cx, yy), 3.4, 3.4)
            p.setFont(QFont("Segoe UI", 10, QFont.Bold))
            p.setPen(self._color_grp(left_g, bond))
            p.drawText(QRectF(cx - arm - 48, yy - 12, 44, 24), Qt.AlignRight | Qt.AlignVCenter, left_g)
            p.setPen(self._color_grp(right_g, bond))
            p.drawText(QRectF(cx + arm + 4, yy - 12, 44, 24), Qt.AlignLeft | Qt.AlignVCenter, right_g)
            p.setFont(QFont("Segoe UI", 7))
            p.setPen(muted)
            p.drawText(QRectF(cx + 5, yy - 15, 22, 12), Qt.AlignLeft, f"C{i+2}")

        p.setFont(QFont("Segoe UI", 8))
        p.setPen(QColor(self.tema.get("text", "#ecfdf5")))
        p.drawText(QRectF(14, rect.height() - 48, rect.width() - 28, 22), Qt.AlignCenter, data["nota"])
        p.setPen(muted)
        p.drawText(QRectF(14, rect.height() - 25, rect.width() - 28, 18), Qt.AlignCenter, "Regla: horizontales salen hacia ti (cuñas) · verticales entran al plano (punteadas)")

    def _paint_caballete(self, p: QPainter, rect: QRectF, bond: QColor, accent: QColor, muted: QColor) -> None:
        cx, cy = rect.width() / 2.0, rect.height() / 2.0 - 10
        f_pt = QPointF(cx - 52, cy + 36)
        b_pt = QPointF(cx + 52, cy - 36)

        p.setFont(QFont("Segoe UI", 9, QFont.Bold))
        p.setPen(accent)
        estado = "Eclipsada (mayor tensión torsional)" if self.sawhorse_eclipsed else "Alternada (mínima energía)"
        p.drawText(QRectF(10, 10, rect.width() - 20, 22), Qt.AlignCenter, f"Proyección de Caballete · {estado}")

        # Eje C1–C2
        p.setPen(QPen(bond, 3.2, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(f_pt, b_pt)

        # Carbono frontal (abajo-izq)
        front_vecs = [(0, 56, "H"), (-46, -24, "H"), (46, -18, "CH₃")]
        for dx, dy, lbl in front_vecs:
            end = QPointF(f_pt.x() + dx, f_pt.y() + dy)
            p.setPen(QPen(accent if lbl == "CH₃" else bond, 2.5))
            p.drawLine(f_pt, end)
            p.setFont(QFont("Segoe UI", 9, QFont.Bold))
            p.drawText(QRectF(end.x() - 22, end.y() - 12, 44, 24), Qt.AlignCenter, lbl)

        # Carbono trasero (arriba-der)
        if self.sawhorse_eclipsed:
            back_vecs = [(0, 56, "H"), (-46, -24, "H"), (46, -18, "CH₃")]
        else:
            back_vecs = [(0, -56, "CH₃"), (-46, 22, "H"), (46, 20, "H")]
        for dx, dy, lbl in back_vecs:
            end = QPointF(b_pt.x() + dx, b_pt.y() + dy)
            col = QColor("#38bdf8") if lbl == "CH₃" else bond
            p.setPen(QPen(col, 2.5))
            p.drawLine(b_pt, end)
            p.setFont(QFont("Segoe UI", 9, QFont.Bold))
            p.drawText(QRectF(end.x() - 22, end.y() - 12, 44, 24), Qt.AlignCenter, lbl)

        p.setFont(QFont("Segoe UI", 8))
        p.setPen(muted)
        p.drawText(QRectF(14, rect.height() - 28, rect.width() - 28, 20), Qt.AlignCenter, "Vista oblicua del enlace σ C–C (pulsa Invertir / Alternar para eclipsar o alternar)")

    def _paint_haworth(self, p: QPainter, rect: QRectF, bond: QColor, accent: QColor, muted: QColor) -> None:
        cx, cy = rect.width() / 2.0, rect.height() / 2.0 - 8
        rx = min(98.0, rect.width() * 0.27)
        ry = 40.0
        # Vértices piranosa: O (arriba-der), C1 (der), C2 (abajo-der), C3 (abajo-izq), C4 (izq), C5 (arriba-izq)
        o_pt = QPointF(cx + rx * 0.55, cy - ry)
        c1 = QPointF(cx + rx, cy)
        c2 = QPointF(cx + rx * 0.55, cy + ry)
        c3 = QPointF(cx - rx * 0.55, cy + ry)
        c4 = QPointF(cx - rx, cy)
        c5 = QPointF(cx - rx * 0.55, cy - ry)

        anomero = "β-D-Glucopiranosa (–OH en C1 arriba)" if self.haworth_beta else "α-D-Glucopiranosa (–OH en C1 abajo)"
        p.setFont(QFont("Segoe UI", 9, QFont.Bold))
        p.setPen(accent)
        p.drawText(QRectF(10, 10, rect.width() - 20, 22), Qt.AlignCenter, f"Proyección de Haworth · {anomero}")

        # Aristas traseras
        p.setPen(QPen(bond, 2.2))
        p.drawLine(c5, o_pt)
        p.drawLine(o_pt, c1)
        p.drawLine(c4, c5)
        # Aristas frontales (más gruesas hacia el lector)
        p.setPen(QPen(bond, 4.4, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(c1, c2)
        p.drawLine(c2, c3)
        p.drawLine(c3, c4)

        # Oxígeno en el anillo
        bg = QColor(self.tema.get("canvas", "#0d1a19"))
        p.setBrush(bg)
        p.setPen(Qt.NoPen)
        p.drawEllipse(o_pt, 12, 12)
        p.setFont(QFont("Segoe UI", 11, QFont.Bold))
        p.setPen(QColor("#fb7185"))
        p.drawText(QRectF(o_pt.x() - 12, o_pt.y() - 12, 24, 24), Qt.AlignCenter, "O")

        # Sustituyentes C1..C5 (arriba/abajo)
        subs = [
            (c1, "OH" if self.haworth_beta else "H", "H" if self.haworth_beta else "OH", "C1"),
            (c2, "H", "OH", "C2"),
            (c3, "OH", "H", "C3"),
            (c4, "H", "OH", "C4"),
            (c5, "CH₂OH", "H", "C5"),
        ]
        for pt, up_txt, dn_txt, tag in subs:
            p.setPen(QPen(bond, 2.0))
            p.drawLine(pt, QPointF(pt.x(), pt.y() - 34))
            p.drawLine(pt, QPointF(pt.x(), pt.y() + 34))
            p.setFont(QFont("Segoe UI", 8, QFont.Bold))
            p.setPen(self._color_grp(up_txt, bond))
            p.drawText(QRectF(pt.x() - 26, pt.y() - 52, 52, 18), Qt.AlignCenter, up_txt)
            p.setPen(self._color_grp(dn_txt, bond))
            p.drawText(QRectF(pt.x() - 26, pt.y() + 35, 52, 18), Qt.AlignCenter, dn_txt)
            p.setFont(QFont("Segoe UI", 7))
            p.setPen(muted)
            p.drawText(QRectF(pt.x() - 10, pt.y() - 7, 20, 14), Qt.AlignCenter, tag)

        p.setFont(QFont("Segoe UI", 8))
        p.setPen(muted)
        p.drawText(QRectF(14, rect.height() - 26, rect.width() - 28, 18), Qt.AlignCenter, "Pulsa Invertir / Alternar para cambiar entre anómeros α y β")


def simular_espectros_rdkit(mol: Optional[Chem.Mol]) -> dict[str, Any]:
    """Calcula espectros didácticos deterministas (IR, ¹H RMN, ¹³C RMN, EM, UV-Vis) usando RDKit."""
    vacio = {"ir": [], "hnmr": [], "cnmr": [], "ms": [], "uv": [], "m_ion": 0}
    if mol is None or mol.GetNumAtoms() == 0:
        return vacio
    try:
        m = Chem.Mol(mol)
        Chem.SanitizeMol(m)
        mh = Chem.AddHs(m)
    except Exception:
        return vacio

    ir: list[dict[str, Any]] = []
    hnmr: list[dict[str, Any]] = []
    cnmr: list[dict[str, Any]] = []
    uv: list[dict[str, Any]] = []

    has_sm = lambda smarts: m.HasSubstructMatch(Chem.MolFromSmarts(smarts))
    count_sm = lambda smarts: len(m.GetSubstructMatches(Chem.MolFromSmarts(smarts)))

    # ---- 1) IR (4000 → 500 cm⁻¹) ----
    if has_sm("[CX3](=O)[OX2H1]"):
        ir.append({"x": 3000, "int": 0.72, "w": 240, "lbl": "O–H (ácido)", "desc": "Banda muy ancha 2500–3300 cm⁻¹"})
        ir.append({"x": 1712, "int": 0.90, "w": 28, "lbl": "C=O (ácido)", "desc": "Estiramiento carbonilo intenso"})
        ir.append({"x": 1280, "int": 0.62, "w": 42, "lbl": "C–O", "desc": "Estiramiento C–O del carboxilo"})
    elif has_sm("[OX2H]"):
        ir.append({"x": 3360, "int": 0.80, "w": 135, "lbl": "O–H", "desc": "Banda ancha por puentes de H (3200–3600 cm⁻¹)"})
        ir.append({"x": 1065, "int": 0.56, "w": 40, "lbl": "C–O", "desc": "Estiramiento C–O alcohol/fenol"})
    if has_sm("[NX3;H2,H1]"):
        ir.append({"x": 3380, "int": 0.55, "w": 55, "lbl": "N–H", "desc": "Estiramiento N–H amina/amida"})
    if has_sm("[CX2]#[CX2]"):
        ir.append({"x": 2130, "int": 0.36, "w": 24, "lbl": "C≡C", "desc": "Estiramiento triple enlace alquino"})
        if has_sm("[CX2H1]#[CX2]"):
            ir.append({"x": 3295, "int": 0.64, "w": 22, "lbl": "≡C–H", "desc": "Alquino terminal agudo"})
    if has_sm("[CX2]#[NX1]"):
        ir.append({"x": 2245, "int": 0.68, "w": 22, "lbl": "C≡N", "desc": "Estiramiento nitrilo agudo"})
    if has_sm("[CX3H1](=O)"):
        ir.append({"x": 2820, "int": 0.42, "w": 28, "lbl": "C–H (ald.)", "desc": "Doblete de Fermi característico de aldehído"})
        ir.append({"x": 2720, "int": 0.40, "w": 28, "lbl": "C–H (ald.)", "desc": "Segundo pico de aldehído"})
        ir.append({"x": 1725, "int": 0.90, "w": 26, "lbl": "C=O (ald.)", "desc": "Carbonilo de aldehído"})
    elif has_sm("[#6][CX3](=O)[#6]") and not has_sm("[CX3](=O)[OX2]"):
        ir.append({"x": 1715, "int": 0.92, "w": 26, "lbl": "C=O (cet.)", "desc": "Carbonilo de cetona muy intenso"})
    elif has_sm("[CX3](=O)[OX2][#6]"):
        ir.append({"x": 1738, "int": 0.92, "w": 26, "lbl": "C=O (éster)", "desc": "Carbonilo de éster (~1735–1750 cm⁻¹)"})
        ir.append({"x": 1240, "int": 0.72, "w": 38, "lbl": "C–O (éster)", "desc": "Estiramiento C–O intenso de éster"})
    if has_sm("[$([NX3](=O)=O),$([NX3+](=O)[O-])]"):
        ir.append({"x": 1525, "int": 0.84, "w": 32, "lbl": "NO₂ asim.", "desc": "Estiramiento asimétrico del grupo nitro"})
        ir.append({"x": 1348, "int": 0.76, "w": 32, "lbl": "NO₂ sim.", "desc": "Estiramiento simétrico del grupo nitro"})
    if has_sm("c1ccccc1"):
        ir.append({"x": 3045, "int": 0.40, "w": 32, "lbl": "=C–H (Ar)", "desc": "C–H aromático >3000 cm⁻¹"})
        ir.append({"x": 1600, "int": 0.56, "w": 28, "lbl": "C=C (Ar)", "desc": "Vibración de anillo aromático"})
        ir.append({"x": 1495, "int": 0.52, "w": 28, "lbl": "C=C (Ar)", "desc": "Segunda banda aromática"})
        ir.append({"x": 745, "int": 0.62, "w": 36, "lbl": "δ C–H (Ar)", "desc": "Flexión fuera del plano aromática"})
    elif has_sm("[CX3]=[CX3]"):
        ir.append({"x": 3080, "int": 0.36, "w": 30, "lbl": "=C–H", "desc": "Estiramiento C–H vinílico"})
        ir.append({"x": 1645, "int": 0.52, "w": 26, "lbl": "C=C", "desc": "Estiramiento alqueno"})
    if has_sm("[CX4H1,CX4H2,CX4H3]"):
        ir.append({"x": 2925, "int": 0.62, "w": 48, "lbl": "C–H (sp³)", "desc": "Estiramiento alifático <3000 cm⁻¹"})
        ir.append({"x": 1455, "int": 0.38, "w": 28, "lbl": "δ CH₂/CH₃", "desc": "Flexión de carbonos sp³"})
    if has_sm("[Cl]"):
        ir.append({"x": 720, "int": 0.58, "w": 30, "lbl": "C–Cl", "desc": "Estiramiento carbono–cloro"})
    if has_sm("[Br]"):
        ir.append({"x": 605, "int": 0.56, "w": 30, "lbl": "C–Br", "desc": "Estiramiento carbono–bromo"})
    if not ir:
        ir.append({"x": 2920, "int": 0.55, "w": 55, "lbl": "C–H", "desc": "Referencia alifática"})

    # ---- 2) ¹H RMN (12 → 0 ppm) y 3) ¹³C RMN (220 → 0 ppm) ----
    # Usamos clases de simetría de RDKit para agrupar equivalentes de forma realista
    ranks = list(Chem.CanonicalRankAtoms(m, breakTies=False))
    h_buckets: dict[tuple[int, str], dict[str, Any]] = {}
    c_buckets: dict[int, dict[str, Any]] = {}

    for atom in m.GetAtoms():
        sym = atom.GetSymbol()
        rk = ranks[atom.GetIdx()]
        n_h = atom.GetTotalNumHs()
        hyb = atom.GetHybridization()
        nbrs = [nb.GetSymbol() for nb in atom.GetNeighbors()]
        has_o = "O" in nbrs
        has_n = "N" in nbrs
        has_x = any(x in nbrs for x in ("Cl", "Br", "F", "I"))
        has_co = any(nb.GetSymbol() == "C" and any(b.GetBondType() == Chem.BondType.DOUBLE and b.GetOtherAtom(nb).GetSymbol() == "O" for b in nb.GetBonds()) for nb in atom.GetNeighbors())
        has_ar = any(nb.GetIsAromatic() for nb in atom.GetNeighbors())

        if sym == "C":
            # ¹³C desplazamiento aproximado
            is_co = any(b.GetBondType() == Chem.BondType.DOUBLE and b.GetOtherAtom(atom).GetSymbol() == "O" for b in atom.GetBonds())
            if is_co:
                if has_o and len([nb for nb in atom.GetNeighbors() if nb.GetSymbol() == "O"]) >= 2:
                    shift_c, c_lbl = (176.0 if has_sm("[CX3](=O)[OX2H1]") else 171.0), "C=O (ácido/éster)"
                elif n_h >= 1:
                    shift_c, c_lbl = 199.0, "CHO (aldehído)"
                else:
                    shift_c, c_lbl = 206.0, "C=O (cetona)"
            elif atom.GetIsAromatic():
                shift_c, c_lbl = (154.0 if has_o else (146.0 if has_n else 128.5)), "C (aromático)"
            elif hyb == Chem.HybridizationType.SP:
                shift_c, c_lbl = (118.0 if has_n else 78.0), "C (sp / triple)"
            elif hyb == Chem.HybridizationType.SP2:
                shift_c, c_lbl = 126.0, "C=C (alqueno)"
            elif has_o:
                shift_c, c_lbl = 62.0, "C–O"
            elif has_n or has_x:
                shift_c, c_lbl = 44.0, "C–N / C–X"
            elif has_co:
                shift_c, c_lbl = 30.0, "Cα (junto a C=O)"
            else:
                shift_c, c_lbl = (14.5 if n_h == 3 else (24.0 if n_h == 2 else 34.0)), f"CH{n_h} (sp³)"
            if rk not in c_buckets:
                c_buckets[rk] = {"x": shift_c, "int": 0.45 + 0.15 * min(3, n_h), "lbl": c_lbl, "count": 0}
            c_buckets[rk]["count"] += 1

            # ¹H desplazamiento + multiplicidad (regla n+1)
            if n_h > 0:
                if is_co:
                    shift_h, h_lbl = 9.85, "–CHO (aldehído)"
                elif atom.GetIsAromatic():
                    shift_h, h_lbl = 7.25, "H–Ar (aromático)"
                elif hyb == Chem.HybridizationType.SP:
                    shift_h, h_lbl = 2.35, "≡C–H (alquino)"
                elif hyb == Chem.HybridizationType.SP2:
                    shift_h, h_lbl = 5.45, "=C–H (alqueno)"
                elif has_x:
                    shift_h, h_lbl = (3.95 if n_h == 1 else 3.45), "CH–X"
                elif has_o:
                    shift_h, h_lbl = (3.95 if n_h == 1 else (3.65 if n_h == 2 else 3.35)), "CH–O"
                elif has_n:
                    shift_h, h_lbl = 2.65, "CH–N"
                elif has_ar:
                    shift_h, h_lbl = (2.75 if n_h == 1 else 2.32), "CH bencílico"
                elif has_co:
                    shift_h, h_lbl = 2.15, "CHα (a C=O)"
                else:
                    shift_h, h_lbl = (0.95 if n_h == 3 else (1.32 if n_h == 2 else 1.65)), f"–CH{n_h}"

                nbr_h = sum(nb.GetTotalNumHs() for nb in atom.GetNeighbors() if nb.GetSymbol() == "C")
                mult_map = {0: "s", 1: "d", 2: "t", 3: "c"}
                mult = mult_map.get(nbr_h, "m")
                key = (rk, h_lbl)
                if key not in h_buckets:
                    h_buckets[key] = {"x": shift_h, "h_count": 0, "mult": mult, "lbl": h_lbl, "broad": False}
                h_buckets[key]["h_count"] += n_h

        elif sym == "O" and n_h > 0:
            is_acid = any(b.GetOtherAtom(atom).GetSymbol() == "C" and any(b2.GetBondType() == Chem.BondType.DOUBLE and b2.GetOtherAtom(b.GetOtherAtom(atom)).GetSymbol() == "O" for b2 in b.GetOtherAtom(atom).GetBonds()) for b in atom.GetBonds())
            shift_h, h_lbl = (11.4, "–COOH (ácido)") if is_acid else ((5.3, "Ar–OH (fenol)") if has_ar else (2.9, "–OH (alcohol)"))
            key = (rk, h_lbl)
            if key not in h_buckets:
                h_buckets[key] = {"x": shift_h, "h_count": 0, "mult": "sa", "lbl": h_lbl, "broad": True}
            h_buckets[key]["h_count"] += n_h
        elif sym == "N" and n_h > 0:
            shift_h, h_lbl = (3.8, "Ar–NH") if has_ar else (1.8, "–NH")
            key = (rk, h_lbl)
            if key not in h_buckets:
                h_buckets[key] = {"x": shift_h, "h_count": 0, "mult": "sa", "lbl": h_lbl, "broad": True}
            h_buckets[key]["h_count"] += n_h

    max_h = max((b["h_count"] for b in h_buckets.values()), default=1) or 1
    for b in sorted(h_buckets.values(), key=lambda z: z["x"], reverse=True):
        hnmr.append({
            "x": round(b["x"], 2),
            "int": max(0.28, min(1.0, b["h_count"] / max_h)),
            "h": b["h_count"],
            "mult": b["mult"],
            "lbl": b["lbl"],
            "broad": b["broad"],
        })
    for c in sorted(c_buckets.values(), key=lambda z: z["x"], reverse=True):
        cnmr.append({"x": round(c["x"], 1), "int": min(1.0, c["int"]), "lbl": f"{c['lbl']} (×{c['count']})"})

    # ---- 4) EM (Espectrometría de masas, m/z) ----
    m_ion = int(round(Descriptors.ExactMolWt(m)))
    ms_peaks: dict[int, tuple[float, str]] = {m_ion: (0.72, "M⁺• (ion molecular)")}
    if has_sm("[Cl]"):
        ms_peaks[m_ion + 2] = (0.24, "M+2 (isótopo ³⁷Cl, ~3:1)")
    if has_sm("[Br]"):
        ms_peaks[m_ion + 2] = (0.70, "M+2 (isótopo ⁸¹Br, ~1:1)")
    if has_sm("[CX4H3]") and m_ion > 30:
        ms_peaks[m_ion - 15] = (0.52, "M−15 (pérdida de •CH₃)")
    if has_sm("[OX2H]") and m_ion > 32:
        ms_peaks[m_ion - 18] = (0.62, "M−18 (pérdida de H₂O)")
    if has_sm("[CX3](=O)[OX2H1]") and m_ion > 50:
        ms_peaks[m_ion - 45] = (0.68, "M−45 (pérdida de •COOH)")
    if has_sm("c1ccccc1"):
        if m_ion >= 91 and has_sm("c1ccccc1[CH2,CH3,CH]"):
            ms_peaks[91] = (1.0, "m/z 91 (ion tropilio C₇H₇⁺)")
        elif m_ion >= 105 and has_sm("c1ccccc1C(=O)"):
            ms_peaks[105] = (1.0, "m/z 105 (ion benzoílo PhCO⁺)")
        if m_ion >= 77:
            ms_peaks[77] = (0.78 if 91 not in ms_peaks and 105 not in ms_peaks else 0.55, "m/z 77 (ion fenilo C₆H₅⁺)")
    if has_sm("CC(=O)") and m_ion >= 45:
        ms_peaks[43] = (0.95, "m/z 43 (ion acilio CH₃CO⁺)")
    if len(ms_peaks) == 1 and m_ion > 29:
        ms_peaks[m_ion - 15] = (0.85, "M−15 (fragmentación α)")
    if ms_peaks:
        best_mz = max(ms_peaks, key=lambda k: ms_peaks[k][0])
        # Normalizar pico base a 100%
        top = ms_peaks[best_mz][0] or 1.0
        ms = [{"x": mz, "int": v[0] / top, "lbl": v[1]} for mz, v in sorted(ms_peaks.items()) if mz > 0]
    else:
        ms = []

    # ---- 5) UV-Vis (190 → 450 nm) ----
    if has_sm("c1ccccc1"):
        uv.append({"x": 204, "int": 0.90, "w": 16, "lbl": "π → π* (banda B/E)", "desc": "Anillo aromático"})
        uv.append({"x": 254, "int": 0.45, "w": 22, "lbl": "π → π* (arom.)", "desc": "Transición bencenoide prohibida"})
        if has_sm("[$([NX3](=O)=O),$([NX3+](=O)[O-])]"):
            uv.append({"x": 270, "int": 0.65, "w": 30, "lbl": "n → π* / CT", "desc": "Grupo nitro conjugado"})
    if has_sm("[CX3]=[OX1]"):
        uv.append({"x": 280, "int": 0.28, "w": 26, "lbl": "n → π* (C=O)", "desc": "Carbonilo (banda débil)"})
    if has_sm("[CX3]=[CX3]-[CX3]=[CX3]"):
        uv.append({"x": 222, "int": 0.85, "w": 18, "lbl": "π → π* (dieno)", "desc": "Sistema conjugado"})
    if not uv:
        uv.append({"x": 195, "int": 0.30, "w": 16, "lbl": "σ → σ*", "desc": "Sin cromóforo UV cercano"})

    return {"ir": ir, "hnmr": hnmr, "cnmr": cnmr, "ms": ms, "uv": uv, "m_ion": m_ion}


def resumen_diagnostico_espectros(mol: Optional[Chem.Mol]) -> str:
    """Devuelve un resumen breve de grupos detectados, fórmula con subíndices y M⁺•."""
    if mol is None or mol.GetNumAtoms() == 0:
        return "Dibuja una estructura válida y pulsa 'Detectar del dibujo'."
    try:
        m = Chem.Mol(mol)
        Chem.SanitizeMol(m)
    except Exception:
        return "Estructura aún incompleta (revisa valencias)."
    form = rdMolDescriptors.CalcMolFormula(m).translate(_NW_SUB)
    m_ion = int(round(Descriptors.ExactMolWt(m)))
    has_sm = lambda sm: m.HasSubstructMatch(Chem.MolFromSmarts(sm))
    tags: list[str] = []
    if has_sm("[CX3](=O)[OX2H1]"): tags.append("Ác. carboxílico")
    elif has_sm("[CX3](=O)[OX2][#6]"): tags.append("Éster")
    elif has_sm("[CX3H1](=O)"): tags.append("Aldehído")
    elif has_sm("[#6][CX3](=O)[#6]"): tags.append("Cetona")
    if has_sm("[OX2H]") and not has_sm("[CX3](=O)[OX2H1]"): tags.append("O–H (alcohol/fenol)")
    if has_sm("[NX3;H2,H1]"): tags.append("N–H (amina/amida)")
    if has_sm("[$([NX3](=O)=O),$([NX3+](=O)[O-])]"): tags.append("–NO₂")
    if has_sm("[CX2]#[NX1]"): tags.append("–C≡N")
    if has_sm("[CX2]#[CX2]"): tags.append("C≡C")
    if has_sm("c1ccccc1"): tags.append("Anillo aromático")
    elif has_sm("[CX3]=[CX3]"): tags.append("Alqueno C=C")
    if has_sm("[Cl]"): tags.append("C–Cl")
    if has_sm("[Br]"): tags.append("C–Br")
    grp = ", ".join(tags) if tags else "Esqueleto saturado C–H"
    return f"Detectado: {form} · M⁺• ≈ {m_ion} m/z · Señales clave: {grp} (simulación didáctica)."


class SpectraWidget(QWidget):
    """Graficador QPainter de espectros didácticos: IR, ¹H RMN, ¹³C RMN, EM y UV-Vis."""

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.setMinimumHeight(210)
        self.mode: str = "ir"  # ir | hnmr | cnmr | ms | uv
        self.data: dict[str, Any] = simular_espectros_rdkit(None)
        self.tema: dict[str, Any] = {
            "canvas": "#0d1a19", "border": "#284945", "bond": "#e6f2ef",
            "text": "#ecfdf5", "muted": "#94b5b0", "accent": "#10b981", "dark": True,
        }

    def set_theme(self, tema: dict[str, Any]) -> None:
        self.tema = tema
        self.update()

    def set_mode(self, mode: str) -> None:
        self.mode = mode
        self.update()

    def set_molecule(self, mol: Optional[Chem.Mol]) -> None:
        self.data = simular_espectros_rdkit(mol)
        self.update()

    def export_png(self, ruta: str) -> bool:
        pix = QPixmap(self.size())
        self.render(pix)
        return pix.save(ruta, "PNG")

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.TextAntialiasing)
        rect = self.rect()
        bg = QColor(self.tema.get("canvas", "#0d1a19"))
        muted = QColor(self.tema.get("muted", "#94b5b0"))
        text_col = QColor(self.tema.get("text", "#ecfdf5"))
        p.fillRect(rect, bg)
        p.setPen(QPen(QColor(self.tema.get("border", "#284945")), 1))
        p.drawRoundedRect(rect.adjusted(1, 1, -1, -1), 10, 10)

        gx, gy = 40.0, 28.0
        gw, gh = max(120.0, rect.width() - 62.0), max(90.0, rect.height() - 68.0)

        # Ejes y rejilla suave
        p.setPen(QPen(QColor(muted.red(), muted.green(), muted.blue(), 60), 1, Qt.DotLine))
        for i in range(1, 4):
            yy = gy + gh * (i / 4.0)
            p.drawLine(QPointF(gx, yy), QPointF(gx + gw, yy))
        p.setPen(QPen(muted, 1.2))
        p.drawLine(QPointF(gx, gy + gh), QPointF(gx + gw, gy + gh))
        p.drawLine(QPointF(gx, gy), QPointF(gx, gy + gh))

        peaks = self.data.get(self.mode, [])
        if not peaks:
            p.setPen(muted)
            p.drawText(rect, Qt.AlignCenter, "Dibuja una molécula válida para simular sus espectros.")
            p.end()
            return

        if self.mode == "ir":
            self._draw_ir(p, gx, gy, gw, gh, peaks, text_col, muted)
        elif self.mode == "hnmr":
            self._draw_hnmr(p, gx, gy, gw, gh, peaks, text_col, muted)
        elif self.mode == "cnmr":
            self._draw_cnmr(p, gx, gy, gw, gh, peaks, text_col, muted)
        elif self.mode == "ms":
            self._draw_ms(p, gx, gy, gw, gh, peaks, text_col, muted)
        else:
            self._draw_uv(p, gx, gy, gw, gh, peaks, text_col, muted)

        p.setFont(QFont("Segoe UI", 7))
        p.setPen(muted)
        p.drawText(QRectF(10, rect.height() - 18, rect.width() - 20, 14), Qt.AlignCenter, "Simulación didáctica basada en reglas + RDKit (NO experimental)")
        p.end()

    def _draw_ir(self, p: QPainter, gx, gy, gw, gh, peaks, text_col, muted) -> None:
        p.setFont(QFont("Segoe UI", 8, QFont.Bold))
        p.setPen(QColor("#a78bfa"))
        p.drawText(QRectF(gx, 6, gw, 18), Qt.AlignLeft, "IR · Transmitancia (%) vs Número de onda (cm⁻¹)")
        path = QPainterPath()
        for idx, wn in enumerate(range(4000, 499, -14)):
            trans = 0.94
            for pk in peaks:
                w = pk.get("w", 38)
                trans -= pk["int"] * 0.78 * math.exp(-((wn - pk["x"]) ** 2) / (2.0 * w * w))
            trans = max(0.08, min(0.96, trans))
            px = gx + ((4000.0 - wn) / 3500.0) * gw
            py = gy + (1.0 - trans) * gh
            if idx == 0:
                path.moveTo(px, py)
            else:
                path.lineTo(px, py)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor("#a78bfa"), 2.0))
        p.drawPath(path)

        p.setFont(QFont("Segoe UI", 7, QFont.Bold))
        for pk in peaks:
            px = gx + ((4000.0 - pk["x"]) / 3500.0) * gw
            py = gy + min(0.92, pk["int"] * 0.80) * gh
            p.setPen(text_col)
            p.drawText(QRectF(px - 28, min(gy + gh - 13, py + 4), 56, 13), Qt.AlignCenter, pk["lbl"])

        p.setFont(QFont("Segoe UI", 7))
        p.setPen(muted)
        for v in (4000, 3500, 3000, 2500, 2000, 1500, 1000, 500):
            tx = gx + ((4000.0 - v) / 3500.0) * gw
            p.drawText(QRectF(tx - 16, gy + gh + 3, 32, 13), Qt.AlignCenter, str(v))

    def _draw_hnmr(self, p: QPainter, gx, gy, gw, gh, peaks, text_col, muted) -> None:
        p.setFont(QFont("Segoe UI", 8, QFont.Bold))
        p.setPen(QColor("#34d399"))
        p.drawText(QRectF(gx, 6, gw, 18), Qt.AlignLeft, "¹H RMN · Intensidad vs Desplazamiento químico δ (ppm)")
        path = QPainterPath()
        steps = 240
        for i in range(steps + 1):
            ppm = 12.0 - (12.0 * i / steps)
            amp = 0.0
            for pk in peaks:
                w = 0.14 if pk.get("broad") else 0.055
                amp += pk["int"] * math.exp(-((ppm - pk["x"]) ** 2) / (2.0 * w * w))
            amp = min(1.0, amp)
            px = gx + ((12.0 - ppm) / 12.0) * gw
            py = gy + gh - amp * (gh - 18)
            if i == 0:
                path.moveTo(px, py)
            else:
                path.lineTo(px, py)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor("#34d399"), 2.0))
        p.drawPath(path)

        p.setFont(QFont("Segoe UI", 7, QFont.Bold))
        for pk in peaks:
            px = gx + ((12.0 - pk["x"]) / 12.0) * gw
            py = gy + gh - pk["int"] * (gh - 18)
            p.setPen(text_col)
            p.drawText(QRectF(px - 24, max(gy, py - 15), 48, 13), Qt.AlignCenter, f"{pk['x']:.1f} ({pk['mult']})")

        p.setFont(QFont("Segoe UI", 7))
        p.setPen(muted)
        for v in (12, 10, 8, 6, 4, 2, 0):
            tx = gx + ((12.0 - v) / 12.0) * gw
            p.drawText(QRectF(tx - 12, gy + gh + 3, 24, 13), Qt.AlignCenter, str(v))

    def _draw_cnmr(self, p: QPainter, gx, gy, gw, gh, peaks, text_col, muted) -> None:
        p.setFont(QFont("Segoe UI", 8, QFont.Bold))
        p.setPen(QColor("#38bdf8"))
        p.drawText(QRectF(gx, 6, gw, 18), Qt.AlignLeft, "¹³C RMN (desacoplado) · δ (ppm)")
        for pk in peaks:
            px = gx + ((220.0 - pk["x"]) / 220.0) * gw
            py = gy + gh - pk["int"] * (gh - 20)
            p.setPen(QPen(QColor("#38bdf8"), 2.6))
            p.drawLine(QPointF(px, gy + gh), QPointF(px, py))
            p.setFont(QFont("Segoe UI", 7, QFont.Bold))
            p.setPen(text_col)
            p.drawText(QRectF(px - 18, max(gy, py - 14), 36, 13), Qt.AlignCenter, f"{pk['x']:.0f}")

        p.setFont(QFont("Segoe UI", 7))
        p.setPen(muted)
        for v in (220, 180, 140, 100, 60, 20, 0):
            tx = gx + ((220.0 - v) / 220.0) * gw
            p.drawText(QRectF(tx - 14, gy + gh + 3, 28, 13), Qt.AlignCenter, str(v))

    def _draw_ms(self, p: QPainter, gx, gy, gw, gh, peaks, text_col, muted) -> None:
        m_ion = self.data.get("m_ion", 100)
        max_mz = max(110.0, float(m_ion) + 15.0)
        p.setFont(QFont("Segoe UI", 8, QFont.Bold))
        p.setPen(QColor("#fb7185"))
        p.drawText(QRectF(gx, 6, gw, 18), Qt.AlignLeft, f"EM · Abundancia relativa (%) vs m/z  (M⁺• ≈ {m_ion})")
        for pk in peaks:
            px = gx + (pk["x"] / max_mz) * gw
            py = gy + gh - pk["int"] * (gh - 20)
            p.setPen(QPen(QColor("#fb7185"), 3.2))
            p.drawLine(QPointF(px, gy + gh), QPointF(px, py))
            p.setFont(QFont("Segoe UI", 7, QFont.Bold))
            p.setPen(text_col)
            p.drawText(QRectF(px - 18, max(gy, py - 14), 36, 13), Qt.AlignCenter, str(pk["x"]))

        p.setFont(QFont("Segoe UI", 7))
        p.setPen(muted)
        for frac in (0, 0.25, 0.5, 0.75, 1.0):
            v = int(round(max_mz * frac))
            tx = gx + frac * gw
            p.drawText(QRectF(tx - 14, gy + gh + 3, 28, 13), Qt.AlignCenter, str(v))

    def _draw_uv(self, p: QPainter, gx, gy, gw, gh, peaks, text_col, muted) -> None:
        p.setFont(QFont("Segoe UI", 8, QFont.Bold))
        p.setPen(QColor("#facc15"))
        p.drawText(QRectF(gx, 6, gw, 18), Qt.AlignLeft, "UV-Vis · Absorbancia vs Longitud de onda λ (nm)")
        path = QPainterPath()
        for i in range(131):
            nm = 190.0 + (260.0 * i / 130.0)
            amp = 0.0
            for pk in peaks:
                w = pk.get("w", 20)
                amp += pk["int"] * math.exp(-((nm - pk["x"]) ** 2) / (2.0 * w * w))
            amp = min(1.0, amp)
            px = gx + ((nm - 190.0) / 260.0) * gw
            py = gy + gh - amp * (gh - 20)
            if i == 0:
                path.moveTo(px, py)
            else:
                path.lineTo(px, py)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor("#facc15"), 2.2))
        p.drawPath(path)

        p.setFont(QFont("Segoe UI", 7, QFont.Bold))
        for pk in peaks:
            px = gx + ((pk["x"] - 190.0) / 260.0) * gw
            py = gy + gh - pk["int"] * (gh - 20)
            p.setPen(text_col)
            p.drawText(QRectF(px - 26, max(gy, py - 15), 52, 13), Qt.AlignCenter, f"{pk['x']} nm")

        p.setFont(QFont("Segoe UI", 7))
        p.setPen(muted)
        for v in (190, 250, 300, 350, 400, 450):
            tx = gx + ((v - 190.0) / 260.0) * gw
            p.drawText(QRectF(tx - 14, gy + gh + 3, 28, 13), Qt.AlignCenter, str(v))

# ==================== 5. VENTANA PRINCIPAL 3 ZONAS ====================

"""Ventana principal de 3 zonas para LQO - Química Orgánica Didáctica (PySide6 + RDKit)."""
import json
import random
import unicodedata
from pathlib import Path
from typing import Any, Optional
from PySide6.QtCore import QByteArray, QSettings, Qt, QTimer
from PySide6.QtGui import QAction, QColor, QIcon, QKeySequence, QPixmap
from PySide6.QtWidgets import (
    QButtonGroup, QCheckBox, QColorDialog, QComboBox, QDialog,
    QDoubleSpinBox, QFileDialog, QFormLayout, QFrame, QGridLayout,
    QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMessageBox,
    QPushButton, QScrollArea, QSlider, QSpinBox, QSplitter,
    QStatusBar, QTableWidget, QTableWidgetItem, QTabWidget,
    QTextBrowser, QVBoxLayout, QWidget,
)
from rdkit import Chem

try:
    from PySide6.QtSvgWidgets import QSvgWidget
    TIENE_SVG_WIDGET = True
except Exception:
    TIENE_SVG_WIDGET = False











ELEMENTOS_PERIODICA = [
    ("H", 1), ("He", 2), ("Li", 3), ("Be", 4), ("B", 5), ("C", 6), ("N", 7), ("O", 8), ("F", 9),
    ("Na", 11), ("Mg", 12), ("Al", 13), ("Si", 14), ("P", 15), ("S", 16), ("Cl", 17),
    ("K", 19), ("Ca", 20), ("Fe", 26), ("Cu", 29), ("Zn", 30), ("Br", 35), ("Pd", 46), ("I", 53),
]


class PeriodicTableDialog(QDialog):
    """Tabla periódica compacta para elegir cualquier átomo adicional."""

    def __init__(self, parent: QWidget):
        super().__init__(parent)
        self.setWindowTitle("Tabla periódica rápida")
        self.selected_symbol: Optional[str] = None
        grid = QGridLayout(self)
        for i, (sym, z) in enumerate(ELEMENTOS_PERIODICA):
            btn = QPushButton(f"{z}\n{sym}")
            btn.setFixedSize(56, 48)
            btn.clicked.connect(lambda _=False, s=sym: self._choose(s))
            grid.addWidget(btn, i // 6, i % 6)

    def _choose(self, sym: str) -> None:
        self.selected_symbol = sym
        self.accept()


class CustomThemeDialog(QDialog):
    """Editor de tema personalizado con vista previa de color, fondo, opacidad y letra."""

    def __init__(self, parent: "LQOMainWindow"):
        super().__init__(parent)
        self.setWindowTitle("Tema personalizado")
        self.resize(400, 260)
        self.accent_hex = parent.tema_actual.get("accent", "#10b981")
        self.bg_path = parent.custom_bg_path

        form = QFormLayout(self)
        self.btn_color = QPushButton(f"Elegir acento ({self.accent_hex})")
        self.btn_color.clicked.connect(self._pick_color)
        form.addRow("Color de acento:", self.btn_color)

        row_img = QHBoxLayout()
        self.lbl_img = QLabel(Path(self.bg_path).name if self.bg_path else "Ninguna")
        btn_img = QPushButton("Subir imagen...")
        btn_img.clicked.connect(self._pick_image)
        btn_clear_img = QPushButton("Quitar")
        btn_clear_img.clicked.connect(self._clear_image)
        row_img.addWidget(self.lbl_img, 1)
        row_img.addWidget(btn_img)
        row_img.addWidget(btn_clear_img)
        form.addRow("Imagen de fondo:", row_img)

        self.slider_op = QSlider(Qt.Horizontal)
        self.slider_op.setRange(5, 80)
        self.slider_op.setValue(int(parent.canvas.bg_opacity * 100))
        form.addRow("Opacidad de fondo:", self.slider_op)

        self.chk_grid = QCheckBox("Mostrar cuadrícula")
        self.chk_grid.setChecked(parent.canvas.show_grid)
        form.addRow("", self.chk_grid)

        self.spin_font = QSpinBox()
        self.spin_font.setRange(8, 14)
        self.spin_font.setValue(parent.font_size)
        form.addRow("Tamaño de letra:", self.spin_font)

        btns = QHBoxLayout()
        ok = QPushButton("Aplicar tema")
        ok.setObjectName("accentBtn")
        ok.clicked.connect(self.accept)
        cancel = QPushButton("Cancelar")
        cancel.clicked.connect(self.reject)
        btns.addStretch()
        btns.addWidget(cancel)
        btns.addWidget(ok)
        form.addRow(btns)

    def _pick_color(self) -> None:
        c = QColorDialog.getColor(QColor(self.accent_hex), self, "Elegir color de acento")
        if c.isValid():
            self.accent_hex = c.name()
            self.btn_color.setText(f"Elegir acento ({self.accent_hex})")

    def _pick_image(self) -> None:
        ruta, _ = QFileDialog.getOpenFileName(self, "Elegir imagen de fondo", "", "Imágenes (*.png *.jpg *.jpeg *.webp)")
        if ruta:
            self.bg_path = ruta
            self.lbl_img.setText(Path(ruta).name)

    def _clear_image(self) -> None:
        self.bg_path = None
        self.lbl_img.setText("Ninguna")


class LQOMainWindow(QMainWindow):
    def __init__(self, icono_personalizado: bool = True, archivo_inicial: Optional[str] = None, app_icon: Optional[QIcon] = None):
        super().__init__()
        self.setWindowTitle("LQO - Química Orgánica Didáctica")
        self.resize(1380, 840)
        self.settings = QSettings("LQO", "QuimicaOrganica")
        self.archivo_actual: Optional[Path] = None
        self.modo: str = "explora"   # explora, practica, examen
        self.aciertos_examen = 0
        self.intentos_examen = 0
        self.flash_idx = 0
        self.flash_show_back = False
        self.custom_bg_path: Optional[str] = self.settings.value("custom_bg_path", None)
        self.font_size: int = int(self.settings.value("font_size", 10))
        saved_theme = str(self.settings.value("theme_key", "pizarron"))
        if saved_theme not in TEMAS_LQO:
            saved_theme = "pizarron"
        self.theme_key = saved_theme
        self.tema_actual: dict[str, Any] = dict(TEMAS_LQO[saved_theme])
        self._app_icon = app_icon
        self._last_summary = None
        self._last_curated: Optional[dict[str, Any]] = None
        self._pista_visible = False
        self._respuesta_revelada = False
        self.syn_score = 0
        self.syn_total = 0
        self.syn_streak = 0
        self._syn_actual: Optional[dict[str, Any]] = None
        self._last_rxn_result: Optional[dict[str, Any]] = None

        self.tool_btn_group = QButtonGroup(self)
        self.tool_btn_group.setExclusive(True)

        self._construir_ui()
        self._construir_menus()
        self._aplicar_tema(self.theme_key)

        if self.custom_bg_path and Path(self.custom_bg_path).exists():
            self.canvas.set_background_image(self.custom_bg_path, float(self.settings.value("bg_opacity", 0.25)))

        # Cargar molécula inicial (3-fenilbutan-2-ol) o archivo .lqo abierto con doble clic
        if archivo_inicial and Path(archivo_inicial).exists():
            self.abrir_lqo(Path(archivo_inicial))
        else:
            self.canvas.load_from_smiles("CC(O)C(C)c1ccccc1")

        if not icono_personalizado:
            self.statusBar().showMessage(
                "Icono temporal activo: agrega tu logo en assets/icon.png para usarlo en ventana, barra de tareas y accesos directos.",
                8000,
            )

    # ---------------- Construcción de la interfaz de 3 zonas ----------------
    def _construir_ui(self) -> None:
        root = QWidget()
        root_lay = QVBoxLayout(root)
        root_lay.setContentsMargins(0, 0, 0, 0)
        root_lay.setSpacing(0)

        # 1) Barra superior moderna
        header = QFrame()
        header.setObjectName("headerBar")
        hlay = QHBoxLayout(header)
        hlay.setContentsMargins(14, 8, 14, 8)
        hlay.setSpacing(10)

        lbl_logo = QLabel()
        if self._app_icon is not None:
            lbl_logo.setPixmap(self._app_icon.pixmap(30, 30))
        hlay.addWidget(lbl_logo)

        title_box = QVBoxLayout()
        title_box.setSpacing(0)
        t1 = QLabel("LQO · Little- Química Orgánica")
        t1.setStyleSheet("font-weight: 800; font-size: 13pt;")
        t2 = QLabel("Editor didáctico con RDKit · Sin registro · Offline")
        t2.setObjectName("sectionTitle")
        title_box.addWidget(t1)
        title_box.addWidget(t2)
        hlay.addLayout(title_box)

        badge_ipn = QLabel("ESIQIE · IPN")
        badge_ipn.setObjectName("chip")
        hlay.addWidget(badge_ipn)
        hlay.addStretch()

        # Selector de modo
        self.mode_buttons: dict[str, QPushButton] = {}
        for key, label in (("explora", "Explora"), ("practica", "Practica"), ("examen", "Examen")):
            b = QPushButton(label)
            b.setCheckable(True)
            b.setChecked(key == self.modo)
            b.clicked.connect(lambda _=False, k=key: self.cambiar_modo(k))
            self.mode_buttons[key] = b
            hlay.addWidget(b)

        # Selector rápido de los 12 temas
        self.cmb_tema = QComboBox()
        for k, v in TEMAS_LQO.items():
            self.cmb_tema.addItem(v["nombre"], k)
        self.cmb_tema.setCurrentIndex(list(TEMAS_LQO.keys()).index(self.theme_key))
        self.cmb_tema.currentIndexChanged.connect(self._on_tema_combo)
        self.cmb_tema.setMinimumWidth(150)
        hlay.addWidget(self.cmb_tema)

        btn_open = QPushButton("Abrir .lqo")
        btn_open.clicked.connect(self.dialogo_abrir)
        btn_save = QPushButton("Guardar .lqo")
        btn_save.setObjectName("accentBtn")
        btn_save.clicked.connect(self.dialogo_guardar)
        hlay.addWidget(btn_open)
        hlay.addWidget(btn_save)
        root_lay.addWidget(header)

        # 2) Splitter central de 3 zonas
        splitter = QSplitter(Qt.Horizontal)
        splitter.setContentsMargins(10, 10, 10, 8)
        splitter.addWidget(self._construir_sidebar_izquierda())
        splitter.addWidget(self._construir_zona_central())
        splitter.addWidget(self._construir_panel_derecho())
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        splitter.setStretchFactor(2, 0)
        splitter.setSizes([225, 690, 465])
        root_lay.addWidget(splitter, 1)

        self.setCentralWidget(root)

        # 3) Barra de estado inferior
        sb = QStatusBar()
        self.lbl_status_chem = QLabel("Listo")
        self.lbl_credit = QLabel("creado por: Kevin Ricardo Ramírez  ")
        self.lbl_credit.setStyleSheet("font-weight: 700; opacity: 0.85;")
        sb.addWidget(self.lbl_status_chem, 1)
        sb.addPermanentWidget(self.lbl_credit)
        self.setStatusBar(sb)

    def _construir_sidebar_izquierda(self) -> QWidget:
        card = QFrame()
        card.setObjectName("panelCard")
        card.setMinimumWidth(215)
        card.setMaximumWidth(270)
        outer = QVBoxLayout(card)
        outer.setContentsMargins(6, 6, 6, 6)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        inner = QWidget()
        lay = QVBoxLayout(inner)
        lay.setContentsMargins(4, 4, 4, 4)
        lay.setSpacing(8)

        # Herramientas principales
        lay.addWidget(self._sec("Herramientas"))
        g_tools = QGridLayout()
        g_tools.setSpacing(4)
        tools = [
            ("Dibujar", "draw"), ("Mover", "select"), ("Borrar", "erase"),
            ("Mover mol.", "move_mol"), ("Carga +", "charge+"), ("Carga −", "charge-"),
            ("Radical •", "radical"),
        ]
        for i, (label, key) in enumerate(tools):
            btn = self._make_tool_btn(label, checked=(key == "draw"))
            btn.clicked.connect(lambda _=False, k=key: self._set_tool(k))
            g_tools.addWidget(btn, i // 2, i % 2)
        lay.addLayout(g_tools)

        # Elementos frecuentes + tabla periódica
        lay.addWidget(self._sec("Átomos frecuentes"))
        g_el = QGridLayout()
        g_el.setSpacing(4)
        elementos = ["C", "H", "O", "N", "S", "P", "F", "Cl", "Br", "I", "B", "Si", "Li", "Mg"]
        for i, sym in enumerate(elementos):
            btn = self._make_tool_btn(sym)
            col = COLORES_CPK.get(sym, "#94a3b8")
            btn.setStyleSheet(f"border-left: 3px solid {col}; font-weight: 800;")
            btn.clicked.connect(lambda _=False, s=sym: self._set_element(s))
            g_el.addWidget(btn, i // 4, i % 4)
        btn_pt = QPushButton("Tabla…")
        btn_pt.clicked.connect(self._open_periodic_table)
        g_el.addWidget(btn_pt, 3, 2, 1, 2)
        lay.addLayout(g_el)

        # Enlaces
        lay.addWidget(self._sec("Enlaces"))
        g_bonds = QGridLayout()
        g_bonds.setSpacing(4)
        bonds = [
            ("Simple —", 1, ""), ("Doble =", 2, ""), ("Triple ≡", 3, ""),
            ("Arom. ⋯", 4, ""), ("Cuña ▲", 1, "wedge"), ("Punt. ⋮", 1, "dash"),
            ("Ondul. ~", 1, "wavy"),
        ]
        for i, (lbl, order, stereo) in enumerate(bonds):
            btn = self._make_tool_btn(lbl)
            btn.clicked.connect(lambda _=False, o=order, st=stereo: self._set_bond(o, st))
            g_bonds.addWidget(btn, i // 2, i % 2)
        lay.addLayout(g_bonds)

        # Anillos rápidos
        lay.addWidget(self._sec("Anillos rápidos"))
        g_rings = QGridLayout()
        g_rings.setSpacing(4)
        rings = [
            ("Benceno", "benzene"), ("Ciclohex.", "cyclohexane"),
            ("Ciclopent.", "cyclopentane"), ("Ciclobut.", "cyclobutane"),
            ("Cicloprop.", "cyclopropane"), ("Ciclohept.", "cycloheptane"),
            ("Naftaleno", "naphthalene"), ("Piridina", "pyridine"),
            ("Pirrol", "pyrrole"), ("Furano", "furan"), ("Tiofeno", "thiophene"),
        ]
        for i, (lbl, key) in enumerate(rings):
            btn = self._make_tool_btn(lbl)
            btn.clicked.connect(lambda _=False, k=key: self._set_ring(k))
            g_rings.addWidget(btn, i // 2, i % 2)
        lay.addLayout(g_rings)

        # Grupos rápidos
        lay.addWidget(self._sec("Grupos funcionales rápidos"))
        g_grp = QGridLayout()
        g_grp.setSpacing(4)
        grupos = ["-OH", "-COOH", "-CHO", "-NH2", "-NO2", "-CN", "-OCH3", "-SO3H", "-SH", "Ph", "Me", "Et", "t-Bu", "Ac"]
        for i, grp in enumerate(grupos):
            btn = self._make_tool_btn(grp)
            btn.clicked.connect(lambda _=False, g=grp: self._set_group(g))
            g_grp.addWidget(btn, i // 3, i % 3)
        lay.addLayout(g_grp)

        # Ejemplos rápidos
        lay.addWidget(self._sec("Ejemplos didácticos"))
        self.cmb_ejemplos = QComboBox()
        for m in MOLECULAS_CURADAS:
            self.cmb_ejemplos.addItem(f"{m['iupac']} ({m['comun']})", m["smiles"])
        btn_load_ex = QPushButton("Cargar ejemplo en lienzo")
        btn_load_ex.clicked.connect(lambda: self.canvas.load_from_smiles(self.cmb_ejemplos.currentData()))
        lay.addWidget(self.cmb_ejemplos)
        lay.addWidget(btn_load_ex)

        lay.addStretch()
        scroll.setWidget(inner)
        outer.addWidget(scroll)
        return card

    def _construir_zona_central(self) -> QWidget:
        box = QWidget()
        lay = QVBoxLayout(box)
        lay.setContentsMargins(6, 0, 6, 0)
        lay.setSpacing(8)

        # Barra superior del lienzo: SMILES + acciones rápidas
        top_card = QFrame()
        top_card.setObjectName("panelCard")
        tlay = QHBoxLayout(top_card)
        tlay.setContentsMargins(8, 6, 8, 6)
        tlay.setSpacing(6)

        self.input_smiles = QLineEdit()
        self.input_smiles.setPlaceholderText("Escribe o pega SMILES (ej. CC(=O)C) y pulsa Enter…")
        self.input_smiles.returnPressed.connect(self._cargar_smiles_desde_barra)
        btn_smiles = QPushButton("Cargar SMILES")
        btn_smiles.setObjectName("accentBtn")
        btn_smiles.clicked.connect(self._cargar_smiles_desde_barra)
        tlay.addWidget(self.input_smiles, 1)
        tlay.addWidget(btn_smiles)

        for label, fn in (
            ("↶", lambda: self.canvas.undo()),
            ("↷", lambda: self.canvas.redo()),
            ("Centrar", lambda: self.canvas.center_view()),
            ("Limpiar 2D", lambda: self.canvas.clean_2d_rdkit()),
            ("Rotar", lambda: self.canvas.rotate_molecule(30)),
            ("Espejo", lambda: self.canvas.mirror_molecule(True)),
            ("Borrar todo", lambda: self.canvas.clear_canvas()),
        ):
            b = QPushButton(label)
            b.clicked.connect(fn)
            tlay.addWidget(b)
        lay.addWidget(top_card)

        # Lienzo interactivo de dibujo
        canvas_frame = QFrame()
        canvas_frame.setObjectName("panelCard")
        cflay = QVBoxLayout(canvas_frame)
        cflay.setContentsMargins(4, 4, 4, 4)
        self.canvas = ChemCanvas()
        self.canvas.molChanged.connect(self.actualizar_analisis)
        self.canvas.statusMessage.connect(lambda m: self.statusBar().showMessage(m, 5000))
        cflay.addWidget(self.canvas)
        lay.addWidget(canvas_frame, 1)

        # Tarjeta de nomenclatura inferior
        nom_card = QFrame()
        nom_card.setObjectName("nomenclatureCard")
        nlay = QVBoxLayout(nom_card)
        nlay.setContentsMargins(14, 10, 14, 10)
        nlay.setSpacing(6)

        row_top = QHBoxLayout()
        left_nom = QVBoxLayout()
        self.lbl_nom_sec = QLabel("NOMBRE IUPAC · ESPAÑOL")
        self.lbl_nom_sec.setObjectName("sectionTitle")
        self.lbl_iupac = QLabel("—")
        self.lbl_iupac.setObjectName("iupacTitle")
        self.lbl_iupac.setTextFormat(Qt.RichText)
        self.lbl_comun = QLabel("—")
        self.lbl_comun.setWordWrap(True)
        left_nom.addWidget(self.lbl_nom_sec)
        left_nom.addWidget(self.lbl_iupac)
        left_nom.addWidget(self.lbl_comun)
        row_top.addLayout(left_nom, 1)

        right_actions = QVBoxLayout()
        self.btn_pubchem = QPushButton("Consultar PubChem")
        self.btn_pubchem.clicked.connect(self._consultar_pubchem)
        self.btn_hint = QPushButton("Mostrar pista")
        self.btn_hint.clicked.connect(self._toggle_pista)
        self.btn_reveal = QPushButton("Revelar respuesta")
        self.btn_reveal.clicked.connect(self._reveal_answer)
        right_actions.addWidget(self.btn_pubchem)
        right_actions.addWidget(self.btn_hint)
        right_actions.addWidget(self.btn_reveal)
        row_top.addLayout(right_actions)
        nlay.addLayout(row_top)

        # Zona de autoevaluación para modo Examen
        self.exam_box = QWidget()
        ex_lay = QHBoxLayout(self.exam_box)
        ex_lay.setContentsMargins(0, 2, 0, 2)
        self.input_exam = QLineEdit()
        self.input_exam.setPlaceholderText("Escribe el nombre IUPAC o fórmula (ej. C10H14O)…")
        btn_check_exam = QPushButton("Calificar")
        btn_check_exam.setObjectName("accentBtn")
        btn_check_exam.clicked.connect(self._verificar_examen)
        self.lbl_exam_score = QLabel("Puntos: 0 / 0")
        ex_lay.addWidget(self.input_exam, 1)
        ex_lay.addWidget(btn_check_exam)
        ex_lay.addWidget(self.lbl_exam_score)
        self.exam_box.setVisible(False)
        nlay.addWidget(self.exam_box)

        # Chips informativos
        chips_row = QHBoxLayout()
        self.chip_formula = QLabel("Fórmula: —")
        self.chip_formula.setTextFormat(Qt.RichText)
        self.chip_mass = QLabel("Masa molar: —")
        self.chip_idh = QLabel("IDH: —")
        self.chip_rings = QLabel("Anillos: —")
        self.chip_pol = QLabel("Don/Acep H: —")
        for c in (self.chip_formula, self.chip_mass, self.chip_idh, self.chip_rings, self.chip_pol):
            c.setObjectName("chip")
            chips_row.addWidget(c)
        chips_row.addStretch()
        nlay.addLayout(chips_row)

        lay.addWidget(nom_card)
        return box

    def _construir_panel_derecho(self) -> QWidget:
        card = QFrame()
        card.setObjectName("panelCard")
        card.setMinimumWidth(330)
        lay = QVBoxLayout(card)
        lay.setContentsMargins(8, 8, 8, 8)

        tabs = QTabWidget()
        tabs.setUsesScrollButtons(True)
        self.right_tabs = tabs

        # Tab 1: Resumen RDKit
        tab_res = QWidget()
        rlay = QVBoxLayout(tab_res)
        self.lbl_validacion = QLabel("Listo")
        self.lbl_validacion.setWordWrap(True)
        self.lbl_props = QLabel()
        self.lbl_props.setWordWrap(True)
        self.lbl_grupos = QLabel()
        self.lbl_grupos.setWordWrap(True)
        self.tbl_atomos = QTableWidget(0, 5)
        self.tbl_atomos.setHorizontalHeaderLabels(["#", "El.", "Hibr.", "H", "Carga"])
        self.tbl_atomos.horizontalHeader().setStretchLastSection(True)
        self.tbl_atomos.verticalHeader().setVisible(False)
        rlay.addWidget(self._sec("Validación en vivo (RDKit)"))
        rlay.addWidget(self.lbl_validacion)
        rlay.addWidget(self._sec("Propiedades exactas"))
        rlay.addWidget(self.lbl_props)
        rlay.addWidget(self._sec("Grupos funcionales y quiralidad"))
        rlay.addWidget(self.lbl_grupos)
        rlay.addWidget(self._sec("Desglose de átomos"))
        rlay.addWidget(self.tbl_atomos, 1)
        tabs.addTab(tab_res, "Resumen")

        # Tab 2: Vista 3D interactiva (RDKit ETKDGv3 + MMFF)
        tab_3d = QWidget()
        l3d = QVBoxLayout(tab_3d)
        self.mol3d_widget = Molecule3DWidget()
        l3d.addWidget(self.mol3d_widget, 1)

        row_3d_style = QHBoxLayout()
        for lbl, mode in (("Bolas y varillas", "ball_stick"), ("Esferas", "spheres"), ("Varillas", "sticks")):
            b = QPushButton(lbl)
            b.clicked.connect(lambda _=False, m=mode: self._set_3d_style(m))
            row_3d_style.addWidget(b)
        l3d.addLayout(row_3d_style)

        row_3d_ctrl = QHBoxLayout()
        self.btn_3d_h = QPushButton("Mostrar H")
        self.btn_3d_h.setCheckable(True)
        self.btn_3d_h.setChecked(True)
        self.btn_3d_h.clicked.connect(self._toggle_3d_h)
        self.btn_3d_spin = QPushButton("Auto-girar")
        self.btn_3d_spin.setCheckable(True)
        self.btn_3d_spin.setChecked(True)
        self.btn_3d_spin.clicked.connect(self._toggle_3d_spin)
        b_3d_reset = QPushButton("Reset")
        b_3d_reset.clicked.connect(self.mol3d_widget.reset_view)
        row_3d_ctrl.addWidget(self.btn_3d_h)
        row_3d_ctrl.addWidget(self.btn_3d_spin)
        row_3d_ctrl.addWidget(b_3d_reset)
        l3d.addLayout(row_3d_ctrl)
        self.tab_3d_idx = tabs.addTab(tab_3d, "3D")

        # Tab 3: Proyecciones (Newman + Silla + Fischer + Caballete + Haworth)
        tab_proj = QWidget()
        lproj = QVBoxLayout(tab_proj)
        lproj.setContentsMargins(4, 4, 4, 4)
        sub_proj = QTabWidget()
        self.sub_proj = sub_proj

        # Sub-tab 3A: Newman & Silla
        tab_nw = QWidget()
        lnw = QVBoxLayout(tab_nw)
        row_nw_top = QHBoxLayout()
        self.cmb_nw_preset = QComboBox()
        for name in NewmanWidget.PRESETS.keys():
            self.cmb_nw_preset.addItem(name)
        self.cmb_nw_preset.setCurrentText("3-Fenilbutan-2-ol")
        self.cmb_nw_preset.currentTextChanged.connect(lambda t: self.newman_widget.set_preset(t))
        b_nw_det = QPushButton("🔍 Detectar estructura")
        b_nw_det.setObjectName("accentBtn")
        b_nw_det.clicked.connect(self._detectar_newman)
        row_nw_top.addWidget(self.cmb_nw_preset, 1)
        row_nw_top.addWidget(b_nw_det)
        lnw.addLayout(row_nw_top)

        self.cmb_nw_bond = QComboBox()
        self.cmb_nw_bond.setPlaceholderText("Enlace C–C detectado del dibujo…")
        self.cmb_nw_bond.currentIndexChanged.connect(self._on_nw_bond_changed)
        lnw.addWidget(self.cmb_nw_bond)

        self.newman_widget = NewmanWidget()
        self.newman_widget.angleChanged.connect(self._sync_newman_slider)
        lnw.addWidget(self.newman_widget, 1)

        self.slider_nw = QSlider(Qt.Horizontal)
        self.slider_nw.setRange(0, 360)
        self.slider_nw.setValue(180)
        self.slider_nw.valueChanged.connect(self._set_newman_angle)
        lnw.addWidget(self.slider_nw)

        snap_row = QHBoxLayout()
        for deg, lbl in ((0, "0° Eclip."), (60, "60° Gauche"), (120, "120° Eclip."), (180, "180° Anti")):
            b = QPushButton(lbl)
            b.clicked.connect(lambda _=False, d=deg: self._snap_newman(d))
            snap_row.addWidget(b)
        lnw.addLayout(snap_row)

        ctrl_nw = QHBoxLayout()
        self.btn_nw_anim = QPushButton("▶ Animar rotación")
        self.btn_nw_anim.setCheckable(True)
        self.btn_nw_anim.clicked.connect(self._toggle_newman_anim)
        self.btn_nw_chair = QPushButton("Silla ciclohexano")
        self.btn_nw_chair.setCheckable(True)
        self.btn_nw_chair.clicked.connect(self._toggle_newman_chair)
        ctrl_nw.addWidget(self.btn_nw_anim)
        ctrl_nw.addWidget(self.btn_nw_chair)
        lnw.addLayout(ctrl_nw)
        self.tab_nw_idx = sub_proj.addTab(tab_nw, "Newman / Silla")

        # Sub-tab 3B: Fischer / Caballete / Haworth
        tab_fi = QWidget()
        lfi = QVBoxLayout(tab_fi)
        row_fi_mode = QHBoxLayout()
        for lbl, md in (("Fischer", "fischer"), ("Caballete", "caballete"), ("Haworth", "haworth")):
            b = QPushButton(lbl)
            b.clicked.connect(lambda _=False, m=md: self._set_proj_mode(m))
            row_fi_mode.addWidget(b)
        lfi.addLayout(row_fi_mode)

        self.cmb_fischer = QComboBox()
        for name in ProjectionsWidget.FISCHER_PRESETS.keys():
            self.cmb_fischer.addItem(name)
        self.cmb_fischer.currentTextChanged.connect(lambda t: self.proj_widget.set_fischer_preset(t))
        lfi.addWidget(self.cmb_fischer)

        self.proj_widget = ProjectionsWidget()
        lfi.addWidget(self.proj_widget, 1)

        btn_inv = QPushButton("⇄ Invertir enantiómero / alternar confórmero / α ↔ β")
        btn_inv.setObjectName("accentBtn")
        btn_inv.clicked.connect(self.proj_widget.toggle_invert)
        lfi.addWidget(btn_inv)
        self.tab_fi_idx = sub_proj.addTab(tab_fi, "Fischer / Haworth")

        lproj.addWidget(sub_proj)
        self.tab_proj_idx = tabs.addTab(tab_proj, "Proyec.")

        # Tab 4: Espectros didácticos (IR, ¹H RMN, ¹³C RMN, EM, UV-Vis)
        tab_sp = QWidget()
        lsp = QVBoxLayout(tab_sp)
        row_sp_mode = QHBoxLayout()
        for lbl, md in (("IR", "ir"), ("¹H RMN", "hnmr"), ("¹³C RMN", "cnmr"), ("EM", "ms"), ("UV-Vis", "uv")):
            b = QPushButton(lbl)
            b.clicked.connect(lambda _=False, m=md: self._set_spectrum_mode(m))
            row_sp_mode.addWidget(b)
        b_sp_det = QPushButton("🔍 Detectar del dibujo")
        b_sp_det.setObjectName("accentBtn")
        b_sp_det.clicked.connect(self._detectar_espectros)
        lsp.addLayout(row_sp_mode)

        row_sp_diag = QHBoxLayout()
        self.lbl_sp_diag = QLabel("Simulación didáctica basada en reglas + RDKit (NO experimental).")
        self.lbl_sp_diag.setWordWrap(True)
        self.lbl_sp_diag.setObjectName("chip")
        row_sp_diag.addWidget(self.lbl_sp_diag, 1)
        row_sp_diag.addWidget(b_sp_det)
        lsp.addLayout(row_sp_diag)

        self.spectra_widget = SpectraWidget()
        lsp.addWidget(self.spectra_widget, 1)

        self.tbl_peaks = QTableWidget(0, 3)
        self.tbl_peaks.setHorizontalHeaderLabels(["Posición", "Señal / Asignación", "Detalle"])
        self.tbl_peaks.verticalHeader().setVisible(False)
        self.tbl_peaks.horizontalHeader().setStretchLastSection(True)
        self.tbl_peaks.setMaximumHeight(160)
        lsp.addWidget(self.tbl_peaks)

        b_sp_png = QPushButton("Exportar espectro como PNG")
        b_sp_png.clicked.connect(self._exportar_espectro_png)
        lsp.addWidget(b_sp_png)
        tabs.addTab(tab_sp, "Espectros")

        # Tab 5: Mecanismos animados con electrones, flechas curvas y paginación por etapas
        tab_mec = QWidget()
        mlay = QVBoxLayout(tab_mec)
        self.mecanismos = list(MECANISMOS_GRAFICOS) + cargar_mecanismos_extra(Path("lqo/data/mechanisms"))
        self.mec_step_idx = 0
        self._mec_auto_timer = QTimer(self)
        self._mec_auto_timer.setInterval(2600)
        self._mec_auto_timer.timeout.connect(self._mec_next_step)

        self.cmb_mec = QComboBox()
        for m in self.mecanismos:
            self.cmb_mec.addItem(f"[{m.get('categoria', 'Extra')}] {m.get('nombre', 'Sin título')}")
        self.cmb_mec.currentIndexChanged.connect(self._on_mec_changed)
        mlay.addWidget(self.cmb_mec)

        self.mec_widget = MechanismWidget()
        mlay.addWidget(self.mec_widget, 1)

        self.lbl_mec_page = QLabel("Página 1 / 1")
        self.lbl_mec_page.setObjectName("chip")
        self.slider_mec_step = QSlider(Qt.Horizontal)
        self.slider_mec_step.setRange(0, 0)
        self.slider_mec_step.valueChanged.connect(self._on_mec_slider_changed)
        row_mec_page = QHBoxLayout()
        row_mec_page.addWidget(self.lbl_mec_page)
        row_mec_page.addWidget(self.slider_mec_step, 1)
        mlay.addLayout(row_mec_page)

        nav_row = QHBoxLayout()
        b_prev = QPushButton("◀ Anterior")
        b_prev.clicked.connect(self._mec_prev_step)
        self.btn_mec_play = QPushButton("▶ Auto")
        self.btn_mec_play.setCheckable(True)
        self.btn_mec_play.clicked.connect(self._toggle_mec_play)
        b_next = QPushButton("Siguiente ▶")
        b_next.clicked.connect(self._mec_next_step)
        b_sne = QPushButton("Tabla SN/E")
        b_sne.clicked.connect(self._mostrar_tabla_sne)
        nav_row.addWidget(b_prev)
        nav_row.addWidget(self.btn_mec_play)
        nav_row.addWidget(b_next)
        nav_row.addWidget(b_sne)
        mlay.addLayout(nav_row)

        self.txt_mec = QTextBrowser()
        self.txt_mec.setMaximumHeight(160)
        mlay.addWidget(self.txt_mec)
        self._mostrar_mecanismo(0)
        self.tab_mec_idx = tabs.addTab(tab_mec, "Mecanismos")

        # Tab 6: Isómeros (constitucionales, espaciales, conformacionales, tautomería)
        tab_iso = QWidget()
        ilay = QVBoxLayout(tab_iso)
        ilay.addWidget(self._sec("Análisis automático de isómeros (RDKit)"))
        self.txt_isomeros = QTextBrowser()
        ilay.addWidget(self.txt_isomeros, 1)
        row_iso_jmp = QHBoxLayout()
        b_iso_nw = QPushButton("Ver Newman")
        b_iso_nw.clicked.connect(lambda: self._ir_a_proyeccion("newman"))
        b_iso_fi = QPushButton("Ver Fischer")
        b_iso_fi.clicked.connect(lambda: self._ir_a_proyeccion("fischer"))
        b_iso_3d = QPushButton("Ver 3D")
        b_iso_3d.clicked.connect(lambda: self.right_tabs.setCurrentIndex(self.tab_3d_idx))
        row_iso_jmp.addWidget(b_iso_nw)
        row_iso_jmp.addWidget(b_iso_fi)
        row_iso_jmp.addWidget(b_iso_3d)
        ilay.addLayout(row_iso_jmp)
        tabs.addTab(tab_iso, "Isómeros")

        # Tab 7: Reacciones (Predictor interactivo + Retos aleatorios de síntesis)
        tab_rxn = QWidget()
        rxn_outer = QVBoxLayout(tab_rxn)
        rxn_outer.setContentsMargins(4, 4, 4, 4)
        sub_rxn = QTabWidget()

        # Sub-tab 7A: Predictor / Síntesis guiada
        t_pred = QWidget()
        play = QVBoxLayout(t_pred)
        b_use_canvas = QPushButton("Usar molécula actual del lienzo como sustrato")
        b_use_canvas.clicked.connect(self._usar_lienzo_en_reaccion)
        play.addWidget(b_use_canvas)

        form_rxn = QFormLayout()
        self.cmb_rxn_sub = QComboBox()
        for label, sm in SUSTRATOS_REACCION:
            self.cmb_rxn_sub.addItem(label, sm)
        self.cmb_rxn_reag = QComboBox()
        for key, label in REACTIVOS_REACCION:
            self.cmb_rxn_reag.addItem(label, key)
        form_rxn.addRow("Sustrato:", self.cmb_rxn_sub)
        form_rxn.addRow("+ Reactivo / Solv.:", self.cmb_rxn_reag)
        play.addLayout(form_rxn)

        b_react = QPushButton("→ Predecir reacción")
        b_react.setObjectName("accentBtn")
        b_react.clicked.connect(self._ejecutar_prediccion_reaccion)
        play.addWidget(b_react)

        self.txt_rxn_res = QTextBrowser()
        play.addWidget(self.txt_rxn_res, 1)

        row_rxn_act = QHBoxLayout()
        b_rxn_load = QPushButton("Cargar producto en lienzo")
        b_rxn_load.clicked.connect(self._cargar_producto_reaccion)
        b_rxn_mec = QPushButton("Ver mecanismo animado")
        b_rxn_mec.clicked.connect(self._abrir_mecanismo_de_reaccion)
        row_rxn_act.addWidget(b_rxn_load)
        row_rxn_act.addWidget(b_rxn_mec)
        play.addLayout(row_rxn_act)
        self._ejecutar_prediccion_reaccion()
        sub_rxn.addTab(t_pred, "Predictor")

        # Sub-tab 7B: Retos aleatorios de Síntesis (mecanismo + reactivos + nombre)
        tab_syn = QWidget()
        slay = QVBoxLayout(tab_syn)
        top_syn = QHBoxLayout()
        self.cmb_syn_diff = QComboBox()
        self.cmb_syn_diff.addItems(["Todas", "Básico", "Intermedio", "Avanzado"])
        b_syn_rand = QPushButton("🎲 Nuevo reto al azar")
        b_syn_rand.setObjectName("accentBtn")
        b_syn_rand.clicked.connect(self._nuevo_reto_sintesis)
        self.lbl_syn_score = QLabel("Aciertos: 0/0 · Racha: 0")
        top_syn.addWidget(self.cmb_syn_diff)
        top_syn.addWidget(b_syn_rand, 1)
        slay.addLayout(top_syn)
        slay.addWidget(self.lbl_syn_score)

        self.lbl_syn_card = QLabel()
        self.lbl_syn_card.setWordWrap(True)
        self.lbl_syn_card.setObjectName("chip")
        slay.addWidget(self.lbl_syn_card)

        row_syn_load = QHBoxLayout()
        b_load_sub = QPushButton("Ver sustrato en lienzo")
        b_load_sub.clicked.connect(lambda: self._cargar_smiles_sintesis("sustrato"))
        b_load_prod = QPushButton("Ver producto en lienzo")
        b_load_prod.clicked.connect(lambda: self._cargar_smiles_sintesis("producto"))
        row_syn_load.addWidget(b_load_sub)
        row_syn_load.addWidget(b_load_prod)
        slay.addLayout(row_syn_load)

        form_syn = QFormLayout()
        self.cmb_syn_mec = QComboBox()
        self.cmb_syn_reag = QComboBox()
        self.input_syn_name = QLineEdit()
        self.input_syn_name.setPlaceholderText("Ej. etanol, but-2-eno, acetofenona…")
        form_syn.addRow("1) Mecanismo:", self.cmb_syn_mec)
        form_syn.addRow("2) Reactivos:", self.cmb_syn_reag)
        form_syn.addRow("3) Nombre prod.:", self.input_syn_name)
        slay.addLayout(form_syn)

        row_syn_act = QHBoxLayout()
        b_syn_check = QPushButton("Calificar reto")
        b_syn_check.setObjectName("accentBtn")
        b_syn_check.clicked.connect(self._calificar_reto_sintesis)
        b_syn_hint = QPushButton("Pista")
        b_syn_hint.clicked.connect(self._mostrar_pista_sintesis)
        b_syn_mec = QPushButton("Ver mecanismo animado")
        b_syn_mec.clicked.connect(self._abrir_mecanismo_del_reto)
        row_syn_act.addWidget(b_syn_check)
        row_syn_act.addWidget(b_syn_hint)
        row_syn_act.addWidget(b_syn_mec)
        slay.addLayout(row_syn_act)

        self.txt_syn_fb = QTextBrowser()
        self.txt_syn_fb.setMaximumHeight(165)
        slay.addWidget(self.txt_syn_fb, 1)
        self._nuevo_reto_sintesis()
        sub_rxn.addTab(tab_syn, "Retos al azar")

        rxn_outer.addWidget(sub_rxn)
        tabs.addTab(tab_rxn, "Reacciones")

        # Tab 7: Vista oficial 2D RDKit + Exportaciones
        tab_rd = QWidget()
        rdlay = QVBoxLayout(tab_rd)
        if TIENE_SVG_WIDGET:
            self.svg_widget = QSvgWidget()
            self.svg_widget.setMinimumHeight(230)
            rdlay.addWidget(self.svg_widget)
        else:
            self.svg_widget = None
            rdlay.addWidget(QLabel("Vista previa SVG no disponible en esta compilación."))
        btn_row = QHBoxLayout()
        b_png = QPushButton("Exportar PNG")
        b_png.clicked.connect(self.exportar_png)
        b_svg = QPushButton("Exportar SVG")
        b_svg.clicked.connect(self.exportar_svg)
        b_mol = QPushButton("Exportar .mol")
        b_mol.clicked.connect(self.exportar_mol)
        btn_row.addWidget(b_png)
        btn_row.addWidget(b_svg)
        btn_row.addWidget(b_mol)
        rdlay.addLayout(btn_row)
        self.txt_smiles_out = QTextBrowser()
        self.txt_smiles_out.setMaximumHeight(110)
        rdlay.addWidget(self._sec("SMILES canónico / InChIKey"))
        rdlay.addWidget(self.txt_smiles_out)
        rdlay.addStretch()
        tabs.addTab(tab_rd, "2D RDKit")

        # Tab 8: Extras (pKa, Prioridad IUPAC, Reactivos, Ref. IR, Flashcards, Calculadoras)
        tab_ext = QWidget()
        elay = QVBoxLayout(tab_ext)
        elay.setContentsMargins(4, 4, 4, 4)
        sub_ext = QTabWidget()
        sub_ext.setUsesScrollButtons(True)

        # 8A: pKa
        t_pka = QWidget()
        lpka = QVBoxLayout(t_pka)
        tbl_pka = QTableWidget(len(TABLA_PKA), 3)
        tbl_pka.setHorizontalHeaderLabels(["Grupo", "Clase", "pKa"])
        tbl_pka.verticalHeader().setVisible(False)
        for i, (g, c, v) in enumerate(TABLA_PKA):
            tbl_pka.setItem(i, 0, QTableWidgetItem(g))
            tbl_pka.setItem(i, 1, QTableWidgetItem(c))
            tbl_pka.setItem(i, 2, QTableWidgetItem(v))
        tbl_pka.resizeColumnsToContents()
        tbl_pka.horizontalHeader().setStretchLastSection(True)
        lpka.addWidget(tbl_pka)
        sub_ext.addTab(t_pka, "pKa")

        # 8B: Prioridad IUPAC
        t_pri = QWidget()
        lpri = QVBoxLayout(t_pri)
        tbl_pri = QTableWidget(len(TABLA_PRIORIDAD_IUPAC), 4)
        tbl_pri.setHorizontalHeaderLabels(["#", "Grupo", "Sufijo", "Prefijo"])
        tbl_pri.verticalHeader().setVisible(False)
        for i, (num, grp, suf, pre) in enumerate(TABLA_PRIORIDAD_IUPAC):
            tbl_pri.setItem(i, 0, QTableWidgetItem(num))
            tbl_pri.setItem(i, 1, QTableWidgetItem(grp))
            tbl_pri.setItem(i, 2, QTableWidgetItem(suf))
            tbl_pri.setItem(i, 3, QTableWidgetItem(pre))
        tbl_pri.resizeColumnsToContents()
        tbl_pri.horizontalHeader().setStretchLastSection(True)
        lpri.addWidget(tbl_pri)
        sub_ext.addTab(t_pri, "IUPAC")

        # 8C: Reactivos clave
        t_reag = QWidget()
        lreag = QVBoxLayout(t_reag)
        tbl_reag = QTableWidget(len(TABLA_REACTIVOS), 3)
        tbl_reag.setHorizontalHeaderLabels(["Reactivo", "Tipo", "Función / Selectividad"])
        tbl_reag.verticalHeader().setVisible(False)
        for i, (rg, tp, fn) in enumerate(TABLA_REACTIVOS):
            tbl_reag.setItem(i, 0, QTableWidgetItem(rg))
            tbl_reag.setItem(i, 1, QTableWidgetItem(tp))
            tbl_reag.setItem(i, 2, QTableWidgetItem(fn))
        tbl_reag.resizeColumnsToContents()
        tbl_reag.horizontalHeader().setStretchLastSection(True)
        lreag.addWidget(tbl_reag)
        sub_ext.addTab(t_reag, "Reactivos")

        # 8D: Referencia IR
        t_ir = QWidget()
        lir = QVBoxLayout(t_ir)
        tbl_ir = QTableWidget(len(TABLA_IR_REF), 3)
        tbl_ir.setHorizontalHeaderLabels(["cm⁻¹", "Enlace", "Aspecto"])
        tbl_ir.verticalHeader().setVisible(False)
        for i, (wn, bd, asp) in enumerate(TABLA_IR_REF):
            tbl_ir.setItem(i, 0, QTableWidgetItem(wn))
            tbl_ir.setItem(i, 1, QTableWidgetItem(bd))
            tbl_ir.setItem(i, 2, QTableWidgetItem(asp))
        tbl_ir.resizeColumnsToContents()
        tbl_ir.horizontalHeader().setStretchLastSection(True)
        lir.addWidget(tbl_ir)
        sub_ext.addTab(t_ir, "Ref. IR")

        # 8E: Flashcards & Calculadoras (IDH, Estereoisómeros 2^n, Rendimiento %)
        t_calc = QWidget()
        lcalc = QVBoxLayout(t_calc)
        lcalc.addWidget(self._sec("Tarjeta de estudio"))
        self.lbl_flash = QLabel()
        self.lbl_flash.setWordWrap(True)
        self.lbl_flash.setMinimumHeight(70)
        self.lbl_flash.setObjectName("chip")
        f_btns = QHBoxLayout()
        b_flip = QPushButton("Voltear")
        b_flip.clicked.connect(self._flip_flashcard)
        b_next = QPushButton("Siguiente →")
        b_next.clicked.connect(self._next_flashcard)
        f_btns.addWidget(b_flip)
        f_btns.addWidget(b_next)
        lcalc.addWidget(self.lbl_flash)
        lcalc.addLayout(f_btns)
        self._render_flashcard()

        lcalc.addWidget(self._sec("Calculadora IDH (grados de insaturación)"))
        calc_row = QHBoxLayout()
        self.sp_c = QSpinBox(); self.sp_c.setPrefix("C:"); self.sp_c.setValue(10); self.sp_c.setMaximum(200)
        self.sp_h = QSpinBox(); self.sp_h.setPrefix("H:"); self.sp_h.setValue(14); self.sp_h.setMaximum(400)
        self.sp_n = QSpinBox(); self.sp_n.setPrefix("N:"); self.sp_n.setValue(0); self.sp_n.setMaximum(50)
        self.sp_x = QSpinBox(); self.sp_x.setPrefix("X:"); self.sp_x.setValue(0); self.sp_x.setMaximum(50)
        for w in (self.sp_c, self.sp_h, self.sp_n, self.sp_x):
            calc_row.addWidget(w)
        lcalc.addLayout(calc_row)
        calc_row2 = QHBoxLayout()
        b_calc = QPushButton("Calcular IDH")
        b_calc.clicked.connect(self._calc_idh)
        self.lbl_idh_res = QLabel("IDH = 4.0")
        self.lbl_idh_res.setStyleSheet("font-weight: 800;")
        calc_row2.addWidget(b_calc)
        calc_row2.addWidget(self.lbl_idh_res)
        calc_row2.addStretch()
        lcalc.addLayout(calc_row2)

        lcalc.addWidget(self._sec("Estereoisómeros máximos (2ⁿ)"))
        iso_row = QHBoxLayout()
        self.sp_quiral = QSpinBox(); self.sp_quiral.setPrefix("n quirales: "); self.sp_quiral.setRange(0, 12); self.sp_quiral.setValue(2)
        self.sp_quiral.valueChanged.connect(self._calc_estereo)
        self.lbl_iso_res = QLabel("2² = 4 estereoisómeros máx.")
        self.lbl_iso_res.setStyleSheet("font-weight: 700;")
        iso_row.addWidget(self.sp_quiral)
        iso_row.addWidget(self.lbl_iso_res, 1)
        lcalc.addLayout(iso_row)

        lcalc.addWidget(self._sec("Rendimiento porcentual (%)"))
        yld_row = QHBoxLayout()
        self.sp_real = QDoubleSpinBox(); self.sp_real.setPrefix("Real g: "); self.sp_real.setRange(0, 99999); self.sp_real.setValue(7.5)
        self.sp_teo = QDoubleSpinBox(); self.sp_teo.setPrefix("Teó. g: "); self.sp_teo.setRange(0.01, 99999); self.sp_teo.setValue(10.0)
        b_yld = QPushButton("Calcular %")
        b_yld.clicked.connect(self._calc_yield)
        self.lbl_yld_res = QLabel("75.0%")
        self.lbl_yld_res.setStyleSheet("font-weight: 800;")
        yld_row.addWidget(self.sp_real)
        yld_row.addWidget(self.sp_teo)
        yld_row.addWidget(b_yld)
        yld_row.addWidget(self.lbl_yld_res)
        lcalc.addLayout(yld_row)
        lcalc.addStretch()
        sub_ext.addTab(t_calc, "Estudio y Calc.")

        elay.addWidget(sub_ext)
        tabs.addTab(tab_ext, "Extras")
        lay.addWidget(tabs)
        return card

    # ---------------- Menús y atajos de Windows ----------------
    def _construir_menus(self) -> None:
        mb = self.menuBar()
        m_arch = mb.addMenu("Archivo")
        self._add_action(m_arch, "Nuevo", "Ctrl+N", self.canvas.clear_canvas)
        self._add_action(m_arch, "Abrir .lqo…", "Ctrl+O", self.dialogo_abrir)
        self._add_action(m_arch, "Guardar .lqo", "Ctrl+S", self.dialogo_guardar)
        self._add_action(m_arch, "Guardar como…", "Ctrl+Shift+S", lambda: self.dialogo_guardar(guardar_como=True))
        m_arch.addSeparator()
        self._add_action(m_arch, "Importar .mol…", None, self.importar_mol)
        self._add_action(m_arch, "Exportar .mol…", None, self.exportar_mol)
        self._add_action(m_arch, "Exportar PNG…", None, self.exportar_png)
        self._add_action(m_arch, "Exportar SVG…", None, self.exportar_svg)
        m_arch.addSeparator()
        self._add_action(m_arch, "Salir", "Alt+F4", self.close)

        m_edit = mb.addMenu("Editar")
        self._add_action(m_edit, "Deshacer", "Ctrl+Z", self.canvas.undo)
        self._add_action(m_edit, "Rehacer", "Ctrl+Y", self.canvas.redo)
        self._add_action(m_edit, "Limpiar estructura 2D (RDKit)", None, self.canvas.clean_2d_rdkit)
        self._add_action(m_edit, "Rotar 30°", None, lambda: self.canvas.rotate_molecule(30))
        self._add_action(m_edit, "Espejo horizontal", None, lambda: self.canvas.mirror_molecule(True))
        self._add_action(m_edit, "Espejo vertical", None, lambda: self.canvas.mirror_molecule(False))
        self._add_action(m_edit, "Limpiar lienzo", None, self.canvas.clear_canvas)

        m_ver = mb.addMenu("Ver")
        self._add_action(m_ver, "Zoom +", "Ctrl++", lambda: self.canvas.adjust_zoom(1.15))
        self._add_action(m_ver, "Zoom −", "Ctrl+-", lambda: self.canvas.adjust_zoom(0.85))
        self._add_action(m_ver, "Centrar molécula", "Ctrl+0", self.canvas.center_view)
        self._add_action(m_ver, "Mostrar / ocultar cuadrícula", None, self._toggle_grid)
        self._add_action(m_ver, "Mostrar / ocultar H en carbonos", None, self._toggle_all_h)

        m_temas = mb.addMenu("Temas")
        for key, data in TEMAS_LQO.items():
            self._add_action(m_temas, data["nombre"], None, lambda _=False, k=key: self._aplicar_tema(k))
        m_temas.addSeparator()
        self._add_action(m_temas, "Personalizar tema…", None, self._abrir_tema_personalizado)

        m_herr = mb.addMenu("Herramientas")
        self._add_action(m_herr, "Consultar nombre IUPAC en PubChem", None, self._consultar_pubchem)
        self._add_action(m_herr, "Tabla periódica rápida…", None, self._open_periodic_table)

        m_ayuda = mb.addMenu("Ayuda")
        self._add_action(m_ayuda, "Atajos de teclado", None, self._mostrar_atajos)
        self._add_action(m_ayuda, "Acerca de LQO", None, self._mostrar_acerca)

    def _add_action(self, menu, text: str, shortcut: Optional[str], slot) -> None:
        act = QAction(text, self)
        if shortcut:
            act.setShortcut(QKeySequence(shortcut))
        act.triggered.connect(slot)
        menu.addAction(act)

    # ---------------- Helpers de UI ----------------
    def _sec(self, text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setObjectName("sectionTitle")
        return lbl

    def _make_tool_btn(self, label: str, checked: bool = False) -> QPushButton:
        b = QPushButton(label)
        b.setCheckable(True)
        b.setChecked(checked)
        self.tool_btn_group.addButton(b)
        return b

    def _set_tool(self, tool: str) -> None:
        self.canvas.tool = tool
        self.statusBar().showMessage(f"Herramienta activa: {tool}", 2500)

    def _set_element(self, symbol: str) -> None:
        self.canvas.active_element = symbol
        self.canvas.tool = "draw"
        self.statusBar().showMessage(f"Átomo seleccionado: {symbol}", 2500)

    def _set_bond(self, order: int, stereo: str) -> None:
        self.canvas.active_bond_order = order
        self.canvas.active_bond_stereo = stereo
        self.canvas.tool = "draw"
        self.statusBar().showMessage(f"Enlace activo: orden {order} {stereo}", 2500)

    def _set_ring(self, ring: str) -> None:
        self.canvas.active_ring = ring
        self.canvas.tool = "ring"
        self.statusBar().showMessage(f"Haz clic en el lienzo o sobre un átomo para añadir {ring}.", 3000)

    def _set_group(self, grp: str) -> None:
        self.canvas.active_group = grp
        self.canvas.tool = "group"
        self.statusBar().showMessage(f"Haz clic en el lienzo o sobre un átomo para añadir {grp}.", 3000)

    def _open_periodic_table(self) -> None:
        dlg = PeriodicTableDialog(self)
        if dlg.exec() and dlg.selected_symbol:
            self._set_element(dlg.selected_symbol)

    def _toggle_grid(self) -> None:
        self.canvas.show_grid = not self.canvas.show_grid
        self.canvas.update()

    def _toggle_all_h(self) -> None:
        self.canvas.show_all_h = not self.canvas.show_all_h
        self.canvas.update()

    # ---------------- Temas ----------------
    def _on_tema_combo(self, idx: int) -> None:
        key = self.cmb_tema.itemData(idx)
        if key:
            self._aplicar_tema(key)

    def _aplicar_tema(self, key: str) -> None:
        if key not in TEMAS_LQO:
            return
        self.theme_key = key
        self.tema_actual = dict(TEMAS_LQO[key])
        self.settings.setValue("theme_key", key)
        self.setStyleSheet(generar_qss(self.tema_actual, self.font_size))
        self.canvas.set_theme(self.tema_actual)
        self.mol3d_widget.set_theme(self.tema_actual)
        self.newman_widget.set_theme(self.tema_actual)
        self.proj_widget.set_theme(self.tema_actual)
        self.spectra_widget.set_theme(self.tema_actual)
        self.mec_widget.set_theme(self.tema_actual)
        self.actualizar_analisis()

    def _abrir_tema_personalizado(self) -> None:
        dlg = CustomThemeDialog(self)
        if dlg.exec():
            self.tema_actual["accent"] = dlg.accent_hex
            self.tema_actual["accent_text"] = dlg.accent_hex
            self.custom_bg_path = dlg.bg_path
            self.font_size = dlg.spin_font.value()
            self.canvas.show_grid = dlg.chk_grid.isChecked()
            self.canvas.set_background_image(dlg.bg_path, dlg.slider_op.value() / 100.0)
            self.settings.setValue("custom_bg_path", dlg.bg_path or "")
            self.settings.setValue("bg_opacity", dlg.slider_op.value() / 100.0)
            self.settings.setValue("font_size", self.font_size)
            self.setStyleSheet(generar_qss(self.tema_actual, self.font_size))
            self.canvas.set_theme(self.tema_actual)
            self.mol3d_widget.set_theme(self.tema_actual)
            self.newman_widget.set_theme(self.tema_actual)
            self.proj_widget.set_theme(self.tema_actual)
            self.spectra_widget.set_theme(self.tema_actual)
            self.mec_widget.set_theme(self.tema_actual)

    # ---------------- Modos: Explora / Practica / Examen ----------------
    def cambiar_modo(self, modo: str) -> None:
        self.modo = modo
        self._pista_visible = False
        self._respuesta_revelada = False
        for k, b in self.mode_buttons.items():
            b.setChecked(k == modo)
        self.exam_box.setVisible(modo == "examen")
        self.btn_hint.setVisible(modo == "practica")
        self.btn_reveal.setVisible(modo == "practica")
        self.actualizar_analisis()

    def _toggle_pista(self) -> None:
        self._pista_visible = not self._pista_visible
        self.actualizar_analisis()

    def _reveal_answer(self) -> None:
        self._respuesta_revelada = True
        self.actualizar_analisis()

    def _verificar_examen(self) -> None:
        if not self._last_summary or not self._last_summary.valido:
            return
        resp = self.input_exam.text().strip().lower()
        if not resp:
            return
        self.intentos_examen += 1
        correctas = {self._last_summary.formula.lower()}
        if self._last_curated:
            correctas.add(self._last_curated["iupac"].lower())
            correctas.add(self._last_curated["comun"].lower())
        if resp in correctas:
            self.aciertos_examen += 1
            self.statusBar().showMessage("¡Correcto! Excelente respuesta.", 4000)
        else:
            esperado = self._last_curated["iupac"] if self._last_curated else self._last_summary.formula
            self.statusBar().showMessage(f"Incorrecto. Respuesta esperada: {esperado}", 6000)
        self.lbl_exam_score.setText(f"Puntos: {self.aciertos_examen} / {self.intentos_examen}")
        self.input_exam.clear()

    # ---------------- Actualización química en vivo (RDKit) ----------------
    def _cargar_smiles_desde_barra(self) -> None:
        sm = self.input_smiles.text().strip()
        if sm:
            if not self.canvas.load_from_smiles(sm):
                QMessageBox.warning(self, "SMILES inválido", "No se pudo interpretar la cadena SMILES ingresada.")

    def actualizar_analisis(self) -> None:
        mol = self.canvas.to_rdkit_mol()
        res = analizar_mol(mol)
        self._last_summary = res
        curada = buscar_curada_por_smiles(res.smiles_canonico) if res.valido else None
        self._last_curated = curada

        if res.valido:
            f_uni = formatear_formula_unicode(res.formula)
            f_html = formatear_formula_html(res.formula)
            self.canvas.set_badge(f"{f_uni} · {res.masa_molar} g/mol")
            if self.input_smiles.text().strip() != res.smiles_canonico and not self.input_smiles.hasFocus():
                self.input_smiles.setText(res.smiles_canonico)
            self.lbl_validacion.setText(f"✅ {res.mensaje}")
            self.lbl_status_chem.setText(f"{f_uni}  ·  {res.masa_molar} g/mol  ·  IDH {res.idh}  ·  {res.mensaje}")
            self.chip_formula.setText(f"Fórmula: <b>{f_html}</b>")
            self.chip_mass.setText(f"Masa: {res.masa_molar} g/mol")
            self.chip_idh.setText(f"IDH: {res.idh}")
            self.chip_rings.setText(f"Anillos: {res.anillos}{' (arom.)' if res.aromatico else ''}")
            self.chip_pol.setText(f"Don/Acep H: {res.donadores_h}/{res.aceptores_h}")

            if self.modo == "practica" and not self._respuesta_revelada:
                self.lbl_iupac.setText("Respuesta oculta (Modo Practica)")
                pista = curada["pista"] if curada else "Cuenta la cadena principal y el grupo funcional de mayor prioridad."
                self.lbl_comun.setText(f"💡 Pista: {pista}" if self._pista_visible else "Pulsa 'Mostrar pista' o 'Revelar respuesta'.")
            elif self.modo == "examen":
                self.lbl_iupac.setText("Modo Examen activo")
                self.lbl_comun.setText("Escribe el nombre IUPAC o la fórmula molecular abajo y pulsa Calificar.")
            elif curada:
                self.lbl_iupac.setText(curada["iupac"])
                self.lbl_comun.setText(f"Común: {curada['comun']}  ·  {curada['familia']}  ·  Eb.: {curada['ebullicion']}\n{curada['nota']}")
            else:
                self.lbl_iupac.setText(f_html)
                self.lbl_comun.setText("Molécula válida verificada con RDKit. Pulsa 'Consultar PubChem' (requiere internet) para obtener el nombre IUPAC oficial.")

            self.lbl_props.setText(
                f"Fórmula: {f_uni}\n"
                f"Masa molar: {res.masa_molar} g/mol\n"
                f"Masa exacta: {res.masa_exacta} u\n"
                f"Átomos pesados: {res.atomos_pesados} · Anillos: {res.anillos}\n"
                f"Donadores H: {res.donadores_h} · Aceptores H: {res.aceptores_h}\n"
                f"LogP (RDKit): {res.logp}"
            )
            grupos_txt = ", ".join(res.grupos) if res.grupos else "Ninguno destacado (alcano/simple)"
            quir_txt = ", ".join([f"C{i+1} ({r})" for i, r in res.centros_quirales]) if res.centros_quirales else "Sin centros quirales detectados"
            self.lbl_grupos.setText(f"Grupos: {grupos_txt}\nQuiralidad: {quir_txt}")
            self.txt_smiles_out.setPlainText(f"SMILES: {res.smiles_canonico}\nInChIKey: {res.inchi_key}")

            self.tbl_atomos.setRowCount(len(res.atomos))
            for row, a in enumerate(res.atomos):
                self.tbl_atomos.setItem(row, 0, QTableWidgetItem(str(a.idx)))
                self.tbl_atomos.setItem(row, 1, QTableWidgetItem(a.simbolo))
                self.tbl_atomos.setItem(row, 2, QTableWidgetItem(a.hibridacion))
                self.tbl_atomos.setItem(row, 3, QTableWidgetItem(str(a.hidrogenos)))
                self.tbl_atomos.setItem(row, 4, QTableWidgetItem(str(a.carga)))
            self.tbl_atomos.resizeColumnsToContents()

            if self.svg_widget is not None and mol is not None:
                try:
                    svg = renderizar_svg_rdkit(mol, oscuro=bool(self.tema_actual.get("dark", True)))
                    self.svg_widget.load(QByteArray(svg.encode("utf-8")))
                except Exception:
                    pass
            self.mol3d_widget.set_molecule(mol)
            self.spectra_widget.set_molecule(mol)
            self.lbl_sp_diag.setText(resumen_diagnostico_espectros(mol))
            self._refrescar_tabla_picos()
            self._actualizar_lista_newman(mol)
            self._actualizar_panel_isomeros(mol)
        else:
            self.mol3d_widget.set_molecule(None)
            self.spectra_widget.set_molecule(None)
            self.lbl_sp_diag.setText("Dibuja una estructura válida para detectar sus señales.")
            self._refrescar_tabla_picos()
            self._actualizar_lista_newman(None)
            self._actualizar_panel_isomeros(None)
            self.canvas.set_badge("Estructura incompleta")
            self.lbl_validacion.setText(f"⚠️ {res.mensaje}")
            self.lbl_status_chem.setText(res.mensaje)
            self.lbl_iupac.setText("—")
            self.lbl_comun.setText(res.mensaje)
            self.chip_formula.setText("Fórmula: —")
            self.chip_mass.setText("Masa: —")
            self.chip_idh.setText("IDH: —")
            self.chip_rings.setText("Anillos: —")
            self.chip_pol.setText("Don/Acep H: —")

    # ---------------- Controles 3D, Newman y Mecanismos Animados ----------------
    def _set_3d_style(self, mode: str) -> None:
        self.mol3d_widget.style_mode = mode
        self.mol3d_widget.update()

    def _toggle_3d_h(self) -> None:
        self.mol3d_widget.show_h = self.btn_3d_h.isChecked()
        self.mol3d_widget.update()

    def _toggle_3d_spin(self) -> None:
        self.mol3d_widget.auto_rotate = self.btn_3d_spin.isChecked()

    def _set_newman_angle(self, deg: int) -> None:
        self.newman_widget.angle_deg = float(deg)
        self.newman_widget.update()

    def _sync_newman_slider(self, deg: int) -> None:
        self.slider_nw.blockSignals(True)
        self.slider_nw.setValue(deg % 361)
        self.slider_nw.blockSignals(False)

    def _snap_newman(self, deg: int) -> None:
        self.newman_widget.chair_mode = False
        self.btn_nw_chair.setChecked(False)
        self.slider_nw.setValue(deg)
        self.newman_widget.angle_deg = float(deg)
        self.newman_widget.update()

    def _toggle_newman_anim(self) -> None:
        self.newman_widget.animating = self.btn_nw_anim.isChecked()

    def _toggle_newman_chair(self) -> None:
        self.newman_widget.chair_mode = self.btn_nw_chair.isChecked()
        self.newman_widget.update()

    def _set_proj_mode(self, mode: str) -> None:
        self.proj_widget.set_mode(mode)
        self.cmb_fischer.setVisible(mode == "fischer")

    def _set_spectrum_mode(self, mode: str) -> None:
        self.spectra_widget.set_mode(mode)
        self._refrescar_tabla_picos()

    def _actualizar_lista_newman(self, mol) -> None:
        bonds = list_newman_bonds(mol)
        self.cmb_nw_bond.blockSignals(True)
        self.cmb_nw_bond.clear()
        if bonds:
            for b_idx, lbl in bonds:
                self.cmb_nw_bond.addItem(lbl, b_idx)
        else:
            self.cmb_nw_bond.addItem("Sin enlace C(sp³)–C(sp³) acíclico", -1)
        self.cmb_nw_bond.blockSignals(False)

    def _detectar_newman(self) -> None:
        mol = self.canvas.to_rdkit_mol()
        b_idx = self.cmb_nw_bond.currentData()
        ok, msg = self.newman_widget.detect_from_mol(mol, b_idx if isinstance(b_idx, int) and b_idx >= 0 else None)
        if ok:
            self.btn_nw_chair.setChecked(False)
            self.statusBar().showMessage(f"Newman actualizado — {msg}", 4500)
        else:
            QMessageBox.information(self, "Proyección de Newman", msg)

    def _on_nw_bond_changed(self, _idx: int) -> None:
        b_idx = self.cmb_nw_bond.currentData()
        if isinstance(b_idx, int) and b_idx >= 0:
            self.newman_widget.detect_from_mol(self.canvas.to_rdkit_mol(), b_idx)

    def _detectar_espectros(self) -> None:
        mol = self.canvas.to_rdkit_mol()
        self.spectra_widget.set_molecule(mol)
        diag = resumen_diagnostico_espectros(mol)
        self.lbl_sp_diag.setText(diag)
        self._refrescar_tabla_picos()
        self.statusBar().showMessage(diag, 4500)

    def _actualizar_panel_isomeros(self, mol) -> None:
        info = analizar_isomeros(mol)
        if not info.get("valido"):
            self.txt_isomeros.setHtml(f"<i>{info.get('resumen', '')}</i>")
            return
        def _li(items):
            return "".join(f"<li>{x}</li>" for x in items)
        self.txt_isomeros.setHtml(
            f"<p><b>Resumen:</b> {info['resumen']}</p>"
            f"<p><b>1. Isómeros constitucionales (estructurales):</b></p><ul>{_li(info['constitucionales'])}</ul>"
            f"<p><b>2. Isómeros espaciales (estereoisómeros R/S, E/Z, cis/trans):</b></p><ul>{_li(info['espaciales'])}</ul>"
            f"<p><b>3. Isómeros conformacionales (Newman / Silla):</b></p><ul>{_li(info['conformacionales'])}</ul>"
            f"<p><b>4. Tautomería:</b></p><ul>{_li(info['tautomeria'])}</ul>"
        )

    def _ir_a_proyeccion(self, cual: str) -> None:
        self.right_tabs.setCurrentIndex(self.tab_proj_idx)
        if cual == "newman":
            self.sub_proj.setCurrentIndex(self.tab_nw_idx)
        else:
            self.sub_proj.setCurrentIndex(self.tab_fi_idx)
            self._set_proj_mode("fischer")

    def _usar_lienzo_en_reaccion(self) -> None:
        if not self._last_summary or not self._last_summary.valido:
            QMessageBox.information(self, "Reacciones", "Primero dibuja una estructura válida en el lienzo.")
            return
        sm = self._last_summary.smiles_canonico
        nombre = self._last_curated["iupac"] if self._last_curated else formatear_formula_unicode(self._last_summary.formula)
        etq = f"[Lienzo] {nombre}"
        idx = self.cmb_rxn_sub.findData(sm)
        if idx >= 0:
            self.cmb_rxn_sub.setCurrentIndex(idx)
        else:
            self.cmb_rxn_sub.insertItem(0, etq, sm)
            self.cmb_rxn_sub.setCurrentIndex(0)
        self._ejecutar_prediccion_reaccion()

    def _ejecutar_prediccion_reaccion(self) -> None:
        sub_sm = self.cmb_rxn_sub.currentData() or ""
        reag_k = self.cmb_rxn_reag.currentData() or ""
        res = predecir_reaccion(sub_sm, reag_k)
        self._last_rxn_result = res
        estado = "ℹ️ No hay reacción directa" if res.get("sin_reaccion") else "✅ Reacción prevista"
        self.txt_rxn_res.setHtml(
            f"<p><b>{estado}</b></p>"
            f"<p><b>{self.cmb_rxn_sub.currentText()}</b> + <b>{self.cmb_rxn_reag.currentText()}</b> →</p>"
            f"<p><b>Producto:</b> {res.get('producto_nombre', '—')}<br>"
            f"<b>Subproducto(s):</b> {res.get('subproductos', '—')}<br>"
            f"<b>Mecanismo:</b> {res.get('mecanismo', '—')}</p>"
            f"<p><b>Explicación (Wade / Bruice):</b> {res.get('explicacion', '')}</p>"
        )

    def _cargar_producto_reaccion(self) -> None:
        if self._last_rxn_result and self._last_rxn_result.get("producto_smiles"):
            self.canvas.load_from_smiles(self._last_rxn_result["producto_smiles"])

    def _abrir_mecanismo_de_reaccion(self) -> None:
        if not self._last_rxn_result:
            return
        target_id = self._last_rxn_result.get("mec_id")
        if not target_id:
            QMessageBox.information(self, "Mecanismo", "Esta combinación no tiene un mecanismo animado asociado (ej. solvente inerte o incompatible).")
            return
        for i, m in enumerate(self.mecanismos):
            if m.get("id") == target_id:
                self.cmb_mec.setCurrentIndex(i)
                self.right_tabs.setCurrentIndex(self.tab_mec_idx)
                return

    def _refrescar_tabla_picos(self) -> None:
        md = self.spectra_widget.mode
        peaks = self.spectra_widget.data.get(md, [])
        self.tbl_peaks.setRowCount(len(peaks))
        for r, pk in enumerate(peaks):
            if md == "ir":
                pos = f"{pk['x']} cm⁻¹"
                det = pk.get("desc", "")
            elif md == "hnmr":
                pos = f"{pk['x']:.2f} ppm"
                det = f"{pk.get('mult', '')} · {pk.get('h', 1)}H"
            elif md == "cnmr":
                pos = f"{pk['x']:.1f} ppm"
                det = f"Int. rel. {int(pk.get('int', 0.5) * 100)}%"
            elif md == "ms":
                pos = f"m/z {pk['x']}"
                det = f"Abund. {int(pk.get('int', 0) * 100)}%"
            else:
                pos = f"{pk['x']} nm"
                det = pk.get("desc", "")
            self.tbl_peaks.setItem(r, 0, QTableWidgetItem(pos))
            self.tbl_peaks.setItem(r, 1, QTableWidgetItem(str(pk.get("lbl", ""))))
            self.tbl_peaks.setItem(r, 2, QTableWidgetItem(det))
        self.tbl_peaks.resizeColumnsToContents()

    def _exportar_espectro_png(self) -> None:
        ruta, _ = QFileDialog.getSaveFileName(self, "Exportar espectro PNG", f"espectro_{self.spectra_widget.mode}.png", "Imagen PNG (*.png)")
        if ruta and self.spectra_widget.export_png(ruta):
            self.statusBar().showMessage(f"Espectro exportado: {Path(ruta).name}", 4000)

    # ---------------- Retos aleatorios de Síntesis ----------------
    def _normalizar_texto(self, txt: str) -> str:
        sin_acentos = "".join(c for c in unicodedata.normalize("NFD", txt.lower().strip()) if unicodedata.category(c) != "Mn")
        return sin_acentos.replace("  ", " ")

    def _nuevo_reto_sintesis(self) -> None:
        filtro = self.cmb_syn_diff.currentText()
        pool = [r for r in RETOS_SINTESIS if filtro == "Todas" or r["dificultad"] == filtro]
        if not pool:
            pool = list(RETOS_SINTESIS)
        candidatos = [r for r in pool if self._syn_actual is None or r["id"] != self._syn_actual["id"]]
        reto = random.choice(candidatos or pool)
        self._syn_actual = reto
        self.lbl_syn_card.setText(
            f"[{reto['dificultad']}] {reto['titulo']}\n"
            f"Sustrato: {reto['sustrato_nombre']}  ({reto['sustrato_smiles']})\n"
            f"Objetivo: sintetizar un producto de fórmula/estructura cargable abajo →"
        )
        self.cmb_syn_mec.clear()
        ops_mec = list(reto["opciones_mecanismo"])
        random.shuffle(ops_mec)
        self.cmb_syn_mec.addItems(ops_mec)

        self.cmb_syn_reag.clear()
        ops_rg = list(reto["opciones_reactivos"])
        random.shuffle(ops_rg)
        self.cmb_syn_reag.addItems(ops_rg)

        self.input_syn_name.clear()
        self.txt_syn_fb.setHtml(
            "<i>Elige el mecanismo, los reactivos y escribe el nombre del producto esperado. "
            "Puedes cargar el sustrato o el producto en el lienzo para ver su 3D y espectros.</i>"
        )

    def _cargar_smiles_sintesis(self, cual: str) -> None:
        if not self._syn_actual:
            return
        sm = self._syn_actual["sustrato_smiles"] if cual == "sustrato" else self._syn_actual["producto_smiles"]
        self.canvas.load_from_smiles(sm)

    def _mostrar_pista_sintesis(self) -> None:
        if self._syn_actual:
            self.txt_syn_fb.setHtml(f"<b>Pista:</b> {self._syn_actual['pista']}")

    def _calificar_reto_sintesis(self) -> None:
        if not self._syn_actual:
            return
        r = self._syn_actual
        ok_mec = self.cmb_syn_mec.currentText() == r["mecanismo_correcto"]
        ok_rg = self.cmb_syn_reag.currentText() == r["reactivos_correctos"]
        resp_nom = self._normalizar_texto(self.input_syn_name.text())
        aceptados = {self._normalizar_texto(x) for x in r["nombres_aceptados"]}
        ok_nom = bool(resp_nom) and resp_nom in aceptados

        self.syn_total += 1
        todo_ok = ok_mec and ok_rg and ok_nom
        if todo_ok:
            self.syn_score += 1
            self.syn_streak += 1
        else:
            self.syn_streak = 0
        self.lbl_syn_score.setText(f"Aciertos: {self.syn_score}/{self.syn_total} · Racha: {self.syn_streak}")

        m_ic = "✅" if ok_mec else "❌"
        r_ic = "✅" if ok_rg else "❌"
        n_ic = "✅" if ok_nom else "❌"
        self.txt_syn_fb.setHtml(
            f"<p><b>{'¡Excelente, síntesis perfecta!' if todo_ok else 'Revisa tus respuestas:'}</b></p>"
            f"<p>{m_ic} <b>Mecanismo:</b> {r['mecanismo_correcto']}<br>"
            f"{r_ic} <b>Reactivos:</b> {r['reactivos_correctos']}<br>"
            f"{n_ic} <b>Producto:</b> {r['producto_nombre']}</p>"
            f"<p><b>Explicación:</b> {r['explicacion']}</p>"
        )

    def _abrir_mecanismo_del_reto(self) -> None:
        if not self._syn_actual:
            return
        target_id = self._syn_actual.get("mec_id")
        for i, m in enumerate(self.mecanismos):
            if m.get("id") == target_id:
                self.cmb_mec.setCurrentIndex(i)
                self.right_tabs.setCurrentIndex(self.tab_mec_idx)
                return

    def _calc_estereo(self, n: int) -> None:
        self.lbl_iso_res.setText(f"2^{n} = {2 ** n} estereoisómeros máx.")

    def _calc_yield(self) -> None:
        teo = self.sp_teo.value()
        pct = (self.sp_real.value() / teo) * 100.0 if teo > 0 else 0.0
        self.lbl_yld_res.setText(f"{pct:.1f}%")

    def _on_mec_changed(self, idx: int) -> None:
        self.mec_step_idx = 0
        self._mostrar_mecanismo(idx)

    def _mec_prev_step(self) -> None:
        idx = self.cmb_mec.currentIndex()
        if 0 <= idx < len(self.mecanismos):
            pasos = self.mecanismos[idx].get("pasos", [])
            if pasos:
                self.mec_step_idx = (self.mec_step_idx - 1) % len(pasos)
                self._mostrar_mecanismo(idx)

    def _mec_next_step(self) -> None:
        idx = self.cmb_mec.currentIndex()
        if 0 <= idx < len(self.mecanismos):
            pasos = self.mecanismos[idx].get("pasos", [])
            if pasos:
                self.mec_step_idx = (self.mec_step_idx + 1) % len(pasos)
                self._mostrar_mecanismo(idx)

    def _toggle_mec_play(self) -> None:
        if self.btn_mec_play.isChecked():
            self._mec_auto_timer.start()
        else:
            self._mec_auto_timer.stop()

    def _on_mec_slider_changed(self, val: int) -> None:
        idx = self.cmb_mec.currentIndex()
        if 0 <= idx < len(self.mecanismos):
            self.mec_step_idx = val
            self._mostrar_mecanismo(idx)

    def _mostrar_mecanismo(self, idx: int) -> None:
        if 0 <= idx < len(self.mecanismos):
            m = self.mecanismos[idx]
            pasos = m.get("pasos", [])
            step_html = ""
            if pasos and isinstance(pasos[0], dict):
                self.mec_step_idx = max(0, min(self.mec_step_idx, len(pasos) - 1))
                st = pasos[self.mec_step_idx]
                self.mec_widget.set_step(st)
                self.slider_mec_step.blockSignals(True)
                self.slider_mec_step.setRange(0, max(0, len(pasos) - 1))
                self.slider_mec_step.setValue(self.mec_step_idx)
                self.slider_mec_step.blockSignals(False)
                rol = st.get("rol", "")
                rol_txt = f" · {rol}" if rol else ""
                self.lbl_mec_page.setText(f"Página {self.mec_step_idx + 1} / {len(pasos)}{rol_txt}")
                step_html = (
                    f"<p style='margin:4px 0'><b>Paso {self.mec_step_idx + 1}/{len(pasos)}: "
                    f"{st.get('titulo', '')}</b>"
                    f"{(' <i>[' + rol + ']</i>') if rol else ''}<br>{st.get('texto', '')}</p>"
                )
            else:
                self.mec_widget.set_step({})
                self.slider_mec_step.blockSignals(True)
                self.slider_mec_step.setRange(0, 0)
                self.slider_mec_step.setValue(0)
                self.slider_mec_step.blockSignals(False)
                self.lbl_mec_page.setText("Página 1 / 1")
                step_html = "<p>" + "<br>".join(str(p) for p in pasos) + "</p>"
            self.txt_mec.setHtml(
                f"<b>{m.get('nombre', '')}</b>"
                f"{step_html}"
                f"<p style='margin:2px 0'><b>Cinética:</b> {m.get('cinetica', '—')} · "
                f"<b>Estéreo:</b> {m.get('estereo', '—')}</p>"
                f"<p style='margin:2px 0'><b>Condiciones:</b> {m.get('condiciones', '—')}</p>"
                f"<p style='margin:2px 0'><b>Ejemplo:</b> <code>{m.get('ejemplo', '')}</code></p>"
            )

    def _mostrar_tabla_sne(self) -> None:
        dlg = QDialog(self)
        dlg.setWindowTitle("Tabla comparativa rápida: SN1 vs SN2 vs E1 vs E2")
        dlg.resize(620, 260)
        lay = QVBoxLayout(dlg)
        tbl = QTableWidget(4, 5)
        tbl.setHorizontalHeaderLabels(["Sustrato", "Nu⁻ débil / prótico", "Nu⁻ fuerte / aprótico", "Base fuerte pequeña", "Base voluminosa"])
        filas = [
            ("Metílico (CH₃–X)", "No reacciona", "SN2", "SN2", "SN2"),
            ("Primario (1°)", "Muy lenta", "SN2", "SN2 (E2 con Δ)", "E2 (Hofmann)"),
            ("Secundario (2°)", "SN1 / E1 (lenta)", "SN2", "E2 (Zaitsev)", "E2 (Hofmann)"),
            ("Terciario (3°)", "SN1 / E1", "E2 (no SN2)", "E2 (Zaitsev)", "E2 (Hofmann)"),
        ]
        for r, vals in enumerate(filas):
            for c, v in enumerate(vals):
                tbl.setItem(r, c, QTableWidgetItem(v))
        tbl.resizeColumnsToContents()
        tbl.horizontalHeader().setStretchLastSection(True)
        lay.addWidget(tbl)
        dlg.exec()

    def _render_flashcard(self) -> None:
        q, a = FLASHCARDS[self.flash_idx]
        self.lbl_flash.setText(f"Respuesta: {a}" if self.flash_show_back else f"Pregunta ({self.flash_idx+1}/{len(FLASHCARDS)}): {q}")

    def _flip_flashcard(self) -> None:
        self.flash_show_back = not self.flash_show_back
        self._render_flashcard()

    def _next_flashcard(self) -> None:
        self.flash_idx = (self.flash_idx + 1) % len(FLASHCARDS)
        self.flash_show_back = False
        self._render_flashcard()

    def _calc_idh(self) -> None:
        idh = calcular_idh_desde_formula(self.sp_c.value(), self.sp_h.value(), self.sp_n.value(), self.sp_x.value())
        self.lbl_idh_res.setText(f"IDH = {idh:.1f}")

    # ---------------- PubChem & Archivos ----------------
    def _consultar_pubchem(self) -> None:
        if not self._last_summary or not self._last_summary.valido:
            QMessageBox.information(self, "PubChem", "Primero dibuja una estructura válida.")
            return
        nombre, err = consultar_pubchem_por_smiles(self._last_summary.smiles_canonico)
        if err:
            QMessageBox.warning(self, "PubChem (en línea)", err)
        else:
            QMessageBox.information(self, "PubChem IUPAC", f"Nombre IUPAC (PubChem):\n{nombre}")

    def dialogo_abrir(self) -> None:
        ruta, _ = QFileDialog.getOpenFileName(self, "Abrir proyecto LQO", "", "Proyectos LQO (*.lqo)")
        if ruta:
            self.abrir_lqo(Path(ruta))

    def abrir_lqo(self, ruta: Path) -> None:
        try:
            datos = json.loads(ruta.read_text(encoding="utf-8"))
            if "atoms" in datos:
                self.canvas.load_dict(datos)
            elif datos.get("smiles"):
                self.canvas.load_from_smiles(datos["smiles"])
            self.archivo_actual = ruta
            self.statusBar().showMessage(f"Abierto: {ruta.name}", 4000)
        except Exception as exc:
            QMessageBox.warning(self, "Error al abrir", f"No se pudo leer {ruta.name}: {exc}")

    def dialogo_guardar(self, guardar_como: bool = False) -> None:
        ruta = None if guardar_como else self.archivo_actual
        if ruta is None:
            sel, _ = QFileDialog.getSaveFileName(self, "Guardar proyecto LQO", "molecula.lqo", "Proyectos LQO (*.lqo)")
            if not sel:
                return
            ruta = Path(sel)
        datos = {
            "app": "LQO",
            "version": 2,
            "smiles": self._last_summary.smiles_canonico if self._last_summary else "",
            **self.canvas.to_dict(),
        }
        ruta.write_text(json.dumps(datos, indent=2, ensure_ascii=False), encoding="utf-8")
        self.archivo_actual = ruta
        self.statusBar().showMessage(f"Guardado: {ruta.name}", 4000)

    def importar_mol(self) -> None:
        ruta, _ = QFileDialog.getOpenFileName(self, "Importar archivo .mol", "", "MDL Molfile (*.mol)")
        if ruta:
            mol = importar_mol_file(ruta)
            if mol is not None:
                self.canvas.load_from_rdkit_mol(mol)
            else:
                QMessageBox.warning(self, "Error .mol", "No se pudo leer el archivo .mol.")

    def exportar_mol(self) -> None:
        mol = self.canvas.to_rdkit_mol()
        if mol is None:
            return
        ruta, _ = QFileDialog.getSaveFileName(self, "Exportar .mol", "molecula.mol", "MDL Molfile (*.mol)")
        if ruta:
            try:
                exportar_mol_file(mol, ruta)
                self.statusBar().showMessage(f"Exportado: {Path(ruta).name}", 4000)
            except Exception as exc:
                QMessageBox.warning(self, "Error al exportar .mol", str(exc))

    def exportar_png(self) -> None:
        ruta, _ = QFileDialog.getSaveFileName(self, "Exportar PNG", "estructura.png", "Imagen PNG (*.png)")
        if ruta and self.canvas.export_png(ruta):
            self.statusBar().showMessage(f"PNG exportado: {Path(ruta).name}", 4000)

    def exportar_svg(self) -> None:
        ruta, _ = QFileDialog.getSaveFileName(self, "Exportar SVG", "estructura.svg", "Gráfico SVG (*.svg)")
        if ruta:
            if self.canvas.export_svg(ruta):
                self.statusBar().showMessage(f"SVG exportado: {Path(ruta).name}", 4000)
            else:
                QMessageBox.warning(self, "SVG", "Exportación SVG no disponible en este entorno.")

    def _mostrar_atajos(self) -> None:
        QMessageBox.information(
            self,
            "Atajos de Windows",
            "Ctrl+N: Nuevo lienzo\nCtrl+O: Abrir .lqo\nCtrl+S: Guardar .lqo\n"
            "Ctrl+Shift+S: Guardar como\nCtrl+Z / Ctrl+Y: Deshacer / Rehacer\n"
            "Supr: Borrar átomo seleccionado\nRueda del ratón: Zoom\nClic derecho/medio + arrastrar: Mover vista",
        )

    def _mostrar_acerca(self) -> None:
        QMessageBox.information(
            self,
            "Acerca de LQO",
            "LQO - Little- Química Orgánica\nESIQIE · IPN\n\n"
            "Software gratuito, didáctico y en español.\n"
            "Motor químico: RDKit (sin datos inventados por IA).\n"
            "Creado por: Kevin Ricardo Ramírez",
        )

    def closeEvent(self, event) -> None:
        for attr in ("_mec_auto_timer",):
            t = getattr(self, attr, None)
            if t is not None:
                t.stop()
        for w_name in ("mec_widget", "mol3d_widget", "newman_widget"):
            w = getattr(self, w_name, None)
            if w is not None and hasattr(w, "_timer"):
                w._timer.stop()
        super().closeEvent(event)

# ==================== 6. PUNTO DE ENTRADA ====================

def resolver_ruta_recurso(relativa: str) -> Path:
    """Funciona tanto en desarrollo como dentro del ejecutable PyInstaller."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / relativa


def crear_icono_temporal() -> QIcon:
    """Genera un icono temporal LQO si icon.ico / icon.png aún no existen."""
    pix = QPixmap(256, 256)
    pix.fill(QColor("#1e0b3a"))
    painter = QPainter(pix)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setPen(QPen(QColor("#34d399"), 10))
    painter.setBrush(Qt.NoBrush)
    painter.drawRoundedRect(14, 14, 228, 228, 42, 42)
    painter.setPen(QColor("#ffffff"))
    painter.setFont(QFont("Segoe UI", 72, QFont.Bold))
    painter.drawText(pix.rect(), Qt.AlignCenter, "LQO")
    painter.end()
    return QIcon(pix)


def cargar_icono_app() -> tuple[QIcon, bool]:
    for rel in ("assets/icon.ico", "icon.ico", "assets/icon.png", "icon.png"):
        p = resolver_ruta_recurso(rel)
        if p.exists():
            return QIcon(str(p)), True
    return crear_icono_temporal(), False


def configurar_id_barra_tareas() -> None:
    if sys.platform == "win32":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("LQO.QuimicaOrganica.1")
        except Exception:
            pass


def main() -> int:
    configurar_id_barra_tareas()
    app = QApplication(sys.argv)
    app.setApplicationName("LQO")
    app.setOrganizationName("LQO Didáctica")

    icono, personalizado = cargar_icono_app()
    app.setWindowIcon(icono)

    archivo_inicial = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].endswith(".lqo") else None
    ventana = LQOMainWindow(
        icono_personalizado=personalizado,
        archivo_inicial=archivo_inicial,
        app_icon=icono,
    )
    ventana.setWindowIcon(icono)
    ventana.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
