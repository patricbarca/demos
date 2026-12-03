# Plantilla de demos (landing + chat + sistema del dueño)

Sale de la landing de Salmon Plumbing. Cada demo nueva toma unos 15 minutos y cuesta unos US$0,20–0,30: el perfil del chat más 7 imágenes Flux dev.

## Pasos para una empresa nueva
1. **Investigar** su web: datos, horario, servicios, reseñas textuales y colores. Se guarda en `leads/<tanda>/investigacion/<slug>.json` (fuera de la carpeta publicada, porque tiene notas de venta). Nunca se inventa nada; si no hay reseñas, la sección no aparece.
2. **Perfil del chat:** con el servidor local (`demos\demo`, `npm start`), `POST /api/demos` con `{url, name, notes}`.
   - Luego se ajustan en `data/demos/<id>.json`:
     - `greeting`;
     - `bookingNotes`, para que reserve en el chat;
     - `durationMinutes`;
     - `quickReplies.starters`;
     - y `emergencyDispatch: true` si es un oficio con emergencias.
   - Se copia a `seed/demos/`.
3. **`<slug>/site.json`:** copia `example-site.json` y cambia todos los textos. Cada dato viene de su web.
4. **Imágenes** en `<slug>/media/`: `hero.jpg` (1920×1088), `card-<k>.jpg` (768×960, una por tarjeta), `story.jpg` (1536×960) y `final.jpg` (1280×960). Sin texto, logos ni caras. Después, comprimirlas con `ffmpeg -q:v 6`.
   - **Evita pies, piernas y cuerpos enteros.** Flux dev los deforma: salieron pies con 7 dedos y una persona con 3 piernas en Bayside y Beenleigh, el 02-12-2026. Prefiere objetos, instrumentos, salas y, como mucho, manos con guantes.
   - **Antes de publicar, mira cada imagen a tamaño completo.** Revisa que no haya dedos, piernas ni manos de más y que no aparezcan marcas inventadas. Las marcas se borran con un `boxblur` de ffmpeg.
5. `python _template/build.py <slug>` genera `index.html`, `system/index.html` y `favicon.svg`.
6. **Probar en local:** chat, reserva, emergencia si aplica y móvil.
7. **Publicar** solo con el sí de Pat:
   - Primero el servidor (`demos\demo`): commit y push de la semilla.
   - Después la landing (`demos\landings`): commit y push.

## Archivos
- `make_template.py`: rehace `template.html` desde la landing de Salmon (se corre solo si cambia Salmon).
- `template.html`, `system.html`: las plantillas con `{{campos}}`.
- `build.py`: llena las plantillas con un `site.json`.
- `../shared/`: los CSS comunes (tokens y componentes). Los colores de cada marca van en la página.

Cada página dice "Design concept by Arthic AI · not the official website · everything here can be changed to suit you".

## Hero: hero-01 de 21st.dev (decisión de Pat, 03-12-2026)
Desde el 03-12-2026 las demos siguen el estilo de 21st.dev. El hero usa **hero-01** ("Agency Hero Section" de shadcnspace, licencia MIT: https://21st.dev/@shadcnspace/components/hero-01), pasado de React a HTML y CSS.

Cómo queda:
- **Fondo y titular:** fondo claro con un brillo difuso en los colores de la marca, que sigue al puntero en escritorio. El titular va centrado y su última línea en *Instrument Serif* itálica; si el `h1_html` no trae `<em>`, `build.py` la pone sola.
- **Botón:** el CTA es una píldora y el círculo de la flecha se desliza al pasar el mouse.
- **Fila de confianza:** fotos redondas de las tarjetas del negocio, más su nota real de Google si la hay. Si no la hay, va "Online 24/7". **Nunca** pongas "Trusted by 1000+" ni avatares inventados: sería engañoso según la ACL.
- **Franja al pie:** en vez de logos, muestra los servicios y las promesas del sistema. El título sale de `mq_title` en `site.json` y, si no está, dice "What we can help with".
- `hero.jpg` ya no aparece en el hero. La seguimos generando por si se usa más adelante.

Ojo: `make_template.py` rehace `template.html` desde Salmon y **borraría** el hero-01. Si lo corres, vuelve a aplicar el parche (copia de seguridad en `template.backup-20261203.html`).
