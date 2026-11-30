---
title: El tipado aún no comprueba el acceso indexado ni el lint con información de tipos
state: open
date: 2026-11-30
domain: verification
phase: H2
---
**Nadie ha decidido si el compilador y el lint deben ser más estrictos de lo que
son.** Hoy `frontend/tsconfig.app.json` y `frontend/tsconfig.node.json` compilan con
`strict`, sin locales ni parámetros sin usar y sin caídas entre casos de un
`switch`, y ESLint aplica las reglas recomendadas de typescript-eslint, que no usan
información de tipos. Quedan fuera tres comprobaciones:

- noUncheckedIndexedAccess: leer `lista[i]` o `mapa[clave]` devuelve el tipo del
  elemento aunque el índice no exista. Activarla da 72 errores: 28 en el código del
  producto y de sus herramientas (10 en `ProjectGallery.tsx`) y 44 en los tests (2
  de ellos en `frontend/eslint.config.test.ts`, que compila con
  `frontend/tsconfig.node.json`). Ninguno es un fallo que hoy vea un visitante: el
  índice lo garantiza la lógica (el primer trozo de un split siempre existe) o un
  test de datos (que todo proyecto tenga imágenes lo exige
  `frontend/src/entities/project/api/data.test.ts`, no su tipo).
- exactOptionalPropertyTypes: distingue una propiedad ausente de una presente con
  valor `undefined`. Activarla da 3 errores, todos en `frontend/tsconfig.app.json`.
- Las reglas de typescript-eslint con información de tipos. Exigen dar al lint el
  servicio de proyectos de TypeScript. El preset strictTypeChecked añade 51 reglas
  y da 269 hallazgos (170 en el código, 99 en los tests), de los que 197 son de dos
  reglas de estilo: restrict-template-expressions (123, sobre todo números dentro de
  una plantilla) y no-confusing-void-expression (74). Las que cazan fallos dan 30
  (15 en el código): promesas sin esperar o pasadas donde se espera `void` (12),
  valores `any` que se cuelan (15, entre ellos `VITE_EMAILJS_SERVICE_ID` y sus dos
  hermanas en `frontend/src/features/contact-form/api/contactApi.ts`, que el tipo
  de Vite deja en `any`) y un tipo de React marcado obsoleto (3). Ningún preset
  recomendado, estricto ni de estilo incluye switch-exhaustiveness-check (solo el
  que activa todas las reglas), así que habría que activarla aparte; sobre los dos
  `switch` del código no da hallazgos. En el host, el lint pasa de unos 6 s a unos
  10 s con el preset entero.

Lo recoge el tramo H2 de `docs/TOOLING.md`, que el dueño abrió para responderlo;
el corte en partes, que propuso el agente y confirmó el dueño, está en
`#h2-is-cut-by-the-cost-of-each-check`. Endurecerlo cambia lo que exigen las
puertas `typecheck` y `lint`, y arreglar los hallazgos toca código probado; dejar
una comprobación fuera es seguir confiando en los tests para lo que ella cazaría.
