#!/usr/bin/env python3
"""The project board: it VALIDATES the living documents and the records against
the tree, and it GENERATES the derived files (STATUS.txt, the page board.html
and the registry indices).

    python tools/board/board.py check    GREEN: "0 hallazgos" + exit 0
    python tools/board/board.py build    GREEN: "BOARD_OK" + exit 0

Everything it reads is DATA: which documents are alive, where the records live,
what is read at startup, the caps, the exceptions and the words of the team
language it reads in prose, all in the data files of tools/board under the root
it is given. Adding a case is adding a row.
Pure logic lives in board_records.py, board_checks.py and board_page.py; this
module owns model assembly, text/index rendering, the I/O edge and the CLI.

Requires Python 3.8+ and nothing else.
"""
import importlib.util
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))


def load_by_path(name, path):
    """The module of this file, loaded by its path: on sys.path, a package of
    the product with that name would stand in for it (a package wins over a
    module of the same name)."""
    loaded = sys.modules.get(name)
    if loaded is not None and os.path.normcase(os.path.abspath(getattr(loaded, "__file__", None) or "")) == os.path.normcase(path):
        return loaded
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def load_sibling(name):
    return load_by_path(name, os.path.join(HERE, name + ".py"))


def take(module):
    for name in dir(module):
        if not name.startswith("_") and name not in ("V", "os", "sys", "re", "json", "html", "datetime", "hashlib", "posixpath", "unquote"):
            globals()[name] = getattr(module, name)


take(load_sibling("board_records"))


def load_runner(root):
    """verify.py of this root."""
    return load_by_path(RUNNER_MODULE, os.path.join(root, RUNNER_FILE))


# gates.txt has one grammar and one parser, verify.py's; the board reads the
# harness rows, guards and atomic file helpers through it. verify.py imports nothing from here.
V = load_runner(ROOT)
REPLACE_PAUSES = V.REPLACE_PAUSES
replace_patiently = V.replace_patiently
discard = V.discard
write_atomically = V.write_atomically

# The other two take board_records.py and verify.py from the ones loaded above.
take(load_sibling("board_checks"))
take(load_sibling("board_page"))

# ----------------------------------------------------------------- model

def parse_verdict(text):
    verdict = {"date": "", "rows": []}
    for raw in text.split("\n"):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("\t")
        if parts[0] == "date" and len(parts) >= 2:
            verdict["date"] = parts[1]
        elif parts[0] == "gate" and len(parts) >= 3:
            verdict["rows"].append({"label": parts[1], "verdict": parts[2]})
    return verdict


def title_of(line, marker):
    text = line[3:].strip()
    if marker:
        text = text[:len(text) - len(marker) - 2].strip()
    dash = text.find("—")
    return text if dash < 0 else text[dash + 1:].strip()


def part_state(name):
    """A part says DONE or IN PROGRESS in its name; one that says neither is
    still to be done."""
    if has_word(name, IN_PROGRESS):
        return IN_PROGRESS
    return DONE if has_word(name, DONE) else PENDING


def parts_of(lines):
    parts, inside = [], False
    for entry in lines:
        line = entry["value"]
        if not line.startswith("  "):
            inside = False
            continue
        stripped = line.strip()
        dot = stripped.find(". ")
        number = "" if dot <= 0 else stripped[:dot]
        if number.isdigit():
            parts.append({"number": number, "text": stripped[dot + 2:]})
            inside = True
            continue
        if inside and parts:
            parts[-1]["text"] += " " + stripped
    # The bold run is the part's name, and its marker lives there and nowhere
    # else: the prose after it, or a part with no bold name, may mention a
    # marker without being one.
    named = [(p, opening_bold(p["text"])) for p in parts]
    return [{"number": p["number"], "title": bullet_name(bold or p["text"]), "state": part_state(bold)} for p, bold in named]


def order_steps(line, phases, prefixes):
    """The phases of the line in its order, then the plan's phases it leaves
    out. A step that is no phase of the plan is not painted: the order check
    reports it."""
    steps, placed = [], set()
    for step in read_order(line, prefixes)["steps"]:
        pid = step["id"]
        if pid not in phases:
            continue
        placed.add(pid)
        steps.append({"kind": "phase", "id": pid, "label": phases[pid]["title"], "marker": phases[pid]["marker"]})
    for pid in phases:
        if pid not in placed:
            steps.append({"kind": "outside", "id": pid, "label": phases[pid]["title"], "marker": phases[pid]["marker"]})
    return steps


def next_step(steps):
    for step in steps:
        if step["kind"] == "outside" or (step["kind"] == "phase" and step["marker"] == DONE):
            continue
        return step
    return {}


def build_axis(axis, file, text):
    prefixes = [axis]
    phases = {}
    for header in phase_headers(text, prefixes):
        phases[header["id"]] = {"id": header["id"], "title": title_of(header["value"], header["marker"]), "marker": header["marker"]}
    lines = order_lines(text, prefixes)
    steps = order_steps(lines[0]["value"], phases, prefixes) if lines else []
    current = {}
    for pid, phase in phases.items():
        if phase["marker"] == IN_PROGRESS:
            current = {"id": pid, "title": phase["title"], "parts": parts_of(section(text, pid + " "))}
            break
    return {"axis": axis, "file": file, "phases": phases, "steps": steps, "current": current, "next": next_step(steps)}


def product_name(readme):
    """The product's name: the title its README opens with, or '' when it
    opens with none, which the title check reports."""
    first = readme.split("\n")[0]
    return first[2:].strip() if first.startswith("# ") else ""


def build_model(plans, records, verdict, name, ledger=(), domains=None):
    axes = [build_axis(p["axis"], p["file"], p["text"]) for p in plans]
    anywhere = {}
    for axis in axes:
        anywhere.update(axis["phases"])
    positions = plan_positions(axes)
    decisions = records.get("decisions", {}).get("records", [])
    return {
        "name": name,
        "axes": axes,
        "positions": positions,
        "phases": anywhere,
        "fronts": fronts_of(decisions, anywhere, positions),
        "retired": len(ledger),
        "debts": debts_of(decisions, ledger),
        "domains": domains or {"ids": [], "titles": {}},
        "records": records,
        "gates": verdict,
    }


def plan_positions(axes):
    """Where each phase stands: its plan, in the order the plans are declared,
    and its step in that plan's order line, the phases the line leaves out
    after the rest. The numbers are identity, not sequence."""
    return {step["id"]: (plan, rank) for plan, axis in enumerate(axes) for rank, step in enumerate(axis["steps"])}


def pending_named_by(ids, phases, positions):
    pending = sorted([pid for pid in ids if phases[pid]["marker"] != DONE], key=by_position(positions))
    if not pending:
        return {}
    return {"names": pending, "open": phases[pending[0]]["marker"] == IN_PROGRESS}


def fronts_of(decisions, phases, positions):
    found = []
    for record in decisions:
        if not is_open(record) or is_debt(record):
            continue
        ids = []
        for token in phases_of(record):
            if token in phases and token not in ids:
                ids.append(token)
        found.append({"id": record["id"], "name": record["fields"].get("title", record["id"]),
                      "phases": ids, "named_by": pending_named_by(ids, phases, positions)})
    return found


def debts_of(decisions, ledger=()):
    """The live debts, from their records, and the paid ones, from the
    ledger: a paid debt left the tree, and its line keeps its identity."""
    found = []
    for record in decisions:
        if not is_live_debt(record):
            continue
        ids = [t for t in phases_of(record) if t != NO_PHASE]
        found.append({"id": record["id"], "name": record["fields"].get("title", record["id"]), "phases": ids,
                      "criterion": record["fields"].get("criterion", ""), "paid": False})
    for row in ledger:
        if row["reason"] == PAID:
            closer = "la cerró #%s" % row["named"] if row["named"] else ""
            found.append({"id": row["id"], "name": "#" + row["id"], "phases": [], "criterion": closer, "paid": True})
    return found

# ----------------------------------------------------------------- render

WIDTH = 78


def render_summary(model):
    text = "ESTADO DEL PROYECTO\n"
    text += "GENERADO por tools/board desde el repositorio. No editar a mano: se reescribe.\n"
    text += STAMP_MARK + PRINT_TOKEN + " — su contenido cambió por última vez el " + DATE_TOKEN + ".\n"
    text += "Esto es un resumen derivado. Manda el documento o el registro, no este fichero.\n"
    text += "-" * WIDTH + "\n"
    rows = model["gates"].get("rows", [])
    if not rows:
        text += "PUERTAS      NO DERIVABLE: no hay veredicto guardado todavía.\n"
    else:
        red = [r["label"] for r in rows if r["verdict"] != GREEN]
        text += "PUERTAS      %d de %d en verde" % (len(rows) - len(red), len(rows))
        if red:
            text += " · EN ROJO: " + ", ".join(red)
        text += " (sin cambios desde %s)\n" % model["gates"]["date"]
    for axis in model["axes"]:
        pieces, outside = [], []
        for step in axis["steps"]:
            if step["kind"] == "phase":
                mark = {DONE: " " + DONE_MARK, IN_PROGRESS: " (en curso)", "": " (SIN MARCADOR)"}.get(step["marker"], "")
                pieces.append(step["id"] + mark)
            else:
                outside.append(step["id"])
        if pieces:
            text += "%-12s %s\n" % ("ORDEN " + axis["axis"], " > ".join(pieces))
        if outside:
            text += "             (fuera de la linea, con motivo registrado: " + " ".join(outside) + ")\n"
    for axis in model["axes"]:
        current = axis["current"]
        if not current:
            if axis["next"]:
                step = axis["next"]
                label = "%s — %s" % (step["id"], step["label"]) if step["label"] else step["id"]
                text += "\nEN CURSO     nada en el eje %s; SIGUIENTE, derivado de la línea: %s\n" % (axis["axis"], label)
            continue
        text += "\nEN CURSO — %s: %s\n" % (current["id"], current["title"])
        for part in current["parts"]:
            text += "  %-6s %-44s %s\n" % (current["id"] + "." + part["number"], part["title"], PART_SHOWN[part["state"]])
    placed = sorted([f for f in model["fronts"] if f["named_by"]], key=by_plan_then_name(model["positions"]))
    unplaced = [f for f in model["fronts"] if not f["named_by"]]
    any_current = any(axis["current"] for axis in model["axes"])
    now = [f for f in placed if not any_current or f["named_by"]["open"]]
    rest = [f for f in placed if any_current and not f["named_by"]["open"]]
    text += "\nFRENTES ABIERTOS  %d vivos (%d registros salieron por %s)\n" % (len(placed) + len(unplaced), model["retired"], RETIRED_FILE)
    text += "  Cada frente es una decision abierta; la fase es la que su registro declara. La\n"
    text += "  lista entera, en el indice de decisiones (seccion ABIERTAS).\n"
    text += ("  DE LA FASE EN CURSO (%d) — lo que arrastra de verdad:\n" if any_current else "  POR FASE (%d):\n") % len(now)
    for front in now:
        text += "    · %-14s %s\n" % (" ".join(front["named_by"]["names"]), front["name"])
    if any_current:
        counts, order = {}, []
        for front in rest:
            first = front["named_by"]["names"][0]
            if first not in counts:
                counts[first] = 0
                order.append(first)
            counts[first] += 1
        text += "  DEL RESTO, POR FASE (%d): %s\n" % (len(rest), " · ".join("%s %d" % (pid, counts[pid]) for pid in order) or "ninguno")
    text += "  SIN FASE PENDIENTE (%d) — su registro dice `%s`, o solo nombra fases ya hechas:\n" % (len(unplaced), NO_PHASE)
    for front in unplaced:
        text += "    · " + front["name"] + "\n"
    alive = [d for d in model["debts"] if not d["paid"]]
    text += "\nDEUDAS       %d vivas, %d pagadas\n" % (len(alive), len(model["debts"]) - len(alive))
    for debt in alive:
        text += "  %-12s %s\n" % (" ".join(debt["phases"]) or "sin fase", debt["name"])
    text += "-" * WIDTH + "\n"
    text += "NO DERIVABLE\n  · Estado del árbol de trabajo y último commit: se miran con `git status`.\n"
    return text


DECISION_SECTIONS = [
    {"title": "ABIERTAS", "states": ["open", "postponed"], "debts": False, "work": True},
    {"title": "DEUDAS VIVAS", "states": LIVE_DEBT_STATES, "debts": True, "work": True},
    {"title": "PROVISIONALES", "states": ["provisional"], "debts": False, "work": True},
    {"title": "CONFIRMADAS", "states": ["confirmed"], "debts": False, "work": False},
    {"title": "DESCARTADAS", "states": ["discarded"], "debts": None, "work": False},
]


def by_date(records):
    """Newest first, and by identity within a day: derived and stable, so a
    versioned index never churns for an unrelated edit."""
    def key(record):
        date = record["fields"].get("date", "")
        digits = date.replace("-", "") if is_date(date) else "0"
        return (-int(digits), record["id"])
    return sorted(records, key=key)


def decision_line(record):
    fields = record["fields"]
    line = "- `#%s` — %s (%s %s)" % (record["id"], fields.get("title", record["id"]), fields.get("state", "").upper(), fields.get("date", ""))
    phases = phases_of(record)
    if phases:
        line += " · " + " ".join(phases)
    if is_debt(record):
        line += " · " + DEBT_TYPE
    return line


def decision_sections(records):
    """Every decision under the one section its state and its debt give it,
    newest first: [(title, records, asks for work)]."""
    sections = []
    for sec in DECISION_SECTIONS:
        rows = [r for r in by_date(records) if r["fields"].get("state", "") in sec["states"]
                and (sec["debts"] is None or is_debt(r) == sec["debts"])]
        sections.append((sec["title"], rows, sec["work"]))
    return sections


def rendered_section(title, records):
    return "\n## %s (%d)\n\n" % (title, len(records)) + "".join(decision_line(r) + "\n" for r in records)


def index_header(title, sources, about):
    """The opening every registry index shares: what generated it, its
    fingerprint and date, and what it holds."""
    text = "# %s (índice)\n\n" % title
    text += "GENERADO por tools/board desde %s. No editar a mano: se reescribe.\n" % sources
    text += STAMP_MARK + PRINT_TOKEN + " — su contenido cambió por última vez el " + DATE_TOKEN + ".\n\n"
    return text + about


def records_by_domain(model):
    """The decisions and lessons of each declared domain that has any, in the
    order domains.txt declares them: what governs a system, whatever phase it
    was decided in."""
    grouped = {}
    for plural in ("decisions", "lessons"):
        for record in model["records"].get(plural, {}).get("records", []):
            grouped.setdefault(record["fields"].get(DOMAIN_KEY, ""), {"decisions": [], "lessons": []})[plural].append(record)
    return [(domain, grouped[domain]) for domain in model["domains"]["ids"] if domain in grouped]


def domain_index_file(domain):
    return "%s/domain-%s.md" % (INDEX_DIR, domain)


def month_of(record):
    date = record["fields"].get("date", "")
    return date[:7] if is_date(date) else UNDATED


def notes_by_month(model):
    deliveries = model["records"].get("deliveries", {}).get("records", [])
    lessons = model["records"].get("lessons", {}).get("records", [])
    grouped = {}
    for kind, records in (("deliveries", deliveries), ("lessons", lessons)):
        for record in records:
            grouped.setdefault(month_of(record), {"deliveries": [], "lessons": []})[kind].append(record)
    months = sorted([m for m in grouped if m != UNDATED], reverse=True) + ([UNDATED] if UNDATED in grouped else [])
    return [(month, grouped[month]) for month in months]


def notes_index_file(month):
    return "%s/notes-%s.md" % (INDEX_DIR, month)


def delivery_line(record):
    return "- %s `#%s` %s" % (record["fields"].get("date", ""), record["id"], record["fields"].get("title", record["id"]))


def lesson_line(record):
    return "- `#%s` %s" % (record["id"], record["fields"].get("title", record["id"]))


def render_decisions_index(model, dirs):
    """The main index lists in full what asks for work (open decisions, live
    debts, provisional ones) and only counts the rest, which every per-phase
    index lists: its size follows the work in flight, not the history."""
    records = model["records"].get("decisions", {}).get("records", [])
    dec_dir = dirs.get("decisions", "docs/registry/decisions") + "/"
    text = index_header("Registro de decisiones", "`%s`" % dec_dir,
                        "Cada decisión es un fichero `%s<identidad>.md` con su cabecera de campos y su\n"
                        "texto; una cita `#<identidad>` resuelve abriendo ese fichero. Cómo se escribe una y cómo\n"
                        "cambia, en `%s`. Una decisión no existe hasta tener su fichero, y todas las\n"
                        "del árbol gobiernan hoy: la que deja de gobernar sale y deja su línea en `%s`.\n\n"
                        "Aquí van enteras las que piden trabajo; el resto solo se cuenta. Todas, sea cual sea su\n"
                        "estado, están en la página de su dominio.\n" % (dec_dir, REGISTRY_README, RETIRED_FILE))
    rest, counted = [], 0
    for title, rows, work in decision_sections(records):
        if work:
            text += rendered_section(title, rows)
            continue
        rest.append("%s %d" % (title, len(rows)))
        counted += len(rows)
    text += "\n## EL RESTO (%d), SOLO CONTADAS\n\n%s\n" % (counted, " · ".join(rest))
    groups = records_by_domain(model)
    text += "\n## Por dominio (%d índices)\n\n" % len(groups)
    for domain, group in groups:
        text += "- `%s` — %s: %d decisiones, %d lecciones\n" % (domain_index_file(domain), model["domains"]["titles"][domain], len(group["decisions"]), len(group["lessons"]))
    text += "\n## Retiradas (%d), en `%s`\n" % (model["retired"], RETIRED_FILE)
    return text


def render_domain_index(domain, group, model, dirs):
    dec_dir = dirs.get("decisions", "docs/registry/decisions") + "/"
    les_dir = dirs.get("lessons", "docs/registry/lessons") + "/"
    text = index_header(model["domains"]["titles"][domain], "`%s` y `%s`" % (dec_dir, les_dir),
                        "Cada decisión y cada lección del dominio `%s`, por identidad; todas rigen hoy. Antes de tocar este\n"
                        "sistema se consulta esta página. El índice principal es `%s`.\n" % (domain, DECISIONS_INDEX_FILE))
    for section_title, rows, _ in decision_sections(group["decisions"]):
        if rows:
            text += rendered_section(section_title, rows)
    lessons = sorted(group["lessons"], key=lambda r: r["id"])
    text += "\n## Lecciones (%d)\n\n" % len(lessons) + "".join(lesson_line(r) + "\n" for r in lessons)
    return text


def render_notes_index(model, dirs):
    """The main notes index shows the most recent deliveries and lessons;
    every one of them, month by month, is in its monthly index."""
    deliveries = by_date(model["records"].get("deliveries", {}).get("records", []))
    lessons = by_date(model["records"].get("lessons", {}).get("records", []))
    del_dir = dirs.get("deliveries", "docs/registry/deliveries") + "/"
    les_dir = dirs.get("lessons", "docs/registry/lessons") + "/"
    text = index_header("Notas de desarrollo", "`%s` y `%s`" % (del_dir, les_dir),
                        "Cada entrega es un fichero `%s<fecha>-<tema>.md` con lo que se hizo, cómo se\n"
                        "verificó y qué costó; cada lección es un fichero `%s<identidad>.md` y se cita como\n"
                        "`#<identidad>`. Para saber cómo está un sistema hoy se leen su código y sus tests; las\n"
                        "entregas dicen cómo llegó a estar así. Aquí van las más recientes de cada clase; todas,\n"
                        "mes a mes, en su índice del mes.\n" % (del_dir, les_dir))
    text += "\n## Entregas (%d; aquí las %d más recientes)\n\n" % (len(deliveries), min(len(deliveries), RECENT_NOTES))
    text += "".join(delivery_line(r) + "\n" for r in deliveries[:RECENT_NOTES])
    text += "\n## Lecciones (%d; aquí las %d más recientes)\n\n" % (len(lessons), min(len(lessons), RECENT_NOTES))
    text += "".join(lesson_line(r) + "\n" for r in lessons[:RECENT_NOTES])
    months = notes_by_month(model)
    text += "\n## Por mes (%d índices)\n\n" % len(months)
    for month, notes in months:
        text += "- `%s` — %s: %d entregas, %d lecciones\n" % (notes_index_file(month), month, len(notes["deliveries"]), len(notes["lessons"]))
    return text


def render_month_index(month, notes, dirs):
    del_dir = dirs.get("deliveries", "docs/registry/deliveries") + "/"
    les_dir = dirs.get("lessons", "docs/registry/lessons") + "/"
    shown = month if month != UNDATED else "sin fecha válida"
    text = index_header("Notas de %s" % shown, "`%s` y `%s`" % (del_dir, les_dir),
                        "Las entregas y las lecciones fechadas en %s. El índice principal es `%s`.\n" % (shown, NOTES_INDEX_FILE))
    deliveries, lessons = by_date(notes["deliveries"]), by_date(notes["lessons"])
    text += "\n## Entregas (%d, la más reciente primero)\n\n" % len(deliveries) + "".join(delivery_line(r) + "\n" for r in deliveries)
    text += "\n## Lecciones (%d, la más reciente primero)\n\n" % len(lessons) + "".join(lesson_line(r) + "\n" for r in lessons)
    return text


def derived_of(model, dirs):
    """Every derivative the board writes, with its template: the summary, the
    page, the two main indexes, one index per domain that records declare and
    one per month that notes carry."""
    derived = [
        {"file": SUMMARY_FILE, "template": render_summary(model)},
        {"file": PAGE_FILE, "template": render_page(model)},
        {"file": DECISIONS_INDEX_FILE, "template": render_decisions_index(model, dirs)},
        {"file": NOTES_INDEX_FILE, "template": render_notes_index(model, dirs)},
    ]
    derived += [{"file": domain_index_file(domain), "template": render_domain_index(domain, group, model, dirs)} for domain, group in records_by_domain(model)]
    derived += [{"file": notes_index_file(month), "template": render_month_index(month, notes, dirs)} for month, notes in notes_by_month(model)]
    return derived



# ----------------------------------------------------------------- I/O edge

class TreeReader:
    """Every file content the board reads comes through here: documents,
    records, data files and derivatives with `text`, decoded once per path;
    declared code sources with `code`, read each time and never kept, because a
    large repository's code does not fit in memory for one comment pass. What
    is wrong with an encoding is gathered, once per path, in `findings` and
    `warnings` for the caller to report."""

    def __init__(self, root):
        self.root = root
        self.findings, self.warnings = [], []
        self._decoded, self._judged = {}, set()

    def _decode(self, rel):
        path = os.path.join(self.root, rel)
        if not os.path.isfile(path):
            return None
        try:
            with open(path, "rb") as handle:
                return decode_text(handle.read())
        except OSError as error:
            if rel not in self._judged:
                self._judged.add(rel)
                self.findings.append(finding(KIND_DATA, rel, rel, "'%s' no se pudo leer: %s" % (rel, error)))
            return None

    def _read(self, rel):
        if rel not in self._decoded:
            self._decoded[rel] = self._decode(rel)
        return self._decoded[rel]

    def text(self, rel):
        decoded = self._read(rel)
        if decoded is None:
            return ""
        if rel not in self._judged:
            self._judged.add(rel)
            self.findings += document_encoding(rel, decoded)
        return decoded["text"]

    def code(self, rel):
        decoded = self._decode(rel)
        if decoded is None:
            return ""
        if rel not in self._judged:
            self._judged.add(rel)
            judged = source_encoding(rel, decoded)
            self.findings += judged["findings"]
            self.warnings += judged["warnings"]
        return decoded["text"]

    def raw(self, rel):
        """The bytes of a file as they are on disk, or None when it is not
        there: what the engine's fingerprint is taken over."""
        path = os.path.join(self.root, rel)
        if not os.path.isfile(path):
            return None
        with open(path, "rb") as handle:
            return handle.read()

    def words_text(self, rel):
        """The text of a file read only for the words of its code: neither
        kept, because the whole tree does not fit in memory, nor judged; a
        file over NAMED_CODE_MAX_BYTES or with a NUL byte is skipped."""
        path = os.path.join(self.root, rel)
        try:
            if not os.path.isfile(path) or os.path.getsize(path) > NAMED_CODE_MAX_BYTES:
                return ""
        except OSError:
            return ""
        decoded = self._decode(rel)
        return "" if decoded is None or "\0" in decoded["text"] else decoded["text"]

    def unjudged(self, rel):
        """The text of a file read only to look for names in it (what a gate
        runs may be any kind of file): its encoding is nobody's finding here."""
        decoded = self._read(rel)
        return "" if decoded is None else decoded["text"]

    def encoding_is_clean(self, rel):
        """UTF-8 without BOM, or absent: a missing file has no encoding to fault."""
        decoded = self._read(rel)
        return decoded is None or (not decoded["bom"] and decoded["bad_byte"] < 0)


class TreeListError(Exception):
    """git could not list the tree; the message says why."""


def join_rel(rel_dir, name):
    return rel_dir + "/" + name if rel_dir else name


def is_tagged_cache(directory):
    try:
        with open(os.path.join(directory, CACHE_TAG), "rb") as handle:
            return handle.read(len(CACHE_TAG_SIGNATURE)) == CACHE_TAG_SIGNATURE
    except OSError:
        # No tag, or a tag that cannot be read: neither proves a cache.
        return False


def is_skipped_dir(rel, directory, generated):
    name = rel.rsplit("/", 1)[-1]
    return (name in SKIPPED_TREES or rel in generated or is_tagged_cache(directory)
            or os.path.isfile(os.path.join(directory, VENV_MARK)))


def walk_files(root, generated):
    files, dirs, findings = [], [], []

    def unreadable(error):
        rel = os.path.relpath(error.filename or root, root).replace("\\", "/")
        findings.append(finding(KIND_DATA, rel, rel, "no se pudo recorrer '%s': %s" % (rel, error)))

    for dirpath, dirnames, filenames in os.walk(root, onerror=unreadable):
        rel_dir = os.path.relpath(dirpath, root).replace("\\", "/")
        rel_dir = "" if rel_dir == "." else rel_dir
        dirnames[:] = [d for d in dirnames if not is_skipped_dir(join_rel(rel_dir, d), os.path.join(dirpath, d), generated)]
        dirs += [join_rel(rel_dir, d) for d in dirnames]
        files += [join_rel(rel_dir, name) for name in filenames]
    return {"files": files, "dirs": dirs, "findings": findings}


def run_git(root, command):
    """What a read-only git command prints, NUL-separated, about the tree at
    `root`, never about the repository a hook's environment points at."""
    env = V.without_git_location(os.environ)
    try:
        done = subprocess.run(command, cwd=root, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=GIT_SECONDS)
    except subprocess.TimeoutExpired:
        raise TreeListError("git ls-files no respondio en %ds" % GIT_SECONDS)
    except OSError as error:
        raise TreeListError("git no se pudo lanzar: %s" % error)
    if done.returncode != 0:
        said = done.stderr.decode("utf-8", "replace").strip().split("\n")[0]
        raise TreeListError("git ls-files salio con %d: %s" % (done.returncode, said))
    return [os.fsdecode(item) for item in done.stdout.split(b"\0") if item]


def git_names(root):
    return run_git(root, GIT_LIST)


def git_modes(root):
    """(mode, path) of every entry the index holds under the hooks directory."""
    entries = []
    for item in run_git(root, GIT_MODES):
        meta, _, path = item.partition("\t")
        entries.append((meta.split(" ")[0], path))
    return entries


def git_files(root, generated, names):
    """What git listed, once per name (an unmerged path comes once per stage),
    minus what the walk would skip and what is gone from the working tree (a
    tracked file deleted and not committed yet)."""
    files, dirs, verdicts = [], set(), {}

    def skipped(rel):
        if rel not in verdicts:
            verdicts[rel] = is_skipped_dir(rel, os.path.join(root, rel), generated)
        return verdicts[rel]

    for name in dict.fromkeys(names):
        parts = name.split("/")
        ancestors = ["/".join(parts[:i]) for i in range(1, len(parts))]
        full = os.path.join(root, name)
        if any(skipped(a) for a in ancestors) or not os.path.lexists(full):
            continue
        if os.path.isdir(full):
            dirs.add(name)
        else:
            files.append(name)
        dirs.update(ancestors)
    return {"files": files, "dirs": sorted(dirs), "findings": []}


def tree_listing(root, generated):
    """The files and directories of the tree. With a .git in the root, git says
    which, so .gitignore decides what is not the repository's; without one, the
    walk skips the known trees and the directories that tag themselves."""
    if os.path.exists(os.path.join(root, ".git")):
        try:
            listing = git_files(root, generated, git_names(root))
            listing["source"] = GIT_SOURCE
            return listing
        except TreeListError as error:
            walked = walk_files(root, generated)
            walked["findings"].append(finding(KIND_DATA, ".git", ".git", "el arbol no se pudo listar con git (%s): se recorrio con os.walk, que no lee .gitignore" % error))
            walked["source"] = "os.walk (git fallo)"
            return walked
    walked = walk_files(root, generated)
    walked["source"] = "os.walk"
    return walked


def index_tree(files, dirs, generated):
    """Every path of the tree (relative, with '/') plus its suffixes at segment
    boundaries; the whole paths; and the markdown and source files."""
    known, markdown = set(), []
    for tree in generated:
        add_suffixes(known, tree)
    for directory in dirs:
        add_suffixes(known, directory)
    for file in files:
        add_suffixes(known, file)
        if file.endswith(".md"):
            markdown.append(file)
    return {"known": known, "paths": set(files) | set(dirs), "markdown": markdown, "sources": list(files)}


def add_suffixes(known, path):
    parts = path.split("/")
    suffix = ""
    for part in reversed(parts):
        suffix = part if not suffix else part + "/" + suffix
        known.add(suffix)


def comment_start(line, prefix):
    """Where the comment of a line starts: the first `prefix` that opens the
    line or follows a blank. A prefix glued to other text ('"## ...', 'http://',
    '`#id`') is inside a string or a word, not a comment."""
    at = line.find(prefix)
    while at >= 0:
        if at == 0 or line[at - 1].isspace():
            return at
        at = line.find(prefix, at + 1)
    return -1


def comments_only(text, prefix):
    """The comment part of every line: a comment at the end of a line of code
    cites as much as a whole-line one. A blank-preceded prefix inside a string
    only widens what is read, and only `#<identity>` spans count."""
    kept = []
    for raw in text.split("\n"):
        at = comment_start(raw, prefix)
        kept.append(raw[at:] if at >= 0 else "")
    return "\n".join(kept)



def load_dirs(root, dirs, reader):
    """Every record group; 'read' says whether its directory could be read at
    all, and 'problems' what is wrong with it or with a file in it."""
    loaded = {}
    for plural, kind in DIR_KEYS.items():
        group = {"kind": kind, "dir": dirs.get(plural, ""), "records": [], "problems": [], "read": False}
        if plural not in dirs:
            group["problems"].append("documents.txt no declara el directorio de '%s'" % plural)
        elif not os.path.isdir(os.path.join(root, group["dir"])):
            group["problems"].append("el directorio de registros '%s' no existe" % group["dir"])
        else:
            names = [n for n in os.listdir(os.path.join(root, group["dir"])) if os.path.isfile(os.path.join(root, group["dir"], n))]
            result = read_dir(group["dir"], names, reader.text)
            group["records"], group["read"] = result["records"], True
            group["problems"].extend(result["problems"])
        loaded[plural] = group
    return loaded



def read_gate_rows(root, reader):
    """The gates and guards of gates.txt, read with verify.py's own parser; a
    file that parser refuses is a finding, never a traceback."""
    if not os.path.isfile(os.path.join(root, GATES_FILE)):
        return {"rows": [], "guards": [], "findings": [finding(KIND_DATA, GATES_FILE, GATES_FILE, "%s no existe: sin el no hay puertas" % GATES_FILE)]}
    try:
        listing = V.parse_gates(reader.text(GATES_FILE), "python")
    except V.GatesFileError as error:
        return {"rows": [], "guards": [], "findings": [finding(KIND_DATA, GATES_FILE, GATES_FILE, str(error))]}
    return {"rows": listing["gates"], "guards": listing["guards"], "findings": []}


def read_skills(directories, files, reader):
    """What the skills directories hold: the folders of each, the SKILL.md of
    each folder, and every markdown under them with its citations and links,
    which are checked as a living document's are."""
    found = {"folders": {}, "texts": {}, "markdown": [], "citations": [], "links": []}
    for directory in directories:
        folders, texts = [], {}
        for path in sorted(files):
            if not path.startswith(directory + "/"):
                continue
            rest = path[len(directory) + 1:].split("/")
            if len(rest) > 1 and rest[0] not in folders:
                folders.append(rest[0])
            if not path.endswith(".md"):
                continue
            found["markdown"].append(path)
            text = reader.text(path)
            if len(rest) == 2 and rest[1] == SKILL_FILE:
                texts[rest[0]] = text
            where = {"doc": path, "dir": os.path.dirname(path)}
            found["citations"] += [dict(where, value=s["value"], line=s["line"]) for s in inline_code(text)]
            found["links"] += [dict(where, value=s["value"], line=s["line"]) for s in markdown_links(text)]
        found["folders"][directory], found["texts"][directory] = folders, texts
    return found


def load(root, reader):
    problems = []
    documents = parse_data(reader.text(BOARD_DIR + "/documents.txt"), "documents.txt", problems)
    exceptions = parse_data(reader.text(BOARD_DIR + "/exceptions.txt"), "exceptions.txt", problems)
    limits = parse_data(reader.text(BOARD_DIR + "/limits.txt"), "limits.txt", problems)
    prose_rows = parse_data(reader.text(BOARD_DIR + "/" + PROSE_FILE), PROSE_FILE, problems)
    prose = {key: one_value(prose_rows, key, PROSE_FILE, problems) for key in PROSE_HEADINGS}
    prose["state_words"] = state_words(values_of(prose_rows, STATE_WORD_KEY))
    prose[SKILLS_KEY] = values_of(prose_rows, SKILLS_KEY)
    manifest = read_manifest(parse_data(reader.text(BOARD_DIR + "/" + MANIFEST_FILE), MANIFEST_FILE, problems), problems)
    domains = read_domains(values_entries(parse_data(reader.text(BOARD_DIR + "/" + DOMAINS_FILE), DOMAINS_FILE, problems), DOMAIN_KEY))
    # Nothing has left a young registry yet: the ledger exists from its first line.
    ledger = read_ledger(parse_data(reader.text(RETIRED_FILE), RETIRED_FILE, problems) if os.path.isfile(os.path.join(root, RETIRED_FILE)) else [])
    plans = []
    for value in values_of(documents, "axis"):
        parts = value.split(" ", 1)
        if len(parts) != 2 or len(parts[0]) != 1 or not parts[0].isupper():
            problems.append("documents.txt: 'axis' espera '<LETRA> <ruta>' y tiene '%s'" % value)
            continue
        plans.append({"axis": parts[0], "file": parts[1].strip(), "text": reader.text(parts[1].strip())})
    return {"documents": documents, "exceptions": exceptions, "limits": limits, "prose": prose, "manifest": manifest, "plans": plans, "problems": problems,
            "name": product_name(reader.text(PRODUCT_README)), "domains": domains, "ledger": ledger}


def inspect(root, day=None):
    """Every check over the tree at `root` on `day` (today when not given),
    without printing anything: the findings left after the exceptions, the
    warnings, the counts and how many checks ran."""
    day = day or today()
    reader = TreeReader(root)
    data = load(root, reader)
    documents, exceptions, limits, plans = data["documents"], data["exceptions"], data["limits"], data["plans"]
    findings = [finding(KIND_DATA, p, "", p) for p in data["problems"]]
    for e in exceptions:
        if not e["motive"]:
            findings.append(finding(KIND_DATA, e["value"], "exceptions.txt:%d" % e["line"], "la excepcion '%s %s' no lleva su motivo escrito al lado" % (e["keyword"], e["value"])))
    live, archives = values_of(documents, "live"), values_of(documents, "closed")
    # A plan is a living document by definition: declared once, under 'axis'.
    live += [p["file"] for p in plans if p["file"] not in live]
    extensions, generated = values_of(documents, "extension"), values_of(documents, "generated")
    startup, timeless = values_of(documents, "startup"), values_of(documents, "timeless")
    declared = live + archives
    adapters = [{"file": value.split()[0], "native": value.split()[1:]} for value in values_of(documents, ADAPTER_KEY)]
    for path in declared + startup + timeless + [p["file"] for p in plans] + [a["file"] for a in adapters]:
        if not os.path.isfile(os.path.join(root, path)):
            findings.append(finding(KIND_DATA, path, "documents.txt", "el documento declarado '%s' no existe" % path))
    listing = tree_listing(root, generated)
    findings += listing["findings"]
    tree = index_tree(listing["files"], listing["dirs"], generated)
    known, markdown, sources = tree["known"], tree["markdown"], tree["sources"]
    texts, citations, links = {}, [], []
    for doc in live:
        texts[doc] = reader.text(doc)
        citations += [{"value": s["value"], "line": s["line"], "doc": doc, "dir": os.path.dirname(doc)} for s in inline_code(texts[doc])]
        links += [{"value": s["value"], "line": s["line"], "doc": doc, "dir": os.path.dirname(doc)} for s in markdown_links(texts[doc])]
    # What only the template has is material for instances, not documents of
    # this tree: it asks for no home. Its markdown quotes the engine, though,
    # so its quoted citations are checked; its links are not, because a
    # layer's files resolve them in the instance they go to.
    template_only = data["manifest"]["template"]
    for doc in [m for m in markdown if under_any(m, template_only)]:
        citations += [{"value": s["value"], "line": s["line"], "doc": doc, "dir": os.path.dirname(doc)} for s in inline_code(reader.text(doc))]
    skill_dirs = values_of(documents, SKILLS_KEY)
    skills = read_skills(skill_dirs, listing["files"], reader)
    citations += skills["citations"]
    links += skills["links"]
    timeless_texts = {doc: reader.text(doc) for doc in timeless}
    code_rules = []
    for value in values_of(documents, "code"):
        parts = value.split(" ", 1)
        if len(parts) == 2:
            code_rules.append((parts[0], parts[1].strip()))
    code_citations = []
    for path in sources:
        for ext, prefix in code_rules:
            if path.endswith(ext):
                for s in inline_code(comments_only(reader.code(path), prefix)):
                    if is_slug_citation(s["value"]):
                        code_citations.append({"value": s["value"], "line": s["line"], "doc": path, "dir": os.path.dirname(path)})
    dirs = dirs_of(documents)
    records = load_dirs(root, dirs, reader)
    groups = list(records.values())
    record_ids, record_files, identity_citations = [], [], []
    for group in groups:
        for record in group["records"]:
            record_ids.append(record["id"])
            record_files.append(record["file"])
            gov = group["kind"] == "lesson" or (group["kind"] == "decision" and governs(record))
            for s in inline_code(record["body"]):
                c = {"value": s["value"], "line": s["line"] + record["body_line"] - 1, "doc": record["file"], "dir": os.path.dirname(record["file"])}
                if gov:
                    citations.append(c)
                elif is_slug_citation(s["value"]):
                    identity_citations.append(c)
            if gov:
                links += [{"value": s["value"], "line": s["line"] + record["body_line"] - 1, "doc": record["file"], "dir": os.path.dirname(record["file"])}
                          for s in markdown_links(record["body"])]
    known_phases = []
    for plan in plans:
        known_phases += [h["id"] for h in phase_headers(plan["text"], [plan["axis"]])]
    gates = read_gate_rows(root, reader)
    findings += gates["findings"]
    records_by_id = {record["id"]: {"kind": group["kind"], "fields": record["fields"]} for group in groups for record in group["records"]}
    timeless_citations = [{"value": s["value"], "line": s["line"], "doc": doc} for doc in timeless for s in inline_code(timeless_texts[doc])]
    contract = texts.get(CONTRACT, "")
    prose = data["prose"]

    def under(text, heading):
        """The lines of a section the board reads by name, or none when
        prose.txt does not name it: an empty heading would match any."""
        return section(text, heading) if heading else []

    def sections_read(text, key, doc):
        return read_sections_exist(text, [prose[key]], doc) if prose[key] else []

    authority_rows = table_rows(under(contract, prose["authority"]))

    def order_of_every_plan():
        found = []
        for plan in plans:
            found += order_and_headers_agree(phase_headers(plan["text"], [plan["axis"]]), order_lines(plan["text"], [plan["axis"]]), plan["file"], [plan["axis"]])
        return found

    def closed_sections():
        found = []
        for plan in plans:
            sections = []
            for header in phase_headers(plan["text"], [plan["axis"]]):
                if header["marker"] == DONE:
                    sections.append({"id": header["id"], "line": header["line"], "bullets": bullets(section(plan["text"], header["value"][3:]))})
            found += closed_sections_are_tombstones(sections, archives, plan["file"])
        return found

    def cap(name):
        values = values_of(limits, name)
        if len(values) != 1 or not values[0].isdigit():
            return None
        return int(values[0])

    def capped(name):
        value = cap(name)
        if value is None:
            return None, [finding(KIND_DATA, name, "limits.txt", "limits.txt tiene que declarar exactamente un tope '%s' y ser un numero" % name)]
        return value, []

    def reading_caps():
        """What a session reads: the startup reading, always, and the main
        indexes and a domain's page, whenever it consults the registry."""
        value, found = capped(STARTUP_LIMIT)
        if value is not None and not startup:
            found.append(finding(KIND_DATA, STARTUP_LIMIT, "documents.txt", "documents.txt no declara ninguna lectura de arranque (`startup`)"))
        elif value is not None:
            found += startup_reading_within({doc: len(reader.text(doc).encode("utf-8")) for doc in startup}, value, "limits.txt")
        value, missing = capped(INDEX_LIMIT)
        found += missing
        if value is not None:
            consulted = {e["file"]: len(stamp(e["template"], day).encode("utf-8")) for e in derived if is_capped_index(e["file"])}
            found += indexes_within(consulted, value, INDEX_LIMIT)
        return found

    def record_caps():
        found = []
        for name, judge in ((IDENTITY_LIMIT, record_ids_within), (LINE_LIMIT, record_lines_within)):
            value, missing = capped(name)
            found += missing if value is None else judge(groups, value, name)
        return found

    ledger_rows = data["ledger"]["rows"]
    model = build_model(plans, records, parse_verdict(reader.text(VERDICT_FILE)), data["name"], ledger_rows, data["domains"])
    derived = derived_of(model, dirs) if model["phases"] else []
    derived_paths = [e["file"] for e in derived] or list(FIXED_DERIVED)

    def adapters_check():
        """Each adapter on its own: what it lists, read by its kind, plus what
        its tool reads by itself, is the startup reading, within its cap."""
        found, limit = [], cap(STARTUP_LIMIT)
        for adapter in adapters:
            file = adapter["file"]
            if not os.path.isfile(os.path.join(root, file)):
                continue
            text = reader.text(file)
            read = adapter_reads(file, text)
            if read["problem"]:
                found.append(finding(KIND_DATA, file, file, read["problem"]))
                continue
            found += adapter_reaches_startup(file, read["listed"], adapter["native"], startup)
            if limit is not None:
                sizes = {path: len(reader.text(path).encode("utf-8")) for path in read["listed"] + adapter["native"] if path in startup}
                if file.endswith(".md"):
                    sizes[file] = len(text.encode("utf-8"))
                found += adapter_reading_within(file, sizes, limit)
        return found

    def skills_check():
        """The skills directories, their skills and the contract's index of
        them, read under the heading that prose.txt declares."""
        if not skill_dirs:
            return []
        if len(prose[SKILLS_KEY]) != 1:
            return [finding(KIND_DATA, SKILLS_KEY, PROSE_FILE, "documents.txt declara skills y %s tiene que declarar exactamente una '%s',"
                            " la cabecera del indice de skills del contrato, y declara %d" % (PROSE_FILE, SKILLS_KEY, len(prose[SKILLS_KEY])))]
        heading = prose[SKILLS_KEY][0]
        found = read_sections_exist(contract, [heading], CONTRACT)
        # The index is the section's bullets: its prose may show the shape of a path.
        spans = [s["value"] for b in bullets(section(contract, heading)) for s in inline_code(b["value"])]
        for directory in skill_dirs:
            if not os.path.isdir(os.path.join(root, directory)):
                found.append(finding(KIND_DATA, directory, "documents.txt", "el directorio de skills declarado '%s' no existe" % directory))
                continue
            indexed = [v for v in spans if v.startswith(directory + "/") and v.endswith("/" + SKILL_FILE)]
            found += skills_are_well_formed(directory, skills["folders"][directory], skills["texts"][directory], indexed)
        return found

    def engine_unchanged():
        found = []
        for path, _ in data["manifest"]["engine"]:
            raw = reader.raw(path)
            found.append((path, None if raw is None else engine_hash(raw)))
        return engine_files_are_unchanged(data["manifest"]["engine"], dict(found))

    def executable_hooks():
        """Only where git listed the tree: without a .git there is no index,
        and a git that failed is already a finding."""
        if listing["source"] != GIT_SOURCE:
            return []
        try:
            return hooks_are_executable(git_modes(root))
        except TreeListError as error:
            return [finding(KIND_DATA, HOOKS_DIR, HOOKS_DIR, "los modos de %s no se pudieron leer con git (%s)" % (HOOKS_DIR, error))]

    def named_code():
        """The vocabulary is the code and data of the tree: no markdown, no
        derivative, and not the files that only name names (the exceptions
        and the ledger), or each of them would excuse itself."""
        quoted = [g for g in groups if any(code_name(s["value"]) for r in g["records"] for s in inline_code(r["body"]))]
        if not quoted:
            return []
        skipped = set(derived_paths) | {BOARD_DIR + "/exceptions.txt", RETIRED_FILE}
        corpus = [p for p in listing["files"] if is_named_code_source(p) and p not in skipped and not is_index_file(p)]
        return named_code_exists(quoted, code_words(reader.words_text(p) for p in corpus), listing["files"])

    def derived_current():
        if not model["phases"]:
            return [finding(KIND_DERIVED, "axis", "documents.txt", "cero cabeceras de fase: sin plan no se puede juzgar si los derivados estan al dia")]
        stored = [{"file": e["file"], "template": e["template"], "stored": reader.text(e["file"])} for e in derived]
        return derived_files_are_current(stored, day) + stray_index_files(listing["files"], derived_paths)

    rows = [
        ("citations", lambda: cited_files_exist(citations, extensions, known, generated) + linked_files_exist(links, tree["paths"], generated)),
        ("order", order_of_every_plan),
        ("title", lambda: [f for doc in live for f in document_opens_with_its_title(texts[doc], doc)]),
        ("records", lambda: records_are_well_formed(groups, known_phases, data["domains"]["ids"]) + data["domains"]["findings"]),
        ("unique ids", lambda: record_ids_are_unique(groups)),
        ("id citations", lambda: slug_citations_resolve(citations + identity_citations + code_citations, record_ids, ledger_rows,
                                                        [r["file"] for r in records.get("deliveries", {}).get("records", [])])),
        ("retired ledger", lambda: data["ledger"]["findings"] + ledger_is_sound(ledger_rows, {r["id"]: g["kind"] for g in groups for r in g["records"]})),
        ("dated bodies", lambda: record_bodies_carry_no_dates(groups)),
        ("named code", named_code),
        ("read sections", lambda: sections_read(contract, "authority", CONTRACT)
            + sections_read(texts.get(BOARD_README, ""), "checklist", BOARD_README)
            + sections_read(texts.get(REGISTRY_README, ""), "fields", REGISTRY_README)),
        ("declared authority", lambda: authority_rows_are_declared(authority_rows, declared, extensions, CONTRACT)),
        ("current derivatives", derived_current),
        ("harness guards", lambda: harnesses_carry_every_guard(
            harness_sources(gates["rows"], set(listing["files"]), reader), gates["guards"])),
        ("skills", skills_check),
        ("executable hooks", executable_hooks),
        ("engine", engine_unchanged),
        ("tombstones", closed_sections),
        ("reading caps", reading_caps),
        ("adapters", adapters_check),
        ("timeless", lambda: documents_are_timeless(timeless_texts)),
        ("record caps", record_caps),
        # A markdown file in the index directory is a derivative: current or stray, the row above judges it.
        ("markdown home", lambda: markdown_files_are_declared([m for m in markdown if not is_index_file(m) and not under_any(m, template_only)],
                                                              declared + record_files + derived_paths + [a["file"] for a in adapters] + [p["file"] for p in plans] + skills["markdown"])),
        ("documented schema", lambda: schema_is_documented(table_rows(under(texts.get(REGISTRY_README, ""), prose["fields"])), all_fields(), STATES, REGISTRY_README)
            if prose["fields"] else []),
        ("body without state", lambda: record_bodies_declare_no_state(groups, prose["state_words"])),
        ("timeless rests on settled", lambda: timeless_cites_only_settled(timeless_citations, records_by_id)),
        ("merged contract", lambda: contract_is_merged(contract, prose[PENDING_KEY], CONTRACT) if prose[PENDING_KEY] else []),
        ("nothing alive in done", lambda: done_phases_leave_nothing_alive(records.get("decisions", {}).get("records", []), model["phases"])),
    ]
    total = len(rows) + 1
    rows.append(("numbered readme", lambda: numbered_list_matches(under(texts.get(BOARD_README, ""), prose["checklist"]), total, BOARD_README)
                 if prose["checklist"] else []))
    for _, run in rows:
        findings += run()
    # Reads happen inside the rows too (the adapter, the derivatives), so what the
    # reader found is gathered after every row ran.
    findings += reader.findings
    return {
        "findings": apply_exceptions(findings, exceptions),
        "warnings": list(reader.warnings),
        "rows": len(rows),
        "stats": {"live": len(live), "known": len(known), "citations": len(citations), "links": len(links), "plans": len(plans),
                  "records": count_records(records), "by_kind": ", ".join("%d %s" % (len(records[k]["records"]), k) for k in DIR_KEYS),
                  "exceptions": len(exceptions), "files": len(listing["files"]), "source": listing["source"]},
    }


def check(root):
    print("=== VALIDADOR DEL TABLERO ===")
    result = inspect(root)
    stats = result["stats"]
    print("documentos vivos: %d | rutas del arbol: %d | fragmentos entre comillas: %d | enlaces: %d | planes: %d" % (stats["live"], stats["known"], stats["citations"], stats["links"], stats["plans"]))
    print("registros: %d (%s) | excepciones: %d | arbol: %d ficheros, por %s" % (stats["records"], stats["by_kind"], stats["exceptions"], stats["files"], stats["source"]))
    for warning in result["warnings"]:
        print("WARNING: " + warning)
    for f in result["findings"]:
        print("[%-8s] %-28s %s" % (f["kind"], f["where"], f["message"]))
    print("RESULT: %d comprobaciones, %d hallazgos" % (result["rows"], len(result["findings"])))
    return 1 if result["findings"] else 0


def build(root):
    """Rewrites the derivatives that do not say what the sources say. One that
    a hand edited (see derived_state), or that some tool wrote with a BOM or
    another encoding, is restored, with its own date when it is trustworthy,
    and the gate goes red once, so the edit is seen instead of vanishing."""
    print("=== TABLERO ===")
    reader = TreeReader(root)
    data = load(root, reader)
    for problem in data["problems"]:
        print("  WARNING: " + problem)
    if not data["plans"]:
        print("RESULT: documents.txt no declara ningun plan")
        return 1
    dirs = dirs_of(data["documents"])
    records = load_dirs(root, dirs, reader)
    unread = [problem for group in records.values() if not group["read"] for problem in group["problems"]]
    if unread:
        # Indexes rendered without a whole group of records would empty or delete
        # what that group still holds: nothing is written until it can be read.
        print("RESULT: BOARD_RED, %s: los derivados no se reescriben ni se borran sin todos sus registros" % "; ".join(unread))
        return 1
    for group in records.values():
        for problem in group["problems"]:
            print("  WARNING: " + problem)
    model = build_model(data["plans"], records, parse_verdict(reader.text(VERDICT_FILE)), data["name"], data["ledger"]["rows"], data["domains"])
    if not model["phases"]:
        print("RESULT: cero cabeceras de fase; el tablero no pinta un plan vacio")
        return 1
    day, written, restored, entries = today(), [], [], derived_of(model, dirs)
    for entry in entries:
        stored = reader.text(entry["file"])
        judged = derived_state(stored, entry["template"], day)
        clean = reader.encoding_is_clean(entry["file"])
        if judged["state"] == DERIVED_CURRENT and clean:
            continue
        try:
            write_atomically(os.path.join(root, entry["file"]), stamp(entry["template"], judged["date"]))
        except OSError as error:
            print("RESULT: no se pudo escribir %s: %s" % (entry["file"], error))
            return 1
        written.append(entry["file"])
        # Only an edited derivative has a 'why'; one in a dirty encoding was saved
        # by some tool, which is an edit all the same.
        touched = judged["why"] or ("" if clean else "no estaba en UTF-8 sin BOM")
        if touched:
            restored.append("%s (%s)" % (entry["file"], touched))
    removed, kept = [], []
    for path in stray_index_paths(root, [entry["file"] for entry in entries]):
        # Only what carries the board's fingerprint was written by the board.
        if STAMP_MARK not in reader.text(path):
            kept.append(path)
            continue
        try:
            os.remove(os.path.join(root, path))
        except OSError as error:
            print("RESULT: no se pudo borrar %s: %s" % (path, error))
            return 1
        removed.append(path)
    for f in reader.findings:
        print("  WARNING: " + f["message"])
    print("fases: %d | frentes: %d | deudas: %d | registros: %d | puertas en el veredicto: %d" % (len(model["phases"]), len(model["fronts"]), len(model["debts"]), count_records(records), len(model["gates"]["rows"])))
    said = []
    if restored:
        said.append("restaurado %s: lo editaron a mano; un derivado se regenera, no se edita" % ", ".join(restored))
    if kept:
        said.append("%s no lleva la huella del tablero y no se borra: el directorio de indices es del tablero, sacalo de ahi" % ", ".join(kept))
    if said:
        print("RESULT: BOARD_RED, %s; esta corrida sale roja para que se vea" % "; ".join(said))
        return 1
    done = ["reescrito " + ", ".join(written)] if written else []
    done += ["borrado " + ", ".join(removed)] if removed else []
    print("RESULT: BOARD_OK, %s" % ("; ".join(done) or "sin cambios"))
    return 0


def index_paths(root):
    """The markdown files of the index directory, as paths from the root."""
    folder = os.path.join(root, *INDEX_DIR.split("/"))
    if not os.path.isdir(folder):
        return []
    return sorted(INDEX_DIR + "/" + name for name in os.listdir(folder) if name.endswith(".md") and os.path.isfile(os.path.join(folder, name)))


def stray_index_paths(root, derived_paths):
    """The markdown files of the index directory that no source generates."""
    wanted = set(derived_paths)
    return [path for path in index_paths(root) if path not in wanted]


def utf8_console():
    """Findings quote the documents, and a Windows console may not be UTF-8:
    a quoted '✔' must never turn a red check into a crash."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def seal(root):
    """Rewrites the sha256 of every engine row of MANIFEST.txt with the content
    the engine has now. Only in the template: in a copy, a local change to the
    engine is declared as an exception, never blessed."""
    print("=== SELLO DEL MOTOR ===")
    reader = TreeReader(root)
    manifest = load(root, reader)["manifest"]
    if not is_template(manifest):
        print("RESULT: esto no es la plantilla (su %s no declara ninguna fila '%s'): un cambio local del motor se declara en exceptions.txt"
              " (`%s <ruta>`), no se sella" % (MANIFEST_FILE, TEMPLATE_KEY, KIND_ENGINE))
        return 1
    rel = BOARD_DIR + "/" + MANIFEST_FILE
    lines, changed = reader.text(rel).split("\n"), []
    for at, line in enumerate(lines):
        parts = line.split()
        if len(parts) != 3 or parts[0] != ENGINE_KEY:
            continue
        raw = reader.raw(parts[1])
        if raw is None:
            print("RESULT: %s declara '%s' y no existe: nada se sella" % (MANIFEST_FILE, parts[1]))
            return 1
        if engine_hash(raw) != parts[2]:
            lines[at] = "%s %s %s" % (ENGINE_KEY, parts[1], engine_hash(raw))
            changed.append(parts[1])
    if changed:
        write_atomically(os.path.join(root, *rel.split("/")), "\n".join(lines))
    print("RESULT: sellado %s" % (", ".join(changed) or "nada: el motor ya estaba sellado"))
    return 0


COMMANDS = {"check": check, "build": build, "seal": seal}


def main_on(argv, root):
    if len(argv) != 1 or argv[0] not in COMMANDS:
        print("uso: board.py check | build | seal")
        return 2
    utf8_console()
    return COMMANDS[argv[0]](root)


def main(argv):
    return main_on(argv, ROOT)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
