# LQO - Little- Química Orgánica (Windows 10/11)

## Método MÁS FÁCIL en GitHub (sin arrastrar carpetas)
Crea un repositorio nuevo vacío en GitHub y sube **SOLO estos 5 archivos sueltos** (en la raíz):
1. `LQO.py` *(toda la app completa en 1 solo archivo)*
2. `requirements.txt`
3. `LQO.spec`
4. `installer.iss`
5. `icon.png` *(tu logo oficial del benceno)*

Después crea `.github/workflows/build-windows.yml` pegando el contenido de ese archivo y pulsa **Commit changes**.
GitHub Actions:
- Recorta los márgenes blancos de `icon.png` y genera `assets/icon.ico` (16–256 px) junto con las marcas de agua `assets/wizard.bmp` y `assets/wizard_small.bmp` para el instalador.
- Verifica la sintaxis de `LQO.py` (con 30 mecanismos animados, Isómeros, Reacciones, detección en Newman/Espectros y subíndices reales).
- Compila `LQO.exe` y el instalador `LQO-Setup.exe` copiando `assets/icon.ico` directamente a `{app}/assets/` para que el acceso directo del Escritorio siempre muestre tu logo.
- Sube ambos en **Actions → Artifacts**.

**Creado por: Kevin Ricardo Ramírez · ESIQIE · IPN**
