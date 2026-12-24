---
title: La experiencia y el perfil dicen lo mismo que LinkedIn (puesto de Globatecnic, fechas de Informática JJ, qué busca y dirección nueva)
date: 2026-12-24
phase: none
---
**Objetivo y dueño:** producto; contenido que el dueño encargó dentro de la
revisión de su presencia pública, para que el portafolio y LinkedIn digan lo
mismo. No abre ni cierra ninguna fase ni tramo: son datos, y no cambian el
código, las rutas ni la arquitectura.

**Qué cambió.** Dos ficheros de contenido y nada más.

- `frontend/src/entities/experience/api/data.json`:
  - **Globatecnic Instalaciones.** El puesto pasa de «Platform & DevOps
    Architect» / «Arquitecto de Plataforma y DevOps» a «Full Stack & DevOps
    Developer (platform architecture)» / «Desarrollador Full Stack y DevOps
    (arquitectura de la plataforma)». El dueño lo eligió entre las opciones que
    le puso el agente («Título mixto»); no lo dictó. La descripción y las
    fechas no cambian.
  - **Informática JJ.** Las prácticas pasan de mayo–junio de 2022 a marzo–mayo
    de 2023. El año estaba mal: el expediente académico del dueño sitúa ese
    módulo en el curso 2022-23, el de su título. Los meses son una estimación
    que el dueño aceptó («Marzo - mayo de 2023»), a falta de las fechas exactas
    del centro. Los días que lleva el JSON, el primero de marzo y el último de
    mayo, son de relleno: la página y su gemelo solo enseñan mes y año
    (`formatMonthYear`).
- `frontend/src/entities/profile/api/data.json`:
  - `linkedinUrl` apunta a la dirección nueva del perfil, que acaba en
    «gonzalo-martinez-garcia-dev». La anterior, con números, sigue redirigiendo
    a la nueva con la sesión iniciada.
  - `aboutSummaryEn` y `aboutSummaryEs`: la frase de la búsqueda añade el
    desarrollo móvil o de escritorio y deja abierta la administración de
    sistemas, que el dueño pidió como opción secundaria. El resto de la
    narrativa se mantiene, como pide `#public-role-is-full-stack-developer`.

**Fuera del repositorio, aplicado antes de este cambio.** LinkedIn ya lleva la
dirección nueva, el mismo puesto en Globatecnic, las mismas fechas en
Informática JJ y la misma idea en «Acerca de».

**Cómo se verificó.**

- **Al arrancar:** árbol limpio en `97bef9a`, publicado y por tanto verificado
  por el hook `pre-push`.
- **Tests:** no hay test nuevo, porque no hay regla nueva. Los datos los cubren
  las pruebas de integridad que ya existían: contrato de campos, formato de
  fecha y orden en `frontend/src/entities/experience/api/data.test.ts`, enlaces
  por https en `frontend/src/entities/profile/api/data.test.ts` y el enlace de
  LinkedIn de llms.txt en `frontend/tooling/agent-files/llmsTxt.test.ts`.
- **Puertas:** `.\dev.cmd verify`, `RESULT: 8 puertas, 0 en rojo` con 525
  tests, repetida hasta que el veredicto no cambió.
- **Navegador**, con `.\dev.cmd start`: `/experience`, `/en/experience`,
  `/about`, `/en/about` y `/contact` enseñan los valores nuevos, con la consola
  limpia y ninguna petición fallida. El puesto, que ahora es más largo, parte
  en dos líneas sin desbordar a `375 px` ni en escritorio. llms.txt y los
  gemelos Markdown de experiencia, sobre mí y contacto llevan lo mismo, y la
  dirección antigua de LinkedIn no queda en ningún fichero versionado.

**Pendiente.** Nada en el repositorio. El nombre visible no se tocó: sigue
rigiendo `#visible-brand-is-the-owner-name`. Tras el push queda comprobar el
sitio publicado, que se despliega solo.
