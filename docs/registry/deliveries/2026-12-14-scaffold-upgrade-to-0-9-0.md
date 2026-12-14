---
title: Actualización a agentic-scaffold 0.9.0, con el informe de los tests en la carpeta de la corrida
date: 2026-12-14
phase: none
---
**Objetivo y dueño:** herramientas de desarrollo; mantenimiento del andamio
encargado por el dueño para dejar cada repositorio consumidor al día con su
plantilla. Lleva el motor de 0.8.2 (commit `43ae5a7` del catálogo, la entrega
`#2026-11-24-scaffold-upgrade-to-0-8-2`) a 0.9.0 (commit `4bf048d`), y la capa
`react-vite` y el stack `react-fsd` de `d086d1e` a `4bf048d`. No abre ni
cierra ninguna fase ni tramo, y no cambia nada que el usuario vea: el build es
el mismo, byte a byte. Palabras del dueño en el encargo: «Autorizado sin
pedirme confirmación en cada paso», en los repos consumidores, para
«planificar, aplicar los upgrades (`--apply`), conciliar, commitear y hacer
push», con «La excepción es un repo cuyo push despliegue a producción (por
ejemplo `portafolio`, que se despliega en Vercel): pregúntame antes de
pushearlo», y «Te delego las decisiones técnicas y de diseño».

**Qué cambió.**

- **Conciliado antes de planificar (commit `076ba15`).** El plan se paraba en
  dos piezas que este producto tiene cambiadas y la plantilla también cambió:
  - `tools/react.sh`. La plantilla lleva el informe JUnit de Vitest a la
    carpeta de la corrida, que el lanzador poda desde 0.9.0, y rechaza un
    identificador de corrida que no sea el del lanzador. Aquí el script
    trabaja en `frontend/`, así que la ruta relativa de la plantilla habría
    escrito el informe en una carpeta que nadie poda: se fusionó a mano con la
    ruta de la raíz del repositorio. Los dos cambios propios siguen: el
    `cd` a `frontend/` y la ruta de la guarda.
  - `.agents/skills/react-fsd-maintainer/SKILL.md`. Lo único que cambió la
    plantilla es la fila de `tests/no-stray-file`, una regla que el lint de
    este producto no tiene y cuya fila esta skill ya no llevaba: no se tomó
    nada.

  Las dos se registraron con `--done`: su base es `4bf048d` y lo propio queda
  como parche local.
- **Lo que tomó la herramienta (plan `f11fd91df43d`, sin rechazos ni
  conflictos).** Del motor: toma `verify.py`, `tools/board/board.py`,
  `tools/board/git-view.ps1`, `tools/board/scaffold.json`,
  `tools/board/README.md`, `tools/guards/junit.py`,
  `tools/guards/dart_test.py`, `tools/launcher/dev.ps1`,
  `tools/launcher/dev.sh`, `docs/ACTUALIZAR.md` y `docs/registry/README.md`;
  añade `tools/board/board_checks.py`, `tools/board/board_page.py` y
  `tools/board/board_records.py`; borra las cuatro herramientas del catálogo
  que una instancia ya no lleva y, con la suite del motor, la fila
  `board: tests` de `gates.txt`. Otros 12 ficheros del motor estaban al día.
- **Componentes.** Nada que tomar: las piezas del lint y de la superficie para
  agentes son del producto desde antes (`--keep`), en `frontend/`. La
  plantilla deja de mantener ocho piezas; las cuatro que este producto tiene
  en la raíz quedan sin tocarlas: `Dockerfile`, `.dockerignore`,
  `compose.yaml` y `docs/ARCHITECTURE.md`.
- **El preset del lint no entra.** 0.9.0 añade al stack dos piezas, el preset
  de las reglas de Feature-Sliced Design y sus tipos, y la herramienta las
  escribió en la raíz, donde este repositorio no tiene ni lint ni paquete de
  npm: su lint es propio y vive en `frontend/eslint.config.js`. Por
  delegación del dueño se registraron con `--keep` y se borraron, como las
  demás piezas del lint, para que ninguna actualización las vuelva a traer.
- **Conciliado a mano y cerrado con `--done`.**
  - `AGENTS.md`, la sección de las puertas: el vigilante mata el grupo de
    procesos de la puerta; el job de Windows ya no existe, porque las puertas
    corren en el contenedor Linux del andamio en cualquier anfitrión.
  - `gates.txt`, la cabecera: el mismo cambio del vigilante, y sale la frase de
    la forma antigua de dos columnas.
- **Lo que no entra:** ninguna imagen del producto, lockfile ni versión de
  dependencia. Nada de `frontend/` se toca.

**Qué se midió.**

- **Al arrancar:** árbol limpio e igual que el remoto en `6f43ae3`.
- **Antes del commit `076ba15`:** `.\dev.cmd verify` en verde con las nueve
  puertas de 0.8.2 y 525 tests, y el informe de la corrida en su carpeta de
  la raíz del repositorio, no en la de `frontend/`.
- **Al terminar:** `.\dev.cmd prepare` y `.\dev.cmd verify` en verde con las
  ocho puertas, repetida hasta `RESULT: BOARD_OK, sin cambios`: 525 tests;
  `templates upgrade` sin pendientes.
- **El build no cambia.** Los 171 ficheros de la carpeta dist de `frontend/`
  son idénticos byte a byte antes y después de la actualización, comparados
  con `diff -rq`.
- **Las referencias de las dos puertas del tablero se midieron de nuevo**, la
  mediana de tres corridas sin otra carga: `board: build` 0,5 s (0,6, 0,5 y
  0,5) y `board: documents` 3,9 s (3,0, 3,9 y 4,0), contra los 0,1 s que
  tenían; el validador de 0.9.0 comprueba más. Las de las puertas del stack se
  conservan: la que más creció, `format`, tardó 4,4 s contra 0,6, y el tope de
  todas es 60 s salvo el de `lint`, 66,4 s.

**Pendiente.**

- `git push` despliega este repositorio en producción, así que espera la
  orden del dueño.
- `frontend/reports/vitest/` guarda 92 carpetas de informes de corridas
  anteriores (9,9 MB), que git ignora y nada vuelve a escribir. Borrarlas es
  irrecuperable y lo decide el dueño.
