# 🛠️ Operations Guide

[![License: Evaluation Only](https://img.shields.io/badge/License-Evaluation--Only-red)](LICENSE)

🇺🇸 **English** | [🇪🇸 Español](docs/es/OPERATIONS.md)

This document covers the infrastructure, deployment pipeline, environment configuration, and local development setup for the Portfolio project.

---

## ☁️ Infrastructure & Deployment

The project is **static-only** — a single deployment, zero servers.

### Cloud Provider
- **Frontend Hosting:** [Vercel](https://vercel.com) (optimized for React/Vite applications), root directory `frontend/`.

### 🚀 CI/CD Pipeline
- **Frontend (Vercel):**
  - Vercel auto-deploys on every push to `main` from the `frontend/` directory.
  - Vercel detects pnpm from `pnpm-lock.yaml`; pnpm then switches to the version pinned in the `packageManager` field of `frontend/package.json` (the build log shows which version ran).
  - Verification runs locally before pushing through `.githooks/pre-push`, which calls the project launcher (`tools/launcher/dev.sh`): it refuses to push anything but HEAD, or with uncommitted or untracked files (`tools/board/pre_push.py`, run inside the scaffold container), and runs the same gates as `./dev verify`, the rows of `gates.txt`; there are no GitHub Actions workflows.
  - esbuild's install script is approved in-repo by `allowBuilds: { esbuild: true }` in `frontend/pnpm-workspace.yaml`, the build-approval setting of pnpm 11 and later; every other dependency's install script stays blocked. That approval counts where install scripts run, which is Vercel's install: the local install of `./dev prepare` runs none (see *Local Development*). Vercel needs no extra configuration.
  - Vercel dashboard: set Install Command to `pnpm install` and Build Command to `pnpm run build`.

### 🌐 Hosting configuration (`frontend/vercel.json`)
- **No rewrites:** every route is an HTML file of its own. Any other address, a missing asset or image included, gets 404.html with status 404 (the app on that page renders `NotFoundPage` with navigation back to the home page). There is no `/favicon.ico`: pages link the icons in /icons/.
- **Canonical URLs:** `trailingSlash: false` redirects route URLs with a trailing slash to the no-slash form used by the generated canonical links and sitemap (`#no-trailing-slash-canonical-urls`). This is URL/SEO normalization, not a request reduction: the redirect can add a CDN request and CPU work for slash-form visits.
- **Security headers:** `Content-Security-Policy`, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy` and `Permissions-Policy` on every response. The CSP allows scripts from the site plus the theme script inlined in `index.html` (by its `sha256` hash), inline styles (maintained for small embedded rules), images, videos and fonts from the site only, and network requests to the site itself and EmailJS only.
  - If you edit the inline script in `index.html`, the `tests` gate fails and prints its new `'sha256-…'` value: put it in the CSP.
  - A new third-party service (analytics, fonts, embeds) needs its host in the matching CSP directive, or the browser blocks it. Vercel's preview toolbar is blocked too, on preview deployments only.
- **Cache:** `/assets/*`, `/images/*`, `/videos/*` and `/icons/*` are immutable for one year (see *Cache immutability* below); `index.html` is always revalidated. Markdown twins, llms.txt, robots.txt and sitemap.xml use a one-day browser cache (`#browser-cache-public-text`), so repeat reads from that browser can skip a CDN request. A content update may remain stale in that browser for up to one day. Vercel also caches static files at the edge automatically; an edge cache hit still counts as a CDN Request.
- **Markdown twins** (`*.md`) are served with `X-Robots-Tag: noindex`: agents read them, search engines index the HTML pages.
- **Google Search Console:** the `google-site-verification` tag in the `<head>` of `frontend/index.html` proves to Google that the owner's account owns the site. Every page carries it, because they all come from that template, and Google checks it on the home page from time to time: removing it or changing its value makes the account lose the verification, so the `tests` gate fails first. The value is public by design.
- **After a deploy**, check with `curl -I`: `/about` and `/projects` return 200 with their own `<title>` and /about/ redirects to /about; /nope and /assets/nope.js return 404; /about/index.md carries `X-Robots-Tag: noindex` and `Cache-Control: public, max-age=86400`; /llms.txt, /robots.txt and /sitemap.xml carry the same cache header; `/icons/g-workbench.svg` carries the immutable `Cache-Control`; every response carries `Content-Security-Policy`.

---

## 🔧 Environment Configuration

### Frontend
- `VITE_EMAILJS_SERVICE_ID`: EmailJS service identifier; it must start with `service_` (with any other value the form reports that contact is not configured, see `frontend/src/features/contact-form/api/contactApi.ts`).
- `VITE_EMAILJS_TEMPLATE_ID`: EmailJS template identifier.
- `VITE_EMAILJS_PUBLIC_KEY`: EmailJS public key.

Local development: place the three `VITE_EMAILJS_*` variables in `frontend/.env.local` (gitignored; expected keys are documented in `frontend/.env.example`). Vercel keeps the production values in the project dashboard. Nothing reads `VITE_API_BASE_URL` or `PNPM_APPROVE_BUILDS` any more: if they are still in the Vercel dashboard, delete them.

---

## 🛠️ Local Development

Node.js, pnpm and Python run inside the project's containers: the host needs Docker with Linux containers and Compose, plus Git. The commands that set up a clone, start the site and run the gates are in the [README](README.md#-running-locally), and the rules they answer to (when the gates run and what counts as green) are `AGENTS.md` §1; which gates exist is `gates.txt`. This section adds what operating the site needs to know about them.

- **One entry point.** `./dev` (`.\dev.cmd` on Windows) is the launcher (`tools/launcher/`): it runs every step in a container described by `compose.yaml`, `Dockerfile` and `tools/stack.txt`, and `./dev status` says whether a server of this checkout is running.
- **Dependencies.** `./dev prepare` builds the images and installs exactly what `frontend/pnpm-lock.yaml` pins, with every install script disabled (`tools/react.sh`). `frontend/node_modules` is a Docker volume of the checkout, not a folder of the host.
- **Development server.** `./dev start` serves the app with hot reload at `http://127.0.0.1:5173/` (`./dev start --port <n>` publishes it on another port) and `./dev stop` stops it. It is published on the loopback address only: nothing in the repository exposes it to the local network. It also serves llms.txt, robots.txt, `sitemap.xml` and the markdown twins; the per-route HTML shells (titles, canonical links, JSON-LD) and 404.html only exist in the build output.
- **Production preview.** `./dev build` writes `frontend/dist/`, and `./dev start --preview` serves that bundle at `http://127.0.0.1:4173/`; open a route's shell at its trailing-slash address (e.g. /about/). One server runs per checkout: stop the development server before starting the preview.
- **Formatting.** `./dev format-fix` rewrites what the `format` gate rejects.
- **Git hooks.** They live in `.githooks/` and are enabled once per clone with `git config core.hooksPath .githooks`. Both call the launcher: `commit-msg` checks the commit message (`tools/board/commit_message.py`) and `pre-push` runs the gates, as *CI/CD Pipeline* says above.

The architecture rules and what enforces each one are in `docs/ARCHITECTURE.md` and the [Architecture Guide](ARCHITECTURE.md#-feature-sliced-design-rules).

### Loading-state verification

Verified on **2026-10-14** (initial baseline, updated on **2026-11-25** during Mesa de Taller): the local gates (`.\dev.cmd verify` / `./dev verify`) and headless Chromium production preview checks cover light and dark themes, narrow screens (`320px` at `24px`), reduced motion, blocked bundles/styles, React mount replacement and the no-JS fallback. Gallery checks cover pending/failed images, manual retry, navigation, zoom and keyboard focus, including short landscape screens. Repeat these browser checks when changing loading behaviour, restoring network and motion overrides afterwards:

- Disable cache and throttle the network, then open a gallery. Confirm a named loading indicator, stable image area, usable navigation/close, and disabled zoom until the selected image loads. Move between images before requests finish and reopen a cached image; an old result must not replace the current state.
- Block a selected `-full.webp` request. Confirm the error text and Retry action; unblock it and retry once. Keep keyboard focus stable through retry/success, and confirm that closing returns focus to the opener. Repeat at narrow widths and with reduced motion.
- Block the application entry bundle and reload a route. The initial HTML must show only the portfolio brand and a named indeterminate indicator, with no visible language-dependent copy. Its CSS rotation continues until React replaces it and is disabled with reduced motion. Also block the app stylesheet to verify the inline presentation. Restore requests and reload: React must replace it without an imposed wait.
- Disable JavaScript on a generated route shell and 404.html: the startup indicator must disappear and the no-JS text links must work. This fallback is generated by the build, so test with the production preview (`./dev start --preview`), not the dev server. Check light and dark themes and reduced motion with JavaScript enabled.

Design references checked before implementation:

- [GoogleChrome Modern Web Guidance: spinner](https://github.com/GoogleChrome/modern-web-guidance-src/blob/9fbd1d0805ad8a37481fda4757d9b105d6a09c25/guides/ui-components/spinner/guide.md) supports named native indeterminate progress and efficient CSS motion; this implementation uses a simple border ring and removes motion under reduced motion. [React's `root.render`](https://react.dev/reference/react-dom/client/createRoot#root-render) documents replacement of the initial root content.
- WAI's [carousel](https://www.w3.org/WAI/ARIA/apg/patterns/carousel/) and [modal dialog](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/) patterns inform controls, keyboard behaviour and focus; [status messages](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html) inform announcements without moving focus.
- Native `<progress>` / CSS skeletons cover React loading states; [MDN's image completion reference](https://developer.mozilla.org/en-US/docs/Web/API/HTMLImageElement/complete) explains why `complete` alone cannot distinguish a cached success from a broken image.

---

## 🧠 Content Management

There is no CMS and no admin panel. All content is **static JSON + self-hosted images**, edited directly in the repo. Every push to `main` deploys automatically via Vercel.

Paths in this section are relative to `frontend/`.

### 1. Edit content

Content lives in `src/entities/<entity>/api/data.json`:

| Content | File | Notes |
|---|---|---|
| Profile | `src/entities/profile/api/data.json` | bilingual fields (`subtitleEn`/`subtitleEs`, …); `focusAreas` are the four Home tiles (bilingual label and technologies) |
| Projects | `src/entities/project/api/data.json` | sorted by `order` asc; `featured` flag controls the home grid |
| Skills | `src/entities/skill/api/data.json` | sorted by `order` asc; `appliedEn`/`appliedEs` show applied examples; `level` 0–100 still selects core skills (`>= 70`) for About and JSON-LD `knowsAbout`; `category` is one of `SKILL_CATEGORY_ORDER` (`src/entities/skill/model/categories.ts`, which also sets the order of the groups on the Skills page); a new category also needs a label in `skills.categories` (`src/shared/config/i18n.ts`, EN and ES) and in `tooling/agent-files/labels.ts` — tests enforce all three |
| Experience | `src/entities/experience/api/data.json` | sorted by `endDate DESC` (open-ended first), then `startDate DESC`; omit `endDate` for current roles; dates are `YYYY-MM-DD` and are shown as month and year (`Mar 2025 – Jun 2025`) |
| Spoken languages | `src/entities/spoken-language/api/data.json` | sorted by `order` asc |

**Add a project:** append an object to the projects array with `id` (slug), bilingual texts, `technologies`, `images`, `links`, `type`, `featured`, and the next `order` value. To place a project elsewhere, insert it at that position and renumber the `order` of the entries after it: the array must stay sorted by `order`.

- `images` is the gallery in order; the first one is the card cover. Each entry is `{ "base": "/images/projects/<slug>/<NN>-<name>", "fullWidth": <width of the -full file in px>, "altEn": "…", "altEs": "…" }`, where `<NN>` is its gallery position (`00`, `01`, …) and the alt texts describe what the screenshot shows (at most 250 characters; the gallery also shows them as captions). The tests check that the three variants exist (see below) and that `fullWidth` matches the file.
- `videos` is optional and holds at most one video per language: `{ "es": { "base": "/videos/projects/<slug>/<slug>_<description>-es", "width": …, "height": …, "label": "…", "transcript": "…" } }`. The card offers it as one more view, only to the readers of that language. `label` names the video for assistive technology and `transcript` writes down what it says and shows; the size is the one of its two files (see *Add a video*).
- `links` is the list of card buttons, in order: `{ "kind": "site" | "download" | "googlePlay" | "microsoftStore" | "repository" | "documentation", "url": "https://…" }`. `site`, `download`, `googlePlay` and `microsoftStore` are primary (filled buttons; llms.txt uses the first primary link); `repository` and `documentation` are secondary. Leave out a private repository rather than linking a page visitors cannot open, and say in the description that the source code is private.
- **New kind of link** (e.g. an App Store button): add it to `PROJECT_LINK_KINDS` in `src/entities/project/model/projectLinks.ts` (label key and emphasis), its label under `projects.links` in `src/shared/config/i18n.ts` (EN and ES, sentence case in Spanish), its twin label in `tooling/agent-files/labels.ts` and its icon in `LINK_ICONS` (`src/entities/project/ui/ProjectCard.tsx`). TypeScript and `labels.test.ts` fail until all four exist; the card logic does not change.

**Card description:** the card shows the first paragraph and a *Read more* button for the rest, so the first paragraph should say on its own what the project is and what it is built with.

**Rich text:** descriptions can store line breaks as literal `\n` sequences and lists as lines starting with `●` (also `•`, `*`, `◦`, `▪`, `-`). A `●`, `•`, `◦` or `▪` in the middle of a line starts a new bullet; `-` and `*` only count at the start of a line, so "Frontend - React" stays one sentence. `src/shared/lib/richText.ts` normalizes both conventions for the UI and the generated markdown twins.

**Open to work badge:** the Home hero and the Experience page, and their markdown twins, show *Open to work* / *Disponible para trabajar* (`common.openToWork` in `src/shared/config/i18n.ts`, `openToWork` in `tooling/agent-files/labels.ts`). `StatusBadge` keeps its green success colour on an opaque surface in both themes (`light` and `dark`). It is not a data field: to stop showing it, remove the `StatusBadge` from `src/pages/home/ui/HomePage.tsx` and `src/pages/experience/ui/ExperiencePage.tsx` and the `openToWorkLine` calls from `tooling/agent-files/twins.ts`, then update `twins.test.ts`.

**Animations:** the header and mobile drawer include an independent button to pause or resume decorative animations together (`PixelGoblin` and the availability dot). The choice is saved for later visits; if site storage is blocked, it still works for the current session. The system's reduced-motion preference takes priority and keeps the control reachable with an explanation via `aria-describedby`.

**Localized links:** Spanish pages live at the root URLs (the root, `/about`, …) and English pages have dedicated `/en` URLs (`/en`, `/en/about`, …), each with their own localized HTML shells and Open Graph metadata, and switching the language with the direct `ES`/`EN` control updates the address bar automatically. Adding `?lang=es` (or `?lang=en`) to any page address is also supported as an explicit override: the visitor's language choice is saved as if they had picked it in the header, and the URL is normalized to the matching localized route without the query parameter.

### 2. Add images

Every project image ships in **three WebP variants** (quality 82) under `public/images/projects/<slug>/`, all sharing the `base` name recorded in `data.json`:
- `<name>-thumb.webp` — 160 px wide, used by the gallery thumbnail strip
- `<name>-800.webp` — 800 px wide, used by the project card cover
- `<name>-full.webp` — original size, used by the fullscreen gallery and, on high-density screens, by the card cover (`srcset`)

Generate them with `ffmpeg` built with libwebp (nothing is downloaded), naming the output after the gallery position and the content:

```bash
cd frontend
src=path/to/capture.png                                  # your own source image
out=public/images/projects/<slug>/NN-<slug>_<description>
ffmpeg -i "$src" -vf "scale='min(160,iw)':-2:flags=lanczos" -c:v libwebp -quality 82 "$out-thumb.webp"
ffmpeg -i "$src" -vf "scale='min(800,iw)':-2:flags=lanczos" -c:v libwebp -quality 82 "$out-800.webp"
ffmpeg -i "$src" -c:v libwebp -quality 82 "$out-full.webp"
```

Never upscale: `min(…, iw)` keeps a narrower source at its own width, so a source 800 px wide or narrower gives an `-800` file the size of the `-full` one (the tests check the width of every variant against `fullWidth`). Record the width of the `-full` file as `fullWidth`.

- **Covers and gallery content:** the card shows the cover at 16:9 (`PROJECT_COVER_RATIO`) and the tests require exactly that ratio in all three variants. Crop a real screenshot to its content, or extend it with rows of its own plain background when it is too short; never put browser chrome in a screenshot. Gallery slides show the product or its functionality; do not add slides containing only a logo, including as the cover.
- **No leftovers:** the tests fail on any file under `public/images/projects/` that no project shows, so delete the old variants when you replace or remove an image.
- **Other images:** WebP only (quality 82 for screenshots, 85 for the profile photo), no external image hosts. The profile photo lives in `public/images/profile/` and its fallback is `public/profile-fallback.webp`.
- **Social preview:** `public/og-cover-mesa-taller-gonzalo-martinez-garcia.jpg` (1200×630 JPEG, quality 85; social crawlers reject WebP): name, role and main stack in Inter Variable on the dark Mesa de Taller workbench card, no photo and no wordmark, rendered in headless Chrome or Edge from `tooling/og-cover/og-cover.html`, which says how. `index.html` links it from `og:image` and `twitter:image` by a root-relative path (the build makes it absolute); each shell describes it in `og:image:alt` and `twitter:image:alt` in its own language, from `SOCIAL_IMAGE_ALT` in `tooling/agent-files/shell.ts` (the text in `index.html` only serves the development server). Social platforms cache previews by URL, so a changed image gets a new file name; after the deploy, refresh the previews with LinkedIn Post Inspector and the Facebook Sharing Debugger, and upload the new image as the repository's social preview on GitHub (*Settings → General → Social preview*), which holds its own copy and has no API.
- **Icons:** the "G" monogram in Mesa de Taller palette (charcoal square with subtle border, off-white G and orange dot) in `public/icons/`: `g-workbench.svg` (preferred by browsers), `g-workbench.ico` (16, 32 and 48 px) and `g-workbench-180.png` (apple-touch icon). A changed icon gets new file names and new links in `index.html`; the `tests` gate checks that every icon and social image `index.html` links exists.

**Cache immutability:** Vercel serves `/assets/*`, `/images/*`, `/videos/*` and `/icons/*` with a 1-year immutable `Cache-Control`. Vite hashes JS/CSS filenames, so they refresh on every build; image, video and icon filenames do not. If you replace an image's content, **rename the file** (keep its numeric prefix, which is the gallery position, and change the descriptive part, e.g. `02-gonzaloapps-site_quotidia` → `02-gonzaloapps-site_quotidia-gallery`; rename the `-thumb`, `-800` and `-full` variants together so they keep one base name) and update `base` in `data.json`, or returning visitors will keep the old image for up to one year. `index.html` is always revalidated, so new deployments are picked up immediately.

### 3. Add a video

A project video is two files of the same size under `public/videos/projects/<slug>/`, named after the project, what the video shows and the language it speaks:
- `<slug>_<description>-<language>.mp4` — the video, light enough for the web (H.264 and AAC, which every browser plays)
- `<slug>_<description>-<language>-poster.webp` — the frame shown until someone presses play

Prepare them from the master with the `ffmpeg` of the images (nothing is downloaded):

```bash
cd frontend
src=path/to/master.mp4                                   # full quality, with its subtitles in the picture
out=public/videos/projects/<slug>/<slug>_<description>-<language>
ffmpeg -i "$src" -map 0:v:0 -map "0:a:0?" -c:v libx264 -preset veryslow -crf 23 -profile:v high -level:v 4.0 -refs 4 -pix_fmt yuv420p -c:a copy -movflags +faststart -map_metadata -1 "$out.mp4"
ffmpeg -ss <second> -i "$src" -frames:v 1 -c:v libwebp -quality 82 "$out-poster.webp"
```

- **Quality:** the sound is copied, not encoded again, when the master's is already AAC; for any other, change `-c:a copy` for `-c:a aac -b:a 192k`. Compare the picture with the master before publishing it, and lower `-crf` if the difference shows. `-level:v 4.0` and `-refs 4` keep old phones able to play it. When `ffprobe` shows no colour tags in the master, add `-vf setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv`, or a browser may guess others and shift its colours.
- **Start at once:** `-movflags +faststart` puts the index of the file first, so it plays while it downloads.
- **Subtitles and transcript:** the subtitles go in the picture, because many people watch without sound and the player adds none. The `transcript` is for whoever cannot see it or hear it.
- **No leftovers:** the tests fail on any file under `public/videos/` that no project shows. A changed video gets a new file name, like a changed image.

### 4. Verify

From the root of the repository:

```bash
./dev verify -- tests lint build    # Windows: .\dev.cmd verify -- tests lint build
```

The `tests` gate holds the data-integrity tests: they FAIL if an image variant is missing, has the wrong width or is unused, a cover is not 16:9, a video or its poster is missing, unused or not the size recorded, an alt text or link is invalid, or fields/orderings break.

### 5. Ship

Before shipping a visual change, preview the production build (`./dev build`, then `./dev start --preview`) and check the direct header controls, keyboard navigation, mobile drawer (`<dialog>`), image gallery, project view switches (`Preview`, `Video` and `Architecture`), and the availability badge on Home and Experience at desktop and narrow widths (`light` and `dark`). Check both the saved animation pause and the system's reduced-motion setting. No test message needs to be sent to EmailJS; its deadline and failure paths are covered with a mocked SDK. See [DESIGN.md](DESIGN.md) for the recorded browser measurements.

Commit and push to `main` → the `.githooks/pre-push` hook runs the gates before anything leaves the machine, and Vercel deploys automatically. There is no CI on GitHub.

---

## 🚫 Legal Notice

**© 2026 Gonzalo Martínez García. All rights reserved.**

This software is **proprietary** and is provided for **evaluation purposes only**.
- **Unauthorized copying**, modification, distribution, or use of this software, via any medium, is strictly prohibited.
- **Personal use for other portfolios is not allowed.**
- See the [LICENSE](LICENSE) file for full terms and conditions.

---

**Developed by Gonzalo Martínez García**
*Full Stack Developer*
