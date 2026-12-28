---
title: La ficha de Rememora cuenta la versión 1.1.0, con las grabaciones y la sincronización opcional
date: 2026-12-28
phase: none
---
**Objetivo y dueño:** producto; contenido que el dueño encargó: que la versión
nueva de Rememora se vea igual en todos los sitios donde sale, sin que ninguno
quede con una captura o una frase de la anterior.

**Qué cambió.**

- `frontend/src/entities/project/api/data.json`: la descripción dice que la
  aplicación también reproduce tus grabaciones y que, si quieres, tienes lo mismo
  en todos tus dispositivos Android mediante tu propio Google Drive; su último
  párrafo dice cómo, sin servidor. La radiografía técnica nombra las dos cosas y
  la API de Google Drive se suma a las tecnologías.
- `frontend/public/images/projects/rememora/`: entra la captura de una clase
  grabada con sus notas, en el cuarto lugar, y sale la de los tres estilos. Las
  demás son las mismas imágenes con el número que les toca ahora.
- `frontend/public/images/projects/gonzaloapps-site/`: `01` y `03`, la lista de
  aplicaciones y la portada en español, son las publicadas hoy, que ya cuentan lo
  nuevo de Rememora. Llevan nombre nuevo, porque las imágenes se sirven como
  inmutables, y las anteriores se retiran.

**Por qué.** El orden y las imágenes son los de la ficha de Google Play y de
gonzaloapps.es, que Rememora compone y comprueba en su repositorio
(`docs/product/store-showcase.md`). `gonzaloapps-site/00` y `portfolio/01` no
enseñan nada que haya cambiado y se quedan.

**Cómo se verificó.**

- **Al arrancar:** árbol limpio en `4b814cd`, publicado y por tanto verificado
  por el hook `pre-push`.
- **Tests:** no hay test nuevo, porque no hay regla nueva. Las pruebas de
  integridad de `frontend/src/entities/project/api/data.test.ts` cubren el orden,
  los anchos, los textos alternativos y que ninguna imagen sobre ni falte.
- **Las capturas de Gonzalo Apps:** de la web publicada, en un navegador con el
  perfil vacío, en modo oscuro y a 1440×900 como las anteriores, y miradas junto a
  ellas.
- **A la vista:** la página de proyectos en el servidor de desarrollo, en español
  a 1440 de ancho en oscuro y en inglés a 390 en claro: la ficha, su texto entero,
  la radiografía técnica, las nueve imágenes de Rememora y las cuatro de Gonzalo
  Apps con su pie, y ningún error en la consola.
- **Puertas:** `.\dev.cmd verify`, repetida con esta entrega en el árbol hasta que
  el veredicto no cambió.
