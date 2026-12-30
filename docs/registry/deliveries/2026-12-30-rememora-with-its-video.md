---
title: La tarjeta de Rememora enseña el vídeo en el que Memo presenta la aplicación
date: 2026-12-30
phase: none
---
**Objetivo y dueño:** producto; que el vídeo promocional de Rememora se vea también en el
portafolio, y que el de otro proyecto entre después como un dato más. Lo encargó el dueño.
Decisión: `#a-project-video-is-one-more-view-of-its-card`. No abre ni cierra ninguna fase
ni tramo.

**Qué cambió.**

- `frontend/public/videos/projects/rememora/`: el vídeo, de medio minuto y 7,7 MB, y su
  portada. Es el mismo fichero que publica gonzaloapps.es, sacado del original que guarda
  el dueño.
- `frontend/src/entities/project/api/data.json`: Rememora lleva su vídeo en español, con su
  tamaño, el nombre que lee un lector de pantalla y la transcripción de lo que se dice y se
  ve.
- `frontend/src/entities/project/model/`: `types.ts` declara los vídeos de un proyecto, como
  mucho uno por idioma; `projectVideos.ts`, las direcciones de sus dos ficheros; y
  `cardViews.ts`, qué vistas ofrece una tarjeta y cuál enseña si la elegida desaparece al
  cambiar de idioma.
- `frontend/src/entities/project/ui/`: `ProjectVideoPlayer` reproduce el vídeo con los
  controles del navegador, enseña la transcripción y, si el vídeo no carga, lo dice y deja
  reintentar. `ProjectCard` pinta las vistas que da `cardViewsFor` en lugar de dos fijas,
  deja las capturas a mano fuera de la vista previa y pausa el vídeo cuando la galería lo
  tapa.
- `frontend/vercel.json`: los vídeos se sirven como inmutables, igual que las imágenes.
- `OPERATIONS.md` dice cómo se prepara y se añade un vídeo. Cuentan lo nuevo `README.md`,
  `ARCHITECTURE.md`, `DESIGN.md`, las copias en español y la skill de convenciones.

**Quién decidió.** El sitio que ocupa el vídeo lo propuso el agente y entró `provisional`.
El dueño lo confirmó en un turno posterior, con las imágenes de antes y de después delante,
siempre que fuera la mejor forma de cara a los próximos vídeos. El agente le respondió que
sí, con dos límites: un vídeo por proyecto e idioma, y los 8 MB que cada versión nueva deja
en el historial.

**Cómo se verificó.**

- **Al arrancar:** árbol limpio en `472711f`, publicado y por tanto verificado por el hook
  `pre-push`.
- **Tests:** se escribieron antes que el código y se vieron fallar. Los de `data.test.ts`
  leen los propios ficheros: cada vídeo en la carpeta de su proyecto y con su idioma en el
  nombre, ninguno de sobra, el tamaño anotado igual al del vídeo y al de la portada, y el
  índice al principio.
- **Defectos reintroducidos:** diecisiete, y los tests cazan los diecisiete. Entre ellos,
  ofrecer el vídeo en los dos idiomas, quedarse en una vista que ya no existe, callar el
  fallo de carga, anotar mal un tamaño, dejar un fichero sin usar y poner el índice al final.
- **Revisión independiente**, por un agente que no lo escribió: encontró que el vídeo seguía
  sonando debajo de la galería, que tras reintentar arrancaba solo, que un segundo proyecto
  con vídeo solo en inglés rompía la comprobación de tipos y que el test del hueco reservado
  no protegía nada. Los cuatro están corregidos, con su test o su comprobación.
- **El vídeo, frente al original:** 96,7 de media en VMAF y 93,4 en el peor fotograma, sobre
  100, y el mismo sonido.
- **A la vista:** el build de producción, en español, a 1280 de ancho en claro y en oscuro,
  a 390 en claro y a 320 con la letra a 24 píxeles, sin desbordes y con la consola limpia.
  El vídeo se reproduce; se para al pasar a la página en inglés, que no lo ofrece, y al
  abrir las capturas, y sigue donde estaba al cerrarlas. Con el fichero escondido sale el
  aviso; al reintentar carga, espera al visitante y el foco queda en el reproductor.
- **Puertas:** `.\dev.cmd verify`, repetida con esta entrega en el árbol hasta que el
  veredicto no cambió.
- **No se comprobó:** Safari, Firefox, un teléfono ni un lector de pantalla.

**Pendiente.** Tras el push queda comprobar la web publicada, que se despliega sola.
