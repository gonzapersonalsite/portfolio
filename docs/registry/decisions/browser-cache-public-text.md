---
title: Los ficheros públicos de texto se conservan un día en el navegador
state: confirmed
date: 2026-12-04
domain: delivery
phase: none
criterion: Tras el primer despliegue, el dueño confirma la cabecera max-age de un día y acepta que esos recursos puedan quedar obsoletos durante esa ventana.
---
**Los gemelos Markdown, llms.txt, robots.txt y sitemap.xml se conservan en
la caché del navegador durante un día.** Una visita repetida desde el mismo
navegador puede evitar una solicitud al CDN; el HIT en el edge no evita que Vercel
cuente la solicitud. La fase F0-F3 ya está cerrada y el plan no tiene una fase
para esta optimización de entrega estática.

## Refutación

- **Evidencia en contra:** si cambia el contenido, el mismo navegador puede
  conservar la versión anterior hasta que venza el día de caché.
- **Lo que se mantiene y por qué:** los recursos son públicos y estáticos, y
  este TTL finito reduce lecturas repetidas sin fijar respuestas durante un año.
  Las visitas nuevas y los clientes que no respeten la caché seguirán llegando
  al edge.
