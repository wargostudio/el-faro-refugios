"""Genera las imágenes para compartir (WhatsApp, Facebook, etc.) en assets/og/.

Cada página tiene una tarjeta JPG de 1200x630: su foto de portada con el logo
de Refugios de Montaña y el nombre de la sección. Se dibujan con Chrome en modo
headless para usar las mismas tipografías del sitio, y se pasan a JPG con Pillow.

Uso (necesita Pillow y Google Chrome instalados):
    python3 _build/og_images.py
Volver a correrlo cuando cambie la foto ("image" en el META de una página).
"""
import json
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PAGES = ROOT / "_build" / "pages"
OUT = ROOT / "assets" / "og"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

LABELS = {
    "index": "Cabañas de piedra y madera",
    "cabanas": "Las cabañas",
    "cabana-zinnia": "Cabaña Zinnia",
    "cabana-la-julieta": "Cabaña La Julieta",
    "cabana-buena-vista": "Cabaña Buena Vista",
    "cabana-latitud-28": "Latitud 28 · Latitud Loft",
    "cabana-mil-grullas-1": "Mil Grullas 1",
    "cabana-mil-grullas-2": "Mil Grullas 2",
    "galeria": "Galería de fotos",
    "termas": "Termas del Sol",
    "como-llegar": "Cómo llegar",
    "contacto": "Contacto y reservas",
    "preguntas": "Preguntas frecuentes",
}

TEMPLATE = """<!DOCTYPE html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Gilda+Display&family=Kumbh+Sans:wght@300;400&display=swap" rel="stylesheet">
<style>
  html,body{{margin:0;width:1200px;height:630px;overflow:hidden;background:#1e4b51}}
  .bg{{position:absolute;inset:0;background:url('{img}') center/cover no-repeat}}
  .shade{{position:absolute;inset:0;background:
    linear-gradient(to top, rgba(14,42,47,.88) 0%, rgba(14,42,47,.45) 38%, rgba(14,42,47,0) 62%),
    linear-gradient(to bottom, rgba(14,42,47,.35), rgba(14,42,47,0) 30%)}}
  .brand{{position:absolute;left:64px;bottom:58px;display:flex;align-items:center;gap:26px;color:#fff}}
  .brand svg{{width:118px;height:59px;color:#e8ddca}}
  .txt small{{display:block;font:400 15px/1 'Kumbh Sans',sans-serif;letter-spacing:.34em;text-transform:uppercase;color:#e8ddca;margin-bottom:12px}}
  .txt strong{{display:block;font:400 54px/1 'Gilda Display',serif;letter-spacing:.06em;text-transform:uppercase}}
  .label{{position:absolute;left:64px;top:52px;background:rgba(14,42,47,.45);font:300 20px/1 'Kumbh Sans',sans-serif;letter-spacing:.22em;text-transform:uppercase;color:#fff;
    padding:14px 22px;border:1px solid rgba(232,221,202,.8)}}
</style></head><body>
<div class="bg"></div><div class="shade"></div>
<div class="brand">
  <svg viewBox="0 0 120 60" fill="none" stroke="currentColor" stroke-width="2.4"><path d="M2 56 L34 22 L50 38 L72 12 L118 56"/><path d="M61.8 24 l5.2 4 5.5-5 5.5 5 6.3-4"/></svg>
  <div class="txt"><small>El Durazno · Córdoba</small><strong>Refugios de Montaña</strong></div>
</div>
{label}
</body></html>"""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        def make(src):
            stem = src.stem
            meta = json.loads(re.match(r"<!--META (.*)-->", src.read_text(encoding="utf-8").split("\n", 1)[0]).group(1))
            photo = ROOT / "assets" / "img" / (meta.get("image", "fachada") + ".webp")
            label = f'<div class="label">{LABELS[stem]}</div>' if stem != "index" else ""
            html = tmp / f"{stem}.html"
            html.write_text(TEMPLATE.format(img=photo.as_uri(), label=label), encoding="utf-8")
            png = tmp / f"{stem}.png"
            subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                            f"--user-data-dir={tmp / ('perfil-' + stem)}",
                            "--allow-file-access-from-files", "--force-device-scale-factor=1",
                            "--window-size=1200,630", "--virtual-time-budget=6000",
                            f"--screenshot={png}", html.as_uri()],
                           check=True, capture_output=True, timeout=60)
            Image.open(png).convert("RGB").crop((0, 0, 1200, 630)).save(
                OUT / f"{stem}.jpg", "JPEG", quality=84, optimize=True, progressive=True)
            return f"{stem} {(OUT / f'{stem}.jpg').stat().st_size // 1024} KB"

        # De a 4 a la vez para que no tarde
        with ThreadPoolExecutor(4) as pool:
            for line in pool.map(make, [p for p in sorted(PAGES.glob("*.html")) if p.stem in LABELS]):
                print(line)


if __name__ == "__main__":
    main()
