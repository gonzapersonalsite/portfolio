#!/usr/bin/env python3
"""The one command that runs every gate of this repository and returns one verdict.

`gates.txt` is the executable list of gates and lives nowhere else. Each gate
runs in its own process and is watched from the outside: a hung gate comes out
red instead of never coming out, and a failing one does not stop the others.
The verdict of a gate is its exit code and its last line, never a partial print.

    python verify.py                 GREEN: "0 en rojo" + exit 0
    python verify.py -- "etiqueta"   one gate only, for iterating (not for verifying)

Another run on the same tree, full or filtered, is refused with exit 3 and
"RESULT: no se verifica -> ..." before any gate runs.

Requires Python 3.8+ and nothing else.
"""
import contextlib
import errno
import hashlib
import json
import math
import os
import re
import shlex
import signal
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
GATES_FILE = "gates.txt"
VERDICT_FILE = os.path.join("tools", "board", "verdict.txt")
# A test runner is a gate whose label carries this tag, and the guards it must
# print are rows of gates.txt too: one file says both, verify.py demands the
# guards printed and the board demands them in the file the row runs.
HARNESS_TAG = "harness"
GUARD_KEY = "guard"
# The gate that renders the versioned derivatives. It runs a SECOND time when the
# verdict changes, because it reads the verdict of the previous run.
DERIVED_GATE = "board: build"
# Each gate declares its reference seconds and is killed at FACTOR times them,
# never under FLOOR: a gate is watched at its own scale and its growth is
# printed. The factor is margin for machines that slow a background process
# down (Windows moves it to slow cores and coarsens its clock, measured up to
# x2.5). gates.txt states these numbers to whoever edits it; a test crosses
# them with these constants.
REFERENCE_FACTOR = 4
BUDGET_FLOOR_SECONDS = 60
# The budget of a gate that declares no reference ('-').
DEFAULT_BUDGET_SECONDS = 120
# A reference above this is a typo, or a way of switching the watchdog off.
MAX_REFERENCE_SECONDS = 3600
NO_REFERENCE = "-"
# How long a kill may take before the report says it did not happen.
KILL_WAIT_SECONDS = 30
KILL_POLL_SECONDS = 0.05
# A wait is taken in slices: a stop that does not wake it, as one that another
# thread raises, is acted on between two of them.
WAIT_SLICE_SECONDS = 0.25
# Windows refuses to replace a file that another program holds open (a board
# check reading it, an editor, an antivirus); they hold it for a moment, so the
# replace, which is idempotent, is tried again after each of these pauses. A
# holder that keeps it longer gets an error that names the file.
REPLACE_PAUSES = (0.05, 0.1, 0.2, 0.4, 0.8)
PYTHON_TOKEN = "{python}"
# '{local:gradlew}' runs a script of the repository's root the way this system
# runs one: cmd.exe may be told not to look in the current directory
# (NoDefaultCurrentDirectoryInExePath), and a POSIX shell never does.
LOCAL_TOKEN = re.compile(r"\{local:([^{}\s]+)\}")
# What chains or pipes another command on a line in cmd.exe or in sh ('|',
# '||' and a lone '&' in both; ';' and a line break in sh only): a row that does
# is refused on every system, because on some shell its verdict would be its
# last command's exit code. '&&' stops at the first failure, and an '&' right
# after '>' or '<' ('2>&1', '>&2') is a redirection, so both stay.
CHAINING = ("||", "|", ";", "&", "\n")
REDIRECTION = (">", "<")
CHAINING_SAID = {"\n": "salto de linea"}
UTF8_BOM = b"\xef\xbb\xbf"
INTERRUPTED_EXIT = 130
# One verification runs on a tree at a time: two would race on its verdict, its
# derivatives and whatever its gates build. The second one runs no gate and
# exits with this code, which tools that run verify.py tell apart from red.
REFUSED_EXIT = 3
LOCK_NAME = "verify-%s.lock"
# A daemon the gate asks to start something (dockerd and its containers) is
# outside the gate's process group: a kill's report says so, because a
# container was seen running long after a gate's tree was dead.
OUTSIDE_THE_TREE = "lo que un daemon arranco para ella (un contenedor de Docker) esta fuera y no se comprobo"
# The verdict of one gate, as the report prints it and verdict.txt keeps it.
GREEN, RED, TIMEOUT = "GREEN", "RED", "TIMEOUT"
# A CI that cancels sends SIGTERM and a closed terminal SIGHUP. The running gate
# leads its own session on POSIX, so it would outlive verify: both take the
# Ctrl+C path, which kills the gate's tree first.
STOP_SIGNALS = ("SIGTERM", "SIGHUP")
# Variables that point git at another repository than the one the cwd is in. A
# hook exports some of them (GIT_DIR, in a linked worktree), and a gate starts
# without them: one whose tests make a repository of their own would run git
# against the caller's. The board's own git calls leave them out too.
GIT_LOCATION = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY",
                "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_CEILING_DIRECTORIES", "GIT_DISCOVERY_ACROSS_FILESYSTEM",
                "GIT_NAMESPACE", "GIT_PREFIX")
USAGE = ("uso: python verify.py                       todas las puertas; escribe el veredicto si cambia\n"
         "     python verify.py -- <etiqueta> [...]   solo esas, para iterar; no escribe el veredicto")
RUNTIME_DIR = ".dev-runtime"
RUN_ID_SHAPE = re.compile(r"^[0-9a-f]{8,64}$")
STACK_ACTION_PREFIX = "@stack:"
STACK_ACTION_SHAPE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,62}$")
KNOWN_GUARD_ADAPTERS = frozenset({"tools/guards/junit.py", "tools/guards/dart_test.py"})


class GatesFileError(Exception):
    """gates.txt cannot be read as a list of gates; the message says where."""


class StopRequested(KeyboardInterrupt):
    """A stop signal (SIGTERM, SIGHUP) taken down the Ctrl+C path."""

    def __init__(self, name):
        super().__init__(name)
        self.name = name


class GateInterrupted(KeyboardInterrupt):
    """A stop that arrived while a gate ran, carrying what killing it did and
    the name of the stop."""

    def __init__(self, kill, name):
        super().__init__(name)
        self.kill = kill
        self.name = name


class TreeBusy(Exception):
    """Another verification holds this tree, or its lock cannot be taken; the
    message says which and where."""


class TreeUnavailable(Exception):
    """This system gives no way of holding a gate's whole process tree; the
    message says where the gates run."""

# ----------------------------------------------------------------- gates.txt

def decode_text(raw):
    """UTF-8 without BOM is the only clean shape. Returns the text and what is
    wrong with the bytes ('' when nothing is)."""
    if raw.startswith(UTF8_BOM):
        return raw[len(UTF8_BOM):].decode("utf-8", "replace"), "empieza por BOM (EF BB BF): guardalo como UTF-8 sin BOM"
    try:
        return raw.decode("utf-8"), ""
    except UnicodeDecodeError as error:
        return raw.decode("utf-8", "replace"), "no es UTF-8 (byte %d): reescribelo en UTF-8 sin BOM" % error.start


def read_text(path):
    with open(path, "rb") as handle:
        return decode_text(handle.read())


def budget_seconds(reference):
    if reference is None:
        return DEFAULT_BUDGET_SECONDS
    return max(BUDGET_FLOOR_SECONDS, REFERENCE_FACTOR * reference)


def parse_reference(text, number):
    if text == NO_REFERENCE:
        return None
    try:
        value = float(text)
    except ValueError:
        value = float("nan")
    if not math.isfinite(value) or value <= 0:
        raise GatesFileError("gates.txt:%d: '%s' no son segundos de referencia: un numero positivo, o '%s' si no estan medidos"
                             % (number, text, NO_REFERENCE))
    if value > MAX_REFERENCE_SECONDS:
        raise GatesFileError("gates.txt:%d: %g segundos de referencia pasan del maximo de %d: un vigilante con ese tope ya no vigila"
                             % (number, value, MAX_REFERENCE_SECONDS))
    return value


def local_script(match):
    if os.name == "nt":
        return ".\\" + match.group(1).replace("/", "\\")
    return "./" + match.group(1)


def expand(command, python):
    """The command a shell of this system runs: the tokens replaced."""
    return LOCAL_TOKEN.sub(local_script, command.replace(PYTHON_TOKEN, '"%s"' % python))


def split_tag(label, number):
    """'board: tests [harness]' -> ('board: tests', True). A tag is a word in
    brackets at the end of the label, and harness is the only one."""
    if not label.endswith("]") or " [" not in label:
        return label, False
    name, tag = label[:-1].rsplit(" [", 1)
    if tag != HARNESS_TAG:
        raise GatesFileError("gates.txt:%d: la marca '[%s]' no existe; la unica es '[%s]', la de un runner de tests" % (number, tag, HARNESS_TAG))
    return name.strip(), True


def chaining_operator(command):
    """The first operator of CHAINING outside double quotes, or ''. The line is
    read as cmd.exe reads it: each double quote opens or closes a quoted
    stretch, and a single quote protects nothing; sh protects as much inside
    double quotes, so a row means one command in both. A double quote that a
    shell reads as a plain character still opens or closes a stretch here: one
    escaped for either shell (\\" in sh, ^" in cmd.exe), or one inside sh's
    single quotes ('"')."""
    quoted, at = False, 0
    while at < len(command):
        if command[at] == '"':
            quoted = not quoted
        elif not quoted and command.startswith("&&", at):
            at += 1
        elif not quoted and not (command[at] == "&" and command[at - 1:at] in REDIRECTION):
            found = next((operator for operator in CHAINING if command.startswith(operator, at)), "")
            if found:
                return found
        at += 1
    return ""


def parse_gate_row(line, number, python):
    """'label | reference seconds | command', the label tagged '[harness]' when
    the gate is a test runner. The command is one command: one that chains
    another (chaining_operator) is refused."""
    parts = line.split("|", 2)
    if len(parts) != 3:
        raise GatesFileError("gates.txt:%d: se esperaba 'etiqueta | segundos de referencia | comando' o '%s <nombre>'" % (number, GUARD_KEY))
    label, harness = split_tag(parts[0].strip(), number)
    middle = parts[1].strip()
    if middle == "":
        raise GatesFileError("gates.txt:%d: la columna de segundos de referencia esta vacia: un numero, o '%s'" % (number, NO_REFERENCE))
    reference, command = parse_reference(middle, number), parts[2].strip()
    if not label or not command:
        raise GatesFileError("gates.txt:%d: etiqueta o comando vacio" % number)
    chained = chaining_operator(command)
    if chained:
        raise GatesFileError("gates.txt:%d: el comando encadena otro con '%s' fuera de comillas dobles, y en algun shell su veredicto seria el codigo del ultimo"
                             " (#lesson-a-script-error-is-not-red): '&&' y las redirecciones valen, y lo demas va en un script de tools/"
                             % (number, CHAINING_SAID.get(chained, chained)))
    return {"label": label, "command": expand(command, python), "raw": command, "harness": harness, "reference": reference,
            "budget": budget_seconds(reference), "line": number}


def guard_row(line):
    """The canonical name a 'guard <name>' row declares (the whole row), or ''."""
    if "|" in line or not line.startswith(GUARD_KEY + " ") or not line[len(GUARD_KEY):].strip():
        return ""
    return GUARD_KEY + " " + line[len(GUARD_KEY):].strip()


def parse_gates(text, python):
    gates, warnings, seen, guards = [], [], {}, {}
    for number, raw in enumerate(text.split("\n"), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        guard = guard_row(line)
        if guard:
            if guard in guards:
                raise GatesFileError("gates.txt:%d: '%s' ya se declara en la fila %d" % (number, guard, guards[guard]))
            guards[guard] = number
            continue
        gate = parse_gate_row(line, number, python)
        if gate["label"] in seen:
            raise GatesFileError("gates.txt:%d: la etiqueta '%s' ya es la de la fila %d: una etiqueta nombra UNA puerta" % (number, gate["label"], seen[gate["label"]]))
        seen[gate["label"]] = number
        gates.append(gate)
    harnesses = [gate for gate in gates if gate["harness"]]
    if harnesses and not guards:
        raise GatesFileError("gates.txt:%d: la puerta '%s' es un runner de tests ([%s]) y gates.txt no declara ninguna '%s':"
                             " no habria nada que exigirle" % (harnesses[0]["line"], harnesses[0]["label"], HARNESS_TAG, GUARD_KEY))
    return {"gates": gates, "warnings": warnings, "guards": list(guards)}


def read_gates(root=ROOT):
    path = os.path.join(root, GATES_FILE)
    try:
        text, problem = read_text(path)
    except OSError as error:
        raise GatesFileError("gates.txt no se puede leer: %s" % error)
    if problem:
        raise GatesFileError("gates.txt " + problem)
    return parse_gates(text, sys.executable)

# ----------------------------------------------------------------- process trees
#
# A tree is how a gate is started so that everything the gate starts can be
# killed with it, and what can be CHECKED afterwards. The gates run in the
# scaffold's Linux container, so there is one, the process group; tests hand
# run_gate another through `make_tree`. Each has:
#   launch(command, root, out, err) -> the gate's Popen
#   terminate(process)              -> what it did, in words
#   emptied(deadline)               -> True only when it saw nothing of the tree alive
#   close(process)                  -> lets go of what it holds

def without_git_location(environment):
    """The environment without GIT_LOCATION: git started with it finds the
    repository of its cwd, never the one the caller's environment points at."""
    return {key: value for key, value in environment.items() if key not in GIT_LOCATION}


def start(command, root, out, err, **platform):
    """Output goes to FILES, never pipes: a child that outlives the gate keeps
    a pipe open and the reader waits for it, so a gate that exits would read as
    hung."""
    return subprocess.Popen(command, cwd=root, shell=True, env=without_git_location(os.environ), stdin=subprocess.DEVNULL,
                            stdout=out, stderr=err, **platform)


def stat_fields(text):
    """State and process group from a /proc/<pid>/stat line. The command name
    may hold spaces and parentheses, so fields count from its last ')'."""
    fields = text.rsplit(")", 1)[-1].split()
    if len(fields) < 3 or not fields[2].lstrip("-").isdigit():
        return None
    return {"state": fields[0], "pgrp": int(fields[2])}


def proc_stats(proc_root="/proc"):
    """The stat line of every process, or None where there is no /proc."""
    if not os.path.isdir(proc_root):
        return None
    stats = []
    for name in os.listdir(proc_root):
        if not name.isdigit():
            continue
        try:
            with open(os.path.join(proc_root, name, "stat"), encoding="utf-8", errors="replace") as handle:
                stats.append(handle.read())
        except OSError:
            # It exited between the listing and the read: it is no member any more.
            continue
    return stats


def live_members(group, stats):
    """How many members of a process group are alive, or None when it cannot
    be told. A zombie is dead: it only waits for a parent to collect it, and in
    a container whose init does not reap, it waits forever."""
    if stats is None:
        return None
    alive = 0
    for text in stats:
        fields = stat_fields(text)
        if fields and fields["pgrp"] == group and fields["state"] != "Z":
            alive += 1
    return alive


def group_alive(group):
    try:
        os.killpg(group, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        # A member exists and belongs to another user.
        return True
    return live_members(group, proc_stats()) != 0


class GroupTree:
    """POSIX. The gate leads its own session, so what it starts shares its
    process group unless it opens a session of its own (a daemon does)."""

    scope = "grupo de procesos, sin lo que abrio su propia sesion"

    def __init__(self):
        self.group = 0

    def launch(self, command, root, out, err):
        process = start(command, root, out, err, start_new_session=True)
        self.group = process.pid
        return process

    def terminate(self, process):
        try:
            os.killpg(self.group, signal.SIGKILL)
        except ProcessLookupError:
            return "killpg: el grupo ya estaba vacio"
        except OSError as error:
            return "killpg fallo: %s" % error
        return "killpg"

    def emptied(self, deadline):
        while group_alive(self.group):
            if time.monotonic() >= deadline:
                return False
            time.sleep(KILL_POLL_SECONDS)
        return True

    def close(self, process=None):
        """It holds nothing: the group dies with its last member."""


def tree_problem(system=None):
    """Why this system cannot hold a gate's process tree, or '' when it can:
    the gates run in the scaffold's Linux container, which the launcher
    starts, and a system without process groups (Windows) has no tree to kill
    a hung gate with."""
    if (os.name if system is None else system) == "posix":
        return ""
    return "las puertas corren en el contenedor Linux del andamio, no en este sistema: lanza la verificacion mediante ./dev verify o .\\dev.cmd verify"


def open_tree():
    """The process group a gate runs in; TreeUnavailable where there is none."""
    problem = tree_problem()
    if problem:
        raise TreeUnavailable(problem)
    return GroupTree()


def launch_watched(command, root, out, err, make_tree):
    tree = make_tree()
    try:
        return tree, tree.launch(command, root, out, err)
    except BaseException:
        tree.close()
        raise

# ----------------------------------------------------------------- running a gate

def wait_within(process, budget):
    """The exit code, or None when the budget ran out."""
    deadline = time.monotonic() + budget
    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return None
        try:
            return process.wait(timeout=min(WAIT_SLICE_SECONDS, remaining))
        except subprocess.TimeoutExpired:
            continue


def kill_tree(process, tree):
    """Kills the gate and the processes of its tree (its process group,
    never what a daemon started for it), and reports only what it
    checked: 'tree' when the tree saw nothing of it left alive, 'gone' when at
    least the gate itself is dead, 'exited' when the gate had already exited on
    its own (a console's Ctrl+C reaches it too)."""
    exited = process.poll() is not None
    how = tree.terminate(process)
    if process.poll() is None:
        try:
            process.kill()
        except OSError as error:
            how += "; kill directo fallo: %s" % error
    deadline = time.monotonic() + KILL_WAIT_SECONDS
    try:
        process.wait(timeout=KILL_WAIT_SECONDS)
        gone = True
    except subprocess.TimeoutExpired:
        gone = False
    return {"tree": gone and tree.emptied(deadline), "gone": gone, "exited": exited, "how": how,
            "scope": tree.scope, "pid": process.pid}


def stop_reason(stop):
    return getattr(stop, "name", "") or "Ctrl+C"


def output_lines(handle):
    handle.seek(0)
    text = handle.read().decode("utf-8", "replace")
    return [line.rstrip() for line in text.splitlines() if line.strip()]


def run_gate(command, budget, root=ROOT, make_tree=open_tree):
    """stdout and stderr go to two files and are read in that order: a runner
    buffers stdout when it is not a console, so one file would put an error
    written to stderr BEFORE the progress lines that were still buffered."""
    started = time.monotonic()
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        try:
            tree, process = launch_watched(command, root, out, err, make_tree)
        except (OSError, ValueError, subprocess.SubprocessError, TreeUnavailable) as error:
            return {"timed_out": False, "code": -1, "lines": ["no se pudo lanzar la puerta: %s" % error],
                    "seconds": time.monotonic() - started, "budget": budget, "kill": None}
        try:
            try:
                code = wait_within(process, budget)
            except KeyboardInterrupt as stop:
                raise GateInterrupted(kill_tree(process, tree), stop_reason(stop))
            kill = None if code is not None else kill_tree(process, tree)
        finally:
            tree.close(process)
        seconds = time.monotonic() - started
        lines = output_lines(out) + output_lines(err)
    return {"timed_out": kill is not None, "code": -1 if kill is not None else code, "lines": lines,
            "seconds": seconds, "budget": budget, "kill": kill}


def verdict_of(result):
    if result["timed_out"]:
        return TIMEOUT
    return GREEN if result["code"] == 0 else RED


def kill_said(kill):
    """What a kill did, in words that never claim more than kill_tree checked:
    the processes of the gate's tree, never what a daemon started for it."""
    gate = "la puerta ya habia salido" if kill["exited"] else "la puerta murio"
    if kill["tree"]:
        if kill["exited"]:
            return "%s, y no queda vivo ningun proceso de su %s; %s" % (gate, kill["scope"], OUTSIDE_THE_TREE)
        return "matada, y no queda vivo ningun proceso de su %s; %s" % (kill["scope"], OUTSIDE_THE_TREE)
    if kill["gone"]:
        return "%s, pero no se pudo comprobar que muriera todo lo que lanzo (%s): puede quedar algun proceso hijo vivo" % (gate, kill["how"])
    return "NO se pudo matar la puerta (pid %d, %s): sigue viva" % (kill["pid"], kill["how"])


def timeout_line(result):
    return "sin veredicto tras su tope de %gs: %s" % (result["budget"], kill_said(result["kill"]))


def last_line(result):
    if result["timed_out"]:
        return timeout_line(result)
    return result["lines"][-1] if result["lines"] else "(sin salida)"


def growth_of(seconds, reference):
    return "-" if reference is None else "x%.2f" % (seconds / reference)


def report_line(label, verdict, result, reference, tail):
    used = "%.1fs/%gs" % (result["seconds"], result["budget"])
    return "%-24s %-8s exit=%-4d %12s %-6s %s" % (label, verdict, result["code"], used, growth_of(result["seconds"], reference), tail)


def failure_transcript(lines):
    """Everything a gate that is not green printed, none of it cut: a long
    suite writes its failure among thousands of lines, and a tail can leave
    out the very cause."""
    return ["    | " + line for line in lines]

# ----------------------------------------------------------------- lock

def git_dir_of(root):
    """The git directory of the repository `root` is in, looking up from it as
    git does: a `.git` folder, or the folder the `gitdir:` line of a `.git`
    file names (a linked worktree's own). None outside any repository;
    TreeBusy when a `.git` file cannot be read."""
    here = os.path.abspath(root)
    while True:
        candidate = os.path.join(here, ".git")
        if os.path.isdir(candidate):
            return candidate
        if os.path.isfile(candidate):
            try:
                text = read_text(candidate)[0]
            except OSError as error:
                raise TreeBusy("no se puede leer %s para saber donde va el cerrojo de verificacion (%s)" % (candidate, error.strerror or error))
            for line in text.splitlines():
                if line.startswith("gitdir:"):
                    return os.path.normpath(os.path.join(here, line[len("gitdir:"):].strip()))
            return None
        parent = os.path.dirname(here)
        if parent == here:
            return None
        here = parent


def lock_path(root, git_dir):
    """The lock of the tree `root`, named after the tree, so two trees of one
    repository do not exclude each other. It lives in the git directory, which
    every run on the tree sees whatever its environment and git never lists;
    without git, in the temporary folder."""
    key = hashlib.sha256(os.path.normcase(os.path.realpath(root)).encode("utf-8")).hexdigest()[:16]
    return os.path.join(git_dir or tempfile.gettempdir(), LOCK_NAME % key)


def lock_file(handle):
    """An operating system lock, which the system drops when its process dies:
    a run that was killed leaves nothing to clean up. OSError when another
    process holds it. fcntl is imported here because the board loads this
    module on a Windows host, where there is none and no gate runs."""
    import fcntl
    fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)


def unlock_file(handle):
    import fcntl
    fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def owner_of(path):
    try:
        line = read_text(path)[0].strip()
    except OSError:
        return ""
    return " (%s)" % line if line else ""


def take_lock(path):
    """The open, locked file that keeps every other verification off the tree
    while it stays open; TreeBusy when another one holds it or it cannot be
    made. It never waits: a full run lasts minutes, and a silent wait is worse
    than a refusal that says who holds the tree."""
    try:
        handle = open(path, "a+b")
    except OSError as error:
        raise TreeBusy("no se puede crear el cerrojo de verificacion %s (%s)" % (path, error.strerror or error))
    try:
        lock_file(handle)
    except OSError:
        handle.close()
        raise TreeBusy("otra verificacion corre sobre este arbol y retiene su cerrojo%s: %s" % (owner_of(path), path))
    handle.seek(0)
    handle.truncate()
    handle.write(("pid %d, desde %s\n" % (os.getpid(), time.strftime("%Y-%m-%d %H:%M:%S"))).encode("utf-8"))
    handle.flush()
    return handle


def release_lock(handle):
    try:
        unlock_file(handle)
    finally:
        handle.close()

# ----------------------------------------------------------------- guards

def missing_guards(lines, guards):
    """A runner that exits 0 without printing every guard is not green: the
    guards are what tell a run that tested nothing from a run that passed."""
    return [guard for guard in guards if not any(guard in line for line in lines)]

# ----------------------------------------------------------------- verdict

def render_verdict(rows, date):
    text = ("# The verdict of the gates. GENERATED by verify.py on every FULL run; never\n"
            "# edited by hand. It is rewritten only when the verdict changes, so its date is\n"
            "# that of the last CHANGE, not of the last run.\n")
    text += "date\t%s\n" % date
    for label, verdict in rows:
        text += "gate\t%s\t%s\n" % (label, verdict)
    return text


def verdict_body(text):
    kept = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith("date\t"):
            continue
        kept.append(line)
    return "\n".join(kept)


def replace_patiently(source, target):
    for pause in REPLACE_PAUSES:
        try:
            os.replace(source, target)
            return
        except PermissionError:
            time.sleep(pause)
    os.replace(source, target)


def discard(temporary):
    if os.path.exists(temporary):
        os.remove(temporary)


def write_atomically(path, text):
    """A reader sees the old file or the new one, never half of one: the text
    goes to a temporary file in the same directory, which then replaces the
    target. A directory or a read-only target is refused, as opening it to
    write would be. The board has the same function; a test crosses the two
    copies."""
    if os.path.isdir(path):
        raise IsADirectoryError(errno.EISDIR, "es un directorio", path)
    if os.path.exists(path) and not os.access(path, os.W_OK):
        raise PermissionError(errno.EACCES, "es de solo lectura", path)
    folder = os.path.dirname(path) or "."
    os.makedirs(folder, exist_ok=True)
    handle, temporary = tempfile.mkstemp(dir=folder, prefix="." + os.path.basename(path) + ".", suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(text)
        # mkstemp creates the file private; the target keeps the mode it had.
        os.chmod(temporary, (os.stat(path).st_mode & 0o777) if os.path.exists(path) else 0o644)
        replace_patiently(temporary, path)
    except BaseException:
        discard(temporary)
        raise


def store_verdict(rows, root=ROOT):
    """Writes the verdict only when it CHANGED. 'changed' says whether it did;
    'error' is set when it changed and could not be written."""
    path = os.path.join(root, VERDICT_FILE)
    fresh = render_verdict(rows, time.strftime("%Y-%m-%d"))
    try:
        stored = read_text(path)[0] if os.path.exists(path) else ""
    except OSError:
        # Unreadable counts as different: the write below then fixes it or says why not.
        stored = ""
    if verdict_body(stored) == verdict_body(fresh):
        return {"changed": False, "error": ""}
    try:
        write_atomically(path, fresh)
    except OSError as error:
        return {"changed": True, "error": str(error)}
    return {"changed": True, "error": ""}

# ----------------------------------------------------------------- coordinated execution

def stack_dispatch(raw):
    """Classify a gate command for host-coordinated container execution:
    either a typed stack action ('@stack:<action>', optionally wrapped by a
    known guard adapter before '--') or an in-scaffold command."""
    try:
        tokens = shlex.split(raw)
    except ValueError:
        return {"executor": "scaffold", "action": "", "guard": None}
    if len(tokens) == 1 and tokens[0].startswith(STACK_ACTION_PREFIX):
        action = tokens[0][len(STACK_ACTION_PREFIX):]
        if STACK_ACTION_SHAPE.match(action):
            return {"executor": "stack", "action": action, "guard": None}
    if "--" in tokens:
        cut = tokens.index("--")
        tail = tokens[cut + 1:]
        head = tokens[:cut]
        if (len(tail) == 1 and tail[0].startswith(STACK_ACTION_PREFIX)
                and len(head) >= 2 and head[0] == PYTHON_TOKEN
                and head[1].replace("\\", "/") in KNOWN_GUARD_ADAPTERS):
            action = tail[0][len(STACK_ACTION_PREFIX):]
            if STACK_ACTION_SHAPE.match(action):
                return {"executor": "stack", "action": action,
                        "guard": {"adapter": head[1].replace("\\", "/"), "args": head[2:]}}
    return {"executor": "scaffold", "action": "", "guard": None}


def run_dir_of(root, run_id):
    if not RUN_ID_SHAPE.match(run_id):
        raise ValueError("run_id invalido: %s" % run_id)
    return os.path.join(root, RUNTIME_DIR, "runs", run_id)


def write_json_atomic(path, payload):
    write_atomically(path, json.dumps(payload, indent=2, sort_keys=True) + "\n")


def write_run_verdict(root, run_id, exit_code, rows, red, changed):
    if not run_id:
        return
    path = os.path.join(run_dir_of(root, run_id), "verdict.json")
    write_json_atomic(path, {
        "schemaVersion": 1,
        "runId": run_id,
        "status": "GREEN" if exit_code == 0 else "RED",
        "exitCode": exit_code,
        "changed": bool(changed),
        "red": list(red),
        "gates": [{"label": label, "verdict": verdict} for label, verdict in rows],
    })


def emit_plan(gates, filter_labels, guards, root, run_id):
    selected = [gate for gate in gates if not filter_labels or gate["label"] in filter_labels]
    steps = []
    for index, gate in enumerate(selected):
        dispatch = stack_dispatch(gate["raw"])
        steps.append({
            "index": index,
            "label": gate["label"],
            "harness": gate["harness"],
            "reference": gate["reference"],
            "budget": gate["budget"],
            "executor": dispatch["executor"],
            "action": dispatch["action"],
            "guard": dispatch["guard"],
        })
    payload = {
        "schemaVersion": 1,
        "runId": run_id,
        "filtered": bool(filter_labels),
        "filterLabels": list(filter_labels),
        "guards": list(guards),
        "steps": steps,
    }
    plan_path = os.path.join(run_dir_of(root, run_id), "plan.json")
    write_json_atomic(plan_path, payload)
    tsv_lines = []
    for step in steps:
        guard = step["guard"] or {}
        adapter = guard.get("adapter", "")
        gargs = " ".join(guard.get("args", []))
        tsv_lines.append("\t".join([
            str(step["index"]),
            step["executor"],
            step["action"] or "-",
            str(int(math.ceil(step["budget"]))),
            adapter or "-",
            gargs or "-",
            step["label"],
        ]))
    write_atomically(os.path.join(run_dir_of(root, run_id), "plan.tsv"), ("\n".join(tsv_lines) + "\n") if tsv_lines else "")
    print(json.dumps(payload, sort_keys=True))
    return 0


def run_planned_step(gates, root, run_id, step_index):
    plan_path = os.path.join(run_dir_of(root, run_id), "plan.json")
    try:
        plan_data = json.loads(read_text(plan_path)[0])
    except (OSError, ValueError) as error:
        print("RESULT: no se puede leer el plan de corrida %s: %s" % (run_id, error))
        return 2
    if plan_data.get("runId") != run_id:
        print("RESULT: el plan no corresponde a la corrida %s" % run_id)
        return 2
    steps = plan_data.get("steps", [])
    if step_index < 0 or step_index >= len(steps):
        print("RESULT: indice de paso fuera de rango: %d" % step_index)
        return 2
    step = steps[step_index]
    if step.get("executor") != "scaffold":
        print("RESULT: el paso %d (%s) pertenece al stack, no al andamio" % (step_index, step.get("label")))
        return 2
    by_label = {gate["label"]: gate for gate in gates}
    gate = by_label.get(step["label"])
    if gate is None:
        print("RESULT: puerta no encontrada en gates.txt: %s" % step["label"])
        return 2
    result = run_gate(gate["command"], gate["budget"], root)
    step_path = os.path.join(run_dir_of(root, run_id), "steps", "%d.json" % step_index)
    write_json_atomic(step_path, {
        "schemaVersion": 1,
        "runId": run_id,
        "index": step_index,
        "label": gate["label"],
        "timed_out": bool(result["timed_out"]),
        "code": result["code"],
        "lines": result["lines"],
        "seconds": result["seconds"],
        "budget": result["budget"],
        "kill": result["kill"],
    })
    return 0


def load_step_result(run_dir, idx, step):
    """Read a step result written either as steps/<idx>.json (by run_planned_step)
    or as steps/<idx>.meta + steps/<idx>.out (by the host launcher)."""
    json_path = os.path.join(run_dir, "steps", "%d.json" % idx)
    if os.path.isfile(json_path):
        return json.loads(read_text(json_path)[0]), ""
    meta_path = os.path.join(run_dir, "steps", "%d.meta" % idx)
    if not os.path.isfile(meta_path):
        return None, "falta el resultado del paso %d (%s)" % (idx, step["label"])
    meta = {}
    for raw in read_text(meta_path)[0].splitlines():
        if "=" in raw:
            k, v = raw.split("=", 1)
            meta[k.strip()] = v.strip()
    out_path = os.path.join(run_dir, "steps", "%d.out" % idx)
    lines = []
    if os.path.isfile(out_path):
        with open(out_path, "rb") as handle:
            text = handle.read().decode("utf-8", "replace")
        lines = [line.rstrip() for line in text.splitlines() if line.strip()]
    return {
        "schemaVersion": 1,
        "runId": meta.get("runId", ""),
        "index": int(meta.get("index", str(idx))) if meta.get("index", str(idx)).isdigit() else -1,
        "label": meta.get("label", ""),
        "timed_out": meta.get("timed_out", "false").lower() == "true",
        "code": int(meta["code"]) if meta.get("code", "").lstrip("-").isdigit() else 1,
        "seconds": float(meta["seconds"]) if meta.get("seconds") else 0.0,
        "budget": step["budget"],
        "lines": lines,
        "kill": None,
    }, ""


def finalize_run(gates, root, run_id):
    run_dir = run_dir_of(root, run_id)
    plan_path = os.path.join(run_dir, "plan.json")
    try:
        plan_data = json.loads(read_text(plan_path)[0])
    except (OSError, ValueError) as error:
        print("RESULT: no se puede leer el plan de corrida %s: %s" % (run_id, error))
        return 2
    if plan_data.get("runId") != run_id:
        print("RESULT: el plan no corresponde a la corrida %s" % run_id)
        return 2
    guards = plan_data.get("guards", [])
    filtered = bool(plan_data.get("filtered"))
    steps = plan_data.get("steps", [])
    red, rows = [], []
    for step in steps:
        idx = step["index"]
        try:
            result, missing_why = load_step_result(run_dir, idx, step)
        except (OSError, ValueError) as error:
            print("RESULT: resultado ilegible en el paso %d (%s): %s" % (idx, step["label"], error))
            write_run_verdict(root, run_id, 2, rows, red + [step["label"]], False)
            return 2
        if result is None:
            print("RESULT: %s para la corrida %s" % (missing_why, run_id))
            write_run_verdict(root, run_id, 2, rows, red + [step["label"]], False)
            return 2
        if result.get("runId") != run_id or result.get("label") != step["label"]:
            print("RESULT: resultado obsoleto o incoherente en el paso %d (%s)" % (idx, step["label"]))
            write_run_verdict(root, run_id, 2, rows, red + [step["label"]], False)
            return 2
        result.setdefault("lines", [])
        result.setdefault("seconds", 0.0)
        result.setdefault("budget", step["budget"])
        result.setdefault("timed_out", False)
        result.setdefault("kill", None)
        verdict = TIMEOUT if result["timed_out"] else (GREEN if result["code"] == 0 else RED)
        tail = "sin veredicto tras su tope de %gs" % result["budget"] if result["timed_out"] and not result["kill"] else last_line(result)
        if verdict == GREEN and step["harness"]:
            missing = missing_guards(result["lines"], guards)
            if missing:
                verdict, tail = RED, "salio 0 sin imprimir sus guardas: " + ", ".join(missing)
        print(report_line(step["label"], verdict, result, step["reference"], tail))
        rows.append((step["label"], verdict))
        if verdict != GREEN:
            red.append(step["label"])
            for line in failure_transcript(result["lines"]):
                print(line)
    stored = {"changed": False, "error": ""}
    if not filtered:
        stored = store_verdict(rows, root)
        if stored["error"]:
            print("WARNING: el veredicto cambio y no se pudo escribir %s (%s): los derivados citan el anterior" % (VERDICT_FILE, stored["error"]))
        elif stored["changed"]:
            if not refresh_derived(gates, root) and DERIVED_GATE not in red:
                red.append(DERIVED_GATE)
    refreshed = stored["changed"] and not stored["error"] and DERIVED_GATE not in red
    said = changed_result_line if refreshed else result_line
    print(said(len(rows), red))
    exit_code = 1 if red or stored["changed"] else 0
    write_run_verdict(root, run_id, exit_code, rows, red, stored["changed"])
    return exit_code

# ----------------------------------------------------------------- command line

def parse_args(argv):
    if argv in (["-h"], ["--help"]):
        return {"help": True, "labels": [], "error": "", "mode": "run", "run_id": "", "step_index": -1}
    if not argv:
        return {"help": False, "labels": [], "error": "", "mode": "run", "run_id": "", "step_index": -1}
    if argv[0] == "--emit-plan":
        if len(argv) < 2 or not RUN_ID_SHAPE.match(argv[1]):
            return {"help": False, "labels": [], "error": "--emit-plan necesita un run_id hexadecimal valido", "mode": "emit-plan", "run_id": "", "step_index": -1}
        rest = argv[2:]
        if rest and (rest[0] != "--" or len(rest) == 1):
            return {"help": False, "labels": [], "error": "argumentos no reconocidos: %s" % " ".join(rest), "mode": "emit-plan", "run_id": "", "step_index": -1}
        return {"help": False, "labels": rest[1:] if rest else [], "error": "", "mode": "emit-plan", "run_id": argv[1], "step_index": -1}
    if argv[0] == "--run-step":
        if len(argv) != 3 or not RUN_ID_SHAPE.match(argv[1]) or not argv[2].isdigit():
            return {"help": False, "labels": [], "error": "--run-step necesita <run_id> <indice>", "mode": "run-step", "run_id": "", "step_index": -1}
        return {"help": False, "labels": [], "error": "", "mode": "run-step", "run_id": argv[1], "step_index": int(argv[2])}
    if argv[0] == "--finalize":
        if len(argv) != 2 or not RUN_ID_SHAPE.match(argv[1]):
            return {"help": False, "labels": [], "error": "--finalize necesita un run_id hexadecimal valido", "mode": "finalize", "run_id": "", "step_index": -1}
        return {"help": False, "labels": [], "error": "", "mode": "finalize", "run_id": argv[1], "step_index": -1}
    if argv[0] == "--run-id":
        if len(argv) < 2 or not RUN_ID_SHAPE.match(argv[1]):
            return {"help": False, "labels": [], "error": "--run-id necesita un run_id hexadecimal valido", "mode": "run", "run_id": "", "step_index": -1}
        rest = argv[2:]
        if rest and (rest[0] != "--" or len(rest) == 1):
            return {"help": False, "labels": [], "error": "argumentos no reconocidos: %s" % " ".join(rest), "mode": "run", "run_id": "", "step_index": -1}
        return {"help": False, "labels": rest[1:] if rest else [], "error": "", "mode": "run", "run_id": argv[1], "step_index": -1}
    if argv[0] != "--" or len(argv) == 1:
        return {"help": False, "labels": [], "error": "argumentos no reconocidos: %s" % " ".join(argv), "mode": "run", "run_id": "", "step_index": -1}
    return {"help": False, "labels": argv[1:], "error": "", "mode": "run", "run_id": "", "step_index": -1}


def utf8_console():
    """Gate output quotes documents; a Windows console may not be UTF-8, and a
    quoted character must never turn a verdict into a crash."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def stop_on(number, frame):
    raise StopRequested(signal.Signals(number).name)


@contextlib.contextmanager
def stop_signals():
    """While the gates run, the stop signals this platform has take the Ctrl+C
    path; the handlers that were there come back afterwards."""
    previous = {}
    for name in STOP_SIGNALS:
        number = getattr(signal, name, None)
        if number is not None:
            previous[number] = signal.signal(number, stop_on)
    try:
        yield
    finally:
        for number, handler in previous.items():
            signal.signal(number, handler)


def run_all(gates, filter_labels, guards, root):
    red, rows = [], []
    for gate in gates:
        if filter_labels and gate["label"] not in filter_labels:
            continue
        result = run_gate(gate["command"], gate["budget"], root)
        verdict, tail = verdict_of(result), last_line(result)
        if verdict == GREEN and gate["harness"]:
            missing = missing_guards(result["lines"], guards)
            if missing:
                verdict, tail = RED, "salio 0 sin imprimir sus guardas: " + ", ".join(missing)
        print(report_line(gate["label"], verdict, result, gate["reference"], tail))
        rows.append((gate["label"], verdict))
        if verdict != GREEN:
            red.append(gate["label"])
            for line in failure_transcript(result["lines"]):
                print(line)
    return {"red": red, "rows": rows}


def refresh_derived(gates, root):
    for gate in gates:
        if gate["label"] == DERIVED_GATE:
            result = run_gate(gate["command"], gate["budget"], root)
            verdict = verdict_of(result)
            print(report_line(gate["label"] + " *", verdict, result, gate["reference"], last_line(result)))
            if verdict != GREEN:
                for line in failure_transcript(result["lines"]):
                    print(line)
            return verdict == GREEN
    print("WARNING: ninguna puerta se llama '%s': los derivados se quedan citando el veredicto anterior" % DERIVED_GATE)
    return True


def stop_said(stop):
    """What stopped a run and, when it stopped a gate, what killing that gate
    did: the words of the RESULT line of an interrupted run, here and in a
    tool that runs its steps through run_gate."""
    kill = getattr(stop, "kill", None)
    return "%s: %s" % (stop_reason(stop), kill_said(kill)) if kill else stop_reason(stop)


def interrupted_line(stop, stored):
    said = stop_said(stop)
    if stored["changed"] and not stored["error"]:
        return "RESULT: interrumpido (%s); el veredicto CAMBIO y ya se escribio, pero los derivados pueden citar el anterior: vuelve a correr" % said
    return "RESULT: interrumpido (%s); el veredicto no se escribe" % said


def run_and_store(gates, filter_labels, guards, root, run_id=""):
    stored = {"changed": False, "error": ""}
    try:
        outcome = run_all(gates, filter_labels, guards, root)
        if not filter_labels:
            stored = store_verdict(outcome["rows"], root)
            if stored["error"]:
                print("WARNING: el veredicto cambio y no se pudo escribir %s (%s): los derivados citan el anterior" % (VERDICT_FILE, stored["error"]))
            elif stored["changed"]:
                if not refresh_derived(gates, root) and DERIVED_GATE not in outcome["red"]:
                    outcome["red"].append(DERIVED_GATE)
    except KeyboardInterrupt as stop:
        print(interrupted_line(stop, stored))
        return INTERRUPTED_EXIT
    red = outcome["red"]
    refreshed = stored["changed"] and not stored["error"] and DERIVED_GATE not in red
    said = changed_result_line if refreshed else result_line
    print(said(len(outcome["rows"]), red))
    code = 1 if red or stored["changed"] else 0
    write_run_verdict(root, run_id, code, outcome["rows"], red, stored["changed"])
    return code


def result_line(count, red):
    """The last line of a run of `count` gates with the labels in `red` red,
    whose verdict did not change, or changed without its derivatives rendered
    again: the line a tool that runs verify.py reads its outcome from."""
    names = "" if not red else " -> " + ", ".join(red)
    return "RESULT: %d puertas, %d en rojo%s" % (count, len(red), names)


def changed_result_line(count, red):
    """result_line of a run whose verdict changed and whose derivatives were
    rendered again with it, which asks for another run."""
    return result_line(count, red) + "; el veredicto CAMBIO: los derivados se regeneraron con el nuevo, vuelve a correr"


def main(argv, root=ROOT):
    utf8_console()
    request = parse_args(argv)
    if request["help"] or request["error"]:
        print(USAGE)
        if request["help"]:
            return 0
        print("RESULT: %s; no se corrio ninguna puerta" % request["error"])
        return 2
    try:
        listing = read_gates(root)
    except GatesFileError as error:
        print("RESULT: %s" % error)
        return 1
    for warning in listing["warnings"]:
        print("WARNING: " + warning)
    gates, filter_labels = listing["gates"], request["labels"]
    labels = [gate["label"] for gate in gates]
    unknown = [label for label in filter_labels if label not in labels]
    if unknown:
        print("RESULT: etiquetas desconocidas -> %s (puertas: %s)" % (", ".join(unknown), ", ".join(labels)))
        return 1
    mode = request.get("mode", "run")
    run_id = request.get("run_id", "")
    if mode == "emit-plan":
        return emit_plan(gates, filter_labels, listing["guards"], root, run_id)
    unavailable = tree_problem()
    if unavailable:
        print("RESULT: %s" % unavailable)
        return 2
    if mode == "run-step":
        with stop_signals():
            return run_planned_step(gates, root, run_id, request["step_index"])
    if mode == "finalize":
        with stop_signals():
            return finalize_run(gates, root, run_id)
    stack_gates = [gate["label"] for gate in gates if (not filter_labels or gate["label"] in filter_labels) and stack_dispatch(gate["raw"])["executor"] == "stack"]
    if stack_gates:
        print("RESULT: estas puertas corren en el contenedor del stack (%s): lanza la verificacion mediante ./dev verify o .\\dev.cmd verify"
              % ", ".join(stack_gates))
        return 2
    lock = None
    if not (os.environ.get("DEV_HOST_LOCK") == "1" and run_id):
        try:
            lock = take_lock(lock_path(root, git_dir_of(root)))
        except TreeBusy as busy:
            print("RESULT: no se verifica -> %s" % busy)
            return REFUSED_EXIT
    try:
        with stop_signals():
            return run_and_store(gates, filter_labels, listing["guards"], root, run_id)
    finally:
        if lock is not None:
            release_lock(lock)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
