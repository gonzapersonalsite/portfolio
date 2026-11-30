---
title: El compilador comprueba el acceso indexado y la portada de un proyecto la garantiza su tipo
date: 2026-11-30
phase: H2
---
**Objetivo y dueño:** herramienta; parte 2 de `H2`, que el dueño ordenó («Sí,
empieza H2.2») con el corte confirmado en `#h2-is-cut-by-the-cost-of-each-check`.
Fuera de la parte: el lint con información de tipos (H2.3).

**Qué cambió.**

- **La opción:** noUncheckedIndexedAccess entra en `frontend/tsconfig.app.json` y
  en `frontend/tsconfig.node.json`. Activada dio 73 errores, uno más que lo medido:
  en `frontend/src/pages/not-found/model/terminalCommands.ts` las dos opciones de
  H2 se combinaban sobre el mismo `detail`.
- **Ningún hallazgo se acalla con una aserción.** Cada uno se resolvió de una de
  tres formas:
  - **La garantía pasa al tipo en el borde.** Que todo proyecto tenga al menos una
    imagen lo exigía un test de datos; ahora lo dice `ProjectImages` y lo exige
    `toProjectImages` al cargar el JSON (en `frontend/src/entities/project/model/types.ts`,
    junto a `toProjectType`), así que la línea del test de datos que lo comprobaba
    sale. Con eso, las ramas de `frontend/src/entities/project/ui/ProjectCard.tsx`
    para un proyecto sin imágenes eran inalcanzables y salen (la portada de
    respaldo, el `alt` del título, la guarda al abrir la galería y la condición de
    la insignia), y la galería recibe `GallerySlides`, con al menos una
    diapositiva. Como `ProjectCard.tsx` era el único que pasaba a
    `frontend/src/shared/ui/ImageWithFallback.tsx` una fuente que podía faltar, el
    `src` de este vuelve a ser opcional sin admitir `undefined` explícito, y sale el
    comentario que lo justificaba en H2.1.
  - **El código deja de indexar.** El comando del terminal 404 se separa por el
    primer espacio en vez de por un `split`; el idioma base y la ruta sin consulta
    se recortan con un `replace`; el sprite del duende lee con `charAt` y busca el
    color con una guarda; `beatMotion` recuerda la última clave en vez de leer el
    final de sus listas; y `GAIT_WINDOWS` es una pareja, no una lista.
  - **El índice lo garantiza la lógica:** `itemAt`, nuevo en
    `frontend/src/shared/lib/itemAt.ts` con su test, devuelve el elemento y lanza un
    `RangeError` con el índice y la longitud si falta, en vez de dejar seguir un
    `undefined`. Lo usan la galería (el índice sale de una miniatura o de un paso
    módulo el total), el patrón de pasos del duende, las rutas y el shell de las
    herramientas, y los tests.
- **Documentos:** el §3 de `AGENTS.md` dice que `typecheck` exige el acceso
  indexado comprobado; `.agents/skills/portfolio-conventions/SKILL.md`, que un
  proyecto tiene al menos una imagen y quién lo exige;
  `#typing-does-not-check-indexed-access-or-type-aware-lint` se reescribe como lo
  único que queda abierto, el lint con tipos, con sus cifras medidas de nuevo
  sobre este código (266 hallazgos con el preset entero, 30 con las reglas que
  cazan fallos); `#h2-is-cut-by-the-cost-of-each-check` deja de citar las cifras
  exactas de antes; `docs/TOOLING.md` marca la parte.

**Cómo se verificó.**

- **Al arrancar:** el árbol estaba limpio sobre `5f548bc`, que el hook `pre-push`
  verificó al publicarlo (9 puertas en verde).
- **Tests primero:** el test de `itemAt` y los de `toProjectImages` se vieron fallar
  antes de existir las funciones.
- **Defectos reintroducidos, vistos fallar:**
  - con la galería leyendo `slides[currentIndex]` sin comprobar, `typecheck` salió
    en rojo (TS18048 en `ProjectGallery.tsx`);
  - con `toProjectImages` comparando con `null` en vez de con `undefined`, `tests`
    salió en rojo en «rejects a project without images, naming it»;
  - con `itemAt` comparando con `null`, `tests` salió en rojo en sus cuatro casos
    de error.

  Cada uno se restauró con la edición inversa.
- **Las puertas:** la verificación completa en verde, con 503 tests (7 nuevos),
  repetida hasta que no regeneró nada.

**Pendiente.** H2.3: el dueño elige qué reglas de lint con tipos entran
(`#typing-does-not-check-indexed-access-or-type-aware-lint`).
