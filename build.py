#!/usr/bin/env python3
"""Genera la web de Kota Drone en ./sitio a partir de ./paginas.

Los datos que cambian (correo, responsable, fecha) están arriba: se cambian aquí y se vuelve a generar.
Uso: python3 build.py
"""
import hashlib
import pathlib
import re
import shutil

CORREO = 'atlasairdrone@gmail.com'
RESPONSABLE = 'Marko Domka'
PAIS = 'España'
ACTUALIZADO = '8 de diciembre de 2026'
APP_STORE = ''  # enlace de la ficha cuando exista
GOOGLE_PLAY = ''  # enlace de la ficha cuando exista

RAIZ = pathlib.Path(__file__).parent
SALIDA = RAIZ / 'sitio'

MENU = [
    ('index.html', 'Inicio'),
    ('soporte.html', 'Ayuda'),
    ('privacidad.html', 'Privacidad'),
    ('terminos.html', 'Términos'),
]

PLANTILLA = """<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo}</title>
<meta name="description" content="{descripcion}">
<meta property="og:title" content="{titulo}">
<meta property="og:description" content="{descripcion}">
<meta property="og:image" content="img/compartir.png">
<meta name="color-scheme" content="light only">
<meta name="theme-color" content="#E4DAC6">
<link rel="icon" href="img/favicon.png">
<link rel="apple-touch-icon" href="img/apple-touch-icon.png">
<style>
{estilo}
</style>
</head>
<body>
<header class="cabecera">
  <div class="envoltura">
    <a href="index.html" aria-label="Kota Drone, inicio">
      <img class="logo-claro" src="img/logo.svg" alt="Kota Drone" width="156" height="52">
    </a>
    <nav class="menu">{menu}</nav>
  </div>
</header>
<main>
{cuerpo}
</main>
<footer class="pie">
  <div class="envoltura">
    <p>Kota Drone es una app independiente. No es un producto de DJI, ENAIRE, AESA ni del IGN, ni está asociada a ellos. La información de zonas y meteorología es orientativa: la fuente oficial de cada país manda.</p>
    <nav>
      <a href="privacidad.html">Privacidad</a>
      <a href="terminos.html">Términos</a>
      <a href="borrar-cuenta.html">Borrar la cuenta</a>
      <a href="en/privacy.html" lang="en">English</a>
      <a href="mailto:{correo}">{correo}</a>
    </nav>
  </div>
</footer>
</body>
</html>
"""


def menu(actual: str, prefijo: str) -> str:
    return ''.join(
        f'<a href="{prefijo}{href}"{" aria-current=\"page\"" if href == actual else ""}>{texto}</a>' for href, texto in MENU
    )


def generar() -> None:
    if SALIDA.exists():
        shutil.rmtree(SALIDA)
    SALIDA.mkdir()
    shutil.copy(RAIZ / 'estilo.css', SALIDA / 'estilo.css')
    shutil.copytree(RAIZ / 'img', SALIDA / 'img')
    (SALIDA / '.nojekyll').write_text('')
    for origen in sorted((RAIZ / 'paginas').rglob('*.html')):
        rel = origen.relative_to(RAIZ / 'paginas')
        texto = origen.read_text(encoding='utf-8')
        # Cabecera de cada página: <!-- titulo: … | descripcion: … | lang: … -->
        meta = dict(re.findall(r'(\w+):\s*([^|>]+?)\s*(?:\||-->)', texto.split('\n', 1)[0]))
        cuerpo = texto.split('\n', 1)[1]
        prefijo = '../' * (len(rel.parts) - 1)
        for k, v in {
            'CORREO': CORREO,
            'RESPONSABLE': RESPONSABLE,
            'PAIS': PAIS,
            'ACTUALIZADO': ACTUALIZADO,
        }.items():
            cuerpo = cuerpo.replace('{{' + k + '}}', v)
        cuerpo = cuerpo.replace('{{TIENDAS}}', tiendas())
        html = PLANTILLA.format(
            lang=meta.get('lang', 'es'),
            titulo=meta.get('titulo', 'Kota Drone'),
            descripcion=meta.get('descripcion', ''),
            menu=menu(rel.as_posix(), prefijo),
            cuerpo=cuerpo,
            correo=CORREO,
            # El estilo va dentro de cada página: así nunca se queda una copia vieja guardada aparte.
            estilo=(RAIZ / 'estilo.css').read_text(encoding='utf-8'),
        )
        # Cada imagen lleva su huella: si cambia, el navegador no enseña la copia vieja.
        def huella(m):
            f = RAIZ / m[1]
            return f'src="{m[1]}?v={hashlib.sha1(f.read_bytes()).hexdigest()[:8]}"' if f.exists() else m[0]
        html = re.sub(r'src="(img/[^"?]+)"', huella, html)
        if prefijo:
            html = re.sub(r'(href|src)="(?!https?:|mailto:|#|\.\./)([^"]+)"', lambda m: f'{m[1]}="{prefijo}{m[2]}"', html)
        destino = SALIDA / rel
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(html, encoding='utf-8')
        print('ok', rel)


def tiendas() -> str:
    def boton(url: str, texto: str, clase: str) -> str:
        if url:
            return f'<a class="boton {clase}" href="{url}">{texto}</a>'
        return f'<span class="boton {clase}" aria-disabled="true">{texto} · pronto</span>'

    return (
        '<div class="botones">'
        + boton(APP_STORE, 'App Store', 'principal')
        + boton(GOOGLE_PLAY, 'Google Play', 'secundario')
        + '</div>'
    )


if __name__ == '__main__':
    generar()
