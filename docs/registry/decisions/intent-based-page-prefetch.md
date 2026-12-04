---
title: Las páginas se precargan solo al mostrar intención de navegar
state: confirmed
date: 2026-12-04
domain: interface
phase: none
criterion: Al revisar el primer despliegue, el dueño confirma que la portada no descarga fragmentos secundarios sin foco o puntero y que enfocar o señalar un enlace precarga su destino.
---
**Las páginas se precargan solo cuando el visitante señala o enfoca un enlace
interno.** No se descargan todos los fragmentos al quedarse el navegador ocioso.
La fase F0-F3 ya está cerrada y el plan no tiene una fase que recoja esta
optimización de la interfaz.

## Refutación

- **Evidencia en contra:** el visitante puede señalar un enlace y no abrirlo,
  lo que genera una solicitud especulativa; un clic muy rápido puede llegar
  antes de que termine la descarga.
- **Lo que se mantiene y por qué:** se limita la precarga al destino que el
  visitante está considerando y se omite en conexiones móviles o limitadas.
  La navegación directa sigue cargando su página con `React.lazy`.
