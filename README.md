# Web de Kota Drone

Portada, política de privacidad, términos, ayuda y borrado de cuenta de la app Kota Drone.

- `paginas/`: el texto de cada página. `estilo.css` e `img/`: diseño e imágenes.
- `build.py`: genera la web en `sitio/` (correo, responsable y enlaces de las tiendas están arriba del archivo).
- GitHub Pages publica `sitio/` con el workflow `.github/workflows/pages.yml` en cada cambio de `main`.

## «Avísame»

Formulario de la portada (`avisame.js`) que guarda el correo en la tabla `waitlist` del Supabase de la app. Aparece al rellenar `AVISAME_URL` y `AVISAME_CLAVE` en `build.py`, con la migración `lista_avisame` de `kota-dron` ya aplicada. Desaparece solo al poner los enlaces de las dos tiendas. Tras el lanzamiento: mandar el aviso y borrar la lista en 30 días, como dice la política de privacidad.

Cuando haya dominio propio: añadir el archivo `paginas/../sitio/CNAME` desde `build.py` y configurarlo en Settings → Pages.
