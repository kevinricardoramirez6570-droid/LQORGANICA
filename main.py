"""Punto de entrada modular de LQO (para uso con la carpeta lqo/)."""
import ctypes
import sys
from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import QApplication
from lqo.ui.main_window import LQOMainWindow


def resolver_ruta_recurso(relativa: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / relativa


def crear_icono_temporal() -> QIcon:
    pix = QPixmap(256, 256)
    pix.fill(QColor("#1e0b3a"))
    painter = QPainter(pix)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setPen(QColor("#34d399"))
    painter.setBrush(Qt.NoBrush)
    painter.drawRoundedRect(12, 12, 232, 232, 42, 42)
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


def main() -> int:
    if sys.platform == "win32":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("LQO.QuimicaOrganica.1")
        except Exception:
            pass
    app = QApplication(sys.argv)
    app.setApplicationName("LQO")
    app.setOrganizationName("LQO Didáctica")
    icono, personalizado = cargar_icono_app()
    app.setWindowIcon(icono)
    archivo_inicial = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].endswith(".lqo") else None
    ventana = LQOMainWindow(icono_personalizado=personalizado, archivo_inicial=archivo_inicial, app_icon=icono)
    ventana.setWindowIcon(icono)
    ventana.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
