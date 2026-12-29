---
title: Las direcciones en español se quedan en español y la ficha de identidad nombra la web de aplicaciones
date: 2026-12-29
phase: none
---
**Objetivo y dueño:** producto; lo que la revisión de las webs públicas del dueño con
Lighthouse encontró en el portafolio, y que él encargó arreglar. Decisión:
`#the-browser-language-does-not-choose-the-page-language`, que fija el orden que antes
fijaba `#localized-spanish-routes-and-shells`. No abre ni cierra ninguna fase ni tramo.

**Qué pasaba.** Con un navegador en inglés y nada guardado, las seis direcciones en
español saltaban a su pareja de `/en` y cambiaban su `canonical`. Así las veía el robot de
Google, que tenía indexada `/about` con el título en inglés, y Lighthouse dejaba en 92 el
SEO de las páginas en español.

**Qué cambió.**

- `resolveInitialLanguage` (`frontend/src/shared/config/language.ts`) deja de recibir el
  idioma del navegador, y `frontend/src/shared/config/i18n.ts` deja de dárselo. `?lang=`,
  el prefijo `/en`, el selector y la elección guardada funcionan igual.
- El `sameAs` del `Person` (`frontend/tooling/agent-files/shell.ts`) nombra también la web
  de aplicaciones, `https://gonzaloapps.es/`. El dato es `appsSiteUrl`, en
  `frontend/src/entities/profile/api/data.json`, y la interfaz no lo enseña. La tarjeta de
  proyecto de esa web lleva la misma dirección, y un test exige que coincidan.
- Dicen lo nuevo la skill de convenciones, `ARCHITECTURE.md` y su copia en español.

**Quién decidió.** El dueño encargó los dos arreglos. Quitar el idioma del navegador lo
propuso el agente que revisó las webs: el dueño preguntó por ello, se le explicó el motivo
y no lo ha confirmado, así que la decisión entra `provisional`.

**Cómo se verificó.**

- **Al arrancar:** árbol limpio en `16845c8`, publicado y por tanto verificado por el hook
  `pre-push`. En la web publicada, un navegador en inglés acababa en `/en/about` al abrir
  `/about`.
- **Tests del idioma:** `LanguageContext.test.tsx` abre cada dirección en español con un
  navegador en inglés, cargando otra vez los módulos como en una visita nueva. Con el
  código anterior fallaron las seis (`/projects` acababa en `/en/projects`) y pasaron los
  otros 528 tests. Otro caso fija que la elección guardada sigue llevando a `/en`. El que
  decía que un idioma detectado no se guarda dice ahora que no se guarda el de la
  dirección, que el visitante no eligió.
- **Tests de la ficha:** antes de añadir el dato fallaron los tres que lo piden: la lista
  exacta de `sameAs`, la coincidencia con la tarjeta de proyecto y el enlace por https.
- **Build servido en local:** las doce páginas, con un navegador en español y otro en
  inglés y el perfil vacío, acaban en su dirección con su `lang`, su `canonical` y su
  título, y sus doce ficheros HTML llevan la web de aplicaciones en `sameAs`. El selector,
  la elección guardada y `?lang=` se probaron en el navegador, sin errores en la consola
  ni peticiones fallidas.
- **Puertas:** `.\dev.cmd verify`, repetida con esta entrega en el árbol hasta que el
  veredicto no cambió.

**Pendiente.** Que el dueño confirme la decisión. Tras el push queda comprobar la web
publicada, que se despliega sola, y volver a medirla con Lighthouse.
