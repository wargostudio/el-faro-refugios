#!/usr/bin/env python3
"""Generador del sitio Refugios de Montaña (solo para desarrollo; NO se sube al hosting).

Arma cada página HTML de la raíz uniendo head + header + cuerpo + footer,
para que el menú y el pie sean idénticos en todas las páginas.

Uso:  python3 _build/build.py
Cada archivo de _build/pages/ empieza con una línea  <!--META {...json...}-->
"""
import json
import pathlib
import re
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = ROOT / "_build" / "pages"
VERSION = "20261230a"
DOMAIN = "https://xn--refugiosdemontaa-lub.com.ar/"
WA_NUM = "5493546540940"


def wa_link(text):
    return f"https://wa.me/{WA_NUM}?text={urllib.parse.quote(text, safe='!')}"


# Botones generales (sin cabaña elegida): el mensaje lo aclara, así quien responde sabe que tiene que preguntar
WA = wa_link("Hola! Quiero consultar disponibilidad en Refugios de Montaña. Todavía no elegí cabaña.")

# clave: (nombre en el mensaje de WhatsApp, opción en el formulario de Contacto)
CABANAS = {
    "zinnia": ("la cabaña Zinnia", "Zinnia (hasta 4 personas)"),
    "julieta": ("la cabaña La Julieta", "La Julieta (hasta 5 personas)"),
    "buenavista": ("la cabaña Buena Vista", "Buena Vista (hasta 4 personas)"),
    "latitud28": ("la casa Latitud 28", "Latitud 28 (5 o 6 personas)"),
    "loft": ("Latitud Loft", "Latitud Loft (2, con opción a 1 o 2 menores)"),
    "latitud": ("Latitud 28 o Latitud Loft", None),
    "milgrullas1": ("la cabaña Mil Grullas 1", "Mil Grullas 1 (hasta 4 personas)"),
    "milgrullas2": ("la cabaña Mil Grullas 2", "Mil Grullas 2 (4, con opción a 5)"),
}

# Precio "desde" por noche. PENDIENTE del cliente: mientras esté vacío no se muestra nada.
# Ejemplo:  "zinnia": "$ 000.000"
DESDE = {}

# Única ficha de Google Maps confirmada (la publican los dueños de Latitud 28). Faltan los puntos de las demás cabañas.
MAPA_L28 = "https://www.google.com/maps?cid=9044891085745593013"
MAPA_EMBED = MAPA_L28 + "&amp;hl=es-419&amp;z=15&amp;output=embed"


def wa_cabana(key):
    if key == "ubicacion":
        return wa_link("Hola! Necesito la ubicación exacta de la cabaña: ")
    return wa_link(f"Hola! Quiero consultar disponibilidad en {CABANAS[key][0]} (Refugios de Montaña).")


def desde(key):
    return f'<p class="desde">Desde <strong>{DESDE[key]}</strong> por noche</p>' if DESDE.get(key) else ""


# Venta de cabañas y terrenos: cuando el cliente pase el link de la inmobiliaria, cambiarlo solo acá
BUY = f"https://wa.me/{WA_NUM}?text=Hola!%20Me%20interesa%20comprar%20una%20caba%C3%B1a%20o%20un%20terreno%20en%20El%20Durazno"

NAV = [
    ("index.html", "Inicio"),
    ("cabanas.html", "Cabañas"),
    ("galeria.html", "Galería"),
    ("termas.html", "Termas del Sol"),
    ("como-llegar.html", "Cómo llegar"),
    ("preguntas.html", "Preguntas"),
    ("contacto.html", "Contacto"),
]

# (archivo, texto alternativo, categoría, clase de tamaño en la grilla)
# Páginas que no están en el menú pero van al sitemap
EXTRA_PAGES = ["cabana-zinnia.html", "cabana-la-julieta.html", "cabana-buena-vista.html", "cabana-latitud-28.html",
               "cabana-mil-grullas-1.html", "cabana-mil-grullas-2.html"]

PHOTOS = [
    ("deck-atardecer", "Cabaña Buena Vista: atardecer sobre las sierras desde el ventanal", "exteriores buenavista", "g-tall"),
    ("living", "Living principal", "interiores", ""),
    ("cocina", "Cocina con barra de piedra", "interiores", ""),
    ("exterior-pinos", "Cabaña Buena Vista entre pinos, con las sierras de fondo", "exteriores buenavista", "g-tall"),
    ("dormitorio-twin", "Dormitorio twin", "interiores", ""),
    ("comedor", "Comedor", "interiores", ""),
    ("noche-estrellas", "Cielo estrellado sobre la cabaña Buena Vista iluminada", "entorno buenavista", "g-wide"),
    ("dormitorio-piedra", "Dormitorio con muro de piedra", "interiores", ""),
    ("bano", "Baño con bacha de piedra", "interiores", ""),
    ("rio", "Río serrano", "entorno", ""),
    ("fachada", "Cabaña Buena Vista: deck colgado sobre la ladera", "exteriores buenavista", "g-wide"),
    ("estar-hogar", "Estar con hogar a leña", "interiores", ""),
    ("exterior-piedra", "Cabaña Buena Vista: muro de piedra y deck asomado al bosque", "exteriores buenavista", ""),
    ("entrada", "Entrada de la cabaña", "exteriores", ""),
    ("hogar-tv", "Hogar de piedra", "interiores", ""),
    ("dormitorio-vista", "Cabaña Buena Vista: suite con ventanal en esquina al valle y las sierras", "interiores buenavista", ""),
    # Cabaña Zinnia (fotos del cliente, 2026-12-11)
    ("zinnia/dormitorio-panoramico", "Cabaña Zinnia: dormitorio con ventanal en esquina a las sierras", "interiores zinnia", "g-wide"),
    ("zinnia/living", "Cabaña Zinnia: living con muro de piedra", "interiores zinnia", "g-tall"),
    ("zinnia/exterior-pileta", "Cabaña Zinnia: galería y pileta sobre muro de piedra", "exteriores zinnia", "g-wide"),
    ("zinnia/comedor", "Cabaña Zinnia: comedor con lámpara de fibras naturales", "interiores zinnia", "g-tall"),
    ("zinnia/deck-hamaca", "Cabaña Zinnia: galería con hamaca paraguaya", "exteriores zinnia", "g-tall"),
    ("zinnia/cocina-barra", "Cabaña Zinnia: barra de madera y piedra en la cocina", "interiores zinnia", ""),
    ("zinnia/quincho-parrilla", "Cabaña Zinnia: mesa de galería y parrilla de piedra", "exteriores zinnia", ""),
    ("zinnia/dormitorio-vista", "Cabaña Zinnia: cama frente al ventanal y el valle", "interiores zinnia", ""),
    ("zinnia/reposera-vista", "Cabaña Zinnia: reposera en el deck con vista a las sierras", "exteriores zinnia", "g-tall"),
    ("zinnia/bano", "Cabaña Zinnia: baño con bacha de apoyo y mesada de madera", "interiores zinnia", ""),
    ("zinnia/deck-galeria", "Cabaña Zinnia: deck de madera y galería", "exteriores zinnia", ""),
    ("zinnia/galeria-futon", "Cabaña Zinnia: galería con futón y faroles", "exteriores zinnia", ""),
    ("zinnia/deck-arbol", "Cabaña Zinnia: deck bajo el árbol con vista al valle", "entorno zinnia", ""),
    # Cabaña La Julieta (fotos del cliente, 2026-12-11)
    ("julieta/exterior-aerea", "Cabaña La Julieta: vista de la casa con deck y pileta entre el bosque", "exteriores julieta", "g-wide"),
    ("julieta/living", "Cabaña La Julieta: living con ventanales al bosque", "interiores julieta", "g-tall"),
    ("julieta/galeria-deck", "Cabaña La Julieta: galería de madera con mesa y vista a los pinos", "exteriores julieta", "g-wide"),
    ("julieta/dormitorio-suite", "Cabaña La Julieta: suite matrimonial con muro de piedra", "interiores julieta", "g-tall"),
    ("julieta/pileta", "Cabaña La Julieta: pileta con reposeras y deck", "exteriores julieta", "g-tall"),
    ("julieta/cartel", "Cartel de La Julieta, casa de montaña, con las cabañas entre los pinos", "entorno julieta", ""),
    # Cabaña Buena Vista (fotos del cliente, 2026-12-11; varias fotos viejas de arriba también son de esta cabaña)
    ("buenavista/exterior-bosque", "Cabaña Buena Vista: casa de piedra y madera entre los pinos, con deck y vista a las sierras", "exteriores buenavista", "g-tall"),
    ("buenavista/living", "Cabaña Buena Vista: living con hogar de piedra, techo de vigas y araña de luz", "interiores buenavista", "g-tall"),
    ("buenavista/dormitorio-piedra", "Cabaña Buena Vista: cama doble frente a un muro de piedra", "interiores buenavista", "g-wide"),
    ("buenavista/deck-velas", "Cabaña Buena Vista: velas sobre la mesa del deck al atardecer", "exteriores buenavista", "g-tall"),
    ("buenavista/bano", "Cabaña Buena Vista: baño con bacha sobre mesada de madera maciza", "interiores buenavista", "g-tall"),
    ("buenavista/entrada", "Cabaña Buena Vista: entrada entre columnas de piedra", "exteriores buenavista", "g-wide"),
    ("buenavista/casa-loma", "Cabaña Buena Vista en lo alto de la loma, entre pinos", "exteriores buenavista", "g-wide"),
    # Latitud 28 (fotos del cliente, 2026-12-14; reemplazan los fotogramas del video)
    ("latitud28/living-vista", "Latitud 28: living con sillón chesterfield y ventanal a las sierras", "interiores latitud28", "g-tall"),
    ("latitud28/pileta-valle", "Latitud 28: pileta con reposeras frente al valle y los pinos", "exteriores latitud28", "g-tall"),
    ("latitud28/exterior-deck", "Latitud 28: casa de piedra y madera con deck sobre la ladera", "exteriores latitud28", "g-wide"),
    ("latitud28/cartel-lavandas", "Cartel de Latitud 28 en un muro de piedra, entre lavandas", "entorno latitud28", ""),
    ("latitud28/exterior-lavandas", "Latitud 28: muro de piedra con lavandas al atardecer", "exteriores latitud28", ""),
    ("latitud28/dormitorio-piedra", "Latitud 28: dormitorio con muro de piedra, cama doble y ventana a los pinos", "interiores latitud28", "g-tall"),
    ("latitud28/deck-sillones", "Latitud 28: deck techado con sillones y vista a las sierras", "exteriores latitud28", "g-tall"),
    ("latitud28/ventanal-pileta", "Latitud 28: ventanal del living con vista al bosque y la pileta", "interiores latitud28", "g-tall"),
    ("latitud28/silla-colgante", "Latitud 28: silla colgante en el deck frente al valle", "exteriores latitud28", "g-tall"),
    ("latitud28/living-hogar", "Latitud 28: living con hogar en muro de piedra y lámparas de fibra", "interiores latitud28", "g-tall"),
    ("latitud28/sillon-ventanal", "Latitud 28: sillón frente al ventanal con vista a las sierras", "interiores latitud28", "g-tall"),
    ("latitud28/cocina-barra", "Latitud 28: cocina equipada con barra de piedra y banquetas", "interiores latitud28", "g-wide"),
    ("latitud28/mesa-deck", "Latitud 28: mesa puesta en el deck, frente a los pinos", "exteriores latitud28", "g-wide"),
    ("latitud28/comedor-mesa", "Latitud 28: mesa del comedor para seis, con ventanales al deck", "interiores latitud28", "g-tall"),
    ("latitud28/comedor-living", "Latitud 28: comedor y living con ventanales al valle", "interiores latitud28", "g-tall"),
    ("latitud28/galeria-mesa", "Latitud 28: galería techada con mesa larga de madera y bancos", "exteriores latitud28", "g-tall"),
    ("latitud28/dormitorio-ventana", "Latitud 28: cama doble frente a una ventana con vista al valle", "interiores latitud28", "g-tall"),
    ("latitud28/bano", "Latitud 28: baño con bacha sobre mesada de madera", "interiores latitud28", "g-wide"),
    ("latitud28/dormitorio-blanco", "Latitud 28: cama doble con ropa blanca y muro de piedra", "interiores latitud28", "g-wide"),
    ("latitud28/dormitorio-twin", "Latitud 28: dormitorio con dos camas individuales y muro de piedra", "interiores latitud28", "g-wide"),
    ("latitud28/parrilla", "Latitud 28: parrilla de piedra", "exteriores latitud28", "g-wide"),
    ("latitud28/exterior-acceso", "Latitud 28: acceso de ripio a la casa, con la galería al fondo", "exteriores latitud28", "g-wide"),
    ("latitud28/lavandas", "Lavandas en flor frente al deck de Latitud 28, con las sierras de fondo", "entorno latitud28", ""),
    ("latitud28/cama-ventana", "Latitud 28: cama individual junto a la ventana y el muro de piedra", "interiores latitud28", ""),
    ("loft/exterior-deck", "Latitud Loft: deck de madera con pileta frente a la casa", "exteriores latitud28 loft", "g-tall"),
    ("loft/vista-pileta", "Latitud Loft: vista desde el living a la pileta y el valle al atardecer", "exteriores latitud28 loft", "g-tall"),
    ("loft/exterior-pileta", "Latitud Loft: la casa de piedra y madera con la pileta y el valle de fondo", "exteriores latitud28 loft", "g-wide"),
    ("loft/pileta-sol", "Latitud Loft: pileta sobre el deck frente a los pinos y las sierras", "exteriores latitud28 loft", "g-wide"),
    ("loft/living-sillon", "Latitud Loft: living con sillón de madera, muro de piedra y lámpara de fibra", "interiores latitud28 loft", "g-tall"),
    ("loft/cocina", "Latitud Loft: cocina con barra de piedra, banquetas y ventana a los pinos", "interiores latitud28 loft", "g-wide"),
    ("loft/comedor-lampara", "Latitud Loft: comedor redondo bajo una lámpara de fibra natural", "interiores latitud28 loft", "g-tall"),
    ("loft/dormitorio-cama", "Latitud Loft: dormitorio con cama doble y ventana al cerro", "interiores latitud28 loft", "g-wide"),
    ("loft/dormitorio-vista", "Latitud Loft: cama frente a la ventana con vista al valle", "interiores latitud28 loft", "g-tall"),
    ("loft/comedor-pileta", "Latitud Loft: mesa del comedor frente al deck y la pileta", "interiores latitud28 loft", "g-tall"),
    ("loft/cocina-barra", "Latitud Loft: barra de madera sobre piedra con banquetas", "interiores latitud28 loft", "g-tall"),
    ("loft/casa-cerro", "Latitud Loft: la casa sobre el cerro, entre pinos", "entorno latitud28 loft", "g-tall"),
    ("loft/deck-entrada", "Latitud Loft: galería con parrilla de piedra y puerta ventana al comedor", "exteriores latitud28 loft", "g-wide"),
    ("loft/bano", "Latitud Loft: baño con revestimiento de madera", "interiores latitud28 loft", ""),
    ("loft/parrilla", "Latitud Loft: parrilla de piedra en la galería", "exteriores latitud28 loft", ""),
    ("buenavista/dormitorio-ventana", "Cabaña Buena Vista: cama doble junto al muro de piedra y un ventanal a los pinos", "interiores buenavista", "g-wide"),
    ("buenavista/pajaro-deck", "Un pájaro posado en la baranda del deck de Buena Vista, entre los pinos", "entorno buenavista", "g-wide"),
    # Buena Vista y Mil Grullas (fotos de Drive del cliente, 2026-12-23). El orden de cada bloque completa filas enteras de la grilla.
    ("buenavista/deck-sillones", "Cabaña Buena Vista: sillones de madera en el deck, entre los pinos", "exteriores buenavista", "g-wide"),
    ("buenavista/silla-colgante", "Cabaña Buena Vista: silla colgante en la galería", "exteriores buenavista", "g-tall"),
    ("buenavista/hamaca-valle", "Cabaña Buena Vista: una tarde en la silla colgante, con el valle de fondo", "exteriores buenavista", "g-wide"),
    ("buenavista/bano-banera", "Cabaña Buena Vista: baño con bañera y ventana al jardín", "interiores buenavista", ""),
    ("buenavista/dormitorio-reflejo", "Cabaña Buena Vista: el atardecer reflejado en el ventanal de la suite", "interiores buenavista", ""),
    ("buenavista/bano-espejo", "Cabaña Buena Vista: baño con espejo redondo y mesada de madera", "interiores buenavista", "g-tall"),
    ("buenavista/dormitorio-lavandas", "Cabaña Buena Vista: la suite vista desde las lavandas", "interiores buenavista", ""),
    ("buenavista/living-comedor", "Cabaña Buena Vista: living, comedor y cocina con muros de piedra", "interiores buenavista", "g-wide"),
    ("buenavista/deck-techado", "Cabaña Buena Vista: deck techado con sillones y asador", "exteriores buenavista", "g-tall"),
    ("buenavista/cocina", "Cabaña Buena Vista: cocina con azulejos y mesada de madera", "interiores buenavista", ""),
    ("buenavista/dormitorio-twin", "Cabaña Buena Vista: dormitorio con dos camas y ventana al jardín", "interiores buenavista", "g-wide"),
    ("buenavista/living-deck", "Cabaña Buena Vista: living con hogar y salida al deck", "interiores buenavista", ""),
    ("buenavista/deck-mesa", "Cabaña Buena Vista: mesa de madera en el deck, entre los pinos", "exteriores buenavista", ""),
    ("milgrullas1/casa-rio", "Mil Grullas 1: la casa con su deck y su pileta entre los pinos, junto al río", "exteriores milgrullas1", "g-wide"),
    ("milgrullas1/living-hogar", "Mil Grullas 1: living con hogar, sillón blanco y ventanales", "interiores milgrullas1", ""),
    ("milgrullas1/deck-pileta", "Mil Grullas 1: deck de madera con reposeras y pileta sobre el río", "exteriores milgrullas1", "g-wide"),
    ("milgrullas1/bano-espejo", "Mil Grullas 1: baño con bacha de piedra y espejo de madera", "interiores milgrullas1", ""),
    ("milgrullas1/dormitorio-pileta", "Mil Grullas 1: dormitorio con ventanas en esquina a la pileta y los pinos", "interiores milgrullas1", "g-wide"),
    ("milgrullas1/pileta-sol", "Mil Grullas 1: pileta sobre el deck con el sol de la tarde", "exteriores milgrullas1", ""),
    ("milgrullas1/parrilla", "Mil Grullas 1: parrilla de piedra con mesa de madera", "exteriores milgrullas1", ""),
    ("milgrullas1/dormitorio-piedra", "Mil Grullas 1: cama doble frente a un muro de piedra", "interiores milgrullas1", ""),
    ("milgrullas1/living-comedor", "Mil Grullas 1: living comedor con cocina de piedra al fondo", "interiores milgrullas1", "g-wide"),
    ("milgrullas1/deck-hamaca", "Mil Grullas 1: deck con silla colgante frente al río", "exteriores milgrullas1", ""),
    ("milgrullas1/cocina", "Mil Grullas 1: cocina con paredes de piedra y barra de madera", "interiores milgrullas1", ""),
    ("milgrullas1/deck-rio", "Mil Grullas 1: deck con sillones de madera y el río al costado", "exteriores milgrullas1", "g-wide"),
    ("milgrullas1/pileta-rio", "Mil Grullas 1: pileta sobre el deck y el río entre los pinos", "exteriores milgrullas1", ""),
    ("milgrullas1/living-ventanales", "Mil Grullas 1: living con ventanales al deck", "interiores milgrullas1", "g-wide"),
    ("milgrullas1/bano", "Mil Grullas 1: baño con mesada de madera maciza", "interiores milgrullas1", ""),
    ("milgrullas1/acceso", "Mil Grullas 1: acceso a la casa bajo la pérgola", "exteriores milgrullas1", ""),
    ("milgrullas1/dormitorio-madera", "Mil Grullas 1: dormitorio con pared de madera y salamandra", "interiores milgrullas1", "g-wide"),
    ("milgrullas2/pileta-deck", "Mil Grullas 2: pileta y deck de madera frente al bosque", "exteriores milgrullas2", "g-wide"),
    ("milgrullas2/hamacas-rio", "Mil Grullas 2: hamacas colgantes en el deck, frente al bosque", "exteriores milgrullas2", ""),
    ("milgrullas2/deck-galeria", "Mil Grullas 2: deck largo con pileta y galería techada", "exteriores milgrullas2", "g-wide"),
    ("milgrullas2/living-vista", "Mil Grullas 2: living con ventanales al deck y al río", "interiores milgrullas2", ""),
    ("milgrullas2/dormitorio-twin", "Mil Grullas 2: dormitorio con dos camas y ventanas en esquina a los pinos", "interiores milgrullas2", ""),
    ("milgrullas2/galeria-mesa", "Mil Grullas 2: mesa larga y parrilla de piedra en la galería", "exteriores milgrullas2", "g-wide"),
    ("milgrullas2/bano", "Mil Grullas 2: baño con bañera y revestimiento de madera", "interiores milgrullas2", ""),
    ("milgrullas2/pileta-reposeras", "Mil Grullas 2: pileta con reposeras entre los pinos", "exteriores milgrullas2", ""),
    ("milgrullas2/comedor", "Mil Grullas 2: comedor con lámparas de fibra y living al fondo", "interiores milgrullas2", ""),
    ("milgrullas2/deck-tarde", "Mil Grullas 2: una tarde en el deck, frente a los pinos", "exteriores milgrullas2", "g-wide"),
    ("milgrullas2/living-hogar", "Mil Grullas 2: living con sillones y hogar de piedra", "interiores milgrullas2", ""),
    ("milgrullas2/bano-piedra", "Mil Grullas 2: baño con bacha de apoyo y espejo de madera", "interiores milgrullas2", "g-tall"),
    ("milgrullas2/parrilla", "Mil Grullas 2: parrilla de piedra y mesa con vista al río", "exteriores milgrullas2", ""),
    ("milgrullas2/living", "Mil Grullas 2: living con techo alto, hogar y sillones blancos", "interiores milgrullas2", ""),
    ("milgrullas2/dormitorio-piedra", "Mil Grullas 2: cama doble con muro de piedra", "interiores milgrullas2", ""),
]

ICONS = {
    "fuego": '<path d="M24 6c2 7 10 10 10 20a10 10 0 0 1-20 0c0-5 3-8 4-11 1 3 3 4 4 4-1-5 0-9 2-13z"/><path d="M8 42h32M12 42l4-6M36 42l-4-6"/>',
    "sierras": '<path d="M3 38l13-16 8 9 7-10 14 17z"/><circle cx="36" cy="11" r="4"/>',
    "cocina": '<path d="M8 20h32v6a12 12 0 0 1-12 12h-8A12 12 0 0 1 8 26z"/><path d="M4 20h40M18 14c0-3 3-3 3-6M26 14c0-3 3-3 3-6"/>',
    "estrellas": '<path d="M24 6l3 8 8 3-8 3-3 8-3-8-8-3 8-3z"/><path d="M38 28l1.5 4 4 1.5-4 1.5-1.5 4-1.5-4-4-1.5 4-1.5zM10 30l1 3 3 1-3 1-1 3-1-3-3-1 3-1z"/>',
    "pino": '<path d="M24 4l-9 14h5l-8 12h7l-7 10h24l-7-10h7l-8-12h5z"/><path d="M24 40v5"/>',
    "rio": '<path d="M4 20c5-4 9 4 14 0s9 4 14 0 9 4 12 1M4 29c5-4 9 4 14 0s9 4 14 0 9 4 12 1M4 38c5-4 9 4 14 0s9 4 14 0 9 4 12 1"/>',
    "termas": '<path d="M6 32h36v4a6 6 0 0 1-6 6H12a6 6 0 0 1-6-6z"/><path d="M16 26c-3-4 3-6 0-10s3-6 0-10M24 26c-3-4 3-6 0-10s3-6 0-10M32 26c-3-4 3-6 0-10s3-6 0-10"/>',
    "familia": '<circle cx="16" cy="13" r="5"/><circle cx="33" cy="15" r="4"/><path d="M6 40v-8a10 10 0 0 1 20 0v8M26 40v-6a7 7 0 0 1 14 0v6"/>',
    "spa": '<path d="M24 42V20M24 30c-8 0-12-6-12-14 8 0 12 6 12 14zM24 26c6 0 10-5 10-12-6 0-10 5-10 12z"/>',
    "resto": '<circle cx="24" cy="26" r="11"/><path d="M8 8v12a3 3 0 0 0 3 3v19M5 8v10M11 8v10M40 8c-3 2-4 6-4 12h4v22"/>',
    "pin": '<path d="M24 44s14-13 14-24a14 14 0 0 0-28 0c0 11 14 24 14 24z"/><circle cx="24" cy="20" r="5"/>',
    "auto": '<path d="M6 30l4-11a4 4 0 0 1 4-3h20a4 4 0 0 1 4 3l4 11v8H6z"/><path d="M6 30h36"/><circle cx="14" cy="36" r="3"/><circle cx="34" cy="36" r="3"/>',
    "montana": '<path d="M2 42l16-26 8 12 6-8 14 22z"/><path d="M14 22l4 3 4-3"/>',
    "calendario": '<rect x="6" y="10" width="36" height="32" rx="2"/><path d="M6 20h36M16 6v8M32 6v8"/>',
    "cama": '<path d="M4 38V14M4 30h40v8M44 30v-6a6 6 0 0 0-6-6H20v12"/><circle cx="12" cy="24" r="4"/>',
    "ventana": '<rect x="6" y="6" width="36" height="36" rx="1"/><path d="M24 6v36M6 24h36"/>',
    "ducha": '<path d="M10 42V12a6 6 0 0 1 12 0v2"/><path d="M16 14h12M18 20v2M22 20v2M26 20v2M20 26v2M24 26v2"/>',
    "cafe": '<path d="M8 18h26v10a10 10 0 0 1-10 10h-6A10 10 0 0 1 8 28z"/><path d="M34 22h3a5 5 0 0 1 0 10h-3M14 6c0 3 3 3 3 6M22 6c0 3 3 3 3 6"/>',
    "frio": '<path d="M24 4v40M7 14l34 20M7 34l34-20"/><path d="M19 8l5 5 5-5M19 40l5-5 5 5M6 20l7-1-2-7M42 28l-7 1 2 7M6 28l7 1-2 7M42 20l-7-1 2-7"/>',
    "pileta": '<path d="M4 34c5-4 9 4 14 0s9 4 14 0 9 4 12 1M4 42c5-4 9 4 14 0s9 4 14 0 9 4 12 1"/><path d="M14 28V8a4 4 0 0 1 8 0M30 28V8a4 4 0 0 1 8 0M14 14h16M14 21h16"/>',
    "hamaca": '<path d="M4 10l6 4M44 10l-6 4"/><path d="M10 14c4 14 24 14 28 0"/><path d="M10 14h28M4 10v32M44 10v32"/>',
    "deck": '<path d="M4 20h40M8 20v22M40 20v22M4 28h40M4 36h40"/><path d="M10 20l14-12 14 12"/>',
}


def icon(name, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<svg{c} viewBox="0 0 48 48" aria-hidden="true">{ICONS[name]}</svg>'


IG_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/>'
          '<circle cx="12" cy="12" r="4.2"/><circle class="ig-dot" cx="17.3" cy="6.7" r="1.1"/></svg>')

WA_SVG = ('<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 .5C7.4.5.5 7.4.5 16c0 2.7.7 5.4 2 7.7L.5 31.5l8-2.1c2.3 1.2 4.8 1.9 7.5 1.9 '
          '8.6 0 15.5-6.9 15.5-15.5S24.6.5 16 .5zm0 28.3c-2.4 0-4.7-.6-6.7-1.8l-.5-.3-4.7 1.2 1.3-4.6-.3-.5c-1.3-2-2-4.4-2-6.8C3.1 8.9 '
          '8.9 3.1 16 3.1S28.9 8.9 28.9 16 23.1 28.8 16 28.8zm7.1-9.6c-.4-.2-2.3-1.1-2.6-1.3-.4-.1-.6-.2-.9.2-.3.4-1 1.3-1.2 1.5-.2.3-.4.3-.8.1-.4-.2-1.6-.6-3.1-1.9-1.1-1-1.9-2.3-2.1-2.6-.2-.4 '
          '0-.6.2-.8.2-.2.4-.4.6-.7.2-.2.3-.4.4-.7.1-.3.1-.5 0-.7-.1-.2-.9-2.1-1.2-2.9-.3-.8-.6-.7-.9-.7h-.8c-.3 0-.7.1-1.1.5-.4.4-1.4 '
          '1.4-1.4 3.4s1.5 3.9 1.7 4.2c.2.3 2.9 4.5 7.1 6.3 1 .4 1.8.7 2.4.9 1 .3 1.9.3 2.6.2.8-.1 2.3-1 2.7-1.9.3-.9.3-1.7.2-1.9-.1-.2-.3-.3-.7-.5z"/></svg>')

BUY_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 11l9-7 9 7"/><path d="M5.5 9.5V20h13V9.5"/><path d="M10 20v-6h4v6"/></svg>')

# Franja de venta: solo se ve en celular y tablet (en escritorio está el botón flotante izquierdo)
BUY_BAND = f"""<section class="buy-band">
  <div class="wrap">
    <p class="kicker">Tu lugar en la montaña</p>
    <h2 class="title">¿Y si te quedás para <span class="script-inline">siempre</span>?</h2>
    <p>También vendemos cabañas y terrenos en El Durazno.</p>
    <a class="btn btn-dark" href="{BUY}" target="_blank" rel="noopener">Comprá tu cabaña o terreno</a>
  </div>
</section>"""

MARK = ('<svg class="{cls}" viewBox="0 0 120 60" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">'
        '<path d="M2 56 L34 22 L50 38 L72 12 L118 56"/><path d="M61.8 24 l5.2 4 5.5-5 5.5 5 6.3-4"/></svg>')


def gallery(items, filters=False):
    out = []
    for f, alt, cat, size in items:
        cls = f' class="{size}"' if size else ""
        out.append(f'    <a{cls} href="assets/img/{f}.webp" data-cat="{cat}"><img src="assets/img/{f}-800.webp" alt="{alt}" loading="lazy"></a>')
    return "\n".join(out)


def head(meta, page):
    url = DOMAIN + ("" if page == "index.html" else page)
    # Imagen para compartir (WhatsApp, Facebook…): JPG 1200x630 hecho con _build/og_images.py
    og_stem = "index" if page == "404.html" else page[:-5]
    img = DOMAIN + "assets/og/" + og_stem + ".jpg?v=" + VERSION
    robots = "noindex, follow" if page == "404.html" else "index, follow"
    extra = meta.get("head_extra", "")
    preload = f'<link rel="preload" as="image" href="assets/img/{meta["preload"]}.webp" fetchpriority="high">\n' if meta.get("preload") else ""
    return f"""<!DOCTYPE html>
<html lang="es-AR">
<head>
<meta charset="UTF-8">
{'<base href="/">' + chr(10) if page == "404.html" else ""}<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{meta["title"]}</title>
<meta name="description" content="{meta["desc"]}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#1e4b51">
<meta name="robots" content="{robots}">
<meta property="og:type" content="website">
<meta property="og:locale" content="es_AR">
<meta property="og:site_name" content="Refugios de Montaña">
<meta property="og:title" content="{meta["title"]}">
<meta property="og:description" content="{meta["desc"]}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{img}">
<meta property="og:image:secure_url" content="{img}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Refugios de Montaña · El Durazno, Córdoba">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{img}">
<link rel="icon" href="favicon.ico?v={VERSION}" sizes="48x48">
<link rel="icon" type="image/svg+xml" href="assets/favicon.svg?v={VERSION}">
<link rel="icon" type="image/png" sizes="32x32" href="assets/icons/favicon-32.png?v={VERSION}">
<link rel="apple-touch-icon" href="assets/icons/apple-touch-icon.png?v={VERSION}">
<link rel="manifest" href="site.webmanifest?v={VERSION}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Gilda+Display&family=Kumbh+Sans:wght@200;300;400;600&family=Pinyon+Script&display=swap" rel="stylesheet">
{preload}<link rel="stylesheet" href="styles.css?v={VERSION}">
{extra}</head>"""


def header(page, light, extra_cls="", nav_page="", wa=WA):
    links = []
    for href, label in NAV:
        cur = ' aria-current="page"' if href == (nav_page or page) else ""
        links.append(f'    <a href="{href}"{cur}>{label}</a>')
    links.append(f'    <a class="nav-cta" href="{wa}" target="_blank" rel="noopener">Reservar</a>')
    nav = "\n".join(links)
    body_cls = ("inner" if light else "home") + (" " + extra_cls if extra_cls else "")
    return f"""<body class="{body_cls}">
<a class="skip" href="#contenido">Saltar al contenido</a>
<header class="header" data-header>
  <a class="brand" href="index.html" aria-label="Refugios de Montaña — inicio">
    {MARK.format(cls="brand-mark")}
    <span class="brand-text"><small>— El Durazno · Córdoba —</small><strong>Refugios de Montaña</strong></span>
  </a>
  <nav class="nav" id="menu" aria-label="Principal">
{nav}
  </nav>
  <button class="burger" data-burger aria-label="Abrir menú" aria-controls="menu" aria-expanded="false"><span></span><span></span><span></span></button>
</header>
"""


def footer(wa=WA):
    links = "\n".join(f'        <li><a href="{h}">{l}</a></li>' for h, l in NAV[1:])
    return f"""
<footer class="footer">
  <div class="wrap foot-grid">
    <div class="foot-col">
      <p>El Durazno, Villa Yacanto de Calamuchita.<br>Valle de Calamuchita · Córdoba – Argentina.</p>
      <p class="foot-alt">990 m s. n. m.</p>
    </div>
    <div class="foot-col">
      <h4>Links útiles</h4>
      <ul class="foot-links">
{links}
      </ul>
    </div>
    <div class="foot-col">
      <h4>Reservas</h4>
      <p><a href="https://wa.me/{WA_NUM}" target="_blank" rel="noopener">WhatsApp: +54 9 3546 54-0940</a></p>
      <a class="foot-cta" href="{wa}" target="_blank" rel="noopener">{WA_SVG}<span>Hablemos de tu escapada</span></a>
      <h4 class="foot-ig-h">Instagram</h4>
      <ul class="foot-links foot-ig">
        <li><a href="https://www.instagram.com/buenavista_casademontana/" target="_blank" rel="noopener">{IG_SVG}@buenavista_casademontana</a></li>
        <li><a href="https://www.instagram.com/latitud28.eldurazno/" target="_blank" rel="noopener">{IG_SVG}@latitud28.eldurazno</a></li>
      </ul>
    </div>
    <a class="foot-brand" href="index.html" aria-label="Refugios de Montaña">
      {MARK.format(cls="")}
      <span><small>— El Durazno · Córdoba —</small><strong>Refugios<br>de Montaña</strong></span>
    </a>
  </div>
  <div class="wrap foot-bottom">
    <p>© <span data-year>2026</span> Refugios de Montaña · Todos los derechos reservados · Diseño y Desarrollo web por <a href="https://wargostudio.com" target="_blank" rel="noopener">Wargo Studio</a></p>
    <div class="foot-social"><a href="https://wa.me/{WA_NUM}" target="_blank" rel="noopener" aria-label="WhatsApp">{WA_SVG}</a></div>
  </div>
</footer>

<a class="to-top" href="#top" data-totop aria-label="Volver arriba"><svg viewBox="0 0 24 24"><path d="M6 15l6-6 6 6"/></svg></a>
<a class="wa-float" href="{wa}" target="_blank" rel="noopener" aria-label="Consultar disponibilidad por WhatsApp">{WA_SVG}<span>Consultar disponibilidad</span></a>

<a class="buy-float" href="{BUY}" target="_blank" rel="noopener">{BUY_SVG}<span>Comprá tu cabaña o terreno</span></a>

<div class="lb" data-lightbox role="dialog" aria-modal="true" aria-label="Galería ampliada" hidden>
  <button class="lb-close" data-lb-close aria-label="Cerrar">&times;</button>
  <button class="lb-nav lb-prev" data-lb-prev aria-label="Foto anterior">&#8249;</button>
  <figure><img data-lb-img src="" alt=""><figcaption data-lb-cap></figcaption></figure>
  <button class="lb-nav lb-next" data-lb-next aria-label="Foto siguiente">&#8250;</button>
</div>

<script defer src="main.js?v={VERSION}"></script>
</body>
</html>
"""

SPLASH = """<div class="splash" data-splash aria-hidden="true">
  <div class="splash-mark">
    <svg class="splash-svg" viewBox="0 0 120 60" fill="none" stroke="currentColor" stroke-width="1.4"><path d="M2 56 L34 22 L50 38 L72 12 L118 56"/><path d="M61.8 24 l5.2 4 5.5-5 5.5 5 6.3-4"/></svg>
    <span>Refugios de Montaña</span>
  </div>
</div>
"""


def render(text):
    """Reemplaza los marcadores {{...}} de los cuerpos de página."""
    def rep(m):
        key = m.group(1).strip()
        if key == "WA":
            return WA
        if key.startswith("WA:"):
            return wa_cabana(key.split(":", 1)[1])
        if key.startswith("DESDE:"):
            return desde(key.split(":", 1)[1])
        if key == "MAPA_L28":
            return MAPA_L28
        if key == "MAPA_EMBED":
            return MAPA_EMBED
        if key == "CABANA_OPTIONS":
            return "\n".join(f'          <option value="{o.partition(" (")[0]}">{o}</option>' for _, o in CABANAS.values() if o)
        if key == "WA_NUM":
            return WA_NUM
        if key == "WA_SVG":
            return WA_SVG
        if key == "BUY_BAND":
            return BUY_BAND
        if key == "IG_SVG":
            return IG_SVG
        if key == "GALLERY_ALL":
            return gallery(PHOTOS)
        if key.startswith("GALLERY_PREFIX:"):
            pre = key.split(":", 1)[1]
            return gallery([p for p in PHOTOS if p[0].startswith(pre)])
        if key.startswith("GALLERY_SIZED:"):
            # Lista explícita que conserva el tamaño de grilla de cada foto
            names = key.split(":", 1)[1].split(",")
            lookup = {p[0]: p for p in PHOTOS}
            return gallery([lookup[n] for n in names])
        if key.startswith("GALLERY:"):
            names = key.split(":", 1)[1].split(",")
            lookup = {p[0]: p for p in PHOTOS}
            return gallery([(lookup[n][0], lookup[n][1], lookup[n][2], "") for n in names])
        if key.startswith("ICON:"):
            parts = key.split(":")
            return icon(parts[1], parts[2] if len(parts) > 2 else "")
        raise KeyError(key)
    return re.sub(r"\{\{([^}]+)\}\}", rep, text)


def faq_schema(body):
    """Datos estructurados de Preguntas, sacados de las mismas tarjetas para que nunca queden distintos."""
    qa = re.findall(r"<summary>(.*?)</summary>\s*<p>(.*?)</p>", body, re.S)
    data = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in qa]}
    return f'<script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>\n'


def build():
    built = []
    for src in sorted(PAGES.glob("*.html")):
        raw = src.read_text(encoding="utf-8")
        first, body = raw.split("\n", 1)
        meta = json.loads(re.match(r"<!--META (.*)-->", first).group(1))
        page = src.name
        if meta.get("faq_schema"):
            meta["head_extra"] = faq_schema(body)
        wa = wa_cabana(meta["cabana"]) if meta.get("cabana") else WA
        html = head(meta, page) + "\n" + header(page, meta.get("light", True), meta.get("body_class", ""), meta.get("nav", ""), wa)
        if meta.get("splash"):
            html += SPLASH
        html += '<main id="contenido">\n' + render(body).rstrip() + "\n</main>\n" + footer(wa)
        (ROOT / page).write_text(html, encoding="utf-8")
        built.append(page)
    # sitemap
    urls = "\n".join(
        f"  <url><loc>{DOMAIN}{'' if p == 'index.html' else p}</loc><lastmod>2026-12-30</lastmod><priority>{'1.0' if p == 'index.html' else '0.8'}</priority></url>"
        for p in [h for h, _ in NAV] + EXTRA_PAGES)
    (ROOT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n',
        encoding="utf-8")
    print("Generadas:", ", ".join(built))


if __name__ == "__main__":
    build()
