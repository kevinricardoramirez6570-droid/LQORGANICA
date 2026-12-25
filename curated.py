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
