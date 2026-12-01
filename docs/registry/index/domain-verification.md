# Puertas, pruebas, herramientas y su medición (índice)

GENERADO por tools/board desde `docs/registry/decisions/` y `docs/registry/lessons/`. No editar a mano: se reescribe.
board-fingerprint:ef2ae7106e19cecc — su contenido cambió por última vez el 2026-12-01.

Cada decisión y cada lección del dominio `verification`, por identidad; todas rigen hoy. Antes de tocar este
sistema se consulta esta página. El índice principal es `docs/registry/DECISIONS.md`.

## PROVISIONALES (1)

- `#typing-does-not-check-indexed-access-or-type-aware-lint` — El lint usa información de tipos solo con las reglas que cazan fallos (PROVISIONAL 2026-12-01) · H2

## CONFIRMADAS (3)

- `#h2-is-cut-by-the-cost-of-each-check` — H2 se corta en tres partes, una por comprobación, de la más barata a la más ruidosa (CONFIRMED 2026-11-30) · H2
- `#eslint-forbids-fixed-font-sizes-and-vite-ignores-pnpm-store` — La regla de tamaño relativo y el filtro del servidor de desarrollo guardan las puertas de verificación (CONFIRMED 2026-11-24) · none
- `#hook-activation-is-a-per-clone-step` — Activar el hook de pre-push es un paso por clon, no una puerta (CONFIRMED 2026-09-21)

## Lecciones (4)

- `#lesson-a-script-error-is-not-red` Un error de script no es rojo por sí solo, es verde falso o cuelgue
- `#lesson-a-silent-suite-reads-as-green` Una suite que no ejecuta un solo check se lee exactamente igual que una verde
- `#lesson-an-injected-defect-changes-a-value-never-removes-a-use` Para ver fallar un test, cambia un valor o una comparación; nunca quites el uso de un símbolo
- `#lesson-the-watchdog-lives-outside-the-gate` Una guarda dentro del proceso no protege contra el proceso que no llega a construirla
