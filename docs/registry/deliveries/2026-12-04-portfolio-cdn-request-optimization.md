---
title: Se reducen las solicitudes evitables del portafolio
date: 2026-12-04
phase: none
---
**Objetivo y dueño:** producto; encargo del dueño para optimizar el consumo de
Vercel sin cambiar a un plan de pago. Parte del portafolio. Decisiones:
`#intent-based-page-prefetch`, `#browser-cache-public-text` y
`#no-trailing-slash-canonical-urls`.

**Qué cambió.**

- El router deja de precargar todas las rutas cuando el navegador está ocioso:
  solo carga el destino al señalar o enfocar un enlace interno, salvo en
  conexiones móviles o limitadas (`frontend/src/app/routing/AppRouter.tsx`).
- Los gemelos Markdown, los textos para agentes, `robots.txt` y `sitemap.xml`
  llevan `Cache-Control: public, max-age=86400`. Un navegador que los haya leído
  puede reutilizarlos durante un día y evitar otra solicitud al CDN; un HIT del
  edge de Vercel sigue contando como solicitud CDN.
- `trailingSlash: false` unifica las rutas canónicas sin barra. Es una mejora
  SEO, no un ahorro: una visita a la variante con barra puede sumar la
  redirección como otra solicitud y aumentar la CPU de CDN.
- La configuración, sus pruebas, las dos guías de operación y la skill de
  convenciones describen la misma política.

**Cómo se verificó.**

- Al reintroducir temporalmente la precarga masiva, la prueba falló al detectar
  la descarga de About antes de cualquier interacción. Retirada la sonda, la
  suite pasó: 525 tests y 0 fallidos.
- Las puertas seleccionadas pasaron: `board: tests` (830 comprobaciones),
  `board: build`, `board: documents` (28 comprobaciones), `format`, `lint`,
  `typecheck`, `tests` y `build`.
- En el navegador local, una carga limpia descargó solo el código de Inicio;
  el foco de teclado en About cargó ese destino. Consola sin errores ni avisos.
- En el panel de Vercel, del 4 de noviembre al 4 de diciembre, el equipo
  registró 791.283 solicitudes: `kanban-board-app` 787.030 (99,5%),
  `portafolio` 3.049 (0,4%) y `pokedex` 1.204 (0,2%). Cleveland acumuló
  787.033 solicitudes del equipo; en Kanban fueron 786.703 (100,0% mostrado).
  La guía oficial recomienda este desglose por proyecto y región. El principal
  consumo pertenece a otro proyecto, no al portafolio.

**Pendiente.**

- El dueño confirmó las tres decisiones; tras el despliegue se comprobaron en
  producción con `curl -I` la ventana de caché (`/robots.txt`, `/sitemap.xml`,
  `/llms.txt` y `/about/index.md` con `max-age=86400`; `/assets/` y `/icons/`
  inmutables) y la canonicalización (`/about/` responde 308 hacia `/about`). La
  navegación se verificó en el navegador local sobre el mismo artefacto.
- No se desplegó ni se modificó ningún otro repositorio. La guía de Vercel
  también señala remontajes frecuentes y sondeo excesivo; la siguiente parte
  debe investigar `kanban-board-app`, que concentra el consumo del equipo, y
  después `pokedex`. La cadencia del contrato requiere revisar esta parte antes
  de empezar la siguiente.
