---
title: El lint suma las reglas con tipos que cazan fallos y no daban hallazgos
date: 2026-12-01
phase: H2
---
**Objetivo y dueño:** herramienta; ajuste de la parte 3 de `H2`
(`#2026-11-30-h2-3-type-aware-lint`). El agente le preguntó al dueño «¿Añado las
reglas de coste cero antes de que confirmes la lista, o la confirmas tal cual?», y
el dueño respondió «Sí, añádelas». La lista sigue `provisional` en
`#typing-does-not-check-indexed-access-or-type-aware-lint` hasta que la confirme.
Fuera: las cuatro reglas que piden arreglar código y el cierre del tramo.

**Qué cambió.**

- **Nueve reglas más en `TYPE_AWARE_RULES`** (`frontend/eslint.config.js`):
  no-array-delete, no-base-to-string, no-duplicate-type-constituents,
  no-for-in-array, no-redundant-type-constituents, only-throw-error,
  prefer-promise-reject-errors, restrict-plus-operands y unbound-method. Ninguna da
  hallazgos en el código, así que no cambia nada fuera de la configuración.
- **Su caso cada una** en `frontend/eslint.config.test.ts`, que la ve saltar sobre
  el fichero más pequeño que la rompe; el formato lo dejó `./dev format-fix`.
- **Documentos:** el registro de la decisión cuenta las diecinueve y quita de la
  refutación el punto que estas resuelven; la viñeta del §3 de `AGENTS.md` nombra
  la nueva familia de fallos; `docs/TOOLING.md` cita esta entrega en la parte.

**Cómo se verificó.**

- **Al arrancar:** el árbol estaba limpio sobre `2385310`, que el hook `pre-push`
  verificó al publicarlo (9 puertas en verde).
- **Sin hallazgos:** el lint del host con las diecinueve reglas sale limpio.
- **Visto fallar:** con las reglas en `warn` en vez de `error`, la puerta `tests`
  salió en rojo en los diecinueve casos de reglas con tipos, los nueve nuevos
  incluidos; se restauró con la edición inversa.
- **Las puertas:** la verificación completa en verde, con 523 tests, repetida hasta
  que no regeneró nada.

**Pendiente.** Que el dueño confirme la lista y, después, cerrar `H2`.
