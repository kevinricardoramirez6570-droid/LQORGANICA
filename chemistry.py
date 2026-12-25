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
