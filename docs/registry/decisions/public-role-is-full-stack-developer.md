---
title: La etiqueta pública del portafolio es Full Stack Developer
state: confirmed
date: 2026-12-24
domain: brand
phase: none
---
**La etiqueta pública del portafolio es Full Stack Developer, sin el adjetivo
junior.** El dueño eligió esta opción entre las que le puso el agente; no la
dictó. Esta decisión fija el puesto que la web declara; el nombre que lo
acompaña lo fija `#visible-brand-is-the-owner-name`.

**Alcance.**

- El dato de perfil (`frontend/src/entities/profile/api/data.json`) cambia el
  subtítulo, el título de Sobre mí y la frase del resumen que decía «junior
  Full Stack developer»; el resto de la narrativa se mantiene, incluida la
  búsqueda de la próxima oportunidad y el crecimiento paso a paso.
- La interfaz y los metadatos (`frontend/src/shared/config/i18n.ts`,
  `frontend/index.html`), los shells y las copias para agentes
  (`frontend/tooling/agent-files/routes.ts`, el fichero de agentes llms.txt,
  los gemelos Markdown) usan `Full Stack Developer` / `Desarrollador Full Stack`.
- El footer del portafolio lleva el puesto bajo la firma, que es el nombre del
  dueño, como en los créditos de Kanban y Pokedex.
- La vista previa social lleva el puesto. Cada vez que cambia recibe un nombre
  de fichero nuevo, porque las plataformas sociales cachean por URL, y la
  imagen anterior se retira.
- README, arquitectura y operaciones del repositorio reflejan el mismo puesto.
- No abre fase: es una decisión de marca y contenido que no cambia la
  arquitectura, las rutas ni el producto. Cae fuera de F2, ya cerrada.

## Refutación

- **Evidencia en contra:** `Junior` era el posicionamiento honesto del
  portafolio y el que mantenían el hero, el About y los metadatos. Quitarlo
  puede leerse como sobrevaloración, y el cambio toca 47 apariciones entre
  datos, SEO, shells, copias markdown, tests y documentación.
- **Lo que se mantiene y por qué:** el dueño pidió expresamente cambiar el
  portafolio a Full Stack; el resumen conserva la búsqueda de la próxima
  oportunidad y el crecimiento paso a paso, que siguen siendo ciertos. La
  alternativa era dejar `Junior` en el portafolio y usar `Full Stack` solo en
  los pies de Kanban y Pokedex, pero eso dejaba dos firmas distintas para la
  misma persona. Si el dueño prefiere recuperar `Junior`, se revierte el dato,
  los textos y la imagen en una sola parte; los tests de shells, gemelos y
  del fichero de agentes lo cubren.

El dueño confirmó este enfoque del puesto después de ver el portafolio con
él, y fijó además que `Junior` no aparezca tampoco en los textos de
disponibilidad (`#visible-brand-is-the-owner-name`).
