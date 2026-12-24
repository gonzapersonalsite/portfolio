---
title: El nombre completo del dueño pasa a ser el único en todo el portafolio
date: 2026-12-24
phase: none
---
**Objetivo y dueño:** producto; cambio de nombre dictado por el dueño. No abre
fase. Decisiones: `#visible-brand-is-the-owner-name` (reescrita con lo
dictado), `#brand-accent-marks-the-surname` y
`#public-role-is-full-stack-developer` (puestas al día). Sustituye lo que la
entrega `#2026-12-24-experience-title-dates-and-linkedin-url` dejó en
«Pendiente» sobre el nombre.

**Qué cambió.**

- El dueño dictó que su nombre sea siempre `Gonzalo Martínez García`. El agente
  le había puesto tres opciones (no tocarlo, que era la recomendada; cambiarlo
  solo en GitHub; cambiarlo en GitHub y aquí) y no eligió ninguna: «es mejor
  cerrar cualquier ambigüedad y poner en todos lados siempre Gonzalo Martínez
  García».
- Datos: `fullNameEn` y `fullNameEs` llevan el nombre completo y `logoText`
  pasa a `GONZALO MARTÍNEZ GARCÍA`. El campo `alternateName` sale del dato, del
  tipo `Profile`, del pie y del JSON-LD: ya no hay un segundo nombre que
  mantener. El pie usa el nombre del perfil.
- Textos: los 28 títulos y descripciones de
  `frontend/src/shared/config/i18n.ts`, los 24 de
  `frontend/tooling/agent-files/routes.ts`, los metadatos y los textos
  alternativos de la tarjeta en `frontend/index.html` y
  `frontend/tooling/agent-files/shell.ts`, la descripción de
  `frontend/package.json`, los dos README y `DESIGN.md`.
- Marca: en `Navbar.tsx` el acento empieza tras el primer espacio, así que lo
  llevan los dos apellidos, y la pantalla de arranque los atenúa igual. Cuando
  el nombre no cabe en una línea, el salto cae tras «GONZALO»
  (`text-wrap: balance` en la barra, en el cajón móvil y en el arranque). Entre
  1024 y 1103 px, donde el menú en línea deja menos sitio, los botones de tema
  y de animaciones se quedan en icono, como en el móvil, y conservan su nombre
  accesible.
- Tarjeta social nueva, `og-cover-mesa-taller-gonzalo-martinez-garcia.jpg`
  (JPEG 1200×630, calidad 85), con el nombre en dos líneas. La anterior se
  retira; `og:image`, `twitter:image` y la documentación la siguen.
- Las cuatro capturas del proyecto `portfolio` se rehicieron a 1440×810, en
  tema oscuro y en inglés, con nombres nuevos (`*-full-name-dark-en`); las doce
  variantes anteriores se retiran. La de Sobre mí recoge además el resumen que
  cambió en la entrega anterior.
- Documentación al día: `OPERATIONS.md`, `ARCHITECTURE.md`,
  `docs/ARCHITECTURE.md`, sus copias en español y la skill
  `portfolio-conventions` nombran la tarjeta nueva y ya no el campo retirado.
- Las dos decisiones que decían que `Junior` podía aparecer en textos de
  disponibilidad dicen lo que vale hoy: el dueño decidió en esta sesión que
  tampoco aparezca ahí, y el estado de su perfil de GitHub ya no lo lleva.

**Cómo se verificó.** El árbol partía de `1421bc5`, que el hook `pre-push`
verificó al publicarlo. Con el defecto puesto —el nombre cambiado solo en
`fullNameEn` y en `logoText`— la puerta `tests` salió roja con tres fallos: el
test nuevo del perfil (`fullNameEs` seguía corto), el test nuevo de la barra
(el acento caía solo en «GARCÍA») y el de arranque (la pantalla decía la marca
anterior). Con el cambio completo, `.\dev.cmd verify` terminó con
`RESULT: 8 puertas, 0 en rojo` y 527 tests. Antes hubo que pasar
`.\dev.cmd prepare`: tocar la descripción de `frontend/package.json` cambia la
huella de dependencias, y la restauración sale del lockfile sin cambios y con
los scripts desactivados.

En navegador, sobre el servidor de desarrollo y en los dos idiomas, la
cabecera no desborda en 21 anchos entre 320 y 1440 px y mide 61 o 62 px de
alto; la marca ocupa una o dos líneas desde 355 px y tres a 320 y 340 px. En
el cajón móvil y en la pantalla de arranque el nombre queda en dos líneas a
320 px, con los dos apellidos juntos. El pie, la línea de identidad, los
títulos y los metadatos muestran el nombre completo, las doce variantes nuevas
y la tarjeta responden `200` y la consola queda sin errores. En la tarjeta, el
nombre ocupa x 467–733 y x 346–854 y el puesto x 428–772, dentro del cuadrado
central (285–915), y todo el texto queda a más de 64 px de cada borde. En el
build, ningún fichero de `frontend/dist/` conserva el nombre corto ni el campo
retirado.

**Pendiente.** Tras el despliegue quedan los pasos manuales de
`OPERATIONS.md`: subir la tarjeta nueva como vista previa social del
repositorio en GitHub (`#github-social-preview-is-a-tolerated-copy`) y
refrescar la vista previa en LinkedIn. Fuera de este repositorio el nombre
corto sigue en otros proyectos y cuentas del dueño; cambiarlo allí lo decide
él, repositorio a repositorio.
