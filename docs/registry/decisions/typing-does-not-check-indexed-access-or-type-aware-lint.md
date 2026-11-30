---
title: El lint aún no usa información de tipos
state: open
date: 2026-11-30
domain: verification
phase: H2
---
**Nadie ha decidido qué reglas de lint con información de tipos debe exigir la
puerta `lint`.** El compilador ya es estricto: `frontend/tsconfig.app.json` y
`frontend/tsconfig.node.json` compilan con `strict`, sin locales ni parámetros sin
usar, sin caídas entre casos de un `switch`, con exactOptionalPropertyTypes (que
entró con H2.1) y con noUncheckedIndexedAccess (que entró con H2.2). ESLint, en
cambio, aplica las reglas recomendadas de typescript-eslint, que no usan
información de tipos.

Las reglas con tipos exigen dar al lint el servicio de proyectos de TypeScript. El
preset strictTypeChecked añade 51 reglas y da 266 hallazgos (165 en el código, 101
en los tests), de los que 203 son de dos reglas de estilo:
restrict-template-expressions (128, sobre todo números dentro de una plantilla) y
no-confusing-void-expression (75). Las que cazan fallos dan 30 (15 en el código):
promesas sin esperar o pasadas donde se espera `void` (12), valores `any` que se
cuelan (15, entre ellos `VITE_EMAILJS_SERVICE_ID` y sus dos hermanas en
`frontend/src/features/contact-form/api/contactApi.ts`, que el tipo de Vite deja en
`any`) y un tipo de React marcado obsoleto (3). Ningún preset recomendado, estricto
ni de estilo incluye switch-exhaustiveness-check (solo el que activa todas las
reglas), así que habría que activarla aparte; sobre los dos `switch` del código no
da hallazgos. En el host, el lint pasa de unos 6 s a unos 10 s con el preset entero.

Lo recoge el tramo H2 de `docs/TOOLING.md`, que el dueño abrió para responderlo;
el corte en partes, que propuso el agente y confirmó el dueño, está en
`#h2-is-cut-by-the-cost-of-each-check`, y esta es la elección de su última parte.
Endurecerlo cambia lo que exige la puerta `lint` y arreglar los hallazgos toca
código probado; dejar una regla fuera es seguir confiando en los tests para lo que
ella cazaría.
