# 🚀 Portafolio profesional

[![License: Evaluation Only](https://img.shields.io/badge/License-Evaluation--Only-red)](../../LICENSE)

🇺🇸 [English](../../README.md) | **🇪🇸 Español**

**Portafolio profesional** es una aplicación web estática y bilingüe que presenta la trayectoria de Gonzalo Martínez García, desarrollador Full Stack: proyectos, experiencia, habilidades y perfil, con una interfaz responsive en temas claro y oscuro.

**Demo en vivo:** [https://mi-portafolio-gonzalo.vercel.app/](https://mi-portafolio-gonzalo.vercel.app/)

---

## ✨ Características principales

### 🎨 Experiencia Mesa de Taller (UX)
- **Estética «Mesa de Taller»:** diseño técnico de mesa de trabajo en modos claro y oscuro, retícula de plano sutil, bordes táctiles y una bahía propia para el duende pixelado SVG artesanal (`PixelGoblin`).
- **Galería de proyectos interactiva:** visor a pantalla completa sobre `<dialog>` nativo con pies de imagen, tira de miniaturas, zoom hasta 4× (botones, clic o teclado), deslizamiento táctil y retorno determinista del foco.
- **Conmutador Vista / Vídeo / Arquitectura:** las tarjetas de proyecto alternan entre vista previa del producto (`Vista`), su vídeo cuando lo hay en el idioma de la página (`Vídeo`) y especificaciones técnicas de arquitectura (`Arquitectura`).
- **Motor de temas y control de movimiento:** modos claro y oscuro guiados por variables CSS. El sitio sigue al sistema operativo hasta que el visitante elige un tema (con compatibilidad pasiva si `themeMode` conservaba `glass`), pinta el fondo antes de cargar e incluye pausa directa de animaciones respetando `prefers-reduced-motion`.
- **Localización dinámica:** soporte bilingüe completo (español/inglés) con conmutador directo `ES` / `EN`, rutas raíz en español y rutas propias en inglés bajo `/en` (además del parámetro `?lang=es|en`) para que compartir cualquier dirección conserve el idioma activo y su vista previa social localizada.

### 📦 Contenido como datos
- **Modelo de contenido JSON estático:** proyectos, habilidades (con ejemplos aplicados concretos), experiencia, perfil e idiomas viven en ficheros JSON versionados — sin CMS, sin API, sin base de datos. Añadir un proyecto es un cambio de datos, no de código.
- **Recursos autohospedados:** todas las imágenes, los vídeos, los iconos y la fuente (Inter Variable autoalojada con rasgos técnicos) se sirven desde el propio sitio — cero hosts de imágenes, vídeos o fuentes de terceros.
- **Formulario de contacto:** impulsado por EmailJS (solo navegador, sin backend), que se carga solo al enviar un mensaje.
- **Diseño responsive:** rejillas fluidas CSS Grid/Flexbox con controles HTML nativos optimizados para escritorio, tablet y móvil hasta 320 px con letra ampliada.

---

## 🛠️ Stack tecnológico

- **Frontend:** React + TypeScript (Vite)
- **UI y estilos:** HTML semántico nativo, iconos SVG propios y CSS co-localizado con tokens en propiedades personalizadas (MUI y Emotion retirados por completo de código, manifiesto y lockfile)
- **Routing:** React Router con páginas lazy-loaded
- **i18n:** i18next + react-i18next
- **Contacto:** EmailJS (solo navegador)
- **Testing:** Vitest + Testing Library
- **Gestión de paquetes:** pnpm
- **Hosting:** Vercel (solo ficheros estáticos)

---

## 🏗️ Arquitectura y principios

El proyecto sigue una **arquitectura de frontend estático** moderna, priorizando mantenibilidad, rendimiento y coste operativo cero.

- **Frontend Feature-Sliced:** arquitectura FSD de 6 capas (`app/`, `pages/`, `widgets/`, `features/`, `entities/`, `shared/`) con límites de importación estrictos aplicados por ESLint.
- **Modelo de contenido estático:** contenido bilingüe en JSON por entidad, validado por tests de integridad de datos.
- **Despliegue continuo:** Vercel despliega cada push a `main`; las puertas locales de pre-push ejecutan todas las comprobaciones del repositorio y del frontend antes de publicar.
- **Salida para agentes y SEO:** una página HTML por ruta con sus propios metadatos y datos estructurados JSON-LD, además de llms.txt, robots/sitemap y copias markdown en inglés y español por ruta, todo generado en build desde el mismo contenido JSON.
- **Cabeceras de seguridad:** una Content-Security-Policy estricta (el único script en línea se permite por su hash) y las cabeceras de endurecimiento habituales en cada respuesta.

📖 **[Contrato de Arquitectura Feature-Sliced Design](../ARCHITECTURE.md)** — Reglas canónicas de capas, slices e imports FSD.
📖 **[Guía de arquitectura](ARCHITECTURE.md)** — Patrones y decisiones de diseño.
🎨 **[Guía de diseño](../../DESIGN.md)** — Para quién es la interfaz, las decisiones visuales tomadas, dónde están hechas y cómo se comprueban.
🛠️ **[Guía de operaciones](OPERATIONS.md)** — Despliegue, CI/CD, variables de entorno, gestión de contenido y setup local.

---

## 🚀 Ejecución local

### Requisitos
- Docker con contenedores Linux y Compose (además de Git para activar los hooks); Node.js, pnpm y Python corren dentro de los contenedores del proyecto.

### Iniciar la aplicación
```bash
git config core.hooksPath .githooks
./dev prepare   # Windows: .\dev.cmd prepare
./dev start     # Windows: .\dev.cmd start
```

**Acceso:**
- Frontend: [http://127.0.0.1:5173/](http://127.0.0.1:5173/) (se para con `./dev stop` / `.\dev.cmd stop`)

### Puertas de calidad
```bash
./dev verify                      # Windows: .\dev.cmd verify — ejecuta todas las puertas del repositorio y del frontend; la corrida completa es la del hook pre-push
./dev verify -- <etiqueta>        # Windows: .\dev.cmd verify -- <etiqueta> — antes de un commit, las puertas que el cambio puede mover
./dev format-fix                  # Windows: .\dev.cmd format-fix — corrige el formato con Prettier
./dev build                       # Windows: .\dev.cmd build — compilación TypeScript + build de producción con Vite
```

Para actualizar el andamio o las piezas de la plantilla desde el catálogo, consulta `docs/ACTUALIZAR.md`.

---

## 🚫 Aviso legal

**© 2026 Gonzalo Martínez García. Todos los derechos reservados.**

Este software es **propietario** y se proporciona **únicamente con fines de evaluación**.
- **Queda estrictamente prohibida la copia**, modificación, distribución o uso no autorizado de este software por cualquier medio.
- **No está permitido el uso personal para otros portafolios.**
- Consulta el archivo [LICENSE](../../LICENSE) para los términos y condiciones completos.

---

**Desarrollado por Gonzalo Martínez García**
*Desarrollador Full Stack*
