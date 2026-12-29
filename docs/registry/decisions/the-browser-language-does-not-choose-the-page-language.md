---
title: El idioma del navegador no elige el idioma de la página
state: provisional
date: 2026-12-29
domain: localization
phase: none
criterion: El dueño relee la refutación y confirma el orden con la nueva medida de la web publicada, en la que ninguna dirección en español cambia sola de idioma ni Lighthouse señala su canonical.
---
**El idioma del navegador no elige el idioma de la página.** El de una visita sale, por
este orden, de `?lang=es|en`, del prefijo `/en` de la dirección y de la elección que el
visitante guardó antes; si no hay nada de eso, es el español. Lo aplica
`resolveInitialLanguage` (`frontend/src/shared/config/language.ts`), que no recibe el
idioma del navegador.

El motivo son los buscadores. Pasar a alguien de `/about` a `/en/about` por el idioma de
su navegador es una redirección, y el robot de Google visita la web como un navegador en
inglés sin nada guardado: no llega a ver la página en español, y encuentra un `canonical`
en inglés donde el HTML dice español. Google pide no redirigir así
(https://developers.google.com/search/docs/specialty/international/managing-multi-regional-sites).

El dueño encargó arreglar ese defecto. Esta forma de arreglarlo la propone el agente: el
dueño preguntó por ella, conoce el motivo y no la ha confirmado. No cae en ninguna fase,
porque las del plan están hechas y ninguna la recoge.

## Refutación

- **Evidencia en contra:** quien lee en inglés y llega a una dirección en español ve
  español hasta que pulsa `EN`, un control que en las pantallas estrechas está dentro del
  menú. Y el sitio es también para quien evalúa a su dueño en inglés
  (`#the-site-is-for-whoever-evaluates-its-owner-as-a-developer`).
- **Lo que se mantiene y por qué:** a quien busca en inglés, los `hreflang` le dan la
  dirección `/en`; un enlace para alguien que lee en inglés puede llevarla, y quien pulsa
  `EN` una vez tiene guardada su elección. Mirar el idioma del navegador solo en la
  portada dejaría en ella el mismo defecto, y enseñar inglés sin cambiar la dirección
  pondría un texto en inglés bajo un `canonical` en español. Un aviso en inglés que no
  mueva la dirección sí cabe con esta decisión, y sería una pieza nueva de la interfaz.
