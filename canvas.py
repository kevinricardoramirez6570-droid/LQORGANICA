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
