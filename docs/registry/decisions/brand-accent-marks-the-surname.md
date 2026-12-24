---
title: La marca de la barra pinta el apellido en el color de acento
state: confirmed
date: 2026-12-24
domain: brand
phase: none
---
**En la marca `GONZALO MARTÍNEZ GARCÍA`, los dos apellidos llevan el color de
acento del tema (`--accent`) y el nombre el color del texto.** Lo propone el
agente; el dueño encargó que se le propusiera qué parte lleva el acento. La
pantalla de arranque, que se pinta antes de que exista el tema, atenúa los
apellidos con la opacidad que ya usaba para el sufijo de la marca anterior. En
`frontend/src/widgets/navbar/ui/Navbar.tsx`, todo lo que sigue al primer
espacio de `logoText` lleva el acento, y un test lo exige. Cuando la marca no
cabe en una línea, el salto cae primero ahí: el nombre arriba y los dos
apellidos debajo.

No abre fase: es un detalle de presentación de la marca
(`#visible-brand-is-the-owner-name`).

## Refutación

- **Evidencia en contra:** dos colores parten en dos un nombre que ahora es una
  sola identidad, y los apellidos en naranja pueden leerse como un añadido, que
  era justo el papel del `.DEV` retirado. Las alternativas son el nombre entero
  en el color del texto, o el acento en el nombre de pila.
- **Lo que se mantiene y por qué:** los dos tonos conservan el aspecto que la
  barra tenía, y los apellidos son la parte que distingue al dueño. Cambiar de
  opción toca dos líneas (`Navbar.tsx` y `frontend/index.html`) y el test que
  fija qué parte lleva el acento.

El dueño eligió esta opción entre las que le puso el agente y la confirmó
después de leer esta refutación, cuando la marca llevaba un solo apellido. Al
pasar al nombre completo, el agente extendió el acento al segundo apellido sin
abrir otra decisión: la regla es la misma, el apellido entero.
