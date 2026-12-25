"""Convierte icon.png a assets/icon.ico (16–256 px) y genera marcas de agua BMP para Inno Setup."""
from pathlib import Path
from PIL import Image, ImageDraw

TAMANOS = [(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]


def _recortar_margen_blanco(img: Image.Image) -> Image.Image:
    rgba = img.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()
    top_cut = 0
    for y in range(int(h * 0.08)):
        vals = [(px[x, y][0] + px[x, y][1] + px[x, y][2]) / 3 for x in range(0, w, max(1, w // 60))]
        if sum(vals) / len(vals) > 218:
            top_cut = y + 1
        else:
            break
    if 0 < top_cut < int(h * 0.08):
        rgba = rgba.crop((0, top_cut, w, h))
        w, h = rgba.size
        px = rgba.load()

    min_x, min_y, max_x, max_y = w, h, 0, 0
    encontrado = False
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < 20 or (r > 232 and g > 226 and b > 220):
                continue
            if x < min_x: min_x = x
            if y < min_y: min_y = y
            if x > max_x: max_x = x
            if y > max_y: max_y = y
            encontrado = True
    if not encontrado or (max_x - min_x) <= w * 0.45 or (max_y - min_y) <= h * 0.45:
        return rgba
    return rgba.crop((min_x, min_y, max_x + 1, max_y + 1))


def generar_wizard_bmps(cuadro: Image.Image, assets_dir: Path) -> None:
    wiz = Image.new("RGB", (164, 314), (11, 24, 23))
    wd = ImageDraw.Draw(wiz)
    for yy in range(314):
        t = yy / 313.0
        r = int(11 + 20 * t)
        g = int(28 - 10 * t)
        b = int(27 + 28 * t)
        wd.line([(0, yy), (163, yy)], fill=(r, g, b))
    wd.rectangle([0, 0, 3, 313], fill=(16, 185, 129))
    wiz_rgba = wiz.convert("RGBA")
    wm = cuadro.resize((180, 180), Image.Resampling.LANCZOS)
    wm.putalpha(wm.split()[3].point(lambda a: int(a * 0.14)))
    wiz_rgba.alpha_composite(wm, (-8, 130))
    wiz_rgba.alpha_composite(cuadro.resize((118, 118), Image.Resampling.LANCZOS), (23, 52))
    wd2 = ImageDraw.Draw(wiz_rgba)
    wd2.text((64, 192), "LQO", fill=(236, 253, 245, 255))
    wd2.text((19, 212), "Quimica Organica", fill=(52, 211, 153, 255))
    wd2.text((40, 232), "ESIQIE - IPN", fill=(148, 181, 176, 255))
    wiz_rgba.convert("RGB").save(assets_dir / "wizard.bmp", format="BMP")

    small_bg = Image.new("RGBA", (55, 55), (13, 26, 25, 255))
    small_bg.alpha_composite(cuadro.resize((49, 49), Image.Resampling.LANCZOS), (3, 3))
    small_bg.convert("RGB").save(assets_dir / "wizard_small.bmp", format="BMP")


def convertir_icono() -> None:
    raiz = Path(__file__).resolve().parent.parent
    origen = raiz / "assets" / "icon.png"
    if not origen.exists():
        origen = raiz / "icon.png"
    destino = raiz / "assets" / "icon.ico"

    if not origen.exists():
        raise FileNotFoundError(
            f"No se encontró icon.png en {raiz / 'assets'} ni en {raiz}."
        )

    img = _recortar_margen_blanco(Image.open(origen))
    lado = max(img.size)
    cuadro = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
    cuadro.paste(img, ((lado - img.width) // 2, (lado - img.height) // 2), img)

    destino.parent.mkdir(parents=True, exist_ok=True)
    cuadro.save(destino, format="ICO", sizes=TAMANOS)
    generar_wizard_bmps(cuadro, destino.parent)
    print(f"OK: Icono y marcas de agua generados en {destino.parent}")


if __name__ == "__main__":
    convertir_icono()
