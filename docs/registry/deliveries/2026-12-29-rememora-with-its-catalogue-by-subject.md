---
title: Las imágenes de Rememora enseñan su catálogo ordenado por materias
date: 2026-12-29
phase: none
---
**Objetivo y dueño:** producto; contenido que el dueño encargó: que ningún sitio
enseñe una captura anterior a la versión 1.2.0 de Rememora, cuyo catálogo pasa de 18 a
154 mazos ordenados por materias.

**Qué cambió.**

- `frontend/public/images/projects/rememora/`: la portada, la página Hoy, el catálogo y la
  página Progreso son las capturas de la versión nueva. Llevan nombre nuevo, porque las
  imágenes se sirven como inmutables, y las anteriores se retiran.
- `frontend/src/entities/project/api/data.json`: los nombres de esas cuatro imágenes y los
  textos alternativos de las tres últimas, que dicen lo que se ve ahora. El de la portada
  sigue siendo cierto.

**Por qué.** Son las imágenes de la ficha de Google Play y de gonzaloapps.es, que Rememora
compone y comprueba en su repositorio (`docs/product/store-showcase.md`). Las otras cinco
de Rememora enseñan la misma pantalla con los mismos datos y se quedan, como las de Gonzalo
Apps, cuyas páginas no cambian. La descripción del proyecto ya nombra el catálogo sin decir
cuántos mazos tiene, y tampoco cambia.

**Cómo se verificó.**

- **Al arrancar:** árbol limpio en `08fd8e9`, publicado y por tanto verificado por el hook
  `pre-push`.
- **Tests:** no hay test nuevo, porque no hay regla nueva. Las pruebas de integridad de
  `frontend/src/entities/project/api/data.test.ts` cubren los anchos, la proporción de la
  portada, los textos alternativos y que ninguna imagen sobre ni falte.
- **A la vista:** la página de proyectos en el servidor de desarrollo, en español a 1024 de
  ancho en oscuro y en inglés a 390 en claro: la portada en la ficha, las nueve imágenes en
  la galería y el pie de las cuatro nuevas, que dice lo que se ve. Ninguna imagen falla y
  no hay ningún error en la consola.
- **Puertas:** `.\dev.cmd verify`, repetida con esta entrega en el árbol hasta que el
  veredicto no cambió.
