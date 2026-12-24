---
title: La habilidad de Flutter vuelve a llamar a Quotidia «planificador», como la web de aplicaciones
date: 2026-12-24
phase: none
---
**Objetivo y dueño:** producto; corrige un dato que cambió la entrega
`#2026-12-24-company-name-work-mode-and-named-technologies`, de este mismo día.

**Qué cambió.** Una línea de `frontend/src/entities/skill/api/data.json`: el
ejemplo en español de la habilidad Flutter vuelve a decir «Quotidia,
planificador Android publicado en Google Play», el texto que tenía antes de
esa entrega.

**Por qué.** Esa entrega lo pasó a «agenda diaria» para igualarlo con la ficha
de Google Play, el CV y LinkedIn, y el agente no vio que la web de
aplicaciones, que es el origen de los textos de cada aplicación, describe
Quotidia como «un planificador diario»: la búsqueda con la que lo comprobó
dejaba fuera esa frase. La descripción del proyecto en este portafolio ya decía
lo mismo que la web. El dueño había aprobado la dirección contraria a la que el
agente tomó: «planificador diario» en el CV y en LinkedIn, que es lo que se
hace ahora fuera de este repositorio.

**Cómo se verificó.**

- **Al arrancar:** árbol limpio en `de1b200`, publicado y por tanto verificado
  por el hook `pre-push`.
- **Tests:** no hay test nuevo, porque no hay regla nueva; el dato lo cubren
  las pruebas de integridad de `frontend/src/entities/skill/api/data.test.ts`.
- **Puertas:** `.\dev.cmd verify`, `RESULT: 8 puertas, 0 en rojo` con 527
  tests, repetida con esta entrega en el árbol hasta que el veredicto no cambió.

**Pendiente.** Nada en el repositorio.
