---
title: El lint usa información de tipos solo con las reglas que cazan fallos
state: provisional
date: 2026-11-30
domain: verification
phase: H2
criterion: Se revisa con el dueño antes de cerrar H2; tras releer la refutación, la confirma o cambia la lista de reglas.
---
**La puerta `lint` exige, con información de tipos, las reglas de typescript-eslint
que cazan fallos y ninguna de estilo:** await-thenable, no-deprecated,
no-floating-promises, no-misused-promises, no-unsafe-argument, no-unsafe-assignment,
no-unsafe-call, no-unsafe-member-access, no-unsafe-return y
switch-exhaustiveness-check. La lista vive en `TYPE_AWARE_RULES`
(`frontend/eslint.config.js`), y el servicio de proyectos de TypeScript le da los
tipos de `frontend/tsconfig.app.json` y `frontend/tsconfig.node.json`. El dueño la
eligió entre las dos opciones que le puso el agente; la otra era el preset
strictTypeChecked entero, cuyas reglas de estilo darían más de doscientos
hallazgos sin cazar ningún fallo. El compilador ya era estricto antes de esta
parte: exactOptionalPropertyTypes entró con H2.1 y noUncheckedIndexedAccess con
H2.2.

Una promesa que nadie espera se marca con `void`, y donde no es evidente por qué no
hay nada que esperar, un comentario lo dice. Un comparador de Vitest, que su tipo
deja en `any`, se guarda como `unknown`.

## Refutación

- **Hay reglas que cazan fallos y quedaron fuera sin motivo de coste.**
  only-throw-error, no-base-to-string, no-for-in-array, no-array-delete,
  prefer-promise-reject-errors, restrict-plus-operands, unbound-method y las de
  tipos duplicados o redundantes dan cero hallazgos en este código: entrarían
  gratis. no-implied-eval, no-misused-spread y no-unsafe-enum-comparison dan uno
  cada una, y no-unnecessary-condition, doce (habría cazado las ramas inalcanzables
  de `ProjectCard.tsx` que H2.2 quitó a mano).
- **`void` no distingue un descuido de una decisión.** no-floating-promises lo
  acepta siempre, así que un `void` puesto sin pensar esconde un rechazo real; lo
  sostiene solo el comentario de al lado, y la revisión.
- **El lint cuesta más.** La puerta pasa de una referencia de 3,3 s a 16,6 s, y el
  test del lint tipa código en cada caso de estas reglas.

**Lo que se mantiene:** la lista es la que el dueño eligió con las cifras delante,
y ampliarla con las reglas de coste cero es añadir entradas a `TYPE_AWARE_RULES` y
sus casos, sin tocar nada más; el agente lo propone al dueño antes de confirmar.
Las de un hallazgo o más piden arreglar código, y no-unnecessary-condition choca a
veces con guardas que el acceso indexado obliga a escribir.
