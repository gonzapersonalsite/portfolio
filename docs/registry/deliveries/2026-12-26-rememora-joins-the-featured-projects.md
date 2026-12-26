---
title: Rememora entra en los proyectos destacados con su portada y sus ocho pantallas
date: 2026-12-26
phase: none
---
**Objetivo y dueño:** producto; contenido que el dueño encargó: que el portafolio
enseñe Rememora con las mismas capturas de teléfono que llevará su ficha de
Google Play. No abre ni cierra ninguna fase ni tramo: son datos e imágenes, y no
cambian el código, las rutas ni la arquitectura.

**Qué cambió.**

- `frontend/src/entities/project/api/data.json`: proyecto `rememora`, móvil y
  destacado, segundo tras Quotidia; los demás conservan su orden y bajan un
  puesto. Enlaza su página de gonzaloapps.es y ninguna tienda, porque todavía no
  está en ninguna, y la descripción lo dice.
- `frontend/public/images/projects/rememora/`: la portada en 16:9, con tres
  pantallas sobre el fondo ámbar de la aplicación, y las ocho capturas de
  teléfono en inglés, como las de los demás proyectos, cada una en sus tres
  variantes WebP a calidad 82.
- `frontend/src/entities/skill/api/data.json`: los ejemplos de Flutter, Dart,
  Kotlin y SQL nombran también Rememora.

**Por qué.**

- Las imágenes son las que Rememora compone y comprueba en su repositorio
  (`branding/screenshots/`), donde un documento dice cómo repetirlas: la tienda,
  gonzaloapps.es y el portafolio enseñan lo mismo.
- La aplicación se presenta como en gonzaloapps.es, «aplicación de tarjetas de
  estudio», que es lo que pide la guía de presencia del dueño: el mismo tipo de
  aplicación, con las mismas palabras, en todos los sitios.
- El texto que la galería muestra bajo cada captura explica lo que se ve en
  ella. No repite el titular que ya lleva la imagen.
- Una habilidad que se apoya en un proyecto destacado lo nombra.

**Cómo se verificó.**

- **Al arrancar:** árbol limpio en `38b5151`, publicado y por tanto verificado
  por el hook `pre-push`.
- **Tests:** no hay test nuevo, porque no hay regla nueva. Las pruebas de
  integridad de `frontend/src/entities/project/api/data.test.ts` cubren los
  campos, el orden, los anchos y la proporción de la portada, los textos
  alternativos y que ninguna imagen sobre ni falte.
- **Afirmaciones:** un lector que no conocía los textos los contrastó con el
  código de Rememora, con las imágenes y con lo que dicen la tienda y
  gonzaloapps.es; se corrigió lo que decía de más o no se entendía.
- **A la vista:** Inicio, Proyectos, Habilidades y la galería en el servidor de
  desarrollo, en español e inglés, a 1440 y a 390 de ancho, en oscuro y en claro:
  la tarjeta, la radiografía técnica, las nueve imágenes con su pie y ningún
  error en la consola.
- **Puertas:** `.\dev.cmd verify`, repetida con esta entrega en el árbol hasta
  que el veredicto no cambió.

**Pendiente.** Cuando gonzaloapps.es publique la página nueva de Rememora, las
capturas de Gonzalo Apps y la de la página de proyectos enseñan sus textos
anteriores; se rehacen como en
`#2026-10-27-captures-with-new-gonzaloapps-banner`. Cuando Rememora esté en
Google Play, su ficha lleva el enlace de la tienda y deja de decir que no está.
