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
