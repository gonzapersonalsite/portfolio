---
title: Los textos públicos dejan de decir cuántas puertas de calidad tiene el repositorio
date: 2026-12-29
phase: none
---
**Objetivo y dueño:** producto; un dato falso de la web publicada, encontrado al revisar
las webs públicas del dueño, que las quiere sin errores. No abre ni cierra ninguna fase
ni tramo.

**Qué pasaba.** La ficha del propio portafolio y los dos README decían que el repositorio
tiene 9 puertas. Son 8 desde `#2026-12-14-scaffold-upgrade-to-0-9-0`, que retiró una.

**Qué cambió.**

- `frontend/src/entities/project/api/data.json`: la línea «Verificación» de la radiografía
  técnica del portafolio nombra las puertas sin contarlas, en los dos idiomas.
- `README.md` y `docs/es/README.md`: `./dev verify` ejecuta «todas las puertas».

**Por qué sin cifra.** Poner 8 la dejaría vieja con la próxima puerta. Cuántas hay lo dice
`gates.txt`, que es la única lista.

**Repaso de esa ficha.** Lo demás que afirma con un número o con el nombre de una
herramienta es cierto en el código: las seis capas, y quién comprueba sus fronteras
(`eslint-plugin-fsd-lint` y la regla propia de `frontend/eslint-fsd-gaps.js`); lo que
genera el plugin de Vite, con un shell HTML para cada una de las doce rutas; lo que corre
el hook `pre-push`; los dos temas, sin kit de componentes; la galería sobre un diálogo
nativo; EmailJS; y las diez tecnologías.

**Cómo se verificó.**

- **Al arrancar:** árbol limpio en `6aa9537`, publicado y por tanto verificado por el hook
  `pre-push`.
- **Tests:** no hay test nuevo, porque no hay regla nueva. Los de datos cubren los dos
  idiomas de la radiografía técnica.
- **Búsqueda:** la cifra no queda en ningún texto vigente, y ninguna captura publicada la
  enseña.
- **A la vista:** la ficha en el build servido en local, en español y en inglés, sin
  errores en la consola.
- **Puertas:** `.\dev.cmd verify`, repetida con esta entrega en el árbol hasta que el
  veredicto no cambió.

**Pendiente.** Tres capturas del portafolio son anteriores al contenido de hoy: `00`, la de
Inicio, y `02`, la de la radiografía técnica, cuentan siete proyectos, y `03`, la de «Sobre
mí», no lleva la frase sobre dónde y cómo busca trabajo.
