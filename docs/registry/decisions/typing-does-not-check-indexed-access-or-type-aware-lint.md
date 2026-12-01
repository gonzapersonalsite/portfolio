---
title: El lint usa información de tipos solo con las reglas que cazan fallos
state: provisional
date: 2026-12-01
domain: verification
phase: H2
criterion: Se revisa con el dueño antes de cerrar H2; tras releer la refutación, la confirma o cambia la lista de reglas.
---
**La puerta `lint` exige, con información de tipos, las reglas de typescript-eslint
que cazan fallos y ninguna de estilo.** Son diecinueve, en `TYPE_AWARE_RULES`
(`frontend/eslint.config.js`): promesas sin tratar (await-thenable,
no-floating-promises, no-misused-promises, prefer-promise-reject-errors), valores
`any` que se cuelan (no-unsafe-argument, no-unsafe-assignment, no-unsafe-call,
no-unsafe-member-access, no-unsafe-return), declaraciones obsoletas
(no-deprecated), `switch` que no cubren todos los casos
(switch-exhaustiveness-check) y valores usados como lo que no son (no-array-delete,
no-base-to-string, no-duplicate-type-constituents, no-for-in-array,
no-redundant-type-constituents, only-throw-error, restrict-plus-operands,
unbound-method). El servicio de proyectos de TypeScript les da los tipos de
`frontend/tsconfig.app.json` y `frontend/tsconfig.node.json`.

El dueño eligió las diez primeras entre las dos opciones que le puso el agente (la
otra era el preset strictTypeChecked entero, cuyas reglas de estilo darían más de
doscientos hallazgos sin cazar ningún fallo), y después mandó añadir las nueve que
cazan fallos y no daban ningún hallazgo en este código. El compilador ya era
estricto: exactOptionalPropertyTypes entró con H2.1 y noUncheckedIndexedAccess con
H2.2.

Una promesa que nadie espera se marca con `void`, y donde no es evidente por qué no
hay nada que esperar, un comentario lo dice. Un comparador de Vitest, que su tipo
deja en `any`, se guarda como `unknown`.

## Refutación

- **Quedan fuera reglas que cazan fallos porque piden arreglar código.**
  no-implied-eval, no-misused-spread y no-unsafe-enum-comparison dan un hallazgo
  cada una, y no-unnecessary-condition, doce (habría cazado las ramas inalcanzables
  de `ProjectCard.tsx` que H2.2 quitó a mano).
- **`void` no distingue un descuido de una decisión.** no-floating-promises lo
  acepta siempre, así que un `void` puesto sin pensar esconde un rechazo real; lo
  sostiene solo el comentario de al lado, y la revisión.
- **El lint cuesta más.** La puerta pasa de una referencia de 3,3 s a 16,6 s, y el
  test del lint tipa código en cada caso de estas reglas.

**Lo que se mantiene:** la lista cubre todas las reglas que cazan fallos sin
pedir cambios de código; las cuatro que los piden son una decisión aparte, y
no-unnecessary-condition choca a veces con guardas que el acceso indexado obliga a
escribir. Añadir una regla más es añadir una entrada a `TYPE_AWARE_RULES` y su caso.
