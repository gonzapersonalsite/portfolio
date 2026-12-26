---
title: Los textos de Quotidia dicen «horario» donde decían «agenda»
date: 2026-12-26
phase: none
---
**Objetivo y dueño:** producto; contenido que el dueño encargó al decidir que
Quotidia se llama «planificador diario» en español en todos sus sitios, y que la
palabra «agenda» no quede en ninguno. No abre ni cierra ninguna fase ni tramo:
son cuatro textos de datos, y no cambian el código, las rutas ni la
arquitectura.

**Qué cambió.** Cuatro textos en español de
`frontend/src/entities/project/api/data.json`. Sus gemelos en inglés no
cambian: ya decían «timeline».

- `descriptionEs` de Quotidia: «se reúnen en una agenda diaria» pasa a «se
  reúnen en un horario diario».
- `altEs` de la portada de Quotidia: «la agenda diaria» pasa a «el horario del
  día».
- `altEs` de la pantalla Hoy de Quotidia: «sobre una agenda de tareas, eventos
  y tiempo reservado» pasa a «sobre un horario de tareas, eventos y tiempo
  reservado».
- `altEs` de la captura de la página de Quotidia en Gonzalo Apps: «la captura
  de la agenda diaria con estilo de papel» pasa a «la captura del horario del
  día con estilo de papel».

**Por qué.** El dueño pidió el cambio «limpio en todos lados», sin que la
palabra quedara en ningún sitio. En estos cuatro textos «agenda» no nombraba el
producto sino lo que la pantalla enseña, el día ordenado por horas, así que no
pasa a «planificador». Pasa a «horario», la palabra con la que Quotidia describe
esa misma pantalla en el texto alternativo de su banner («la prioridad del día
y su horario»). El título y la primera frase del proyecto ya decían
«planificador diario», como la web de aplicaciones.

**Cómo se verificó.**

- **Al arrancar:** árbol limpio en `29689dd`, publicado y por tanto verificado
  por el hook `pre-push`.
- **Tests:** no hay test nuevo, porque no hay regla nueva. Los cuatro textos los
  cubren las pruebas de integridad de
  `frontend/src/entities/project/api/data.test.ts`.
- **Búsqueda:** «agenda» ya no aparece en `frontend/`; queda solo en los
  registros de entregas, que cuentan lo que se hizo. La primera búsqueda dejó
  fuera la descripción porque recortaba cada línea, y la repetida sin recorte
  la encontró.
- **Puertas:** `.\dev.cmd verify`, repetida con esta entrega en el árbol hasta
  que el veredicto no cambió.

**Pendiente.** Nada en el repositorio. Tras el push queda comprobar el sitio
publicado, que se despliega solo.
