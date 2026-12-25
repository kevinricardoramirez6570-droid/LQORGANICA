"""Permite agregar nuevos mecanismos colocando archivos .json en lqo/data/mechanisms/."""
import json
from pathlib import Path
from typing import Any


def cargar_mecanismos_extra(carpeta: Path) -> list[dict[str, Any]]:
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
