"""Pure data constants, record/document/data-file parsers and encoding rules for the project board.

Zero filesystem or subprocess I/O: every function operates on strings and in-memory structures.
"""
import datetime
import os
import re
from urllib.parse import unquote

RUNNER_FILE = "verify.py"
RUNNER_MODULE = "verify"

BOARD_DIR = "tools/board"
CONTRACT = "AGENTS.md"
BOARD_README = "tools/board/README.md"
REGISTRY_README = "docs/registry/README.md"
# The words of the team language the board reads in prose are data: the
# headings of the sections it reads by name (the authority table of the
# contract, the numbered checks of the board's README, the field table of the
# registry's README, the section of the contract that has to be gone) and the
# words that name a state.
PROSE_FILE = "prose.txt"
# Instantiating an existing repository leaves the contract it had whole under
# this heading, to merge (tools/board/instantiate.py writes it): while the
# contract keeps that section, two contracts govern.
PENDING_KEY = "pending"
PROSE_HEADINGS = ("authority", "checklist", "fields", PENDING_KEY)
STATE_WORD_KEY = "state-word"
# The heading of the contract's section that indexes the project's skills:
# required once a skills directory is declared, because not every tool reads it.
SKILLS_KEY = "skills"
SKILL_FILE = "SKILL.md"
SKILL_BLOCKS = ("|", ">", "|-", ">-", "|+", ">+")
# A plain YAML scalar cannot open with these: they start another kind of node.
YAML_INDICATORS = "[]{}&*!%@`"
# An adapter is how one tool reaches the startup reading: documents.txt
# declares each, with the startup documents its tool reads by itself.
ADAPTER_KEY = "adapter"
ADAPTER_LIST = "instructions"
VERDICT_FILE = "tools/board/verdict.txt"
SUMMARY_FILE = "STATUS.txt"
# The same model as the summary, as a page a person opens in a browser.
PAGE_FILE = "board.html"
DECISIONS_INDEX_FILE = "docs/registry/DECISIONS.md"
NOTES_INDEX_FILE = "docs/registry/NOTES.md"
# The derivatives every tree has, at paths that never change: whatever lists
# the board's files (the adoption, the upgrade, the tests) reads them here.
FIXED_DERIVED = (SUMMARY_FILE, PAGE_FILE, DECISIONS_INDEX_FILE, NOTES_INDEX_FILE)
# The document that says what the product is (AGENTS.md §4): its title is the
# product's name, the only one the page can derive.
PRODUCT_README = "README.md"
# The board owns this directory: one index per domain that records declare and
# one per month that notes carry, all derived. What no source generates is removed.
INDEX_DIR = "docs/registry/index"
# What stopped governing leaves the tree and leaves its line in this ledger;
# the closed list of the domains a record declares is data of each repository.
RETIRED_FILE = "docs/registry/retired.txt"
DOMAINS_FILE = "domains.txt"
DOMAIN_KEY = "domain"
# How many deliveries and lessons the main notes index shows: enough to see
# what happened lately; every one of them is in the index of its month.
RECENT_NOTES = 20
UNDATED = "undated"
SKIPPED_TREES = {".git", "__pycache__", ".venv", "node_modules", ".dev-runtime"}
# A directory that says what it is is skipped too, whatever its name: a cache
# tagged by the Cache Directory Tagging Specification (pytest, ruff and mypy
# write one) or a Python virtual environment.
CACHE_TAG = "CACHEDIR.TAG"
CACHE_TAG_SIGNATURE = b"Signature: 8a477f597d28d172789f06886806bc55"
VENV_MARK = "pyvenv.cfg"
# With a .git in the root, the tree is what git lists: tracked plus untracked
# that .gitignore does not exclude. Paths come NUL-separated and unquoted.
GIT_LIST = ["git", "ls-files", "-co", "--exclude-standard", "-z"]
GIT_SECONDS = 30
GIT_SOURCE = "git ls-files"
# A file of the hooks directory without an extension is a hook, and git on
# Linux and macOS ignores a hook that is not executable; the mode that counts
# is the index's, the one a clone checks out.
HOOKS_DIR = ".githooks"
GIT_MODES = ["git", "ls-files", "-s", "-z", "--", HOOKS_DIR]
EXECUTABLE_MODE = "100755"
UTF8_BOM = b"\xef\xbb\xbf"
EXTERNAL_LINK = re.compile(r"^(?:[A-Za-z][A-Za-z0-9+.\-]*:|//)")
# A reference definition is the label, the destination and at most a quoted
# title, alone on the line: '[nota]: esto es prosa' is a sentence, not a link.
LINK_DEFINITION = re.compile(r"^ {0,3}\[[^\]^][^\]]*\]:[ \t]*(<[^>]*>|\S+)(?:[ \t]+(?:\"[^\"]*\"|'[^']*'|\([^)]*\)))?[ \t]*$")
STARTUP_LIMIT = "startup"
LINE_LIMIT = "line"
IDENTITY_LIMIT = "identity"
INDEX_LIMIT = "index"
DONE, IN_PROGRESS, PENDING = "DONE", "IN PROGRESS", "PENDING"
PHASE_MARKERS = [DONE, IN_PROGRESS, PENDING]
# How the summary, a text for a person, shows the state of a part.
PART_SHOWN = {DONE: "HECHA", IN_PROGRESS: "EN CURSO", PENDING: "PENDIENTE"}
# The verdict of a gate as verify.py writes it in verdict.txt.
GREEN = "GREEN"
# What separates the steps of an order line, and what a done phase carries there.
ORDER_SEPARATORS = ("→", "·")
DONE_MARK = "✔"
KEY_STOPS = ["(", ":", " — ", " – ", " -- "]
NOT_IN_A_PATH = " ()[]{}<>*?\"'|=+,;!#$%&@^~`\\:"
GATES_FILE = "gates.txt"
# A word of a command: a quoted run or a run without blanks.
COMMAND_WORD = re.compile(r"\"[^\"]*\"|'[^']*'|\S+")
SETTLED_STATES = ["confirmed"]
IMPORT_MARK = "@"
STAMP_MARK = "board-fingerprint:"
DATE_TOKEN = "@DATE@"
PRINT_TOKEN = "@FINGERPRINT@"
DERIVED_MISSING, DERIVED_CURRENT, DERIVED_STALE, DERIVED_EDITED = "missing", "current", "stale", "edited"
TITLE_SHOWN = 60

KIND_CITE = "citation"
KIND_MARKER = "marker"
KIND_ORDER = "order"
KIND_SHAPE = "shape"
KIND_SLUG = "slug"
KIND_RECORD = "record"
KIND_DERIVED = "derived"
KIND_DATA = "data"
KIND_ENCODING = "encoding"
KIND_ENGINE = "engine"
# A name of code a record quotes and the tree does not have: excusable, with
# its motive, for a name of another program.
KIND_NAME = "identifier"

# The engine of this copy: the template's version and the sha256 of each of
# its files as the template shipped them. A copy that changes one declares it
# as an exception (an `engine` finding is excusable), so an upgrade knows what
# to merge by hand; the template itself reseals with `board.py seal`.
MANIFEST_FILE = "MANIFEST.txt"
VERSION_KEY, ENGINE_KEY, TEMPLATE_KEY = "version", "engine", "template"
UNSEALED = "-"
# Where a copy learns how its engine is upgraded: the header of the file the upgrade rewrites.
UPGRADE_POINTER = "como se actualiza el motor lo dice la cabecera de %s/%s" % (BOARD_DIR, MANIFEST_FILE)
VERSION_SHAPE = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")

# ----------------------------------------------------------------- records

SCHEMA = {
    "decision": {"required": ["title", "state", "date", DOMAIN_KEY], "known": ["phase", "type", "criterion", "origin"]},
    "lesson": {"required": ["title", "date", DOMAIN_KEY], "known": ["origin"]},
    "delivery": {"required": ["title", "date"], "known": ["phase"]},
}
STATES = ["confirmed", "provisional", "open", "postponed", "discarded"]
OPEN_STATES = ["open", "postponed"]
# A debt is alive while its record is in the tree and not discarded: one list
# for the summary, the page and the index. Paying it is taking it out.
LIVE_DEBT_STATES = ["open", "postponed", "provisional", "confirmed"]
DEBT_TYPE = "debt"
DATE_FIELDS = ["date"]
# Why a record left the tree, and what its ledger line names: the record that
# now says the rule, the delivery that closed it, or nothing.
SUCCESSOR, CLOSER = "successor", "closer"
RETIREMENTS = {"superseded": SUCCESSOR, "answered": SUCCESSOR, "paid": CLOSER, "applied": CLOSER, "withdrawn": None}
PAID = "paid"
# A date in the body of what governs: what changed, and when, is told by the
# delivery that changed it. A date joined to a letter or a hyphen is part of a
# name, such as the identity of a delivery, which opens with its day.
BODY_DATE = re.compile(r"(?<![\w-])([0-9]{4}-[0-9]{2}-[0-9]{2})(?![\w-])")
# A name of code: dotted parts, each a word; quoted as a call, the name before the parenthesis.
CODE_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*")
CODE_CALL = re.compile(r"([A-Za-z_][A-Za-z0-9_.]*)\(.*\)")
CODE_WORD = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
NO_PHASE = "none"
FENCE = "---"
RECORD_SUFFIX = ".md"
DIR_KEYS = {"decisions": "decision", "lessons": "lesson", "deliveries": "delivery"}


def finding(kind, key, where, message):
    return {"kind": kind, "key": key, "where": where, "message": message}


def is_slug(text):
    return len(text) >= 2 and all(c == "-" or c.isdigit() or ("a" <= c <= "z") for c in text)


def is_date(text):
    if len(text) != 10 or text[4] != "-" or text[7] != "-":
        return False
    if not all(text[i].isdigit() for i in (0, 1, 2, 3, 5, 6, 8, 9)):
        return False
    try:
        datetime.date(int(text[:4]), int(text[5:7]), int(text[8:]))
    except ValueError:
        return False
    return True


def record_id(file):
    name = os.path.basename(file)
    return name[:-len(RECORD_SUFFIX)] if name.endswith(RECORD_SUFFIX) else name


def parse_record(text, file):
    record = {"file": file, "id": record_id(file), "fields": {}, "body": "", "body_line": 0, "problems": []}
    lines = text.split("\n")
    if not lines or lines[0].strip() != FENCE:
        record["problems"].append("no abre con la cabecera '%s'" % FENCE)
        record["body"] = text
        record["body_line"] = 1
        return record
    closed = -1
    for i in range(1, len(lines)):
        line = lines[i]
        if line.strip() == FENCE:
            closed = i
            break
        if not line.strip():
            continue
        colon = line.find(":")
        if colon <= 0:
            record["problems"].append("linea %d de la cabecera no es 'clave: valor': '%s'" % (i + 1, line.strip()))
            continue
        key = line[:colon].strip()
        value = line[colon + 1:].strip()
        if key in record["fields"]:
            record["problems"].append("la clave '%s' se repite en la cabecera" % key)
            continue
        record["fields"][key] = value
    if closed < 0:
        record["problems"].append("la cabecera no se cierra con '%s'" % FENCE)
        return record
    record["body_line"] = closed + 2
    record["body"] = "\n".join(lines[closed + 1:])
    return record


def phases_of(record):
    return [token for token in record["fields"].get("phase", "").split(" ") if token.strip()]


def is_debt(record):
    return record["fields"].get("type", "") == DEBT_TYPE


def is_open(record):
    return record["fields"].get("state", "") in OPEN_STATES


def is_live_debt(record):
    return is_debt(record) and record["fields"].get("state", "") in LIVE_DEBT_STATES


def is_provisional(record):
    return record["fields"].get("state", "") == "provisional"


def is_alive(record):
    """What still asks for work: an open or postponed decision, a provisional
    one and a live debt."""
    return is_open(record) or is_provisional(record) or is_live_debt(record)


def needs_phase(record):
    return is_alive(record)


def governs(record):
    state = record["fields"].get("state", "")
    return state in ("confirmed", "provisional") or state in OPEN_STATES


def validate_record(record, kind, known_phases, domains):
    found = list(record["problems"])
    if kind not in SCHEMA:
        found.append("'%s' no es una clase de registro conocida" % kind)
        return found
    if not is_slug(record["id"]):
        found.append("el nombre del fichero no es una identidad valida (minusculas, digitos y guiones): '%s'" % record["id"])
    schema, fields = SCHEMA[kind], record["fields"]
    for key in schema["required"]:
        if not fields.get(key, ""):
            found.append("falta el campo obligatorio '%s'" % key)
    for key in fields:
        if key not in schema["required"] and key not in schema["known"]:
            found.append("el campo '%s' no existe para un registro de clase '%s'" % (key, kind))
    for key in DATE_FIELDS:
        if key in fields and not is_date(fields[key]):
            found.append("'%s' no es una fecha AAAA-MM-DD: '%s'" % (key, fields[key]))
    if "state" in fields and fields["state"] not in STATES:
        found.append("el estado '%s' no es uno de %s" % (fields["state"], "/".join(STATES)))
    if fields.get(DOMAIN_KEY) and fields[DOMAIN_KEY] not in domains:
        found.append("el dominio '%s' no esta en tools/board/%s" % (fields[DOMAIN_KEY], DOMAINS_FILE))
    if "phase" in fields:
        for token in phases_of(record):
            if token != NO_PHASE and token not in known_phases:
                found.append("la fase '%s' no existe en ningun plan" % token)
    if needs_phase(record) and "phase" not in fields:
        why = "'%s'" % DEBT_TYPE if is_debt(record) else "'%s'" % fields.get("state", "")
        found.append("un registro %s tiene que decir su 'phase' (o '%s' con el motivo en el cuerpo)" % (why, NO_PHASE))
    if is_debt(record) and "criterion" not in fields:
        found.append("una deuda declara su 'criterion' de pago")
    elif is_provisional(record) and "criterion" not in fields:
        found.append("una provisional declara su 'criterion': con que se revisa")
    return found


def all_fields():
    fields = []
    for kind in SCHEMA:
        for key in SCHEMA[kind]["required"] + SCHEMA[kind]["known"]:
            if key not in fields:
                fields.append(key)
    return fields


def opening_bold(body):
    text = body.lstrip("\n")
    if not text.startswith("**"):
        return ""
    close = text.find("**", 2)
    return "" if close < 0 else text[2:close]


def has_word(text, word):
    """Whether `word` is in `text` as a whole word: 'DONE' is not in 'ABANDONED'."""
    at = text.find(word)
    while at >= 0:
        before = text[at - 1] if at > 0 else " "
        end = at + len(word)
        after = text[end] if end < len(text) else " "
        if not before.isalpha() and not after.isalpha():
            return True
        at = text.find(word, at + 1)
    return False


def state_words(team_words):
    """The words that name a state in a decision's prose: those of the team
    language, declared in prose.txt, and the states of the schema in capitals."""
    words = list(team_words)
    for state in STATES:
        if state.upper() not in words:
            words.append(state.upper())
    return words


def state_word_in_opening(body, words):
    run = opening_bold(body)
    for word in words:
        if has_word(run, word):
            return word
    return ""


def longest_line(record):
    longest, at = 0, record["body_line"]
    for number, line in prose_lines(record["body"]):
        if not line.startswith("|") and len(line) > longest:
            longest, at = len(line), record["body_line"] + number - 1
    return {"length": longest, "line": at}


def read_dir(rel_dir, names, read):
    records, problems = [], []
    for name in sorted(names):
        file = rel_dir + "/" + name
        if name.startswith("."):
            # A hidden file is no record: '.gitkeep' keeps an empty directory in git.
            continue
        if not name.endswith(RECORD_SUFFIX):
            problems.append("'%s' no es un registro: en este directorio solo viven ficheros %s" % (file, RECORD_SUFFIX))
            continue
        records.append(parse_record(read(file), file))
    return {"records": records, "problems": problems}


def dirs_of(documents):
    return {entry["keyword"]: entry["value"] for entry in documents if entry["keyword"] in DIR_KEYS}


def count_records(loaded):
    return sum(len(group["records"]) for group in loaded.values())

# ----------------------------------------------------------------- data files

LEGEND_OPEN = "--- KEYS ---"


def legend_keys(text):
    keys, inside = [], False
    for raw in text.split("\n"):
        line = raw.strip()
        if not line.startswith("#"):
            if inside:
                break
            continue
        body = line[1:].strip()
        if body == LEGEND_OPEN:
            inside = True
            continue
        if not inside:
            continue
        if not body:
            break
        colon = body.find(":")
        if colon <= 0:
            continue
        key = body[:colon].strip()
        if " " in key or key in keys:
            continue
        keys.append(key)
    return keys


def parse_data(text, source, problems):
    keywords = legend_keys(text)
    if not keywords:
        problems.append("%s: su leyenda no declara ninguna clave (falta '%s'?)" % (source, LEGEND_OPEN))
        return []
    entries, commented = [], ""
    for number, raw in enumerate(text.split("\n"), 1):
        line = raw.strip()
        if not line:
            commented = ""
            continue
        if line.startswith("#"):
            sentence = line[1:].strip()
            commented = sentence if not commented else commented + " " + sentence
            continue
        if " " not in line:
            problems.append("%s:%d: '%s' no es 'palabra valor'" % (source, number, line))
            continue
        keyword, value = line.split(" ", 1)
        value = value.strip()
        if keyword not in keywords:
            problems.append("%s:%d: palabra desconocida '%s' (validas: %s)" % (source, number, keyword, ", ".join(keywords)))
            continue
        if not value:
            problems.append("%s:%d: '%s' sin valor" % (source, number, keyword))
            continue
        entries.append({"keyword": keyword, "value": value, "line": number, "motive": commented})
    return entries


def values_entries(entries, keyword):
    return [entry for entry in entries if entry["keyword"] == keyword]


def values_of(entries, keyword):
    return [entry["value"] for entry in entries if entry["keyword"] == keyword]


def one_value(entries, keyword, source, problems):
    """The value of a keyword that a data file declares exactly once, or ''
    with the problem said: a missing or repeated one is never guessed."""
    values = values_of(entries, keyword)
    if len(values) == 1:
        return values[0]
    problems.append("%s tiene que declarar exactamente una '%s' y declara %d" % (source, keyword, len(values)))
    return ""

# ----------------------------------------------------------------- documents

def fence_opening(stripped):
    for char in "`~":
        if stripped.startswith(char * 3):
            return char * (len(stripped) - len(stripped.lstrip(char)))
    return ""


def prose_lines(text):
    """(line number, line) of every line outside fenced code blocks. A fence is
    three or more backticks or tildes, and only a run of the same character,
    at least as long and alone on its line, closes it."""
    lines, fence = [], ""
    for number, raw in enumerate(text.split("\n"), 1):
        stripped = raw.strip()
        if fence:
            if stripped.startswith(fence) and not stripped.strip(fence[0]):
                fence = ""
            continue
        fence = fence_opening(stripped)
        if not fence:
            lines.append((number, raw))
    return lines


def inline_code(text):
    spans = []
    for number, raw in prose_lines(text):
        i = 0
        while i < len(raw):
            if raw[i] != "`":
                i += 1
                continue
            close = raw.find("`", i + 1)
            if close < 0:
                break
            value = raw[i + 1:close]
            if value:
                spans.append({"value": value, "line": number})
            i = close + 1
    return spans


def blank_code_spans(line):
    """The line with every `code span` turned into spaces, so a link written
    as code is not a link; positions do not move."""
    out, i = list(line), 0
    while i < len(line):
        if line[i] != "`":
            i += 1
            continue
        close = line.find("`", i + 1)
        if close < 0:
            break
        for j in range(i, close + 1):
            out[j] = " "
        i = close + 1
    return "".join(out)


def link_target(line, start):
    """The destination of the inline link whose '(' is just before `start`, and
    where scanning resumes. None when the parentheses never close on the line."""
    if line[start:start + 1] == "<":
        close = line.find(">", start)
        return (None, start) if close < 0 else (line[start + 1:close], close + 1)
    depth, i = 0, start
    while i < len(line):
        if line[i] == "(":
            depth += 1
        elif line[i] == ")":
            if depth == 0:
                inside = line[start:i].split()
                return (inside[0] if inside else "", i + 1)
            depth -= 1
        i += 1
    return None, start


def escaped(line, at):
    """Whether the character at `at` is escaped by an odd run of backslashes."""
    slashes = 0
    while at - slashes - 1 >= 0 and line[at - slashes - 1] == "\\":
        slashes += 1
    return slashes % 2 == 1


def closes_link_text(line, close):
    """Whether the ']' at `close` ends a link text: it is not escaped, and an
    unescaped '[' opens it earlier on the line, nested brackets counted."""
    if escaped(line, close):
        return False
    depth = 0
    for i in range(close - 1, -1, -1):
        if line[i] not in "[]" or escaped(line, i):
            continue
        if line[i] == "]":
            depth += 1
        elif depth == 0:
            return True
        else:
            depth -= 1
    return False


def markdown_links(text):
    """Every markdown link destination, inline `[text](dest)`, image or
    reference definition `[label]: dest`, with its line. Fenced blocks and code
    spans are not prose and are skipped; escaped brackets are not a link."""
    links = []
    for number, raw in prose_lines(text):
        line = blank_code_spans(raw)
        definition = LINK_DEFINITION.match(line)
        if definition:
            links.append({"value": definition.group(1).strip("<>"), "line": number})
        at = line.find("](")
        while at >= 0:
            target, resume = link_target(line, at + 2) if closes_link_text(line, at) else (None, at + 2)
            if target:
                links.append({"value": target, "line": number})
            at = line.find("](", max(resume, at + 2))
    return links


def link_path(target):
    """The repository path a link points at, or '' when it points outside the
    tree (a URL, a mail address) or only at an anchor of the same page."""
    if not target or target.startswith("#") or EXTERNAL_LINK.match(target):
        return ""
    return unquote(target.split("#", 1)[0].split("?", 1)[0])


def phase_ids(text, prefixes):
    found, i = [], 0
    while i < len(text):
        c = text[i]
        if c not in prefixes or (i > 0 and text[i - 1].isalnum()):
            i += 1
            continue
        j = i + 1
        while j < len(text) and text[j].isdigit():
            j += 1
        if j == i + 1:
            i += 1
            continue
        found.append({"id": text[i:j], "from": i, "to": j - 1})
        i = j
    return found


def is_phase_id(value, prefixes):
    found = phase_ids(value, prefixes)
    return len(found) == 1 and found[0]["id"] == value


def trailing_marker(line):
    if not line.endswith(")"):
        return ""
    open_at = line.rfind("(")
    if open_at < 0:
        return ""
    marker = line[open_at + 1:-1]
    return marker if marker in PHASE_MARKERS else ""


def phase_headers(text, prefixes):
    headers = []
    for number, raw in enumerate(text.split("\n"), 1):
        line = raw.strip()
        if not line.startswith("## ") or line[3:4] not in prefixes:
            continue
        body = line[3:]
        cut = body.find(" ")
        pid = body if cut < 0 else body[:cut]
        if not is_phase_id(pid, prefixes):
            continue
        headers.append({"id": pid, "marker": trailing_marker(line), "line": number, "value": line})
    return headers


def opens_with_phase_id(line, prefixes):
    if not line.startswith("**"):
        return False
    rest = line[2:]
    cut = rest.find(" ")
    return cut > 0 and is_phase_id(rest[:cut], prefixes)


def order_step(item, prefixes):
    """One step of an order line: a phase id of its plan with at most its
    marker, '✔' when done or one parenthesis that may say IN PROGRESS. The id
    and the marker it gives, or None when the step is anything else."""
    ids = phase_ids(item, prefixes)
    if not ids or ids[0]["from"] != 0:
        return None
    rest = item[ids[0]["to"] + 1:].strip()
    if rest not in ("", DONE_MARK) and not (rest.startswith("(") and rest.find(")") == len(rest) - 1):
        return None
    marker = IN_PROGRESS if IN_PROGRESS in rest else (DONE if rest == DONE_MARK else PENDING)
    return {"id": ids[0]["id"], "marker": marker}


def is_order_line(folded, prefixes):
    """A bold run with separators, or a bold run that is ONE step: a plan with
    a single phase still has an order."""
    if any(separator in folded for separator in ORDER_SEPARATORS):
        return True
    return order_step(folded.strip("*").strip(), prefixes) is not None


def order_lines(text, prefixes):
    lines, raw_lines, i = [], text.split("\n"), 0
    while i < len(raw_lines):
        line = raw_lines[i].strip()
        if not opens_with_phase_id(line, prefixes):
            i += 1
            continue
        folded, last = line, i
        while not folded.endswith("**") and last + 1 < len(raw_lines):
            last += 1
            folded += " " + raw_lines[last].strip()
        if not is_order_line(folded, prefixes):
            i += 1
            continue
        lines.append({"value": folded, "line": i + 1})
        i = last + 1
    return lines


def order_items(line):
    """What lies between the separators of an order line."""
    flat = line.replace("**", "")
    for separator in ORDER_SEPARATORS[1:]:
        flat = flat.replace(separator, ORDER_SEPARATORS[0])
    return [item.strip() for item in flat.split(ORDER_SEPARATORS[0]) if item.strip()]


def read_order(line, prefixes):
    """The steps of an order line, each phase once and in its order with the
    marker the line gives it, and the items that are no step."""
    steps, strays, seen = [], [], set()
    for item in order_items(line):
        step = order_step(item, prefixes)
        if step is None:
            strays.append(item)
        elif step["id"] not in seen:
            seen.add(step["id"])
            steps.append(step)
    return {"steps": steps, "strays": strays}


def heading_matches(line, heading):
    return line.startswith("## ") and line[3:].strip().startswith(heading)


def section(text, heading):
    lines, inside = [], False
    for number, raw in enumerate(text.split("\n"), 1):
        if raw.startswith("## "):
            inside = heading_matches(raw, heading)
            continue
        if inside:
            lines.append({"value": raw, "line": number})
    return lines


def has_section(text, heading):
    return any(heading_matches(raw, heading) for raw in text.split("\n"))


def without_trailing_punctuation(text):
    while text.endswith(".") or text.endswith(","):
        text = text[:-1].strip()
    return text


def bullet_name(value):
    plain = value.replace("**", "").replace("`", "").replace("*", "")
    cut = len(plain)
    for stop in KEY_STOPS:
        at = plain.find(stop)
        if 0 <= at < cut:
            cut = at
    return without_trailing_punctuation(plain[:cut].strip())


def bullets(lines):
    found = []
    for entry in lines:
        line = entry["value"]
        if line.startswith("- "):
            value = line[2:].strip()
            found.append({"name": bullet_name(value), "head": value, "value": value, "line": entry["line"]})
            continue
        if not found or not line.strip():
            continue
        found[-1]["value"] += " " + line.strip()
    return found


def ordered_items(lines):
    items = []
    for entry in lines:
        line = entry["value"]
        dot = line.find(". ")
        if dot <= 0:
            continue
        head = line[:dot]
        if not head.isdigit():
            continue
        items.append({"value": int(head), "line": entry["line"]})
    return items


def table_rows(lines):
    rows = []
    for entry in lines:
        line = entry["value"].strip()
        if not line.startswith("|"):
            continue
        parts = line.split("|")
        if len(parts) >= 2:
            parts = parts[1:-1]
        rows.append({"cells": [part.strip() for part in parts], "line": entry["line"]})
    for i, row in enumerate(rows):
        if row["cells"] and all(cell and set(cell) <= set("-:") for cell in row["cells"]):
            return rows[i + 1:]
    return rows


def dates_in(text):
    found = []
    for number, raw in enumerate(text.split("\n"), 1):
        at = raw.find("-")
        while at >= 0:
            if at >= 4 and at + 5 < len(raw) and raw[at + 3] == "-":
                candidate = raw[at - 4:at + 6]
                if is_date(candidate):
                    found.append({"value": candidate, "line": number})
            at = raw.find("-", at + 1)
    return found


def by_position(positions):
    return lambda pid: positions[pid]


def by_plan_then_name(positions):
    return lambda front: (by_position(positions)(front["named_by"]["names"][0]), front["name"])



# ----------------------------------------------------------------- encoding

def decode_text(raw):
    """UTF-8 without BOM is the only clean shape. Returns the text (BOM dropped,
    undecodable bytes replaced, line ends folded to '\\n') and what was wrong:
    'bom', and the offset of the first byte that is not UTF-8 (-1 when none)."""
    bom = raw.startswith(UTF8_BOM)
    body = raw[len(UTF8_BOM):] if bom else raw
    bad_byte = -1
    try:
        text = body.decode("utf-8")
    except UnicodeDecodeError as error:
        text = body.decode("utf-8", "replace")
        bad_byte = error.start + (len(UTF8_BOM) if bom else 0)
    return {"text": text.replace("\r\n", "\n").replace("\r", "\n"), "bom": bom, "bad_byte": bad_byte}


def document_encoding(path, decoded):
    """A document, a record, a data file or a derivative is UTF-8 without BOM,
    or a [datos] finding says what it is instead: never a traceback, and never
    the misleading findings that a BOM causes in a header or a first line."""
    if decoded["bad_byte"] >= 0:
        return [finding(KIND_DATA, path, path, "'%s' no es UTF-8 (byte %d): reescribelo en UTF-8 sin BOM" % (path, decoded["bad_byte"]))]
    if decoded["bom"]:
        return [finding(KIND_DATA, path, path, "'%s' empieza por BOM (EF BB BF): guardalo como UTF-8 sin BOM" % path)]
    return []


def source_encoding(path, decoded):
    """A code source is read only for its comments. Some editors write a BOM in
    their languages, so a BOM is dropped with a warning; bytes that are not
    UTF-8 are an excusable finding, because a legacy source may have to stay."""
    if decoded["bad_byte"] >= 0:
        message = "'%s' no es UTF-8 (byte %d): sus comentarios se leen con sustituciones; conviertelo a UTF-8 o excusalo con su motivo" % (path, decoded["bad_byte"])
        return {"findings": [finding(KIND_ENCODING, path, path, message)], "warnings": []}
    if decoded["bom"]:
        return {"findings": [], "warnings": ["'%s' empieza por BOM (EF BB BF): se ignora para leer sus comentarios" % path]}
    return {"findings": [], "warnings": []}

NAMED_CODE_MAX_BYTES = 512 * 1024
NAMED_CODE_SKIPPED_NAMES = frozenset({
    "pnpm-lock.yaml", "package-lock.json", "yarn.lock",
    "packages.lock.json", "pubspec.lock", "verification-metadata.xml",
})
NAMED_CODE_BINARY_SUFFIXES = frozenset({
    ".png", ".jpg", ".jpeg", ".webp", ".gif", ".ico", ".bmp", ".svgz",
    ".pdf", ".jar", ".zip", ".gz", ".tar", ".xz", ".7z",
    ".woff", ".woff2", ".ttf", ".otf", ".eot",
    ".exe", ".dll", ".so", ".dylib", ".bin", ".class", ".pyc", ".o", ".a",
    ".mp3", ".mp4", ".wav", ".ogg", ".webm", ".db", ".sqlite", ".sqlite3",
})


def is_named_code_source(path):
    """Whether `path` may hold named code tokens (pure path filter before I/O):
    excludes markdown, known lockfiles/integrity manifests and binary extensions."""
    if path.endswith(".md"):
        return False
    name = path.rsplit("/", 1)[-1].lower()
    if name in NAMED_CODE_SKIPPED_NAMES:
        return False
    dot = name.rfind(".")
    if dot > 0 and name[dot:] in NAMED_CODE_BINARY_SUFFIXES:
        return False
    return True


