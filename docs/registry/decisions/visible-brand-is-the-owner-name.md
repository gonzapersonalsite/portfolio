---
title: La marca visible es el nombre del dueño; gonzalo.dev desaparece de todo lo que se ve
state: confirmed
date: 2026-12-24
domain: brand
phase: none
---
**La marca «gonzalo.dev» (escrita «GONZALO.DEV») desaparece de todo lo que ve
una persona, y el nombre que la sustituye es siempre el completo,
`Gonzalo Martínez García`.** Lo dictó el dueño. La retirada, después de
comprobarse que «gonzalo.dev» y «gonzalomartinez.dev» son webs en uso de otros
desarrolladores. El nombre completo, con estas palabras: «es mejor cerrar
cualquier ambigüedad y poner en todos lados siempre Gonzalo Martínez García».
Lo dictado, sin añadirle motivo:

- Donde la marca nombraba a la persona o al editor, se escribe
  `Gonzalo Martínez García`: en la marca, en el contenido, en los metadatos y
  en los textos legales. No hay un segundo nombre más corto.
- Donde hacía de «mi web», se usa el dominio del dueño, `gonzaloapps.es`.
- `SOFTWARE STUDIO` desaparece en todas partes.
- El puesto es `Full Stack Developer` en todas partes, sin adjetivo de nivel;
  `Junior` no aparece tampoco en los textos de disponibilidad.
- Los identificadores técnicos y los registros fechados se quedan como están.
- En la vista previa social basta con quitar el logotipo, porque el nombre y el
  puesto ya están en la tarjeta.

**Alcance en este repositorio.** El nombre es un solo dato: `fullNameEn` y
`fullNameEs` en `frontend/src/entities/profile/api/data.json` llevan el mismo
texto, y `logoText` es ese texto en mayúsculas, `GONZALO MARTÍNEZ GARCÍA`; un
test del perfil lo exige. La marca de la barra de navegación y la de la
pantalla de arranque (`frontend/index.html`) lo muestran igual en los dos
idiomas, y el pie, los títulos, las descripciones, el fichero de agentes, los
gemelos Markdown y el JSON-LD usan el mismo nombre. La vista previa social y
los iconos cambian de fichero cuando cambian; las capturas del proyecto
`portfolio` muestran la marca vigente; y los textos alternativos del proyecto
`gonzaloapps-site` no dicen «software studio». El puesto lo fija
`#public-role-is-full-stack-developer`.

No abre fase: es una decisión de marca y contenido que no cambia la
arquitectura, las rutas ni el producto.
