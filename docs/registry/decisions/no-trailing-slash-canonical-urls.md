---
title: Las rutas canónicas del portafolio no terminan en barra
state: confirmed
date: 2026-12-04
domain: localization
phase: none
criterion: Tras el primer despliegue, el dueño confirma que /about/ redirige a /about y que el HTML y el sitemap conservan sus URLs canónicas sin barra.
---
**Las rutas canónicas del portafolio no terminan en barra.** Vercel redirige las
variantes con barra final a las direcciones sin barra que ya generan el HTML y
el sitemap. La fase F0-F3 ya está cerrada y el plan no tiene una fase para esta
normalización de URLs.

## Refutación

- **Evidencia en contra:** una visita a la variante con barra puede generar una
  solicitud adicional para seguir la redirección, y Vercel incluye el número
  de redirecciones entre los factores que pueden aumentar CPU de CDN.
- **Lo que se mantiene y por qué:** un único formato canónico evita que las dos
  variantes de la misma página se presenten como URLs distintas a los buscadores.
  Esta decisión no se cuenta como ahorro de solicitudes CDN.
