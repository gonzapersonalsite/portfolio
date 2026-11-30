---
title: H2 se corta en tres partes, una por comprobación, de la más barata a la más ruidosa
state: confirmed
date: 2026-11-30
domain: verification
phase: H2
---
**H2 se corta en tres partes, una por comprobación y de menos a más coste, y cada
una sale con su comprobación activada y las puertas `typecheck` y `lint` en
verde.** El dueño abrió el tramo sin dar sus partes: este corte lo propuso el
agente y el dueño lo confirmó después de releer la refutación de abajo. Confirmarlo
no elige qué reglas entran en H2.3; esa elección se le pide al empezarla.
Las cifras son las del frente que H2 responde,
`#typing-does-not-check-indexed-access-or-type-aware-lint`.

1. **H2.1 — Propiedades opcionales exactas.** Activa exactOptionalPropertyTypes
   en `frontend/tsconfig.app.json` y en `frontend/tsconfig.node.json`, y corrige
   sus 3 hallazgos.
2. **H2.2 — Acceso indexado comprobado.** Activa noUncheckedIndexedAccess en los
   dos y corrige sus 72 hallazgos sin acallarlos con una aserción: donde un test de
   datos garantiza el índice, la garantía pasa al tipo en el borde. Va entera en
   una parte porque los tests compilan con el mismo `frontend/tsconfig.app.json`
   que el código: la opción no se activa para una mitad.
3. **H2.3 — Lint con información de tipos.** Da al lint el servicio de proyectos de
   TypeScript y activa las reglas que el dueño elija con las cifras del frente: el
   preset strictTypeChecked entero (unos 270 hallazgos, tres cuartas partes de
   estilo) o las que cazan fallos (30 hallazgos) más switch-exhaustiveness-check. El agente recomienda lo
   segundo. La parte deja en `frontend/eslint.config.test.ts` el caso que hace
   saltar cada regla nueva y vuelve a medir la referencia de `lint` en `gates.txt`.

**Cierre del tramo:** H2 pasa a DONE cuando cada comprobación está activada en
verde o descartada por el dueño, y el frente abierto sale respondido o se
reescribe como la regla que quede.

**El orden** va de la parte más barata a la más ruidosa, para que la vía (opción
del compilador, hallazgos corregidos, puerta en verde) se estrene con poco riesgo.
H2.2 va antes que H2.3 además porque el lint con tipos lee los tipos que deja el
compilador: sin el acceso indexado comprobado, no-unnecessary-condition (del preset
entero) da por innecesarias las guardas que H2.2 añade.

## Refutación

- **Ordenar por coste no es ordenar por valor.** El acceso indexado es lo que más
  supuestos esconde (10 hallazgos en `ProjectGallery.tsx`), y las propiedades
  opcionales lo que menos. Empezar por H2.1 retrasa una parte lo valioso.
- **H2.2 puede no caber en un turno.** Con 72 hallazgos, si no cabe, la única
  forma de partirla es corregir primero sin activar la opción, y esa parte no
  tendría una puerta que la sostenga.
- **El valor del tramo es preventivo.** Ninguna de las tres comprobaciones
  encuentra hoy un fallo que vea un visitante; lo que gana es que el compilador y
  el lint exijan lo que ahora sostienen la lógica y los tests, a cambio de tocar
  código probado en unos 105 hallazgos (3, 72 y 30).
- **Medir H2.3 podía cambiar el corte.** Se midió antes de confirmarlo: unos 270
  hallazgos con el preset entero. No cambia el corte, pero sí lo que H2.3 decide.

**Lo que se mantiene:** H2.1 es pequeña y no bloquea a las demás, así que cuesta
poco tenerla delante; si el dueño prefiere el valor antes, H2.1 y H2.2 se
intercambian sin tocar nada más. H2.2 se mantiene entera porque partirla deja
trabajo sin puerta. Y el corte vale aunque el dueño descarte una comprobación:
esa parte no se hace y el tramo cierra con las demás.
