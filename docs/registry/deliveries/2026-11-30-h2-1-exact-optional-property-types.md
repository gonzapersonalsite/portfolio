---
title: El compilador distingue una propiedad opcional ausente de una presente con undefined
date: 2026-11-30
phase: H2
---
**Objetivo y dueño:** herramienta; parte 1 de `H2`, que el dueño ordenó («Empieza
H2.1») con el corte confirmado en `#h2-is-cut-by-the-cost-of-each-check`. Fuera de
la parte: el acceso indexado (H2.2) y el lint con información de tipos (H2.3).

**Qué cambió.**

- **La opción:** exactOptionalPropertyTypes entra en `frontend/tsconfig.app.json` y
  en `frontend/tsconfig.node.json`. La segunda no tenía hallazgos; se activa igual
  para que la configuración de las herramientas no pueda reintroducirlos.
- **Los 3 hallazgos, corregidos en su causa:**
  - `frontend/src/shared/ui/ImageWithFallback.tsx`: su `src` admite `undefined`
    de forma explícita, porque el componente existe para eso (una fuente ausente
    muestra la imagen de respaldo) y `ProjectCard.tsx` le pasa la portada de un
    proyecto que podría no tenerla. Lleva un comentario que dice por qué.
  - `frontend/src/pages/not-found/model/useTerminalSession.ts`: la entrada del
    historial solo lleva `detail` cuando la salida del comando lo trae, en vez de
    copiarlo vacío.
  - `frontend/src/entities/project/ui/ProjectCard.test.tsx`: el ayudante del test
    recibe las propiedades que pasa, y sin argumento no pasa el nivel del título,
    así que los casos sin argumento siguen probando el valor por defecto (`h2`).
- **Documentos:** el §3 de `AGENTS.md` dice que `typecheck` exige propiedades
  opcionales exactas; `#typing-does-not-check-indexed-access-or-type-aware-lint`
  deja de contarla entre lo que queda fuera; `docs/TOOLING.md` marca la parte.

**Cómo se verificó.**

- **Al arrancar:** el árbol estaba limpio sobre `6536ba1`, que el hook `pre-push`
  verificó al publicarlo (9 puertas en verde), así que no se volvió a verificar.
- **El defecto, visto fallar:** con la opción activada se reintrodujo la copia de
  `detail` vacío en `useTerminalSession.ts`, y la puerta `typecheck` salió en rojo
  (TS2345 en la línea 68). Ese mismo código pasaba `typecheck` en `6536ba1`, sin la
  opción. Se restauró con la edición inversa.
- **Medido antes de activarla**, con el `tsc` de la serie 6 del host: 3 errores en
  `frontend/tsconfig.app.json` y 0 en `frontend/tsconfig.node.json`.
- **Las puertas que el cambio mueve:** `format`, `lint`, `typecheck` y `tests`
  (496 tests) en verde; `board: build` y `board: documents` en verde, repetidas
  hasta que no regeneraron nada.

**Pendiente.** H2.2 y H2.3, que siguen en el corte; la elección de reglas de H2.3
se le pide al dueño al empezarla.
