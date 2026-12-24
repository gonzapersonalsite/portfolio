---
title: El portafolio nombra la empresa como el resto de sitios, dice dónde trabaja el dueño y nombra las tecnologías que enseñan sus otros perfiles
date: 2026-12-24
phase: none
---
**Objetivo y dueño:** producto; contenido que el dueño encargó al cerrar la
revisión de su presencia pública, tras una revisión a ciegas que comparó el
portafolio con su CV, LinkedIn, InfoJobs y GitHub. No abre ni cierra ninguna
fase ni tramo: son datos y tres pies de documento, y no cambian el código, las
rutas ni la arquitectura.

**Qué cambió.**

- `frontend/src/entities/experience/api/data.json`: la empresa pasa de
  «Globatecnic Instalaciones» a «Globatecnic», como la nombran el CV, LinkedIn
  e InfoJobs. El puesto, las fechas y la descripción no cambian.
- `frontend/src/entities/profile/api/data.json`: `aboutSummaryEn` y
  `aboutSummaryEs` añaden dónde y cómo busca trabajo: «En Palma, presencial o
  híbrido, o en remoto para España». Antes solo lo decía LinkedIn.
- `frontend/src/entities/skill/api/data.json`:
  - **Git** pasa a llamarse «Git (GitHub, GitLab)» y su ejemplo añade los
    repositorios en GitLab del ciclo de DAW. El dueño dijo dónde lo usó («En el
    ciclo de DAW») al preguntárselo el agente.
  - **CI/CD (GitHub Actions, Forgejo Actions)** añade a su ejemplo el workflow
    de GitHub Actions que verifica la documentación pública de License
    Generator. El nombre ya citaba GitHub Actions y el ejemplo solo hablaba de
    Forgejo. El workflow existe: `verify-docs.yml`, en el repositorio público
    `license-generator-docs`.
  - **Metodologías ágiles** pasa a «Metodologías ágiles (Scrum, Kanban)» en los
    dos idiomas, con el mismo ejemplo.
  - **Flutter**, en español: Quotidia es una «agenda diaria», como en su ficha
    de Google Play, el CV y LinkedIn; decía «planificador». El inglés no cambia.
  - Tres habilidades nuevas, al final del orden: **LDAP** (`Other`, nociones
    básicas del CFGM), **Bash** (`Tools`, los scripts de shell de este
    repositorio, de Quotidia y de Globatecnic) y **Godot** (`Other`, un juego
    propio en desarrollo). Ninguna llega a `CORE_SKILL_LEVEL` ni está en una
    categoría de `CORE_SKILL_CATEGORIES`, así que no entran en las
    competencias principales ni en `knowsAbout`.
- `README.md`, `ARCHITECTURE.md` y `OPERATIONS.md`: el pie firma «Full Stack
  Developer», sin el segundo título «Software Engineering & Innovation», que
  ningún otro sitio usa.

**Por qué.** El CV, LinkedIn y el README de GitHub nombraban GitLab, LDAP,
Scrum, Kanban, Bash y Godot, y el portafolio, que es el origen de las
tecnologías del dueño, no. El dueño confirmó que las seis son ciertas y pidió
nombrarlas aquí en vez de quitarlas de los demás sitios: eligió «GitLab y
LDAP», «Scrum y Kanban», «Bash» y «Godot» entre las opciones que le puso el
agente, y aprobó el resto de arreglos con «Sí, todos». Los ejemplos de cada
habilidad salen de hechos comprobados en esta sesión: el historial de este
repositorio, que ya nombró GitLab; los scripts `tools/launcher/dev.sh` y
`.githooks/pre-push`; el script `scripts/verify.sh` de Quotidia; y el proyecto
de Godot del dueño, con su código en GDScript.

**Cómo se verificó.**

- **Al arrancar:** árbol limpio en `b104341`, publicado y por tanto verificado
  por el hook `pre-push`.
- **Tests:** no hay test nuevo, porque no hay regla nueva. Los datos los cubren
  las pruebas de integridad que ya existían: contrato de campos, categorías
  conocidas y orden en `frontend/src/entities/skill/api/data.test.ts`, y el
  agrupado y las competencias principales en
  `frontend/src/entities/skill/api/skillApi.test.ts`.
- **Puertas:** `.\dev.cmd verify`, `RESULT: 8 puertas, 0 en rojo` con 527
  tests, repetida con esta entrega en el árbol hasta que el veredicto no cambió.
- **Navegador**, con `.\dev.cmd start`: `/skills`, `/en/skills`, `/about`,
  `/en/about` y `/experience` enseñan los valores nuevos, con la consola limpia
  y ninguna petición fallida. A `375 px`, `/skills` y `/about` no desbordan a
  lo ancho. Los gemelos Markdown de habilidades, sobre mí y experiencia llevan
  lo mismo, y «Instalaciones» no queda en ellos ni en llms.txt.

**Pendiente.** Nada en el repositorio. Tras el push queda comprobar el sitio
publicado, que se despliega solo.
