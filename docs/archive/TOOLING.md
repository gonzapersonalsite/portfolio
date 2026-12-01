# Archivo del plan de herramienta — tramos cerrados (CERRADO)

Los cuerpos de los tramos ya DONE del andamio. **Este documento no gobierna
nada**: se lee para saber qué entregó un tramo y con qué propiedad se cerró.
Manda `../TOOLING.md`, donde cada tramo conserva su cabecera, su marcador y la
lápida que apunta aquí. Solo crece por el final.

## H0 — Adoptar el andamio en el repositorio existente (DONE)

- **Propiedad entregada:** el repositorio se explica por sí solo ante cualquier
  agente, sus puertas salen en verde con `../../verify.py`, y sus decisiones y
  entregas viven en `../registry/`.
- **Partes:**
  1. **Instanciar el andamio y la capa — DONE.** Instanciación oficial desde
     `templates` (`39bead6c761666ac5f5648e83bf89a4265d07aaf`), activación de
     hooks (`.githooks/commit-msg` y `.githooks/pre-push`) y decisión de
     adopción `#this-repository-uses-the-agentic-scaffold` registrada en
     `#2026-10-18-adopt-agentic-scaffold-and-react-fsd`. La activación por clon
     queda en `#hook-activation-is-a-per-clone-step`.
  2. **Conciliar documentos y skills del proyecto — DONE.** Conciliados
     `../../AGENTS.md`, `../../README.md`, `../ARCHITECTURE.md` y
     `../../tools/board/documents.txt` en
     `#2026-10-18-adopt-agentic-scaffold-and-react-fsd`.

## H1 — Incorporar las puertas y el stack React (DONE)

- **Propiedad entregada:** cada estándar del §3 de `../../AGENTS.md` para el
  producto React lo sostiene una puerta en `../../gates.txt` (`dependencies`,
  `format`, `lint`, `typecheck`, `tests`, `build`) y queda registrado en
  `../../tools/board/components.txt` (`layer:react-vite` y `stack:react-fsd`),
  verificado en `#2026-10-18-adopt-agentic-scaffold-and-react-fsd`.

## H2 — Endurecer el tipado: acceso indexado, propiedades opcionales y lint con tipos (DONE)

- **Propiedad entregada:** el compilador y el lint rechazan lo que antes solo
  cazaban los tests —el acceso por índice sin comprobar, la propiedad opcional
  confundida con un `undefined` explícito y los fallos que solo se ven con
  información de tipos—, sostenido por las puertas `typecheck` y `lint`. Las
  reglas de lint las eligió y confirmó el dueño
  (`#typing-does-not-check-indexed-access-or-type-aware-lint`).
- **Partes**, en el orden que confirmó el dueño:
  1. **Propiedades opcionales exactas — DONE.** exactOptionalPropertyTypes en
     `../../frontend/tsconfig.app.json` y `../../frontend/tsconfig.node.json`, con
     sus hallazgos corregidos (`#2026-11-30-h2-1-exact-optional-property-types`).
  2. **Acceso indexado comprobado — DONE.** noUncheckedIndexedAccess en los dos,
     con sus hallazgos corregidos sin acallarlos
     (`#2026-11-30-h2-2-checked-indexed-access`).
  3. **Lint con información de tipos — DONE.** El servicio de proyectos de
     TypeScript en el lint y las reglas con tipos que el dueño eligió al empezarla
     (`#2026-11-30-h2-3-type-aware-lint`), con las que no daban hallazgos añadidas
     después (`#2026-12-01-h2-3-zero-cost-type-aware-rules`).
- **Cierre:** el dueño confirmó la lista de reglas después de releer su
  refutación y ordenó cerrar el tramo (`#2026-12-01-h2-closed-with-the-lint-rules-confirmed`).
