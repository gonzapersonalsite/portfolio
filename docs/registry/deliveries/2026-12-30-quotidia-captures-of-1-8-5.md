---
title: Las capturas de Quotidia enseñan la versión 1.8.5
date: 2026-12-30
phase: none
---
**Objetivo y dueño:** producto; mantenimiento de contenido que el dueño encargó con
Quotidia 1.8.5, enviada hoy a Google Play. No abre ni cierra ninguna fase ni tramo.

**Qué cambió.**

- `quotidia/02`, `04`, `06`, `07` y `08` son las tomas inglesas de la campaña de Quotidia
  rehechas con la 1.8.5: el editor de un evento lleva compartir arriba, junto al título, y
  los buscadores de notas, tareas, metas y diario dicen en qué buscan.
- `quotidia/00`, la portada, se recompone con las tomas 01, 02 y 03 de hoy y la misma
  maquetación.
- `portfolio/01`, la página de proyectos, se rehace porque su primera tarjeta enseña esa
  portada.
- Las siete llevan nombre nuevo, porque las imágenes se sirven como inmutables, y sus
  veintiuna variantes anteriores se retiran. Los textos alternativos no cambian: siguen
  diciendo lo que se ve.

**Qué se queda como estaba.** `quotidia/01`, `03` y `05`, que la 1.8.5 no cambia, y
`gonzaloapps-site/02`, la única captura de otra ficha que enseña una toma de Quotidia:
enseña la 01.

**Cómo se verificó.**

- **Al arrancar:** árbol limpio en `7d34939`, publicado y por tanto verificado por el hook
  `pre-push`.
- **Las tomas:** salen de `branding/screenshots/phone/generated/en/` de Quotidia, hechas con
  la compilación firmada de la 1.8.5. Las tres variantes WebP siguen la receta de
  `OPERATIONS.md`.
- **La portada:** antes de rehacerla, la maquetación se probó con las tres tomas anteriores
  y dio los mismos bytes que la publicada.
- **La página de proyectos:** del build de producción servido en local, con Chrome, perfil
  vacío, tema oscuro, en inglés, a 1440 por 810 y con las animaciones en pausa, como la
  anterior. Comparadas píxel a píxel, solo cambia el editor de la portada.
- **Búsqueda:** ningún texto vigente nombra las capturas retiradas.
- **Tests:** no hay test nuevo, porque no hay regla nueva. Los de datos exigen las tres
  variantes de cada imagen con sus medidas, y que no sobre ningún fichero.
- **A la vista:** la ficha y su galería en el build servido en local, en español y en
  inglés, sin errores en la consola ni peticiones fallidas.
- **Puertas:** `.\dev.cmd verify`, repetida con esta entrega en el árbol hasta que el
  veredicto no cambió.
