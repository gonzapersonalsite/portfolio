---
title: Las capturas viejas del portafolio se rehacen y los documentos en español firman solo con la etiqueta
date: 2026-12-29
phase: none
---
**Objetivo y dueño:** producto; cierra lo que la entrega
`#2026-12-29-public-texts-stop-counting-the-gates` dejó pendiente. No abre ni cierra
ninguna fase ni tramo.

**Qué cambió.**

- `portfolio/00` (Inicio), `02` (radiografía técnica) y `03` («Sobre mí») son las páginas
  publicadas hoy: las dos primeras ya cuentan ocho proyectos y la tercera lleva la frase
  sobre dónde y cómo busca trabajo.
- Las tres llevan nombre nuevo, porque las imágenes se sirven como inmutables, y sus nueve
  variantes anteriores se retiran. Los textos alternativos no cambian: siguen diciendo lo
  que se ve.
- `docs/es/README.md`, `docs/es/ARCHITECTURE.md` y `docs/es/OPERATIONS.md` firman como
  «Desarrollador Full Stack», sin un segundo título detrás, igual que en inglés.

**Qué se queda como estaba.** `portfolio/01` y las cuatro capturas de la ficha de
gonzaloapps.es enseñan lo mismo que las dos webs publicadas hoy.

**Cómo se verificó.**

- **Al arrancar:** árbol limpio en `5df8619`, todavía sin publicar, con el contenido que la
  parte anterior dejó con todas las puertas en verde.
- **Capturas:** de las webs publicadas, con el método de
  `#2026-12-26-captures-with-rememora-new-texts`, esta vez con Chrome: perfil vacío, tema
  oscuro, y el idioma y las medidas de cada una de las anteriores. Las tres variantes WebP
  salen a calidad 82 con ffmpeg.
- **Comparación:** las ocho capturas de las dos fichas junto a las páginas de hoy, a la
  vista y píxel a píxel. En las tres rehechas solo cambian los recuentos de proyectos y la
  frase nueva. De las otras cinco, dos salen idénticas byte a byte y tres solo difieren en el
  suavizado de las imágenes, sin que cambie lo que enseñan.
- **Búsqueda:** ningún texto vigente nombra las capturas retiradas ni la firma anterior.
- **Tests:** no hay test nuevo, porque no hay regla nueva. Los de datos exigen las tres
  variantes de cada imagen con sus medidas, y que no sobre ningún fichero.
- **A la vista:** la ficha y su galería en el build servido en local, en español y en
  inglés, sin errores en la consola ni peticiones fallidas.
- **Puertas:** `.\dev.cmd verify`, repetida con esta entrega en el árbol hasta que el
  veredicto no cambió.
