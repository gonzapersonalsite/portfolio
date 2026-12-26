---
title: La ficha de Rememora dice que está en prueba cerrada
date: 2026-12-26
phase: none
---
**Objetivo y dueño:** producto; contenido. El dueño encargó que todos sus sitios
digan lo mismo.

**Qué cambió.** En `frontend/src/entities/project/api/data.json`, la descripción
de Rememora decía «Todavía no está en Google Play» y ahora dice «Está en prueba
cerrada en Google Play», en español y en inglés.

**Por qué.** La prueba cerrada empezó después de
`#2026-12-26-rememora-joins-the-featured-projects`. LinkedIn, GitHub, el CV e
InfoJobs ya dicen en qué fase está, y la guía de presencia del dueño lo pide en
los sitios de candidato. gonzaloapps.es sigue diciendo que todavía no está en
Google Play, porque habla a quien quiere instalarla.

**Cómo se verificó.** Ninguna captura del portafolio enseña esa frase, así que no
se rehace ninguna. No hay test nuevo, porque no hay regla nueva: los de datos
cubren los campos de los dos idiomas. `./dev verify`, repetida con esta entrega
en el árbol hasta que el veredicto no cambió.

**Pendiente.** Cuando Rememora esté publicada, su ficha lleva el enlace de la
tienda y dice que está disponible.
