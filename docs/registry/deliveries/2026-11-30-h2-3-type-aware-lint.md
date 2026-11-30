---
title: El lint caza con información de tipos los fallos que el compilador deja pasar
date: 2026-11-30
phase: H2
---
**Objetivo y dueño:** herramienta; parte 3 de `H2`, con el corte confirmado en
`#h2-is-cut-by-the-cost-of-each-check`. El agente le preguntó al dueño «¿Empiezo H2.3
solo con las reglas que cazan fallos más la de los `switch`?», y el dueño respondió
«Sí, empieza H2.3». Esa elección queda `provisional` en
`#typing-does-not-check-indexed-access-or-type-aware-lint`, con su refutación, hasta
que el dueño la confirme. Fuera de la parte: el cierre del tramo.

**Qué cambió.**

- **La configuración:** `frontend/eslint.config.js` da al lint el servicio de
  proyectos de TypeScript y activa las diez reglas de `TYPE_AWARE_RULES` como error.
  Activadas dieron los 30 hallazgos medidos.
- **Los hallazgos, corregidos en su causa:**
  - las tres variables de EmailJS se declaran en `frontend/src/app/vite-env.d.ts`,
    opcionales porque pueden faltar, en vez del `any` que deja el tipo de Vite;
  - `FormEvent`, que los tipos de React marcan obsoleto, pasa a `SubmitEvent` en el
    formulario de contacto, su test y el terminal 404;
  - las llamadas a `navigate` del cambio de idioma y del terminal 404 se marcan con
    `void`, y también el `init` de i18next, con un comentario: sus recursos están
    en línea y no hay nada que esperar;
  - el formulario de contacto envuelve el envío asíncrono en su `onSubmit`, y
    `handleSubmit` dice en un comentario por qué nunca rechaza;
  - en los tests, los botones que navegan marcan la promesa con `void`, el espía
    de `scrollTo` lleva su tipo, el script de prepintado se ejecuta como función
    sin argumentos (un cast con su motivo), y los comparadores de Vitest, que
    devuelven `any`, se guardan como `unknown` o se sustituyen por comparaciones
    directas.
- **El test del lint:** `frontend/eslint.config.test.ts` gana un caso por regla
  nueva que la ve saltar y uno que la ve callar. Como sus casos de arquitectura
  lintan ficheros que no existen, y el servicio de proyectos no los puede tipar,
  esos corren con `tseslint.configs.disableTypeChecked`. Los de tipos usan la
  configuración real sobre la ruta de `frontend/src/shared/lib/itemAt.ts`: el
  servicio tipa el texto que recibe y no lee el disco.
- **Las referencias de `gates.txt`:** `lint` pasa de 3,3 s a 16,6 s, y `tests` de
  7,2 s a 11,3 s (medianas de tres corridas en esta máquina, sin otro trabajo pesado
  en paralelo: `lint` 15,9, 16,6 y 17,6 s; `tests` 11,2, 11,3 y 11,6 s). La de
  `lint` ya iba por encima antes de esta parte (en torno a 10 s en las corridas del
  día).
- **Documentos:** el §3 de `AGENTS.md` gana la viñeta del lint con tipos;
  `docs/TOOLING.md` marca la parte y dice que la elección queda provisional.

**Cómo se verificó.**

- **Al arrancar:** el árbol estaba limpio sobre `9da2d3f`, que el hook `pre-push`
  verificó al publicarlo (9 puertas en verde).
- **Defectos reintroducidos, vistos fallar:**
  - sin el `void` de un `navigate` de `LanguageProvider.tsx`, la puerta `lint` salió
    en rojo (no-floating-promises en la línea 62);
  - con las reglas nuevas en `warn` en vez de `error`, la puerta `tests` salió en rojo
    en los diez casos nuevos.

  Cada uno se restauró con la edición inversa.
- **Medido para la refutación:** las demás reglas de typescript-eslint que cazan
  fallos y quedaron fuera dan cero hallazgos, salvo no-implied-eval,
  no-misused-spread y no-unsafe-enum-comparison (uno cada una) y
  no-unnecessary-condition (doce).
- **Las puertas:** la verificación completa en verde, con 514 tests, repetida hasta
  que no regeneró nada.

**Pendiente.** Que el dueño confirme o cambie la lista de reglas
(`#typing-does-not-check-indexed-access-or-type-aware-lint`) y, después, cerrar
`H2`.
