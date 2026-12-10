# El Faro Refugios de Montaña — sitio web

Sitio estático de varias páginas (HTML, CSS y JavaScript sin frameworks) para El Faro Refugios de Montaña, El Durazno, Villa Yacanto de Calamuchita, Córdoba. Está listo para Hostinger.

## Estructura
- `index.html`, `cabanas.html`, `galeria.html`, `termas.html`, `como-llegar.html`, `preguntas.html`, `contacto.html`, `404.html`: páginas generadas.
- `styles.css`, `main.js`: estilos y comportamiento compartidos.
- `assets/img/`: fotos en WebP (versión completa y `-800`).
- `_build/`: generador. Las páginas fuente están en `_build/pages/`, y el menú y el footer se arman desde `_build/build.py`.

## Editar y regenerar
Los cambios se hacen en `_build/pages/*.html` o en `_build/build.py`. Después se corre:

```bash
python3 _build/build.py
```

Para que los visitantes vean los cambios sin vaciar la caché, subí `VERSION` en `build.py`.

## Publicar
Subí a `public_html` todo menos `_build/`, `README.md` y `.gitignore`.

---
Diseño y Desarrollo web por [Wargo Studio](https://wargostudio.com)
