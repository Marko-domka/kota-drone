# Web de Kota Drone

Portada, política de privacidad, términos, ayuda y borrado de cuenta de la app Kota Drone.

- `paginas/`: el texto de cada página. `estilo.css` e `img/`: diseño e imágenes.
- `build.py`: genera la web en `sitio/` (correo, responsable y enlaces de las tiendas están arriba del archivo).
- GitHub Pages publica `sitio/` con el workflow `.github/workflows/pages.yml` en cada cambio de `main`.

Cuando haya dominio propio: añadir el archivo `paginas/../sitio/CNAME` desde `build.py` y configurarlo en Settings → Pages.
