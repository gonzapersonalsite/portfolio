---
title: Las capturas que enseñaban los textos anteriores de Rememora se rehacen
date: 2026-12-26
phase: none
---
**Objetivo y dueño:** producto; cierra lo que la entrega
`#2026-12-26-rememora-joins-the-featured-projects` dejó pendiente de que
gonzaloapps.es publicara la página nueva de Rememora.

**Qué cambió.**

- `gonzaloapps-site/00`, `01` y `03` son la portada en inglés, la lista de
  aplicaciones y la portada en español tal como están publicadas hoy: Rememora se
  presenta como «aplicación de tarjetas de estudio», igual que en su ficha del
  portafolio.
- `portfolio/01` es la página de proyectos publicada, que ya cuenta ocho
  proyectos y dos aplicaciones móviles.
- Las cuatro llevan nombre nuevo, porque las imágenes se sirven como inmutables,
  y las variantes anteriores se retiran. Los textos alternativos no cambian:
  siguen diciendo lo que se ve.

**Cómo se verificó.** Las capturas se hicieron de las dos webs publicadas, con
Edge por su protocolo de depuración y un perfil vacío, en modo oscuro, sin marco
y con las medidas de las anteriores (1440×810 y 1440×900), y se miraron junto a
ellas; las tres variantes WebP salen a calidad 82 con ffmpeg. En el servidor de
desarrollo las dos galerías las enseñan con su pie y sin errores en la consola. Los
tests de datos pasan con los nombres nuevos y `.\dev.cmd verify` quedó en verde,
repetida hasta que el veredicto no cambió.
