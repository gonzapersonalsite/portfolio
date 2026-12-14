"""Pure validation checks for the project board (documents, records, indexes, engine manifest and hooks).

Zero filesystem or subprocess I/O: imports shared constants/parsers from board_records and gate grammar constants from verify.py.
"""
import datetime
import hashlib
import json
import os
import posixpath
import sys
import time

# A part of board.py, which loads board_records.py and verify.py by their path
# before this module: they are taken from there and never searched on the import path.
_R = sys.modules["board_records"]
for _name in dir(_R):
    if not _name.startswith("_"):
        globals()[_name] = getattr(_R, _name)
V = sys.modules[RUNNER_MODULE]

# ----------------------------------------------------------------- checks

# A malformed record is fixed in its header, a stale derivative is rebuilt and
# a broken data file is corrected: none is excused, whatever the legend says.
UNEXCUSABLE = (KIND_RECORD, KIND_DERIVED, KIND_DATA)


def apply_exceptions(findings, exceptions):
    refused = [e for e in exceptions if e["keyword"] in UNEXCUSABLE]
    exceptions = [e for e in exceptions if e["keyword"] not in UNEXCUSABLE]
    used = {(e["keyword"], e["value"]): False for e in exceptions}
    reported = []
    for f in findings:
        key = (f["kind"], f["key"])
        if key in used:
            used[key] = True
            continue
        reported.append(f)
    for e in exceptions:
        if not used[(e["keyword"], e["value"])]:
            reported.append(finding(KIND_DATA, e["value"], "exceptions.txt:%d" % e["line"],
                                    "excepcion huerfana: '%s %s' ya no excusa nada" % (e["keyword"], e["value"])))
    for e in refused:
        reported.append(finding(KIND_DATA, e["value"], "exceptions.txt:%d" % e["line"],
                                "'%s %s': un hallazgo de la clase '%s' no se excusa, se corrige en su fuente" % (e["keyword"], e["value"], e["keyword"])))
    return reported


def is_path_citation(value, extensions):
    if not value or any(c in NOT_IN_A_PATH for c in value):
        return False
    if value.endswith("/"):
        return True
    dot = value.rfind(".")
    if dot < 0 or (dot == 0 and "/" not in value):
        return False
    return value[dot:] in extensions


def inside_generated(path, generated):
    return any(path.startswith(tree + "/") for tree in generated)


def resolves(value, from_dir, known, generated=()):
    target = value.rstrip("/")
    if not target:
        return False
    if target in known or inside_generated(target, generated):
        return True
    if not from_dir:
        return False
    relative = os.path.normpath(from_dir + "/" + target).replace("\\", "/")
    return relative in known or inside_generated(relative, generated)


def cited_files_exist(citations, extensions, known, generated=()):
    broken, order = {}, []
    for c in citations:
        value = c["value"]
        if not is_path_citation(value, extensions) or resolves(value, c["dir"], known, generated):
            continue
        if value not in broken:
            broken[value] = []
            order.append(value)
        broken[value].append("%s:%d" % (c["doc"], c["line"]))
    return [finding(KIND_CITE, v, broken[v][0], "`%s` no existe en el arbol (citado %d vez/veces: %s)" % (v, len(broken[v]), ", ".join(broken[v]))) for v in order]


def link_resolves(path, from_dir, paths, generated=()):
    """A link resolves the way a renderer resolves it: from the directory of the
    document that writes it ('/' = the root of the repository), to a path that
    exists whole. Unlike a quoted fragment, a link is never matched by suffix."""
    if path.startswith("/"):
        target = posixpath.normpath(path.lstrip("/") or ".")
    else:
        target = posixpath.normpath(posixpath.join(from_dir or ".", path))
    if target == ".":
        return True
    if target == ".." or target.startswith("../"):
        return False
    return target in paths or inside_generated(target, generated)


def linked_files_exist(links, paths, generated=()):
    broken, order = {}, []
    for link in links:
        path = link_path(link["value"])
        if not path or link_resolves(path, link["dir"], paths, generated):
            continue
        value = link["value"]
        if value not in broken:
            broken[value] = []
            order.append(value)
        broken[value].append("%s:%d" % (link["doc"], link["line"]))
    return [finding(KIND_CITE, v, broken[v][0], "el enlace '%s' no lleva a nada del arbol desde donde se escribe (citado %d vez/veces: %s)" % (v, len(broken[v]), ", ".join(broken[v]))) for v in order]


def order_and_headers_agree(headers, lines, doc, prefixes):
    findings, by_id = [], {}
    for header in headers:
        if header["id"] in by_id:
            findings.append(finding(KIND_ORDER, header["id"], "%s:%d" % (doc, header["line"]), "hay dos secciones '## %s'" % header["id"]))
            continue
        by_id[header["id"]] = header
        if not header["marker"]:
            findings.append(finding(KIND_MARKER, header["id"], "%s:%d" % (doc, header["line"]), "la cabecera de %s no termina en %s" % (header["id"], ", ".join("(%s)" % m for m in PHASE_MARKERS))))
    # The model paints one phase in progress per plan, and the line has one
    # cursor.
    in_progress = [h for h in by_id.values() if h["marker"] == IN_PROGRESS]
    for header in in_progress[1:]:
        findings.append(finding(KIND_ORDER, header["id"], "%s:%d" % (doc, header["line"]),
                                "%s tambien esta (%s) y un plan tiene una sola fase en curso: ya lo esta %s" % (header["id"], IN_PROGRESS, in_progress[0]["id"])))
    if len(lines) != 1:
        findings.append(finding(KIND_ORDER, "line", doc, "se esperaba UNA linea de orden y hay %d" % len(lines)))
        return findings
    where, named, order = "%s:%d" % (doc, lines[0]["line"]), set(), read_order(lines[0]["value"], prefixes)
    for item in order["strays"]:
        findings.append(finding(KIND_ORDER, item, where, "la linea de orden solo nombra fases de su plan, cada una con '%s' o su estado entre parentesis como mucho, y '%s' no es eso: una candidata a fase o una duda se escriben en la prosa del plan o en su registro" % (DONE_MARK, item)))
    for phase in order["steps"]:
        named.add(phase["id"])
        if phase["id"] not in by_id:
            findings.append(finding(KIND_ORDER, phase["id"], where, "la linea de orden nombra %s y no hay seccion '## %s'" % (phase["id"], phase["id"])))
            continue
        header = by_id[phase["id"]]
        if header["marker"] and header["marker"] != phase["marker"]:
            findings.append(finding(KIND_ORDER, phase["id"], where, "la linea de orden da %s por %s y su cabecera dice (%s)" % (phase["id"], phase["marker"], header["marker"])))
    for header in headers:
        if header["id"] not in named:
            findings.append(finding(KIND_ORDER, header["id"], "%s:%d" % (doc, header["line"]), "'## %s' tiene seccion y no aparece en la linea de orden" % header["id"]))
    return findings


def document_opens_with_its_title(text, doc):
    first = text.split("\n")[0]
    if first.startswith("# "):
        return []
    shown = first.strip()
    if len(shown) > TITLE_SHOWN:
        shown = shown[:TITLE_SHOWN] + "…"
    if not shown:
        shown = "(linea vacia)"
    return [finding(KIND_SHAPE, doc, "%s:1" % doc, "'%s' no empieza por su titulo '# ...' sino por '%s'" % (doc, shown))]


def records_are_well_formed(groups, known_phases, domains):
    findings = []
    for group in groups:
        for record in group["records"]:
            for message in validate_record(record, group["kind"], known_phases, domains):
                findings.append(finding(KIND_RECORD, "#" + record["id"], record["file"], "%s: %s" % (record["file"], message)))
        for problem in group["problems"]:
            findings.append(finding(KIND_RECORD, problem, group["dir"], problem))
    return findings


def read_domains(entries):
    """The closed list of domains: its ids in order, their titles, and what is
    wrong with a row."""
    ids, titles, findings = [], {}, []
    for entry in entries:
        parts = entry["value"].split(" ", 1)
        where = "tools/board/%s:%d" % (DOMAINS_FILE, entry["line"])
        if len(parts) != 2 or not is_slug(parts[0]) or not parts[1].strip():
            findings.append(finding(KIND_DATA, entry["value"], where, "un dominio se escribe '%s <identidad> <titulo>' y aqui pone '%s'" % (DOMAIN_KEY, entry["value"])))
            continue
        if parts[0] in titles:
            findings.append(finding(KIND_DATA, parts[0], where, "el dominio '%s' se declara dos veces" % parts[0]))
            continue
        ids.append(parts[0])
        titles[parts[0]] = parts[1].strip()
    return {"ids": ids, "titles": titles, "findings": findings}


def read_ledger(entries):
    """The rows of retired.txt as records of what left, with what is wrong
    with their shape: the reason is the keyword, then the identity, the day
    and what the reason names."""
    rows, findings = [], []
    for entry in entries:
        parts = entry["value"].split()
        where = "%s:%d" % (RETIRED_FILE, entry["line"])
        named = RETIREMENTS.get(entry["keyword"])
        wanted = {SUCCESSOR: (3, 3), CLOSER: (2, 3), None: (2, 2)}[named]
        if not wanted[0] <= len(parts) <= wanted[1] or not is_slug(parts[0]) or not is_date(parts[1]):
            shape = {SUCCESSOR: "<identidad> <fecha> <sustituta>", CLOSER: "<identidad> <fecha> [<entrega>]", None: "<identidad> <fecha>"}[named]
            findings.append(finding(KIND_RECORD, entry["value"], where, "una linea '%s' se escribe '%s %s' y aqui pone '%s'" % (entry["keyword"], entry["keyword"], shape, entry["value"])))
            continue
        rows.append({"reason": entry["keyword"], "id": parts[0], "date": parts[1], "named": parts[2] if len(parts) == 3 else "", "where": where})
    return {"rows": rows, "findings": findings}


def ledger_is_sound(rows, kinds):
    """What left is out of the tree, once, and what its line names is there:
    a successor is a decision, a lesson or another line of the ledger, and a
    closer a delivery. `kinds` maps every record in the tree to its kind."""
    findings, seen = [], set()
    retired = {row["id"] for row in rows}
    for row in rows:
        if row["id"] in seen:
            findings.append(finding(KIND_RECORD, "#" + row["id"], row["where"], "'%s' sale dos veces en %s" % (row["id"], RETIRED_FILE)))
            continue
        seen.add(row["id"])
        if row["id"] in kinds:
            findings.append(finding(KIND_RECORD, "#" + row["id"], row["where"], "'%s' esta en %s y su fichero sigue en el arbol: lo que sale, sale del arbol en el mismo cambio" % (row["id"], RETIRED_FILE)))
        named = RETIREMENTS[row["reason"]]
        if not row["named"]:
            continue
        if named == SUCCESSOR and row["named"] not in retired and kinds.get(row["named"]) not in ("decision", "lesson"):
            findings.append(finding(KIND_RECORD, "#" + row["id"], row["where"], "'%s' dice que la sustituye '%s', que no es ninguna decision ni leccion del arbol ni otra linea de %s" % (row["id"], row["named"], RETIRED_FILE)))
        elif named == CLOSER and kinds.get(row["named"]) != "delivery":
            findings.append(finding(KIND_RECORD, "#" + row["id"], row["where"], "'%s' dice que la cerro '%s', que no es ninguna entrega del arbol" % (row["id"], row["named"])))
    return findings


def record_bodies_carry_no_dates(groups):
    """What governs says what holds today: a date in its body is the story of
    how it changed, which belongs to the delivery that changed it."""
    findings = []
    for group in groups:
        if group["kind"] not in ("decision", "lesson"):
            continue
        for record in group["records"]:
            for offset, line in enumerate(record["body"].split("\n")):
                for match in BODY_DATE.finditer(line):
                    if is_date(match.group(1)):
                        findings.append(finding(KIND_RECORD, "#" + record["id"], "%s:%d" % (record["file"], record["body_line"] + offset),
                                                "%s lleva la fecha %s en su cuerpo: un registro se reescribe para decir lo que vale hoy, y como cambio"
                                                " lo cuenta la entrega que lo cambio" % (record["file"], match.group(1))))
    return findings


def code_name(value):
    """The name of code a quoted span states, or '' when it states none: a
    dotted name, one with an underscore, a call, or a word that mixes cases.
    A lower-case word, an upper-case one without underscore, a capitalized
    word, an identity citation and a path are prose or another check's."""
    value = value.strip()
    call = CODE_CALL.fullmatch(value)
    name = call.group(1) if call else value
    if not CODE_NAME.fullmatch(name):
        return ""
    mixed = any(c.islower() for c in name) and any(c.isupper() for c in name[1:])
    return name if call or "." in name or "_" in name or mixed else ""


def code_words(texts):
    """Every word of the code and data of the tree, the vocabulary a quoted name is looked for in."""
    words = set()
    for text in texts:
        words.update(CODE_WORD.findall(text))
    return words


def named_code_exists(groups, words, paths):
    """A decision or a lesson names only code that exists: each part of a
    quoted name is a whole word of the tree's code and data. A name that is a
    file of the tree is a citation, which another check judges."""
    names = set(paths) | {os.path.basename(p) for p in paths}
    findings = []
    for group in groups:
        if group["kind"] not in ("decision", "lesson"):
            continue
        for record in group["records"]:
            for span in inline_code(record["body"]):
                name = code_name(span["value"])
                if not name or name in names:
                    continue
                missing = [part for part in name.split(".") if part not in words]
                if missing:
                    findings.append(finding(KIND_NAME, name, "%s:%d" % (record["file"], span["line"] + record["body_line"] - 1),
                                            "%s nombra `%s` y el codigo del arbol no tiene %s: o se corrige con el codigo delante, o es un nombre ajeno"
                                            " y se excusa con su motivo" % (record["file"], name, ", ".join("'%s'" % p for p in missing))))
    return findings


def done_phases_leave_nothing_alive(decisions, phases):
    """A phase is DONE with nothing of its own alive: a decision or a debt that
    still asks for work and names only phases already done is fixed in its
    record, by giving it the open phase that will take it, by discarding it,
    or by taking it out through the ledger."""
    findings = []
    for record in decisions:
        named = [t for t in phases_of(record) if t in phases]
        if not is_alive(record) or not named or any(phases[t]["marker"] != DONE for t in named):
            continue
        findings.append(finding(KIND_RECORD, "#" + record["id"], record["file"],
                                "%s: sigue %s y solo nombra fases hechas (%s): dale la fase abierta que la recoge, descartala o sacala por el libro de retiradas"
                                % (record["file"], record["fields"].get("state", ""), " ".join(named))))
    return findings


def record_ids_are_unique(groups):
    seen, findings = {}, []
    for group in groups:
        for record in group["records"]:
            rid = record["id"]
            if rid in seen:
                findings.append(finding(KIND_SLUG, "#" + rid, record["file"], "la identidad '#%s' ya la usa %s: una identidad nombra UNA cosa" % (rid, seen[rid])))
                continue
            seen[rid] = record["file"]
    return findings


def is_slug_citation(value):
    return value.startswith("#") and is_slug(value[1:])


def slug_citations_resolve(citations, declared, ledger=(), history=()):
    """Every `#<identity>` names a record of the tree. One that left through
    the ledger resolves there only from a delivery, which is history; from
    anything that governs, the citation moves to its successor."""
    known, broken, order = set(declared), {}, []
    left = {row["id"]: row for row in ledger}
    history = set(history)
    findings = []
    for c in citations:
        value = c["value"]
        if not is_slug_citation(value) or value[1:] in known:
            continue
        if value[1:] in left:
            if c["doc"] not in history:
                row = left[value[1:]]
                instead = " (la sustituye `#%s`)" % row["named"] if RETIREMENTS[row["reason"]] == SUCCESSOR else ""
                findings.append(finding(KIND_SLUG, value, "%s:%d" % (c["doc"], c["line"]),
                                        "'%s' salio por %s como '%s'%s: lo que gobierna no cita lo que salio, cita a su sustituta o pierde la cita"
                                        % (value, RETIRED_FILE, row["reason"], instead)))
            continue
        slug = value[1:]
        if slug not in broken:
            broken[slug] = []
            order.append(slug)
        broken[slug].append("%s:%d" % (c["doc"], c["line"]))
    return findings + [finding(KIND_SLUG, "#" + s, broken[s][0], "'#%s' no es ningun registro: ni decision, ni leccion, ni entrega (citado %d vez/veces: %s)" % (s, len(broken[s]), ", ".join(broken[s]))) for s in order]


def read_sections_exist(text, headings, doc):
    return [finding(KIND_SHAPE, h, doc, "el documento no tiene seccion '%s', y las comprobaciones que la leen se quedan sin nada que mirar" % h)
            for h in headings if not has_section(text, h)]


def contract_is_merged(text, heading, doc):
    """The section under `heading`, where instantiating an existing repository
    leaves the contract it had, is gone from the contract: while it is there,
    two contracts govern and nothing says which one wins."""
    for number, raw in enumerate(text.split("\n"), 1):
        if heading_matches(raw, heading):
            return [finding(KIND_SHAPE, heading, "%s:%d" % (doc, number), "%s conserva la seccion '%s', donde la instanciacion dejo el contrato que"
                            " tenia el repositorio: lo suyo pasa al contrato, al §3 o al §4 (cada conflicto entre los dos, una decision), y la seccion"
                            " se borra" % (doc, heading))]
    return []


def authority_rows_are_declared(rows, declared, extensions, doc):
    known, findings = set(declared), []
    for row in rows:
        cells = row["cells"]
        if len(cells) <= 1:
            continue
        for span in inline_code(cells[1]):
            value = span["value"]
            if not is_path_citation(value, extensions) or value in known:
                continue
            findings.append(finding(KIND_DATA, value, "%s:%d" % (doc, row["line"]), "'%s' manda en §4 y no esta declarado en documents.txt: nada de lo que escriba se comprueba" % value))
    return findings


def numbered_list_matches(lines, rows, doc):
    items, findings = ordered_items(lines), []
    for i, item in enumerate(items):
        if item["value"] != i + 1:
            findings.append(finding(KIND_SHAPE, str(item["value"]), "%s:%d" % (doc, item["line"]), "la lista numerada llega a %d donde tocaba %d" % (item["value"], i + 1)))
            break
    if len(items) != rows:
        findings.append(finding(KIND_SHAPE, "lista numerada", doc, "el README numera %d comprobaciones y board.py corre %d" % (len(items), rows)))
    return findings


def closed_sections_are_tombstones(sections, archives, doc):
    findings = []
    for s in sections:
        if len(s["bullets"]) != 1:
            findings.append(finding(KIND_SHAPE, s["id"], "%s:%d" % (doc, s["line"]), "'%s' esta (%s) y su cuerpo sigue en el plan: %d vinetas donde va una lapida" % (s["id"], DONE, len(s["bullets"]))))
            continue
        cited = any(archive.endswith(span["value"]) for span in inline_code(s["bullets"][0]["value"]) for archive in archives)
        if not cited:
            findings.append(finding(KIND_SHAPE, s["id"], "%s:%d" % (doc, s["bullets"][0]["line"]), "la lapida de '%s' no cita ningun archivo declarado: su cuerpo no se sabe donde fue" % s["id"]))
    return findings


def startup_reading_within(sizes, cap, source):
    total = sum(sizes.values())
    if total <= cap:
        return []
    said = ", ".join("%s %d" % (name, sizes[name]) for name in sorted(sizes))
    return [finding(KIND_SHAPE, STARTUP_LIMIT, source, "la lectura obligatoria pesa %d B y el tope son %d: %s — la pregunta es que documento sale de la lista, no cuanto subir el tope" % (total, cap, said))]


def adapter_reads(path, text):
    """What an adapter makes its tool load at startup, by its kind: the '@'
    lines of a markdown file, the 'instructions' list of a JSON one."""
    if path.endswith(".md"):
        return {"listed": [line.strip()[1:].strip() for line in text.split("\n") if line.strip().startswith(IMPORT_MARK)], "problem": ""}
    if not path.endswith(".json"):
        kind = os.path.splitext(path)[1] or "sin extension"
        return {"listed": [], "problem": "'%s': el tablero no sabe leer un adaptador %s; sabe .md, con lineas '%s', y .json, con '%s'" % (path, kind, IMPORT_MARK, ADAPTER_LIST)}
    try:
        data = json.loads(text)
    except ValueError as error:
        return {"listed": [], "problem": "'%s' no es JSON valido: %s" % (path, error)}
    listed = data.get(ADAPTER_LIST) if isinstance(data, dict) else None
    if not isinstance(listed, list) or not all(isinstance(item, str) for item in listed):
        return {"listed": [], "problem": "'%s' no tiene una lista '%s' de rutas" % (path, ADAPTER_LIST)}
    return {"listed": listed, "problem": ""}


def adapter_reaches_startup(adapter, listed, native, startup):
    """Between what the adapter lists and what its tool reads by itself, the
    tool loads the whole startup reading, once, and in the declared order."""
    findings, seen = [], []
    for path in startup:
        if path not in listed and path not in native:
            findings.append(finding(KIND_DATA, path, adapter, "'%s' es lectura de arranque (`startup`) y %s no lo carga" % (path, adapter)))
    for path in listed:
        if path not in startup:
            findings.append(finding(KIND_DATA, path, adapter, "%s carga '%s' y documents.txt no lo declara como `startup`" % (adapter, path)))
        elif path in native or path in seen:
            findings.append(finding(KIND_DATA, path, adapter, "%s carga '%s' dos veces: lo lista%s" % (adapter, path, " y su herramienta ya lo lee por si misma" if path in native else " mas de una vez")))
        else:
            seen.append(path)
    for path in native:
        if path not in startup:
            findings.append(finding(KIND_DATA, path, adapter, "documents.txt dice que la herramienta de %s lee '%s' por si misma, y no es lectura de arranque" % (adapter, path)))
    if seen != [path for path in startup if path in seen]:
        findings.append(finding(KIND_DATA, adapter, adapter, "%s carga la lectura de arranque en otro orden que documents.txt: %s" % (adapter, ", ".join(seen))))
    return findings


def adapter_reading_within(adapter, sizes, cap):
    """What a tool loads at startup through its adapter, the adapter itself
    included when its own text is instructions, against the startup cap."""
    total = sum(sizes.values())
    if total <= cap:
        return []
    said = ", ".join("%s %d" % (name, sizes[name]) for name in sorted(sizes))
    return [finding(KIND_SHAPE, adapter, adapter, "lo que una herramienta carga por %s pesa %d B y el tope de arranque son %d: %s" % (adapter, total, cap, said))]


def documents_are_timeless(texts):
    findings = []
    for doc in sorted(texts):
        dates = dates_in(texts[doc])
        if not dates:
            continue
        first = dates[0]
        findings.append(finding(KIND_SHAPE, doc, "%s:%d" % (doc, first["line"]), "'%s' es intemporal y lleva %d fecha(s), la primera '%s': la historia vive en un registro que este documento cita por identidad" % (doc, len(dates), first["value"])))
    return findings


def record_lines_within(groups, cap, source):
    findings = []
    for group in groups:
        for record in group["records"]:
            longest = longest_line(record)
            if longest["length"] <= cap:
                continue
            findings.append(finding(KIND_SHAPE, "#" + record["id"], "%s:%d" % (record["file"], longest["line"]), "%s tiene una linea de %d caracteres y el tope (%s) son %d: parte el parrafo" % (record["file"], longest["length"], source, cap)))
    return findings


def record_ids_within(groups, cap, source):
    """An id is a file name: under a clone's path, a long one passes the 260
    characters that git on Windows refuses without core.longpaths."""
    findings = []
    for group in groups:
        for record in group["records"]:
            if len(record["id"]) <= cap:
                continue
            findings.append(finding(KIND_RECORD, "#" + record["id"], record["file"], "la identidad de %s tiene %d caracteres y el tope (%s) son %d: con la ruta del clon, git en Windows sin core.longpaths no la puede versionar" % (record["file"], len(record["id"]), source, cap)))
    return findings


def markdown_files_are_declared(markdown, allowed):
    known = set(allowed)
    return [finding(KIND_DATA, path, path, "'%s' es un documento sin casa: no es `live` ni `closed` en documents.txt, ni registro, ni derivado, ni adaptador" % path)
            for path in sorted(markdown) if path not in known]


def schema_is_documented(rows, fields, states, doc):
    documented, state_cell = {}, ""
    for row in rows:
        cells = row["cells"]
        if not cells:
            continue
        for span in inline_code(cells[0]):
            documented[span["value"]] = row["line"]
            if span["value"] == "state" and len(cells) > 1:
                state_cell = cells[-1]
    findings = []
    for field in fields:
        if field not in documented:
            findings.append(finding(KIND_SHAPE, field, doc, "el esquema conoce el campo '%s' y la tabla de campos de %s no lo documenta" % (field, doc)))
    for field in documented:
        if field not in fields:
            findings.append(finding(KIND_SHAPE, field, "%s:%d" % (doc, documented[field]), "la tabla de campos documenta '%s' y el esquema no lo conoce" % field))
    if not state_cell:
        return findings
    named = {span["value"] for span in inline_code(state_cell)}
    for state in states:
        if state not in named:
            findings.append(finding(KIND_SHAPE, state, doc, "el esquema admite el estado '%s' y la fila 'state' de %s no lo nombra" % (state, doc)))
    for state in sorted(named):
        if state not in states:
            findings.append(finding(KIND_SHAPE, state, doc, "la fila 'state' de %s nombra '%s' y el esquema no lo admite" % (doc, state)))
    return findings


def record_bodies_declare_no_state(groups, words):
    findings = []
    for group in groups:
        if group["kind"] != "decision":
            continue
        for record in group["records"]:
            word = state_word_in_opening(record["body"], words)
            if word:
                findings.append(finding(KIND_RECORD, "#" + record["id"], "%s:%d" % (record["file"], record["body_line"]), "%s abre su cuerpo declarando '%s': el estado lo manda la cabecera y el cuerpo no lo repite" % (record["file"], word)))
    return findings


def named_files(command, files):
    """The files of the tree a gate's command names, once each and in order:
    its words, unquoted, with '{local:...}' unwrapped and Windows separators
    folded. The other tokens ('{python}') name no file."""
    named = []
    for word in COMMAND_WORD.findall(command):
        word = word.strip("\"'")
        local = V.LOCAL_TOKEN.fullmatch(word)
        if local:
            word = local.group(1)
        elif word.startswith("{"):
            continue
        word = word.replace("\\", "/")
        while word.startswith("./"):
            word = word[2:]
        if word in files and word not in named:
            named.append(word)
    return named


def harness_sources(gates, files, reader):
    """Resolve ordinary commands and the guard used by a typed stack action."""
    stack_guards = {}
    if "tools/stack.txt" in files:
        for line in reader.unjudged("tools/stack.txt").splitlines():
            if line.startswith("harness "):
                action, separator, path = line[len("harness "):].partition("|")
                if separator and path.strip() in files:
                    stack_guards.setdefault(action.strip(), []).append(path.strip())
    rows = []
    for gate in gates:
        paths = named_files(gate["raw"], files)
        dispatch = V.stack_dispatch(gate["raw"])
        if dispatch["executor"] == "stack":
            paths.extend(stack_guards.get(dispatch["action"], []))
        rows.append({"label": gate["label"], "harness": gate["harness"], "line": gate["line"],
                     "named": {path: reader.unjudged(path) for path in paths}})
    return rows


def harnesses_carry_every_guard(rows, guards):
    """The static half: the files a [harness] row runs carry the name of every
    guard, and a row whose files carry them all is marked [harness]. The
    dynamic half lives in verify.py, which demands the names in the runner's
    output, so a docstring alone never satisfies the convention."""
    findings = []
    for row in rows:
        where = "%s:%d" % (GATES_FILE, row.get("line", 0))
        named = row["named"]
        carried = [guard for guard in guards if any(guard in text for text in named.values())]
        if row["harness"] and not named:
            findings.append(finding(KIND_DATA, row["label"], where, "la puerta '%s' es un runner de tests ([%s]) y su comando no nombra ningun fichero del arbol:"
                                    " no se ven sus guardas; corre el runner, o su adaptador, por su ruta" % (row["label"], V.HARNESS_TAG)))
        elif row["harness"]:
            for guard in guards:
                if guard not in carried:
                    findings.append(finding(KIND_DATA, row["label"], where, "la puerta '%s' es un runner de tests y ninguno de los ficheros que corre (%s) lleva la '%s':"
                                            " una leccion que solo alcanza a un arnes no es una regla" % (row["label"], ", ".join(named), guard)))
        elif guards and len(carried) == len(guards):
            findings.append(finding(KIND_DATA, row["label"], where, "la puerta '%s' corre %s, que lleva las guardas, y su fila no lleva la marca [%s]:"
                                    " verify.py no exigiria verlas impresas" % (row["label"], ", ".join(named), V.HARNESS_TAG)))
    return findings


def quoted_end(value):
    """Where the quoted YAML scalar that opens `value` closes, or -1: '' is a
    single quote inside single quotes, and a backslash escapes the next
    character inside double quotes."""
    quote, at = value[0], 1
    while at < len(value):
        if quote == '"' and value[at] == "\\":
            at += 2
            continue
        if value[at] == quote:
            if quote == "'" and value[at + 1:at + 2] == "'":
                at += 2
                continue
            return at
        at += 1
    return -1


def yaml_scalar(value):
    """The text of a one-line YAML scalar, and what keeps it from being one ('' when
    nothing does): a quoted one is unquoted; a plain one loses its trailing
    comment, and may neither carry ': ' nor open another kind of node."""
    if value[:1] in ("'", '"'):
        end = quoted_end(value)
        rest = value[end + 1:].strip() if end >= 0 else ""
        if end < 0 or (rest and not rest.startswith("#")):
            return value, "abre comillas y no las cierra al final del valor"
        return (value[1:end].replace("''", "'") if value[0] == "'" else value[1:end]), ""
    cut = value.find(" #")
    text = value[:cut].rstrip() if cut >= 0 else value
    if ": " in text or text.endswith(":"):
        return text, "lleva ': ' sin comillas, y YAML lo lee como otra clave: ponlo entre comillas"
    if text[:1] in YAML_INDICATORS or text.startswith("- ") or text == "-":
        return text, "empieza por '%s', que en YAML abre otra cosa que un texto: ponlo entre comillas" % text[:1]
    return text, ""


def skill_frontmatter(text):
    """The top-level 'key: value' pairs of a skill's YAML header, with quotes
    and folded or literal blocks read as their text; nested maps are skipped.
    'problem' says what keeps the header from being YAML that a tool loads:
    the first thing found, its fields read all the same."""
    lines = text.split("\n")
    if not lines or lines[0].strip() != FENCE:
        return {"fields": {}, "problem": "no abre con su cabecera YAML '%s'" % FENCE}
    fields, key, block, problem = {}, "", False, ""
    for number in range(1, len(lines)):
        line = lines[number]
        if line.strip() == FENCE:
            return {"fields": fields, "problem": problem}
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0] in " \t":
            if block:
                fields[key] = (fields[key] + " " + line.strip()).strip()
            continue
        colon = line.find(":")
        if colon <= 0:
            return {"fields": fields, "problem": "la linea %d de la cabecera no es 'clave: valor'" % (number + 1)}
        key, value = line[:colon].strip(), line[colon + 1:].strip()
        block = value in SKILL_BLOCKS
        if block:
            value = ""
        elif value:
            value, wrong = yaml_scalar(value)
            problem = problem or ("el valor de '%s' %s" % (key, wrong) if wrong else "")
        fields[key] = value
    return {"fields": fields, "problem": "la cabecera YAML no se cierra con '%s'" % FENCE}


def skills_are_well_formed(directory, folders, texts, indexed):
    """Every folder of a skills directory is a skill: an id, a SKILL.md whose
    header names it and says when to use it, and a line in the contract's
    index; and every line of the index is a skill that exists."""
    findings, wanted = [], set()
    for folder in folders:
        path = "%s/%s/%s" % (directory, folder, SKILL_FILE)
        wanted.add(path)
        if not is_slug(folder):
            findings.append(finding(KIND_SHAPE, folder, path, "la carpeta de la skill '%s' no es una identidad (minusculas, digitos y guiones, en ingles como todo nombre)" % folder))
        if folder not in texts:
            findings.append(finding(KIND_SHAPE, folder, "%s/%s" % (directory, folder), "la carpeta '%s/%s' no tiene %s: no es una skill que una herramienta pueda cargar" % (directory, folder, SKILL_FILE)))
            continue
        header = skill_frontmatter(texts[folder])
        fields = header["fields"]
        if header["problem"]:
            findings.append(finding(KIND_SHAPE, folder, path, "%s %s" % (path, header["problem"])))
        elif fields.get("name", "") != folder:
            findings.append(finding(KIND_SHAPE, folder, path, "%s dice 'name: %s' y su carpeta es '%s': una herramienta la carga por su nombre" % (path, fields.get("name", ""), folder)))
        elif not fields.get("description", ""):
            findings.append(finding(KIND_SHAPE, folder, path, "%s no dice su 'description': sin ella, nadie sabe cuando usarla" % path))
        if path not in indexed:
            findings.append(finding(KIND_SHAPE, folder, path, "la skill '%s' no esta en el indice de skills del contrato: no todas las herramientas leen %s" % (folder, directory)))
    for path in indexed:
        if path not in wanted:
            findings.append(finding(KIND_SHAPE, path, CONTRACT, "el indice de skills del contrato cita '%s' y esa skill no existe" % path))
    return findings


def engine_hash(raw):
    """The sha256 of an engine file's content, its line ends folded to LF: the
    repository fixes line ends (.gitattributes), a checkout does not change
    the engine."""
    return hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()


def engine_files_are_unchanged(declared, actual):
    """`declared`: (path, sha256) rows of MANIFEST.txt; `actual`: the sha256
    of each path today, None when it is gone."""
    findings = []
    for path, sealed in declared:
        now = actual.get(path)
        if now is None:
            findings.append(finding(KIND_ENGINE, path, path, "'%s' es del motor de la plantilla y no existe: restauralo de su version, o declara por que falta;"
                                    " %s" % (path, UPGRADE_POINTER)))
        elif sealed == UNSEALED:
            findings.append(finding(KIND_ENGINE, path, MANIFEST_FILE, "'%s' es del motor y su huella esta sin sellar: en la plantilla, `python tools/board/board.py seal`" % path))
        elif now != sealed:
            findings.append(finding(KIND_ENGINE, path, path, "'%s' es del motor y cambio respecto a la plantilla: un parche local se declara en exceptions.txt"
                                    " (`%s %s`) con su motivo, para que una actualizacion sepa que fusionar a mano; %s" % (path, KIND_ENGINE, path, UPGRADE_POINTER)))
    return findings


def read_manifest(rows, problems):
    """The version, the engine rows and the template-only paths of MANIFEST.txt."""
    versions = values_of(rows, VERSION_KEY)
    if len(versions) != 1:
        problems.append("%s tiene que declarar exactamente una '%s' y declara %d" % (MANIFEST_FILE, VERSION_KEY, len(versions)))
    elif not VERSION_SHAPE.match(versions[0]):
        problems.append("%s: la version '%s' no es X.Y.Z" % (MANIFEST_FILE, versions[0]))
    engine = []
    for value in values_of(rows, ENGINE_KEY):
        parts = value.split()
        if len(parts) != 2:
            problems.append("%s: '%s %s' no es '%s <ruta> <sha256>'" % (MANIFEST_FILE, ENGINE_KEY, value, ENGINE_KEY))
            continue
        engine.append((parts[0], parts[1]))
    return {"version": versions[0] if versions else "", "engine": engine, "template": values_of(rows, TEMPLATE_KEY)}


def is_template(manifest):
    """The template is the tree whose MANIFEST.txt declares `template` rows: a
    copy's never does (instantiate.py writes it without them), so a folder of
    the same name in a copy never makes it the template."""
    return bool(manifest["template"])


def under_any(path, roots):
    """Whether a path is one of `roots` or lies under one of them."""
    return path in roots or inside_generated(path, roots)


def hooks_are_executable(entries):
    """(mode, path) of what the index holds under the hooks directory: a hook
    (a file with no extension) is executable there, or a clone on Linux or
    macOS never runs it."""
    findings = []
    for mode, path in entries:
        if "." in path.rsplit("/", 1)[-1] or mode == EXECUTABLE_MODE:
            continue
        findings.append(finding(KIND_DATA, path, path, "el hook '%s' esta en el indice como %s: git en Linux y macOS ignora un hook que no es ejecutable;"
                                " `git update-index --chmod=+x %s`" % (path, mode, path)))
    return findings


def timeless_cites_only_settled(citations, records):
    """A timeless document states rules; a rule resting on a provisional, open,
    postponed or discarded decision has no base. A lesson and a delivery
    always qualify. Citations that resolve to nothing, or to what left through
    the ledger, are the identity check's business, not this one's."""
    findings = []
    for c in citations:
        if not is_slug_citation(c["value"]):
            continue
        record = records.get(c["value"][1:])
        if record is None or record["kind"] != "decision":
            continue
        state = record["fields"].get("state", "")
        if state in SETTLED_STATES:
            continue
        why = "'%s'" % state if state else "sin estado"
        findings.append(finding(KIND_SHAPE, c["value"], "%s:%d" % (c["doc"], c["line"]), "'%s' se apoya en '%s', una decision %s: un documento intemporal solo cita decisiones confirmadas, lecciones y entregas" % (c["doc"], c["value"], why)))
    return findings


def fingerprint(template):
    return hashlib.sha256(template.encode("utf-8")).hexdigest()[:16]


def stamp(template, date):
    return template.replace(PRINT_TOKEN, fingerprint(template)).replace(DATE_TOKEN, date)


def stored_stamp(text):
    at = text.find(STAMP_MARK)
    if at < 0:
        return ""
    value, i = "", at + len(STAMP_MARK)
    while i < len(text) and text[i] in "0123456789abcdef":
        value += text[i]
        i += 1
    return value


def stored_date(stored_text, template):
    """The date the stored derivative was sealed with, read where the template
    puts it: right after the text that precedes the date token on its line."""
    sealed = template.replace(PRINT_TOKEN, fingerprint(template))
    at = sealed.find(DATE_TOKEN)
    if at < 0:
        return ""
    anchor = sealed[sealed.rfind("\n", 0, at) + 1:at]
    found = stored_text.find(anchor) if anchor else (0 if stored_text.startswith(sealed[:at]) else -1)
    if found < 0:
        return ""
    candidate = stored_text[found + len(anchor):found + len(anchor) + 10]
    return candidate if is_date(candidate) else ""


def is_current(stored_text, template):
    """Current means the WHOLE text is what the template seals, with the stored
    date: the fingerprint alone would let a hand edit that kept it live on."""
    if DATE_TOKEN not in template:
        return stored_text == stamp(template, "")
    date = stored_date(stored_text, template)
    return bool(date) and stored_text == stamp(template, date)


def today():
    return time.strftime("%Y-%m-%d")


def latest_honest_date(day):
    """A derivative is sealed with the local date, and a collaborator east of
    here may already be on tomorrow; anything later was typed by a hand."""
    return (datetime.date.fromisoformat(day) + datetime.timedelta(days=1)).isoformat()


def derived_state(stored_text, template, day):
    """What a stored derivative is against what its sources say on `day`, and
    the date to seal it with when it is rewritten. Only a hand writes a
    derivative without its fingerprint, with its fingerprint and other text,
    or with a date after tomorrow; one with another fingerprint is just old."""
    if not stored_text.strip():
        return {"state": DERIVED_MISSING, "date": day, "why": ""}
    print_value = stored_stamp(stored_text)
    if not print_value:
        return {"state": DERIVED_EDITED, "date": day, "why": "no lleva su huella"}
    if print_value != fingerprint(template):
        return {"state": DERIVED_STALE, "date": day, "why": ""}
    date = stored_date(stored_text, template)
    if date > latest_honest_date(day):
        return {"state": DERIVED_EDITED, "date": day, "why": "lleva la fecha %s, posterior a hoy" % date}
    if not is_current(stored_text, template):
        return {"state": DERIVED_EDITED, "date": date or day, "why": "conserva su huella y dice algo que sus fuentes no dicen"}
    return {"state": DERIVED_CURRENT, "date": date, "why": ""}


DERIVED_FINDINGS = {
    DERIVED_MISSING: "el derivado '{file}' no existe o esta vacio: lo escribe el build",
    DERIVED_STALE: "el derivado '{file}' se quedo viejo: dice algo distinto de lo que dicen hoy las fuentes",
    DERIVED_EDITED: "el derivado '{file}' {why}: lo editaron a mano; se regenera, no se edita",
}


def derived_files_are_current(derived, day):
    findings = []
    for entry in derived:
        judged, file = derived_state(entry["stored"], entry["template"], day), entry["file"]
        if judged["state"] in DERIVED_FINDINGS:
            findings.append(finding(KIND_DERIVED, file, file, DERIVED_FINDINGS[judged["state"]].format(file=file, why=judged["why"])))
    return findings


def is_index_file(path):
    return path.startswith(INDEX_DIR + "/") and path.endswith(".md")


def stray_index_files(files, derived_paths):
    """A markdown file in the index directory that no source generates any
    more: the board owns that directory, so it is a derivative to remove."""
    wanted = set(derived_paths)
    return [finding(KIND_DERIVED, path, path, "'%s' ya no lo genera ninguna fuente: el build lo borra si lleva la huella del tablero" % path)
            for path in sorted(files) if is_index_file(path) and path not in wanted]


# The indexes a session consults before it opens records or touches anything
# (AGENTS.md §5.1), each a cost per session under the `index` cap, with the
# question its finding asks: a main index grows with the work in flight, and
# a domain's page with what governs that system.
CAPPED_INDEXES = {
    DECISIONS_INDEX_FILE: "lo que pide trabajo ha crecido; la pregunta es qué se cierra",
    NOTES_INDEX_FILE: "lo que pide trabajo ha crecido; la pregunta es qué se cierra",
}
DOMAIN_CAP_REASON = "lo que gobierna ese sistema no cabe en una lectura; la pregunta es si el dominio son dos, con una fila más en domains.txt"


def is_capped_index(path):
    return path in CAPPED_INDEXES or (path.startswith(INDEX_DIR + "/domain-") and path.endswith(".md"))


def indexes_within(sizes, cap, source):
    return [finding(KIND_SHAPE, INDEX_LIMIT, path, "el índice %s pesa %d B y el tope (%s) son %d: %s, no cuánto subir el tope"
                    % (path, size, source, cap, CAPPED_INDEXES.get(path, DOMAIN_CAP_REASON)))
            for path, size in sorted(sizes.items()) if size > cap]

