---
title: La web lleva la verificación de Google Search Console y la decisión del idioma queda confirmada
date: 2026-12-29
phase: none
---
**Objetivo y dueño:** producto; lo que faltaba de la revisión de las webs públicas del
dueño, que sigue a `#2026-12-29-spanish-addresses-stay-in-spanish`. No abre ni cierra
ninguna fase ni tramo.

**Qué cambió.**

- `frontend/index.html` lleva en su `<head>` la etiqueta `google-site-verification`, con la
  que Google reconoce la cuenta del dueño como propietaria del sitio en Search Console. Está
  en el HTML servido, sin depender de JavaScript, y en todas las páginas, porque todas salen
  de esa plantilla.
- `OPERATIONS.md`, su copia en español y la skill de convenciones dicen para qué está y qué
  pasa si se quita.
- `#the-browser-language-does-not-choose-the-page-language` pasa de `provisional` a
  `confirmed`.

**Quién decidió.** Dar de alta la web en Search Console lo encargó el dueño. Quitar el
idioma del navegador lo propuso el agente: el dueño preguntó si no era correcto que un
navegador en inglés saltase a la versión inglesa, se le explicó por qué para Google es un
fallo, y lo aceptó: «no no pasa nada, haz lo que debas si dices eso pues eso».

**Cómo se verificó.**

- **Al arrancar:** árbol limpio en `491a190`, publicado y por tanto verificado por el hook
  `pre-push`.
- **La decisión, con la web publicada delante:** las doce páginas, abiertas con un navegador
  en español y otro en inglés, se quedan en su dirección y en su idioma. PageSpeed da a
  `/about` 100 en SEO, donde daba 92, y por válido su `canonical`. En el código, los tests,
  los comentarios y los documentos vigentes no queda nada de la detección anterior.
- **La etiqueta:** un caso nuevo de `frontend/tooling/agent-files/shell.test.ts` la exige, con
  su valor, en el HTML de la portada. Sin ella falló ese caso y pasaron los otros 536 tests.
  En el build está en las doce páginas y en 404.html.
- **Puertas:** `.\dev.cmd verify`, repetida con esta entrega en el árbol hasta que el
  veredicto no cambió.

**Pendiente.** Pedir la verificación en Search Console cuando la etiqueta esté publicada.
Google puede seguir enseñando el título en inglés de `/about` hasta que vuelva a visitarla.
