#!/usr/bin/env python3
"""Runs a test command of package:test, `flutter test` or `dart test`, that
writes the JSON report of its file reporter, and prints, from it, the three
guards that gates.txt declares (`#lesson-a-silent-suite-reads-as-green`).
Neither runner writes JUnit XML.

    python tools/guards/dart_test.py --report <file> -- <command ...>

The command names the same file in its reporter, as in
`flutter test --file-reporter json:build/reports/tests.json`. Before it runs,
the report a previous run left is removed, so none passes for this one: only a
file whose first event is the reporter's `start`; any other file there is
neither removed nor read as a report. A report path that is the root of the
repository, holds it, or is versioned is refused before anything is removed or
run, as junit.py refuses it. The command is joined again and runs through the
system's shell, from where the gate runs; it is bounded by the budget verify.py
gives the gate. Then the report is read, one JSON event per line:

- `guard registered`: the tests that started, the hidden ones out (the loading
  of a suite, setUpAll and tearDownAll), against the tests the root group of
  every suite declares, and at least one; every suite declares tests (a test
  file without any has no root group); and every line of the report is an
  event. A suite that does not load shows up as a visible test that the groups
  never declared. Only the root groups count: a nested group declares a part
  of its root's tests.
- `guard finished`: every test that started finished, none in `error` (it
  crashed or did not load instead of failing an assertion), and the report
  closes with the runner's `done` event. flutter test reports an expectation
  that fails inside testWidgets as an `error` too, so a widget test that
  fails turns this guard red as well: the verdict is red either way.
- `guard silent`: the report does not count the assertions of a test, so this
  is the weaker guard junit.py prints for a report that does not count them,
  and it says so: more than 0 tests ran and none failed. A test that checks
  nothing passes it.

The verdict is green only if the command exits 0, nothing failed or crashed
and the three guards hold. Requires Python 3.8+ and nothing else.
"""
import json
import os
import shlex
import subprocess
import sys

SEPARATOR = "--"
REPORT_FLAG = "--report"
CLEAN_ONLY_FLAG = "--clean-only"
CHECK_ONLY_FLAG = "--check-only"
EXIT_CODE_FLAG = "--exit-code"
USAGE = "uso: python tools/guards/dart_test.py --report <fichero> -- <comando ...>"
WEAKER = "debil: el informe no cuenta aserciones, asi que vale mas de 0 ejecutados y 0 fallidos"
START, DONE = "start", "done"
# From here to shell_line, junit.py's own, copied: a product whose only runner
# is Dart's carries this guard without junit.py. The board's suite fails when a
# copy stops matching its original.
GIT_SECONDS = 30
SHOWN = 5
GIT_LOCATION = ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY",
                "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_CEILING_DIRECTORIES", "GIT_DISCOVERY_ACROSS_FILESYSTEM",
                "GIT_NAMESPACE", "GIT_PREFIX")


def tracked_under(path):
    """The files git versions under a path, [] where git cannot say (no git,
    no repository): then only reports are ever removed, which is still safe."""
    environment = {key: value for key, value in os.environ.items() if key not in GIT_LOCATION}
    try:
        done = subprocess.run(["git", "ls-files", "-z", "--", path], env=environment, stdin=subprocess.DEVNULL, capture_output=True, timeout=GIT_SECONDS)
    except (OSError, subprocess.TimeoutExpired):
        return []
    return [name for name in done.stdout.decode("utf-8", "replace").split("\0") if name] if done.returncode == 0 else []


def unsafe_report_path(path, here, tracked):
    """Why a report path must not be emptied, or '' when it may: the root of
    the repository (where the gate runs) or a folder that holds it, or one
    with versioned files. `tracked` lists what git versions under a path."""
    full, root = os.path.normcase(os.path.abspath(path)), os.path.normcase(os.path.abspath(here))
    if full == root or root.startswith(full.rstrip(os.sep) + os.sep):
        return "'%s' es la raiz del repositorio o la contiene: los informes viven en su propia carpeta" % path
    versioned = tracked(path)
    if versioned:
        more = "" if len(versioned) <= SHOWN else " y %d mas" % (len(versioned) - SHOWN)
        return "'%s' tiene ficheros versionados (%s%s): un informe no se versiona, y vaciar esa ruta los borraria" % (path, ", ".join(versioned[:SHOWN]), more)
    return ""


def shell_line(command):
    return subprocess.list2cmdline(command) if os.name == "nt" else " ".join(shlex.quote(word) for word in command)


def parse_args(argv):
    """The report path, mode ('run', 'clean', or 'check'), and the command, or an error in words."""
    if SEPARATOR not in argv and CLEAN_ONLY_FLAG not in argv and CHECK_ONLY_FLAG not in argv:
        return {"report": "", "command": [], "mode": "run", "exit_code": 0, "error": "falta '%s' antes del comando" % SEPARATOR}
    if SEPARATOR in argv:
        cut = argv.index(SEPARATOR)
        options, command = argv[:cut], argv[cut + 1:]
    else:
        options, command = list(argv), []
    report, mode, exit_code, has_exit = "", "run", 0, False
    while options:
        if options[0] == CLEAN_ONLY_FLAG:
            if mode != "run":
                return {"report": "", "command": [], "mode": "run", "exit_code": 0, "error": "no se pueden combinar %s y %s" % (CLEAN_ONLY_FLAG, CHECK_ONLY_FLAG)}
            mode, options = "clean", options[1:]
            continue
        if options[0] == CHECK_ONLY_FLAG:
            if mode != "run":
                return {"report": "", "command": [], "mode": "run", "exit_code": 0, "error": "no se pueden combinar %s y %s" % (CLEAN_ONLY_FLAG, CHECK_ONLY_FLAG)}
            mode, options = "check", options[1:]
            continue
        if options[0] == EXIT_CODE_FLAG:
            if len(options) < 2 or not options[1].lstrip("-").isdigit():
                return {"report": "", "command": [], "mode": "run", "exit_code": 0, "error": "%s necesita un codigo de salida entero" % EXIT_CODE_FLAG}
            exit_code, has_exit, options = int(options[1]), True, options[2:]
            continue
        if options[0] == REPORT_FLAG and len(options) >= 2 and not report:
            report, options = options[1], options[2:]
            continue
        return {"report": "", "command": [], "mode": "run", "exit_code": 0, "error": "hacen falta un %s <fichero> y un comando" % REPORT_FLAG}
    if mode == "run":
        if SEPARATOR not in argv:
            return {"report": "", "command": [], "mode": "run", "exit_code": 0, "error": "falta '%s' antes del comando" % SEPARATOR}
        if not report or not command or has_exit:
            return {"report": "", "command": [], "mode": "run", "exit_code": 0, "error": "hacen falta un %s <fichero> y un comando" % REPORT_FLAG}
    else:
        if not report or command or (mode == "clean" and has_exit):
            return {"report": "", "command": [], "mode": "run", "exit_code": 0, "error": "hacen falta un %s <fichero> valido" % REPORT_FLAG}
    return {"report": report, "command": command, "mode": mode, "exit_code": exit_code, "error": ""}


def read_events(text):
    """The events of a report, one JSON object per line, and what could not
    be read as one."""
    events, problems = [], []
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except ValueError:
            problems.append("la linea %d del informe no es JSON" % number)
            continue
        if not isinstance(event, dict) or not isinstance(event.get("type"), str):
            problems.append("la linea %d del informe no es un evento" % number)
            continue
        events.append(event)
    return events, problems


def is_report(path):
    """Whether a file is a report of the JSON reporter: its first event is the
    runner's `start`, with the protocol version."""
    try:
        with open(path, "rb") as handle:
            first = handle.readline().decode("utf-8", "replace")
    except OSError:
        return False
    events, _ = read_events(first)
    return bool(events) and events[0]["type"] == START and "protocolVersion" in events[0]


def counts_of(events):
    """What the events of a report say, by test id."""
    declared, started, finished, suites, declaring = 0, {}, {}, set(), set()
    for event in events:
        kind = event["type"]
        if kind == "suite" and isinstance(event.get("suite"), dict):
            suites.add(event["suite"].get("id"))
        elif kind == "group" and isinstance(event.get("group"), dict) and event["group"].get("parentID") is None:
            count = event["group"].get("testCount")
            declared += count if isinstance(count, int) else 0
            declaring.add(event["group"].get("suiteID"))
        elif kind == "testStart" and isinstance(event.get("test"), dict):
            started[event["test"].get("id")] = event["test"].get("name", "")
        elif kind == "testDone":
            finished[event.get("testID")] = event
    visible = [test for test in started if not finished.get(test, {}).get("hidden")]
    done = [finished[test] for test in visible if test in finished]
    ran = [event for event in done if not event.get("skipped")]
    return {"declared": declared, "started": len(visible), "unfinished": len(visible) - len(done),
            "crashed": sum(1 for event in done if event.get("result") == "error"),
            "failed": sum(1 for event in done if event.get("result") == "failure"),
            "ran": len(ran), "closed": any(event["type"] == DONE for event in events), "empty": len(suites - declaring)}


def guard_lines(counts, problems):
    """The three guards by their canonical names, [PASS] or [FAIL], and whether all hold."""
    registered = counts["started"] > 0 and counts["started"] == counts["declared"] and counts["empty"] == 0 and not problems
    finished = counts["crashed"] == 0 and counts["unfinished"] == 0 and counts["closed"] and not problems
    silent = counts["ran"] > 0 and counts["failed"] == 0
    lines = ["[%s] guard registered: %d arrancados, %d declarados por los grupos de sus suites, %d suites sin ningun test"
             % ("PASS" if registered else "FAIL", counts["started"], counts["declared"], counts["empty"]),
             "[%s] guard finished: %d con error, %d sin terminar%s" % ("PASS" if finished else "FAIL", counts["crashed"], counts["unfinished"],
                                                                     "" if counts["closed"] else ", y el informe no llega al final del runner"),
             "[%s] guard silent: %d ejecutados, %d fallidos (%s)" % ("PASS" if silent else "FAIL", counts["ran"], counts["failed"], WEAKER)]
    return {"lines": lines, "hold": registered and finished and silent}


def main(argv):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    request = parse_args(argv)
    if request["error"]:
        print(USAGE)
        print("RESULT: %s" % request["error"])
        return 2
    report = request["report"]
    if request["mode"] in ("run", "clean"):
        unsafe = unsafe_report_path(report, os.getcwd(), tracked_under)
        if not unsafe and os.path.isdir(report):
            unsafe = "'%s' es un directorio: el informe de este runner es un fichero" % report
        if unsafe:
            print(unsafe)
            print("RESULT: la ruta del informe no se puede vaciar; no se borro ni se corrio nada")
            return 2
        if os.path.isfile(report) and is_report(report):
            os.remove(report)
        if request["mode"] == "clean":
            return 0
    sys.stdout.flush()
    if request["mode"] == "run":
        code = subprocess.run(shell_line(request["command"]), shell=True, stdin=subprocess.DEVNULL).returncode
    else:
        code = request["exit_code"]
    events, problems = [], []
    if not os.path.isfile(report):
        problems.append("el comando no escribio el informe %s" % report)
    elif not is_report(report):
        problems.append("%s no es un informe del reporter JSON: su primer evento no es el '%s' con la version del protocolo" % (report, START))
    else:
        with open(report, "rb") as handle:
            events, problems = read_events(handle.read().decode("utf-8", "replace"))
    counts = counts_of(events)
    for problem in problems:
        print(problem)
    guards = guard_lines(counts, problems)
    for line in guards["lines"]:
        print(line)
    print("RESULT: %d tests, %d fallidos, %d con error, el comando salio con %d" % (counts["started"], counts["failed"], counts["crashed"], code))
    # guard silent holds only with no test failed.
    return 0 if code == 0 and guards["hold"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
