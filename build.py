#!/usr/bin/env python3
"""Genera la web de Hakaze en ./sitio a partir de ./paginas.

Los datos que cambian (correo, responsable, fecha) están arriba: se cambian aquí y se vuelve a generar.
Uso: python3 build.py
"""
import hashlib
import json
import pathlib
import re
import shutil

# Dirección pública de la web (sin barra final). Con ella salen la imagen de compartir, la dirección canónica y el mapa del sitio.
DOMINIO = 'https://hakaze.app'
CORREO = 'atlasairdrone@gmail.com'
RESPONSABLE = 'Marko Domka'
APP_STORE = ''  # enlace de la ficha cuando exista
GOOGLE_PLAY = ''  # enlace de la ficha cuando exista

# «Avísame»: los correos se guardan en la tabla waitlist del Supabase de la app (repositorio kota-dron).
# La clave es la pública (anon / publishable), hecha para verse en una web: solo permite apuntarse.
# Mientras falte alguno de los dos datos, el formulario no aparece.
AVISAME_URL = 'https://gjpylwrjaxrmjcbrsead.supabase.co'  # https://xxxxxxxx.supabase.co
AVISAME_CLAVE = 'sb_publishable_2OZI1tGOygNPzxLiZY4Z2A_3DFXarga'
AVISAME_VERSION = '2026-12-28'  # fecha de la política de privacidad que se acepta al apuntarse

# Idiomas: español en la raíz; inglés, portugués y francés en en/, pt/ y fr/.
# Cada página lleva en su cabecera «clave: …» para enlazar la misma página en los otros idiomas.
IDIOMAS = ['es', 'en', 'pt', 'fr']
NOMBRE_IDIOMA = {'es': 'Español', 'en': 'English', 'pt': 'Português', 'fr': 'Français'}
# Banderas redondas del selector de idioma (SVG propio, se ve igual en todos los sistemas).
BANDERA = {
    'es': '<svg viewBox="0 0 30 30" aria-hidden="true"><rect width="30" height="30" fill="#AA151B"/><rect y="7.5" width="30" height="15" fill="#F1BF00"/></svg>',
    'en': '<svg viewBox="0 0 30 30" aria-hidden="true"><rect width="30" height="30" fill="#012169"/><path d="M0 0L30 30M30 0L0 30" stroke="#FFF" stroke-width="6"/><path d="M0 0L30 30M30 0L0 30" stroke="#C8102E" stroke-width="2"/><path d="M15 0V30M0 15H30" stroke="#FFF" stroke-width="10"/><path d="M15 0V30M0 15H30" stroke="#C8102E" stroke-width="6"/></svg>',
    'pt': '<svg viewBox="0 0 30 30" aria-hidden="true"><rect width="30" height="30" fill="#DA291C"/><rect width="12" height="30" fill="#046A38"/><circle cx="12" cy="15" r="5.5" fill="none" stroke="#FFE900" stroke-width="2"/><path d="M9.5 12.5h5v4a2.5 2.5 0 0 1-5 0z" fill="#FFF" stroke="#DA291C" stroke-width="0.8"/></svg>',
    'fr': '<svg viewBox="0 0 30 30" aria-hidden="true"><rect width="30" height="30" fill="#FFF"/><rect width="10" height="30" fill="#002654"/><rect x="20" width="10" height="30" fill="#CE1126"/></svg>',
}

TEXTOS = {
    'es': {
        'PAIS': 'España', 'ACTUALIZADO': '28 de diciembre de 2026', 'PRIVACIDAD_ACTUALIZADA': '28 de diciembre de 2026',
        'menu': [('index', 'Inicio'), ('soporte', 'Ayuda'), ('privacidad', 'Privacidad'), ('terminos', 'Términos')],
        'pie': 'Hakaze es una app independiente. No es un producto de DJI, ENAIRE, AESA ni del IGN, ni está asociada a ellos. La información de zonas y meteorología es orientativa: la fuente oficial de cada país manda.',
        'pie_enlaces': [('privacidad', 'Privacidad'), ('terminos', 'Términos'), ('borrar-cuenta', 'Borrar la cuenta'), ('articulo-viento', 'El viento en altura')],
        'pronto': 'pronto', 'inicio': 'Hakaze, inicio', 'idioma': 'Idioma',
    },
    'en': {
        'PAIS': 'Spain', 'ACTUALIZADO': '28 December 2026', 'PRIVACIDAD_ACTUALIZADA': '28 December 2026',
        'menu': [('index', 'Home'), ('soporte', 'Help'), ('privacidad', 'Privacy'), ('terminos', 'Terms')],
        'pie': 'Hakaze is an independent app. It is not a product of, or affiliated with, DJI, ENAIRE, AESA or the IGN. Zone and weather information is for guidance only: the official source in each country always prevails.',
        'pie_enlaces': [('privacidad', 'Privacy'), ('terminos', 'Terms'), ('borrar-cuenta', 'Delete your account')],
        'pronto': 'coming soon', 'inicio': 'Hakaze, home', 'idioma': 'Language',
    },
    'pt': {
        'PAIS': 'Espanha', 'ACTUALIZADO': '28 de dezembro de 2026', 'PRIVACIDAD_ACTUALIZADA': '28 de dezembro de 2026',
        'menu': [('index', 'Início'), ('soporte', 'Ajuda'), ('privacidad', 'Privacidade'), ('terminos', 'Termos')],
        'pie': 'A Hakaze é uma app independente. Não é um produto da DJI, da ENAIRE, da AESA nem do IGN, nem está associada a eles. A informação sobre zonas e meteorologia é indicativa: prevalece sempre a fonte oficial de cada país.',
        'pie_enlaces': [('privacidad', 'Privacidade'), ('terminos', 'Termos'), ('borrar-cuenta', 'Eliminar a conta')],
        'pronto': 'em breve', 'inicio': 'Hakaze, início', 'idioma': 'Idioma',
    },
    'fr': {
        'PAIS': 'Espagne', 'ACTUALIZADO': '28 décembre 2026', 'PRIVACIDAD_ACTUALIZADA': '28 décembre 2026',
        'menu': [('index', 'Accueil'), ('soporte', 'Aide'), ('privacidad', 'Confidentialité'), ('terminos', 'Conditions')],
        'pie': 'Hakaze est une application indépendante. Elle n’est ni un produit de DJI, d’ENAIRE, de l’AESA ou de l’IGN, ni associée à ces organismes. Les informations sur les zones et la météo sont indicatives : la source officielle de chaque pays fait foi.',
        'pie_enlaces': [('privacidad', 'Confidentialité'), ('terminos', 'Conditions'), ('borrar-cuenta', 'Supprimer le compte')],
        'pronto': 'bientôt', 'inicio': 'Hakaze, accueil', 'idioma': 'Langue',
    },
}

AVISAME_TEXTOS = {
    'es': {
        'titulo': 'Hakaze llega pronto a iPhone y Android',
        'texto': 'Deja tu correo y te avisamos el día que puedas descargarla. Un solo correo.',
        'campo': 'Tu correo',
        'boton': 'Avisadme',
        'priv': 'Solo usamos tu correo para este aviso. <a href="{privacidad}">Política de privacidad</a>.',
        'ok': '¡Hecho! Te escribimos el día que salga.',
        'mal': 'Revisa el correo: parece que falta algo.',
        'error': 'No hemos podido guardarlo. Prueba otra vez en un rato.',
        'enviando': 'Guardando…',
    },
    'en': {
        'titulo': 'Hakaze is coming soon to iPhone and Android',
        'texto': 'Leave your email and we’ll let you know the day you can download it. One email only.',
        'campo': 'Your email',
        'boton': 'Notify me',
        'priv': 'We only use your email for this notice. <a href="{privacidad}">Privacy policy</a>.',
        'ok': 'You’re on the list! We’ll write to you on launch day.',
        'mal': 'Check your email address: something seems to be missing.',
        'error': 'We couldn’t save it. Please try again in a while.',
        'enviando': 'Saving…',
    },
    'pt': {
        'titulo': 'A Hakaze chega em breve ao iPhone e ao Android',
        'texto': 'Deixe o seu email e avisamos no dia em que a puder descarregar. Um único email.',
        'campo': 'O seu email',
        'boton': 'Avisem-me',
        'priv': 'Só usamos o seu email para este aviso. <a href="{privacidad}">Política de privacidade</a>.',
        'ok': 'Já está na lista! Escrevemos-lhe no dia do lançamento.',
        'mal': 'Verifique o email: parece que falta alguma coisa.',
        'error': 'Não foi possível guardar. Tente novamente daqui a pouco.',
        'enviando': 'A guardar…',
    },
    'fr': {
        'titulo': 'Hakaze arrive bientôt sur iPhone et Android',
        'texto': 'Laissez votre e-mail et nous vous préviendrons le jour où vous pourrez la télécharger. Un seul e-mail.',
        'campo': 'Votre e-mail',
        'boton': 'Prévenez-moi',
        'priv': 'Votre e-mail sert uniquement à cet avis. <a href="{privacidad}">Politique de confidentialité</a>.',
        'ok': 'C’est noté ! Nous vous écrirons le jour du lancement.',
        'mal': 'Vérifiez votre e-mail : il semble manquer quelque chose.',
        'error': 'Impossible de l’enregistrer. Réessayez dans un moment.',
        'enviando': 'Enregistrement…',
    },
}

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
<meta property="og:image" content="{dominio}/img/compartir.png">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="{url}">
<meta name="color-scheme" content="light only">
<meta name="theme-color" content="#E4DAC6">
<link rel="icon" href="img/favicon.png">
<link rel="apple-touch-icon" href="img/apple-touch-icon.png">
{alternativas}<style>
{estilo}
</style>
</head>
<body>
{aviso_idioma}<header class="cabecera">
  <div class="envoltura">
    <a href="{inicio_href}" aria-label="{inicio}">
      <img class="logo-claro" src="img/logo.svg" alt="Hakaze" width="160" height="52">
    </a>
    <nav class="menu">{menu}<span class="idiomas" aria-label="{idioma}">{idiomas}</span></nav>
  </div>
</header>
<main>
{cuerpo}
</main>
<footer class="pie">
  <div class="envoltura">
    <p>{pie}</p>
    <nav>
      {pie_enlaces}
      <a href="mailto:{correo}">{correo}</a>
    </nav>
  </div>
</footer>
</body>
</html>
"""


# Portada en español: si el navegador está en inglés, portugués o francés, sale una línea con el enlace a ese idioma.
# No se cambia sola de idioma: Google lo desaconseja, porque puede dejar de ver la portada en español.
# Si ya se ha elegido un idioma en el menú, manda ese: con español no sale la línea.
AVISO_IDIOMA = {
    'en': ('This page is also available in', 'English'),
    'pt': ('Esta página também está disponível em', 'português'),
    'fr': ('Cette page est aussi disponible en', 'français'),
}


def aviso_idioma() -> str:
    lineas = ''.join(
        f'<p class="aviso-idioma" lang="{l}" data-aviso="{l}" hidden>{texto} <a href="{l}/" hreflang="{l}" data-idioma="{l}">{nombre}</a></p>\n'
        for l, (texto, nombre) in AVISO_IDIOMA.items()
    )
    return lineas + """<script>
(function () {
  try {
    var l = localStorage.getItem('idioma') || (navigator.languages && navigator.languages[0] || navigator.language || '').slice(0, 2).toLowerCase();
    var linea = document.querySelector('[data-aviso="' + l + '"]');
    if (linea) linea.hidden = false;
  } catch (e) {}
})();
</script>
"""


def leer_paginas() -> dict:
    """{(idioma, clave): ruta relativa} y el texto de cada página."""
    paginas = {}
    for origen in sorted((RAIZ / 'paginas').rglob('*.html')):
        rel = origen.relative_to(RAIZ / 'paginas')
        texto = origen.read_text(encoding='utf-8')
        meta = dict(re.findall(r'(\w+):\s*([^|>]+?)\s*(?:\||-->)', texto.split('\n', 1)[0]))
        paginas[(meta.get('lang', 'es'), meta.get('clave', rel.stem))] = (rel, meta, texto.split('\n', 1)[1])
    return paginas


def generar() -> None:
    if SALIDA.exists():
        shutil.rmtree(SALIDA)
    SALIDA.mkdir()
    shutil.copy(RAIZ / 'estilo.css', SALIDA / 'estilo.css')
    shutil.copytree(RAIZ / 'img', SALIDA / 'img')
    (SALIDA / '.nojekyll').write_text('')
    paginas = leer_paginas()
    ruta = {k: v[0].as_posix() for k, v in paginas.items()}
    for (lang, clave), (rel, meta, cuerpo) in paginas.items():
        t = TEXTOS[lang]
        prefijo = '../' * (len(rel.parts) - 1)
        enlace = lambda c, l=lang: prefijo + ruta.get((l, c), ruta[('es', c)])
        for k, v in {'CORREO': CORREO, 'RESPONSABLE': RESPONSABLE, 'PAIS': t['PAIS'], 'ACTUALIZADO': t['ACTUALIZADO'], 'PRIVACIDAD_ACTUALIZADA': t['PRIVACIDAD_ACTUALIZADA']}.items():
            cuerpo = cuerpo.replace('{{' + k + '}}', v)
        cuerpo = cuerpo.replace('{{TIENDAS}}', tiendas(t['pronto']))
        cuerpo = cuerpo.replace('{{AVISAME}}', avisame(lang, enlace('privacidad')))
        # Enlaces internos escritos como {{enlace:clave}} apuntan a la página de ese idioma.
        cuerpo = re.sub(r'\{\{enlace:([\w-]+)\}\}', lambda m: enlace(m[1]), cuerpo)
        menu = ''.join(
            f'<a href="{enlace(c)}"{" aria-current=\"page\"" if c == clave else ""}>{x}</a>' for c, x in t['menu']
        )
        idiomas = ''.join(
            f'<a href="{prefijo}{ruta[(l, clave)]}" hreflang="{l}" lang="{l}" data-idioma="{l}"'
            + (' aria-current="true"' if l == lang else '') + f' title="{NOMBRE_IDIOMA[l]}" aria-label="{NOMBRE_IDIOMA[l]}">{BANDERA[l]}</a>'
            for l in IDIOMAS if (l, clave) in ruta
        )
        alternativas = ''.join(
            f'<link rel="alternate" hreflang="{l}" href="{absoluta(ruta[(l, clave)])}">\n' for l in IDIOMAS if (l, clave) in ruta
        ) + (f'<link rel="alternate" hreflang="x-default" href="{absoluta(ruta[("es", clave)])}">\n' if ('es', clave) in ruta else '')
        pie_enlaces = '\n      '.join(f'<a href="{enlace(c)}">{x}</a>' for c, x in t['pie_enlaces'])
        html = PLANTILLA.format(
            lang=lang,
            dominio=DOMINIO,
            url=absoluta(rel.as_posix()),
            titulo=meta.get('titulo', 'Hakaze'),
            descripcion=meta.get('descripcion', ''),
            menu=menu,
            idiomas=idiomas,
            idioma=t['idioma'],
            inicio=t['inicio'],
            inicio_href=enlace('index'),
            pie=t['pie'],
            pie_enlaces=pie_enlaces,
            alternativas=alternativas,
            aviso_idioma=aviso_idioma() if (lang, clave) == ('es', 'index') else '',
            cuerpo=cuerpo,
            correo=CORREO,
            # El estilo va dentro de cada página: así nunca se queda una copia vieja guardada aparte.
            estilo=(RAIZ / 'estilo.css').read_text(encoding='utf-8'),
        )
        # Al tocar un idioma se recuerda la elección (la línea de la portada la respeta).
        html = html.replace('</body>', "<script>document.querySelectorAll('[data-idioma]').forEach(function(a){a.addEventListener('click',function(){try{localStorage.setItem('idioma',a.dataset.idioma)}catch(e){}})})</script>\n</body>")
        # Cada imagen lleva su huella: si cambia, el navegador no enseña la copia vieja.
        def huella(m):
            f = RAIZ / m[1]
            return f'src="{m[1]}?v={hashlib.sha1(f.read_bytes()).hexdigest()[:8]}"' if f.exists() else m[0]
        html = re.sub(r'src="(img/[^"?]+)"', huella, html)
        html = re.sub(r'href="(img/[^"?]+)"', lambda m: f'href="{prefijo}{m[1]}"', html) if prefijo else html
        if prefijo:
            html = re.sub(r'src="(img/[^"]+)"', lambda m: f'src="{prefijo}{m[1]}"', html)
            html = re.sub(r'content="(img/[^"]+)"', lambda m: f'content="{prefijo}{m[1]}"', html)
        destino = SALIDA / rel
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(html, encoding='utf-8')
        print('ok', rel)
    # Mapa del sitio, robots y dominio propio.
    urls = ''.join(f'  <url><loc>{absoluta(r)}</loc></url>\n' for r in sorted(ruta.values()))
    (SALIDA / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + '</urlset>\n', encoding='utf-8')
    (SALIDA / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {DOMINIO}/sitemap.xml\n', encoding='utf-8')
    (SALIDA / 'CNAME').write_text(DOMINIO.split('//', 1)[1] + '\n')


def absoluta(rel: str) -> str:
    """Dirección completa de una página: index.html se escribe como la carpeta."""
    rel = rel[:-len('index.html')] if rel.endswith('index.html') else rel
    return f'{DOMINIO}/{rel}'


def avisame(lang: str, privacidad: str) -> str:
    """Formulario «Avísame». Vacío si falta la conexión o si la app ya está en las tiendas."""
    if not (AVISAME_URL and AVISAME_CLAVE) or (APP_STORE and GOOGLE_PLAY):
        return ''
    t = AVISAME_TEXTOS[lang]
    datos = json.dumps({
        'url': AVISAME_URL, 'clave': AVISAME_CLAVE, 'version': AVISAME_VERSION, 'idioma': lang,
        **{k: t[k] for k in ('ok', 'mal', 'error', 'enviando')},
    }, ensure_ascii=False).replace('<', '\\u003c')
    return f"""<form class="avisame" id="avisame" novalidate>
        <h2>{t['titulo']}</h2>
        <p>{t['texto']}</p>
        <div class="avisame-fila">
          <input type="email" name="email" required maxlength="254" autocomplete="email" inputmode="email" aria-label="{t['campo']}" placeholder="{t['campo']}">
          <input class="avisame-trampa" type="text" name="web" tabindex="-1" autocomplete="off" aria-hidden="true">
          <button class="boton principal" type="submit">{t['boton']}</button>
        </div>
        <p class="avisame-estado" role="status"></p>
        <p class="nota">{t['priv'].format(privacidad=privacidad)}</p>
      </form>
      <script type="application/json" id="avisame-datos">{datos}</script>
      <script>
{(RAIZ / 'avisame.js').read_text(encoding='utf-8')}      </script>"""


def tiendas(pronto: str) -> str:
    def boton(url: str, texto: str, clase: str) -> str:
        if url:
            return f'<a class="boton {clase}" href="{url}">{texto}</a>'
        return f'<span class="boton {clase}" aria-disabled="true">{texto} · {pronto}</span>'

    return (
        '<div class="botones">'
        + boton(APP_STORE, 'App Store', 'principal')
        + boton(GOOGLE_PLAY, 'Google Play', 'secundario')
        + '</div>'
    )


if __name__ == '__main__':
    generar()
