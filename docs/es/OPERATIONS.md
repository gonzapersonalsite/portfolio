# 🛠️ Guía de operaciones

[![License: Evaluation Only](https://img.shields.io/badge/License-Evaluation--Only-red)](../../LICENSE)

🇺🇸 [English](../../OPERATIONS.md) | **🇪🇸 Español**

Este documento cubre la infraestructura, el pipeline de despliegue, la configuración de entorno y el desarrollo local del proyecto Portafolio.

---

## ☁️ Infraestructura y despliegue

El proyecto es **solo estático**: un único despliegue, cero servidores.

### Proveedor cloud
- **Hosting del frontend:** [Vercel](https://vercel.com) (optimizado para aplicaciones React/Vite), directorio raíz `frontend/`.

### 🚀 Pipeline CI/CD
- **Frontend (Vercel):**
  - Vercel despliega automáticamente en cada push a `main` desde el directorio `frontend/`.
  - Vercel detecta pnpm por `pnpm-lock.yaml`; después pnpm cambia a la versión fijada en el campo `packageManager` de `frontend/package.json` (el log del build muestra qué versión se ejecutó).
  - La verificación se ejecuta en local antes de subir mediante `.githooks/pre-push`, que llama al lanzador del proyecto (`tools/launcher/dev.sh`): rechaza empujar algo que no sea HEAD, o con cambios sin commitear o ficheros sin versionar (`tools/board/pre_push.py`, que corre dentro del contenedor del andamio), y ejecuta las mismas puertas que `./dev verify`, las filas de `gates.txt`; no hay workflows de GitHub Actions.
  - El script de instalación de esbuild se aprueba en el repo con `allowBuilds: { esbuild: true }` en `frontend/pnpm-workspace.yaml`, el ajuste de aprobación de builds de pnpm 11 y posteriores; el script de instalación de cualquier otra dependencia sigue bloqueado. Esa aprobación cuenta donde se ejecutan los scripts de instalación, que es la instalación de Vercel: la instalación local de `./dev prepare` no ejecuta ninguno (ver *Desarrollo local*). Vercel no necesita configuración extra.
  - Panel de Vercel: Install Command `pnpm install` y Build Command `pnpm run build`.

### 🌐 Configuración del hosting (`frontend/vercel.json`)
- **Sin rewrites:** cada ruta es un fichero HTML propio. Cualquier otra dirección, incluido un asset o una imagen que no existen, recibe 404.html con estado 404 (la app de esa página muestra `NotFoundPage` con retorno al inicio). No hay `/favicon.ico`: las páginas enlazan los iconos de /icons/.
- **URLs canónicas:** `trailingSlash: false` redirige las rutas con barra final a la forma sin barra que usan los enlaces canónicos y el sitemap generados (`#no-trailing-slash-canonical-urls`). Es una normalización SEO, no una reducción de solicitudes: la redirección puede sumar una solicitud CDN y trabajo de CPU a las visitas con barra.
- **Cabeceras de seguridad:** `Content-Security-Policy`, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy` y `Permissions-Policy` en cada respuesta. La CSP permite scripts del propio sitio más el script de tema incrustado en `index.html` (por su hash `sha256`), estilos en línea (mantenido para estilos mínimos incrustados), imágenes, vídeos y fuentes solo del propio sitio y peticiones de red solo al propio sitio y a EmailJS.
  - Si editas el script incrustado en `index.html`, la puerta `tests` falla e imprime su nuevo valor `'sha256-…'`: ponlo en la CSP.
  - Un servicio de terceros nuevo (analítica, fuentes, embeds) necesita su host en la directiva de la CSP que corresponda o el navegador lo bloquea. La barra de herramientas de Vercel también queda bloqueada, solo en los despliegues de preview.
- **Caché:** `/assets/*`, `/images/*`, `/videos/*` y `/icons/*` son inmutables durante un año (ver *Inmutabilidad de caché* más abajo); `index.html` siempre se revalida. Las copias Markdown, llms.txt, robots.txt y sitemap.xml usan caché del navegador durante un día (`#browser-cache-public-text`), así que las lecturas repetidas desde ese navegador pueden evitar una solicitud CDN. Tras actualizar el contenido, ese navegador podría ver la versión anterior hasta un día. Vercel también cachea los ficheros estáticos en el edge automáticamente; cada HIT del edge sigue contando como solicitud CDN.
- **Copias markdown** (`*.md`): se sirven con `X-Robots-Tag: noindex`; los agentes las leen y los buscadores indexan las páginas HTML.
- **Google Search Console:** la etiqueta `google-site-verification` del `<head>` de `frontend/index.html` demuestra a Google que el sitio es de la cuenta del dueño. La llevan todas las páginas, porque todas salen de esa plantilla, y Google la comprueba en la portada de vez en cuando: quitarla o cambiar su valor hace que la cuenta pierda la verificación, así que antes falla la puerta `tests`. El valor es público por diseño.
- **Tras un despliegue**, comprueba con `curl -I`: `/about` y `/projects` devuelven 200 con su propio `<title>` y /about/ redirige a /about; /nope y /assets/nope.js devuelven 404; /about/index.md lleva `X-Robots-Tag: noindex` y `Cache-Control: public, max-age=86400`; /llms.txt, /robots.txt y /sitemap.xml llevan la misma cabecera; `/icons/g-workbench.svg` lleva el `Cache-Control` inmutable; todas las respuestas llevan `Content-Security-Policy`.

---

## 🔧 Configuración de entorno

### Frontend
- `VITE_EMAILJS_SERVICE_ID`: identificador del servicio de EmailJS; debe empezar por `service_` (con cualquier otro valor el formulario indica que el contacto no está configurado; ver `frontend/src/features/contact-form/api/contactApi.ts`).
- `VITE_EMAILJS_TEMPLATE_ID`: identificador de la plantilla de EmailJS.
- `VITE_EMAILJS_PUBLIC_KEY`: clave pública de EmailJS.

Desarrollo local: coloca las tres variables `VITE_EMAILJS_*` en `frontend/.env.local` (gitignored; las claves esperadas están documentadas en `frontend/.env.example`). Vercel mantiene los valores de producción en el panel del proyecto. Ya nada lee `VITE_API_BASE_URL` ni `PNPM_APPROVE_BUILDS`: si siguen en el panel de Vercel, bórralas.

---

## 🛠️ Desarrollo local

Node.js, pnpm y Python corren dentro de los contenedores del proyecto: el host necesita Docker con contenedores Linux y Compose, además de Git. Los comandos que preparan un clon, arrancan el sitio y pasan las puertas están en el [README](README.md#-ejecución-local), y las reglas a las que responden (cuándo se pasan las puertas y qué cuenta como verde) son el §1 de `AGENTS.md`; qué puertas hay lo dice `gates.txt`. Esta sección añade lo que hace falta saber de ellos para operar el sitio.

- **Una sola entrada.** `./dev` (`.\dev.cmd` en Windows) es el lanzador (`tools/launcher/`): ejecuta cada paso en un contenedor descrito por `compose.yaml`, `Dockerfile` y `tools/stack.txt`, y `./dev status` dice si hay un servidor de este clon en marcha.
- **Dependencias.** `./dev prepare` construye las imágenes e instala exactamente lo que fija `frontend/pnpm-lock.yaml`, con todos los scripts de instalación desactivados (`tools/react.sh`). `frontend/node_modules` es un volumen de Docker del clon, no una carpeta del host.
- **Servidor de desarrollo.** `./dev start` sirve la aplicación con recarga en caliente en `http://127.0.0.1:5173/` (`./dev start --port <n>` la publica en otro puerto) y `./dev stop` lo para. Se publica solo en la dirección de loopback: nada en el repositorio lo expone a la red local. También sirve llms.txt, robots.txt, `sitemap.xml` y las copias markdown; los shells HTML por ruta (títulos, canonical, JSON-LD) y 404.html solo existen en la salida del build.
- **Preview de producción.** `./dev build` escribe `frontend/dist/`, y `./dev start --preview` sirve ese bundle en `http://127.0.0.1:4173/`; abre el shell de una ruta en su dirección con barra final (p. ej. /about/). Corre un servidor por clon: para el de desarrollo antes de arrancar la preview.
- **Formato.** `./dev format-fix` reescribe lo que rechaza la puerta `format`.
- **Hooks de Git.** Viven en `.githooks/` y se activan una vez por clon con `git config core.hooksPath .githooks`. Los dos llaman al lanzador: `commit-msg` comprueba el mensaje de commit (`tools/board/commit_message.py`) y `pre-push` pasa las puertas, como dice *Pipeline CI/CD* más arriba.

Las reglas de arquitectura y qué hace cumplir cada una están en `docs/ARCHITECTURE.md` y en la [Guía de arquitectura](ARCHITECTURE.md#-reglas-de-feature-sliced-design).

### Verificación de estados de carga

Verificado en **2026-10-14** (línea base) y actualizado en **2026-11-25** durante «Mesa de Taller»: las puertas locales (`.\dev.cmd verify` / `./dev verify`) y las comprobaciones de preview en Chromium headless cubren claro y oscuro, pantallas estrechas (`320 px` a `24 px`), movimiento reducido, bundles/estilos bloqueados, sustitución por React y fallback sin JS. Las comprobaciones de galería cubren imágenes pendientes/fallidas, reintento manual, navegación, zoom y foco de teclado, incluidas pantallas horizontales de poca altura. Repite estas comprobaciones al cambiar el comportamiento de carga y restaura después los ajustes de red y movimiento:

- Desactiva la caché y limita la velocidad de red; después abre una galería. Comprueba el indicador de carga con nombre accesible, el área estable de la imagen, la navegación y el cierre disponibles, y el zoom desactivado hasta que cargue la imagen seleccionada. Cambia de imagen antes de que terminen las peticiones y vuelve a abrir una imagen en caché; un resultado antiguo no debe sustituir el estado actual.
- Bloquea la petición de una imagen `-full.webp`. Comprueba el texto de error y Reintentar; desbloquéala y reintenta una vez. Mantén estable el foco de teclado durante el reintento y tras el éxito, y comprueba que cerrar devuelve el foco al control de apertura. Repite en anchuras estrechas y con movimiento reducido.
- Bloquea el bundle de entrada de la aplicación y recarga una ruta. El HTML inicial debe mostrar solo la marca del portfolio y un indicador indeterminado con nombre accesible, sin textos visibles dependientes del idioma. Su giro CSS continúa hasta que React lo sustituye y se desactiva con movimiento reducido. Bloquea también la hoja de estilos de la app para verificar la presentación incrustada. Restaura las peticiones y recarga: React debe sustituirlo sin una espera impuesta.
- Desactiva JavaScript en un shell generado y en 404.html: el indicador inicial debe desaparecer y los enlaces de texto sin JS deben funcionar. El build genera este fallback, así que compruébalo con la preview de producción (`./dev start --preview`), no con el servidor de desarrollo. Comprueba claro y oscuro y el movimiento reducido con JavaScript activado.

Referencias de diseño contrastadas antes de implementar:

- [GoogleChrome Modern Web Guidance: spinner](https://github.com/GoogleChrome/modern-web-guidance-src/blob/9fbd1d0805ad8a37481fda4757d9b105d6a09c25/guides/ui-components/spinner/guide.md) respalda el progreso nativo indeterminado con nombre accesible y el movimiento CSS eficiente; esta implementación usa un aro de borde sencillo y elimina el movimiento con la preferencia de movimiento reducido. [`root.render` de React](https://react.dev/reference/react-dom/client/createRoot#root-render) documenta la sustitución del contenido inicial de la raíz.
- Los patrones WAI de [carrusel](https://www.w3.org/WAI/ARIA/apg/patterns/carousel/) y [diálogo modal](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/) orientan los controles, el teclado y el foco; los [mensajes de estado](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html) orientan los anuncios sin mover el foco.
- El progreso nativo y esqueletos CSS cubren los estados de carga en React; la [referencia de MDN sobre imágenes completadas](https://developer.mozilla.org/en-US/docs/Web/API/HTMLImageElement/complete) explica por qué `complete` por sí solo no distingue una carga correcta desde caché de una imagen fallida.

---

## 🧠 Gestión de contenido

No hay CMS ni panel de administración. Todo el contenido es **JSON estático + imágenes autohospedadas**, editado directamente en el repositorio. Cada push a `main` despliega automáticamente vía Vercel.

Las rutas de esta sección son relativas a `frontend/`.

### 1. Editar contenido

El contenido vive en `src/entities/<entidad>/api/data.json`:

| Contenido | Fichero | Notas |
|---|---|---|
| Perfil | `src/entities/profile/api/data.json` | campos bilingües (`subtitleEn`/`subtitleEs`, …); `focusAreas` son las cuatro tarjetas de Inicio (etiqueta bilingüe y tecnologías) |
| Proyectos | `src/entities/project/api/data.json` | ordenado por `order` asc; el flag `featured` controla la parrilla de inicio |
| Habilidades | `src/entities/skill/api/data.json` | ordenado por `order` asc; `appliedEn`/`appliedEs` recogen ejemplos concretos; `level` 0–100 sigue eligiendo competencias principales (`>= 70`) para Sobre mí y `knowsAbout` del JSON-LD; `category` es una de `SKILL_CATEGORY_ORDER` (`src/entities/skill/model/categories.ts`, que además fija el orden de los grupos en la página de habilidades); una categoría nueva necesita también su etiqueta en `skills.categories` (`src/shared/config/i18n.ts`, EN y ES) y en `tooling/agent-files/labels.ts`; los tests exigen las tres |
| Experiencia | `src/entities/experience/api/data.json` | ordenado por `endDate` DESC (sin fecha primero), luego `startDate` DESC; omitir `endDate` en puestos actuales; las fechas van en formato `YYYY-MM-DD` y se muestran como mes y año (`mar 2025 – jun 2025`) |
| Idiomas | `src/entities/spoken-language/api/data.json` | ordenado por `order` asc |

**Añadir un proyecto:** añade un objeto al array de proyectos con `id` (slug), textos bilingües, `technologies`, `images`, `links`, `type`, `featured` y el siguiente valor de `order`. Para colocarlo en otra posición, insértalo ahí y renumera el `order` de las entradas siguientes: el array debe seguir ordenado por `order`.

- `images` es la galería en orden; la primera es la portada de la tarjeta. Cada entrada es `{ "base": "/images/projects/<slug>/<NN>-<nombre>", "fullWidth": <ancho del fichero -full en px>, "altEn": "…", "altEs": "…" }`, donde `<NN>` es su posición en la galería (`00`, `01`, …) y los textos alternativos describen lo que muestra la captura (250 caracteres como máximo; la galería también los muestra como pie de imagen). Los tests comprueban que existen las tres variantes (ver más abajo) y que `fullWidth` coincide con el fichero.
- `videos` es opcional y guarda como mucho un vídeo por idioma: `{ "es": { "base": "/videos/projects/<slug>/<slug>_<descripcion>-es", "width": …, "height": …, "label": "…", "transcript": "…" } }`. La tarjeta lo ofrece como una vista más, solo a quien lee en ese idioma. `label` nombra el vídeo para las tecnologías de asistencia y `transcript` escribe lo que se dice y lo que se ve; el tamaño es el de sus dos ficheros (ver *Añadir un vídeo*).
- `links` es la lista de botones de la tarjeta, en orden: `{ "kind": "site" | "download" | "googlePlay" | "microsoftStore" | "repository" | "documentation", "url": "https://…" }`. `site`, `download`, `googlePlay` y `microsoftStore` son principales (botones rellenos; llms.txt usa el primer enlace principal); `repository` y `documentation` son secundarios. No enlaces un repositorio privado, que sería una página que los visitantes no pueden abrir, e indica en la descripción que el código fuente es privado.
- **Nuevo tipo de enlace** (p. ej. un botón de App Store): añádelo a `PROJECT_LINK_KINDS` en `src/entities/project/model/projectLinks.ts` (clave de etiqueta y énfasis), su etiqueta en `projects.links` de `src/shared/config/i18n.ts` (EN y ES, en español solo con la primera letra en mayúscula), su etiqueta de copia markdown en `tooling/agent-files/labels.ts` y su icono en `LINK_ICONS` (`src/entities/project/ui/ProjectCard.tsx`). TypeScript y `labels.test.ts` fallan hasta que existen los cuatro; la lógica de la tarjeta no cambia.

**Descripción en la tarjeta:** la tarjeta muestra el primer párrafo y un botón *Leer más* para el resto, así que el primer párrafo debe explicar por sí solo qué es el proyecto y con qué está hecho.

**Texto enriquecido:** las descripciones pueden guardar saltos de línea como secuencias literales `\n` y listas como líneas que empiezan por `●` (también `•`, `*`, `◦`, `▪`, `-`). Un `●`, `•`, `◦` o `▪` en mitad de una línea empieza una viñeta nueva; `-` y `*` solo cuentan al principio de la línea, así que "Frontend - React" sigue siendo una sola frase. `src/shared/lib/richText.ts` normaliza ambas convenciones para la UI y las copias markdown generadas.

**Distintivo Disponible para trabajar:** el hero de inicio y la página de experiencia, y sus copias markdown, muestran *Open to work* / *Disponible para trabajar* (`common.openToWork` en `src/shared/config/i18n.ts`, `openToWork` en `tooling/agent-files/labels.ts`). `StatusBadge` conserva el verde de estado positivo sobre una superficie opaca en claro y oscuro. No es un campo de datos: para dejar de mostrarlo, quita el `StatusBadge` de `src/pages/home/ui/HomePage.tsx` y `src/pages/experience/ui/ExperiencePage.tsx` y las llamadas a `openToWorkLine` de `tooling/agent-files/twins.ts`, y actualiza `twins.test.ts`.

**Animaciones:** la cabecera y el cajón móvil ofrecen un botón directo e independiente para pausar o reanudar las animaciones decorativas (`PixelGoblin` y el punto de disponibilidad). La elección se guarda para futuras visitas; si el navegador bloquea el almacenamiento, sigue funcionando durante la sesión actual. La preferencia de movimiento reducido del sistema tiene prioridad y mantiene alcanzable el botón con explicación mediante `aria-describedby`.

**Enlaces por idioma:** las páginas en español viven en las URLs raíz (la raíz, `/about`, …) y las páginas en inglés tienen sus propias URLs bajo `/en` (`/en`, `/en/about`, …), cada una con shells HTML y metadatos Open Graph localizados, y cambiar el idioma con el conmutador directo `ES`/`EN` actualiza automáticamente la barra de direcciones. Añadir `?lang=es` (o `?lang=en`) a la dirección de cualquier página sigue funcionando como override explícito: el idioma queda guardado para ese visitante igual que si lo hubiera elegido en la cabecera, y la dirección se normaliza a la ruta localizada sin el parámetro.

### 2. Añadir imágenes

Cada imagen de proyecto se guarda en **tres variantes WebP** (calidad 82) bajo `public/images/projects/<slug>/`, todas con el nombre `base` que figura en `data.json`:
- `<nombre>-thumb.webp` — 160 px de ancho, usada por la tira de miniaturas de la galería
- `<nombre>-800.webp` — 800 px de ancho, usada por la portada de la tarjeta de proyecto
- `<nombre>-full.webp` — tamaño original, usada por la galería a pantalla completa y, en pantallas de alta densidad, por la portada de la tarjeta (`srcset`)

Genéralas con `ffmpeg` compilado con libwebp (no se descarga nada), con un nombre de salida que indique la posición en la galería y el contenido:

```bash
cd frontend
src=ruta/a/captura.png                                   # tu propia imagen de origen
out=public/images/projects/<slug>/NN-<slug>_<descripcion>
ffmpeg -i "$src" -vf "scale='min(160,iw)':-2:flags=lanczos" -c:v libwebp -quality 82 "$out-thumb.webp"
ffmpeg -i "$src" -vf "scale='min(800,iw)':-2:flags=lanczos" -c:v libwebp -quality 82 "$out-800.webp"
ffmpeg -i "$src" -c:v libwebp -quality 82 "$out-full.webp"
```

Nunca se amplía: `min(…, iw)` mantiene un origen más estrecho en su propio ancho, así que un origen de 800 px de ancho o menos da un fichero `-800` del mismo tamaño que el `-full` (los tests comprueban el ancho de cada variante frente a `fullWidth`). Anota el ancho del fichero `-full` como `fullWidth`.

- **Portadas y contenido de la galería:** la tarjeta muestra la portada en 16:9 (`PROJECT_COVER_RATIO`) y los tests exigen exactamente esa proporción en las tres variantes. Recorta una captura real a su contenido, o amplíala con filas de su propio fondo liso cuando se quede corta; nunca incluyas la interfaz del navegador en una captura. Las diapositivas de la galería muestran el producto o sus funciones; no añadas diapositivas que contengan solo un logotipo, tampoco como portada.
- **Sin restos:** los tests fallan con cualquier fichero de `public/images/projects/` que ningún proyecto muestre, así que borra las variantes antiguas al sustituir o quitar una imagen.
- **Otras imágenes:** solo WebP (calidad 82 para las capturas, 85 para la foto de perfil), sin hosts de imágenes externos. La foto de perfil vive en `public/images/profile/` y su fallback es `public/profile-fallback.webp`.
- **Vista previa social:** `public/og-cover-mesa-taller-gonzalo-martinez-garcia.jpg` (JPEG de 1200×630, calidad 85; los crawlers sociales rechazan WebP): el nombre, el puesto y el stack principal en Inter Variable sobre la ficha oscura «Mesa de Taller», sin foto ni logotipo, renderizada en Chrome o Edge headless desde `tooling/og-cover/og-cover.html`, que dice cómo. `index.html` la enlaza desde `og:image` y `twitter:image` con una ruta relativa a la raíz (el build la hace absoluta); cada shell la describe en `og:image:alt` y `twitter:image:alt` en su idioma, desde `SOCIAL_IMAGE_ALT` en `tooling/agent-files/shell.ts` (el texto de `index.html` solo sirve al servidor de desarrollo). Las redes sociales guardan en caché las vistas previas por URL, así que una imagen cambiada lleva un nombre de fichero nuevo; tras el despliegue, refresca las vistas previas con LinkedIn Post Inspector y Facebook Sharing Debugger, y sube la imagen nueva como vista previa social del repositorio en GitHub (*Settings → General → Social preview*), que guarda su propia copia y no tiene API.
- **Iconos:** el monograma «G» en paleta «Mesa de Taller» (cuadrado carbón con filete sutil, «G» crema y punto naranja acento) en `public/icons/`: `g-workbench.svg` (el que prefieren los navegadores), `g-workbench.ico` (16, 32 y 48 px) y `g-workbench-180.png` (icono apple-touch). Un icono cambiado lleva nombres de fichero nuevos y enlaces nuevos en `index.html`; la puerta `tests` comprueba que existe cada icono e imagen social que enlaza `index.html`.

**Inmutabilidad de caché:** Vercel sirve `/assets/*`, `/images/*`, `/videos/*` y `/icons/*` con `Cache-Control` immutable de 1 año. Vite pone hash en los nombres de JS/CSS, así que se refrescan en cada build; los nombres de imágenes, vídeos e iconos no. Si reemplazas el contenido de una imagen, **renombra el fichero** (conserva su prefijo numérico, que es la posición en la galería, y cambia la parte descriptiva, p. ej. `02-gonzaloapps-site_quotidia` → `02-gonzaloapps-site_quotidia-gallery`; renombra juntas las variantes `-thumb`, `-800` y `-full` para que compartan nombre base) y actualiza `base` en `data.json`; de lo contrario los visitantes recurrentes verán la imagen antigua hasta un año. `index.html` siempre se revalida, así que cada despliegue se ve al instante.

### 3. Añadir un vídeo

El vídeo de un proyecto son dos ficheros del mismo tamaño en `public/videos/projects/<slug>/`, con el nombre del proyecto, lo que enseña y el idioma que habla:
- `<slug>_<descripcion>-<idioma>.mp4` — el vídeo, ligero para la web (H.264 y AAC, que reproduce cualquier navegador)
- `<slug>_<descripcion>-<idioma>-poster.webp` — el fotograma que se ve hasta que alguien lo pone en marcha

Prepáralos desde el original con el mismo `ffmpeg` de las imágenes (no se descarga nada):

```bash
cd frontend
src=ruta/al/original.mp4                                 # a toda calidad, con los subtítulos en la imagen
out=public/videos/projects/<slug>/<slug>_<descripcion>-<idioma>
ffmpeg -i "$src" -map 0:v:0 -map "0:a:0?" -c:v libx264 -preset veryslow -crf 23 -profile:v high -level:v 4.0 -refs 4 -pix_fmt yuv420p -c:a copy -movflags +faststart -map_metadata -1 "$out.mp4"
ffmpeg -ss <segundo> -i "$src" -frames:v 1 -c:v libwebp -quality 82 "$out-poster.webp"
```

- **Calidad:** el sonido se copia, no se vuelve a codificar, cuando el del original ya es AAC; si es otro, cambia `-c:a copy` por `-c:a aac -b:a 192k`. Compara la imagen con el original antes de publicarla y baja `-crf` si se nota la diferencia. `-level:v 4.0` y `-refs 4` permiten que también lo reproduzca un móvil antiguo. Si `ffprobe` no enseña etiquetas de color en el original, añade `-vf setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv`; sin ellas, un navegador puede suponer otras y cambiarle los colores.
- **Que empiece enseguida:** `-movflags +faststart` pone el índice del fichero al principio, así que se ve mientras se descarga.
- **Subtítulos y transcripción:** los subtítulos van en la imagen, porque mucha gente lo ve sin sonido y el reproductor no añade ninguno. La `transcript` es para quien no puede verlo u oírlo.
- **Sin restos:** los tests fallan con cualquier fichero de `public/videos/` que ningún proyecto muestre. Un vídeo cambiado lleva un nombre de fichero nuevo, como una imagen cambiada.

### 4. Verificar

Desde la raíz del repositorio:

```bash
./dev verify -- tests lint build    # Windows: .\dev.cmd verify -- tests lint build
```

La puerta `tests` lleva los tests de integridad de datos: FALLAN si falta una variante de imagen, su ancho no cuadra o no se usa, una portada no es 16:9, un vídeo o su portada faltan, sobran o no miden lo anotado, hay un texto alternativo o un enlace no válido, o se rompe el contrato/orden.

### 5. Publicar

Antes de publicar un cambio visual, previsualiza el build de producción (`./dev build` y después `./dev start --preview`) y comprueba los controles directos de cabecera, el cajón móvil (`<dialog>`), la navegación por teclado, la galería de imágenes, los conmutadores de vista de los proyectos (`Vista`, `Vídeo` y `Arquitectura`) y el distintivo de disponibilidad en Inicio y Experiencia, en escritorio y anchuras estrechas (`light` y `dark`). Comprueba tanto la pausa de animaciones guardada como el movimiento reducido del sistema. No hace falta enviar mensajes de prueba a EmailJS; su plazo y sus fallos se prueban con un SDK simulado. Las mediciones de navegador registradas viven en [DESIGN.md](../../DESIGN.md).

Haz commit y push a `main` → el hook `.githooks/pre-push` ejecuta las puertas antes de que nada salga de la máquina, y Vercel despliega automáticamente. No hay CI en GitHub.

---

## 🚫 Aviso legal

**© 2026 Gonzalo Martínez García. Todos los derechos reservados.**

Este software es **propietario** y se proporciona **únicamente con fines de evaluación**.
- **Queda estrictamente prohibida la copia**, modificación, distribución o uso no autorizado de este software por cualquier medio.
- **No está permitido el uso personal para otros portafolios.**
- Consulta el archivo [LICENSE](../../LICENSE) para los términos y condiciones completos.

---

**Desarrollado por Gonzalo Martínez García**
*Desarrollador Full Stack*
