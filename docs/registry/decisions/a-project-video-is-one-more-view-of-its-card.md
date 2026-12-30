---
title: El vídeo de un proyecto es una vista más de su tarjeta, y solo para quien lee en su idioma
state: confirmed
date: 2026-12-30
domain: interface
phase: none
---
**El vídeo de un proyecto es una vista más de su tarjeta, entre la vista previa y la
arquitectura, y solo lo ofrece la página en el idioma que habla.** Los datos guardan como
mucho uno por idioma, en `videos`; qué vistas tiene una tarjeta lo decide `cardViewsFor`, y
lo reproduce `ProjectVideoPlayer` con los controles del navegador. El fichero y su portada
los sirve el propio sitio, como las imágenes.

El dueño encargó que el portafolio enseñara el vídeo. El sitio que ocupa lo propuso el
agente, y el dueño lo confirmó con la tarjeta delante, en el escritorio y en el móvil; no
lo dictó. No cae en ninguna fase, porque las del plan están hechas y ninguna la recoge.

No va en la galería, que es un visor de imágenes: usa las flechas para pasar de una a otra,
y el dedo y las teclas para ampliar, justo lo que un reproductor necesita para sí, y su
cuenta de capturas dejaría de ser verdad. Tampoco se incrusta desde YouTube: la política de
seguridad no admite otro origen, y quien abre la página no tiene por qué darse a conocer a
un tercero. El dueño preguntó si no convenía hacerlo, por tener el vídeo en un solo sitio y
aligerar las webs, y lo dejó al criterio técnico.

## Refutación

- **Evidencia en contra:** quien lee en inglés no se entera de que hay un vídeo, y con el
  sonido quitado también enseña cómo es la aplicación. Un vídeo pesa lo que un centenar de
  capturas y se queda en el historial del repositorio. En un móvil de 320 píxeles con la
  letra a 24, el conmutador de vistas ocupa dos líneas.
- **Lo que se mantiene y por qué:** un vídeo que habla y se subtitula en español no se
  entiende en la página inglesa, que ya tiene las capturas en su idioma; el día que haya
  uno en inglés, se añade como un dato. El peso no lo paga quien visita la página: nadie
  descarga el vídeo sin abrir su vista. Dos líneas de botones se leen y se pulsan igual.
