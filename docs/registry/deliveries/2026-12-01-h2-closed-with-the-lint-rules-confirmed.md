---
title: H2 se cierra con la lista de reglas de lint confirmada por el dueño
date: 2026-12-01
phase: H2
---
**Objetivo y dueño:** herramienta; cierre del tramo `H2`. El agente le preguntó al
dueño «¿Confirmas la lista de 19 reglas y me das permiso para cerrar H2, commitear y
publicar?», y el dueño respondió «Sí, confirmo y cierra». No toca código.

**Qué cambió.**

- **La lista de reglas queda confirmada:**
  `#typing-does-not-check-indexed-access-or-type-aware-lint` pasa de `provisional`
  a `confirmed`. El agente escribió su refutación en el registro, le resumió al
  dueño lo que seguía en contra (las cuatro reglas que piden arreglar código, que
  un `void` no distingue un descuido de una decisión y el coste del lint), y el
  dueño la confirmó en un turno posterior.
- **`H2` pasa a `(DONE)`:** `docs/TOOLING.md` lo marca en su línea de orden y deja
  la lápida; el cuerpo, con sus tres partes y el cierre, va a
  `docs/archive/TOOLING.md`.
- **El corte de partes sale del registro:** era el plan del tramo y está hecho, así
  que `h2-is-cut-by-the-cost-of-each-check` deja su línea `applied` en
  `docs/registry/retired.txt`, que nombra esta entrega, y el archivo deja de
  citarlo.

**Cómo se verificó.**

- **Al arrancar:** el árbol estaba verificado entero sobre el ajuste de las reglas,
  commiteado como `9388330` con permiso del dueño.
- **Ningún frente queda abierto:** no hay decisiones abiertas, provisionales ni
  deudas vivas; todas las fases y todos los tramos están hechos.
- **Las puertas:** la verificación completa en verde, repetida hasta que no
  regeneró nada.

**Pendiente.** Nada de este tramo. El siguiente lo abre el dueño.
