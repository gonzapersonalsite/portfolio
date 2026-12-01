# Plan de herramienta (el trabajo que no es del producto)

**Qué planifica:** el andamio con el que se construye el producto — el
contrato, las puertas, los arneses, el tablero y la gobernanza de los
documentos. **No planifica nada que el usuario vaya a ver**: eso es `ROADMAP.md`,
y esa frontera es la regla dura 5 de `../AGENTS.md`.

## Cómo leer este plan

- **Un tramo entrega una propiedad del andamio**, no una tarea suelta: algo que
  antes no se podía garantizar y después sí, verificado por una puerta.
- **Los números son IDENTIDAD, no secuencia.** El orden de trabajo, en una línea:

  **H0 ✔ → H1 ✔ → H2 (IN PROGRESS)**

- **La línea, las cabeceras y las partes siguen las reglas de `ROADMAP.md`:**
  qué puede nombrar la línea, quién decide las partes, quién las marca DONE y
  dónde va el porqué de cada cifra.
- **Este plan cede el paso.** Ningún tramo interrumpe una fase del producto en
  curso: el andamio se arregla entre fases, o cuando una fase tropieza con él.
- **Un tramo que cierra archiva su cuerpo** en `archive/TOOLING.md` y deja lápida.
- **El andamio que ningún tramo recoge** se registra `open`, como cualquier
  hueco, con el tramo que tropezaría con él o `none` y el motivo (regla dura 5
  de `../AGENTS.md`); no se cuelga del primero que quede abierto.

## H0 — Adoptar el andamio en el repositorio existente (DONE)

- Cuerpo y entregas archivados en `archive/TOOLING.md`.

## H1 — Incorporar las puertas y el stack React (DONE)

- Cuerpo y entregas archivados en `archive/TOOLING.md`.

## H2 — Endurecer el tipado: acceso indexado, propiedades opcionales y lint con tipos (IN PROGRESS)

- **Propiedad que busca:** el compilador y el lint rechazan lo que hoy solo
  cazan los tests —el acceso por índice sin comprobar, la propiedad opcional
  confundida con un `undefined` explícito y los fallos que solo se ven con
  información de tipos—, sostenido por las puertas `typecheck` y `lint`. Qué
  reglas de lint entran lo eligió el dueño dentro del tramo, y queda provisional
  hasta que lo confirme (`#typing-does-not-check-indexed-access-or-type-aware-lint`).
- **Partes**, en el orden que confirmó el dueño
  (`#h2-is-cut-by-the-cost-of-each-check`):
  1. **Propiedades opcionales exactas — DONE.** exactOptionalPropertyTypes en
     `frontend/tsconfig.app.json` y `frontend/tsconfig.node.json`, con sus
     hallazgos corregidos (`#2026-11-30-h2-1-exact-optional-property-types`).
  2. **Acceso indexado comprobado — DONE.** noUncheckedIndexedAccess en los dos, con
     sus hallazgos corregidos sin acallarlos
     (`#2026-11-30-h2-2-checked-indexed-access`).
  3. **Lint con información de tipos — DONE.** El servicio de proyectos de
     TypeScript en el lint y las reglas con tipos que el dueño eligió al empezarla
     (`#2026-11-30-h2-3-type-aware-lint`), con las que no daban hallazgos añadidas
     después (`#2026-12-01-h2-3-zero-cost-type-aware-rules`).
