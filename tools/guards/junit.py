#!/usr/bin/env python3
"""Runs a test command that writes JUnit XML reports and prints, from them, the
three guards that gates.txt declares (`#lesson-a-silent-suite-reads-as-green`).
It is the adapter of any runner that writes that format: Gradle, Maven
Surefire, pytest (--junitxml), Vitest and Jest (with a junit reporter), Karma
(with karma-junit-reporter).

    python tools/guards/junit.py [--forbid-skipped] [--forbid-repeated] [--require-assertions] --report <file or directory> [--report ...] -- <command ...>

Before the command runs, the reports a previous run left are removed, so none
passes for this one: the XML files whose root is a test suite, the named file
or those under the named directory; any other XML there (a pom.xml, a
manifest) is neither removed nor read. A report path that is the root of the
repository, holds it, or holds versioned files is refused before anything is
removed or run: a report is not versioned, and a typo there would delete the
repository's files on every run. The command is joined again and runs through
the system's shell, from where the gate runs; it is bounded by the budget
verify.py gives the gate. Then every report is read:

- `guard registered`: the test cases the reports list against the tests their
  suites declare, and at least one. Where a suite does not declare its total
  there is nothing to compare, and the weaker guard is printed as such: at
  least one test case is listed.
- `guard finished`: no test case ended in <error>: it crashed instead of
  failing an assertion.
- `guard silent`: where the report counts the assertions of each test case (an
  `assertions` attribute), every one that ran made one. Where it does not, and
  most runners do not, the weaker guard the owner accepted is printed as such:
  more than 0 tests ran and none failed.

The verdict is green only if the command exits 0, nothing failed or crashed
and the three guards hold. A skipped test case (a <skipped> element) is
listed and does not run: beside cases that ran it changes nothing, and a
report whose every case is skipped fails `guard silent`, since none ran. With
`--forbid-skipped`, which a gate row opts into, any skipped case makes the
verdict red and the skipped cases are named: Vitest writes one for it.skip,
describe.skip, it.todo, ctx.skip and a skip in the options object. With
`--forbid-repeated`, which a row opts into when its runner gives every case a
name of its own, a case that repeats the class and the name of another one of
its suite makes the verdict red and is named; without it such cases are read
as any other, because some runners write them by design (Vitest and Jest, for
the rows of an it.each whose title does not use them). With
`--require-assertions`, which a row opts into when its runner writes both, no
guard is read in its weaker form: a report that does not count assertions, or
a suite that does not declare its total, makes the verdict red. Requires
Python 3.8+ and nothing else.
"""
import os
import shlex
import subprocess
import sys
import xml.etree.ElementTree as ElementTree

SEPARATOR = "--"
REPORT_FLAG = "--report"
FORBID_SKIPPED_FLAG = "--forbid-skipped"
FORBID_REPEATED_FLAG = "--forbid-repeated"
REQUIRE_ASSERTIONS_FLAG = "--require-assertions"
# What a row opts into, by the name the request gives it.
SWITCHES = {FORBID_SKIPPED_FLAG: "forbid_skipped", FORBID_REPEATED_FLAG: "forbid_repeated", REQUIRE_ASSERTIONS_FLAG: "require_assertions"}
CLEAN_ONLY_FLAG = "--clean-only"
CHECK_ONLY_FLAG = "--check-only"
EXIT_CODE_FLAG = "--exit-code"
USAGE = "uso: python tools/guards/junit.py [--forbid-skipped] [--forbid-repeated] [--require-assertions] --report <fichero o directorio> [--report ...] -- <comando ...>"
WEAKER = "debil: el informe no cuenta aserciones, asi que vale mas de 0 ejecutados y 0 fallidos"
# The root elements of a JUnit XML report, with any namespace dropped.
REPORT_ROOTS = ("testsuite", "testsuites")
GIT_SECONDS = 30
SHOWN = 5


def refused_request(error):
    return {"reports": [], "command": [], **dict.fromkeys(SWITCHES.values(), False), "mode": "run", "exit_code": 0, "error": error}


def parse_args(argv):
    """The report paths, what the row opts into (SWITCHES), the mode ('run',
    'clean' or 'check') and the command, or an error in words."""
    if SEPARATOR not in argv and CLEAN_ONLY_FLAG not in argv and CHECK_ONLY_FLAG not in argv:
        return refused_request("falta '%s' antes del comando" % SEPARATOR)
    if SEPARATOR in argv:
        cut = argv.index(SEPARATOR)
        options, command = argv[:cut], argv[cut + 1:]
    else:
        options, command = list(argv), []
    reports, switches, mode, exit_code, has_exit = [], dict.fromkeys(SWITCHES.values(), False), "run", 0, False
    while options:
        if options[0] in SWITCHES:
            switches[SWITCHES[options[0]]], options = True, options[1:]
            continue
        if options[0] == CLEAN_ONLY_FLAG:
            if mode != "run":
                return refused_request("no se pueden combinar %s y %s" % (CLEAN_ONLY_FLAG, CHECK_ONLY_FLAG))
            mode, options = "clean", options[1:]
            continue
        if options[0] == CHECK_ONLY_FLAG:
            if mode != "run":
                return refused_request("no se pueden combinar %s y %s" % (CLEAN_ONLY_FLAG, CHECK_ONLY_FLAG))
            mode, options = "check", options[1:]
            continue
        if options[0] == EXIT_CODE_FLAG:
            if len(options) < 2 or not options[1].lstrip("-").isdigit():
                return refused_request("%s necesita un codigo de salida entero" % EXIT_CODE_FLAG)
            exit_code, has_exit, options = int(options[1]), True, options[2:]
            continue
        if options[0] != REPORT_FLAG or len(options) < 2:
            return refused_request("argumento no reconocido: %s" % options[0])
        reports.append(options[1])
        options = options[2:]
    if mode == "run":
        if SEPARATOR not in argv:
            return refused_request("falta '%s' antes del comando" % SEPARATOR)
        if not reports or not command:
            return refused_request("hacen falta al menos un %s y un comando" % REPORT_FLAG)
        if has_exit:
            return refused_request("%s solo se usa con %s" % (EXIT_CODE_FLAG, CHECK_ONLY_FLAG))
    else:
        if command:
            return refused_request("%s no admite comando despues de '%s'" % (CLEAN_ONLY_FLAG if mode == "clean" else CHECK_ONLY_FLAG, SEPARATOR))
        if not reports:
            return refused_request("hace falta al menos un %s" % REPORT_FLAG)
        if mode == "clean" and has_exit:
            return refused_request("%s solo se usa con %s" % (EXIT_CODE_FLAG, CHECK_ONLY_FLAG))
    return {"reports": reports, "command": command, **switches, "mode": mode, "exit_code": exit_code, "error": ""}


def root_tag(path):
    """The tag of an XML file's root element without its namespace, or ''
    when it does not open as XML. Only the start is read, so a report that a
    crash cut short still names its root."""
    try:
        with open(path, "rb") as handle:
            for _, element in ElementTree.iterparse(handle, events=("start",)):
                return element.tag.rsplit("}", 1)[-1]
    except (ElementTree.ParseError, OSError):
        return ""
    return ""


def is_report(path):
    return root_tag(path) in REPORT_ROOTS


def report_files(path):
    """The reports a report path names: the file itself, or the .xml files
    under the directory whose root is a test suite."""
    if os.path.isfile(path):
        return [path]
    found = []
    for folder, _, names in os.walk(path):
        found += [os.path.join(folder, name) for name in sorted(names) if name.endswith(".xml") and is_report(os.path.join(folder, name))]
    return sorted(found)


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


def case_name(case):
    """A test case as a person finds it: its class or file, when the report
    gives one, and its name."""
    classname, name = case.get("classname", ""), case.get("name", "")
    return "%s > %s" % (classname, name) if classname else name


def counts_of(texts):
    """What a set of JUnit XML reports say. A suite's 'tests' counts as
    declared only in the suites that hold test cases themselves, so a nested
    report is not counted twice. 'skipped_cases' names the skipped ones,
    'repeated_cases' the ones that repeat the class and the name of another
    case of their suite, and 'problems' what could not be read."""
    counts = {"listed": 0, "declared": 0, "declares": True, "failed": 0, "crashed": 0, "skipped": 0, "skipped_cases": [], "repeated_cases": [],
              "ran": 0, "with_checks": 0, "counts_checks": True, "problems": []}
    for name, text in texts:
        try:
            root = ElementTree.fromstring(text)
        except ElementTree.ParseError as error:
            counts["problems"].append("%s no es XML: %s" % (name, error))
            continue
        tag = root.tag.rsplit("}", 1)[-1]
        if tag not in REPORT_ROOTS:
            counts["problems"].append("%s no es un informe JUnit: su raiz es <%s>, no <%s>" % (name, tag, "> ni <".join(REPORT_ROOTS)))
            continue
        for suite in root.iter("testsuite"):
            cases = suite.findall("testcase")
            if not cases:
                continue
            if suite.get("tests", "").isascii() and suite.get("tests", "").isdigit():
                counts["declared"] += int(suite.get("tests"))
            else:
                counts["declares"] = False
            suite_identities = set()
            suite_failed = suite_crashed = suite_skipped = 0
            for case in cases:
                tc_name = case.get("name", "")
                identity = (case.get("classname", ""), tc_name)
                if not tc_name.strip():
                    counts["problems"].append("%s contiene un testcase sin nombre" % name)
                elif identity in suite_identities:
                    counts["repeated_cases"].append(case_name(case))
                else:
                    suite_identities.add(identity)
                if case.find("skipped") is not None:
                    suite_skipped += 1
                else:
                    if case.find("failure") is not None:
                        suite_failed += 1
                    if case.find("error") is not None:
                        suite_crashed += 1
            for attr, actual, label in (("errors", suite_crashed, "errores"),
                                        ("failures", suite_failed, "fallos"),
                                        ("skipped", suite_skipped, "saltados")):
                raw_attr = suite.get(attr)
                if raw_attr is not None:
                    if not raw_attr.isascii() or not raw_attr.isdigit():
                        counts["problems"].append("%s declara %s='%s' no numerico en testsuite" % (name, attr, raw_attr))
                    elif int(raw_attr) > actual:
                        counts["problems"].append("%s declara %s %s en testsuite pero solo %d en testcase" % (name, raw_attr, label, actual))
        for case in root.iter("testcase"):
            counts["listed"] += 1
            if case.find("skipped") is not None:
                counts["skipped"] += 1
                counts["skipped_cases"].append(case_name(case))
                continue
            counts["ran"] += 1
            counts["failed"] += 1 if case.find("failure") is not None else 0
            counts["crashed"] += 1 if case.find("error") is not None else 0
            checks = case.get("assertions", "")
            if not checks.isascii() or not checks.isdigit():
                counts["counts_checks"] = False
            elif int(checks) > 0:
                counts["with_checks"] += 1
    return counts


def guard_lines(counts, require_assertions=False):
    """The three guards by their canonical names, [PASS] or [FAIL], and whether all hold."""
    declared = counts["declared"] if counts["declares"] else counts["listed"]
    registered = counts["listed"] > 0 and counts["listed"] == declared and not counts["problems"]
    untold = "" if counts["declares"] else " (no declaran su total)"
    if require_assertions and not counts["declares"]:
        registered, untold = False, " (no declaran su total, y %s no admite guarda debil)" % REQUIRE_ASSERTIONS_FLAG
    finished = counts["crashed"] == 0 and not counts["problems"]
    if not counts["ran"]:
        silent, said = False, "0 ejecutados: no corrio ningun test"
    elif counts["counts_checks"]:
        silent = counts["with_checks"] == counts["ran"] and not counts["problems"]
        said = "%d ejecutados, %d con al menos una asercion" % (counts["ran"], counts["with_checks"])
    elif require_assertions:
        silent = False
        said = "%d ejecutados, faltan cuentas de aserciones (%s no admite guarda debil)" % (counts["ran"], REQUIRE_ASSERTIONS_FLAG)
    else:
        silent = counts["failed"] == 0
        said = "%d ejecutados, %d fallidos (%s)" % (counts["ran"], counts["failed"], WEAKER)
    lines = ["[%s] guard registered: %d en los informes, %d declarados por sus suites%s"
             % ("PASS" if registered else "FAIL", counts["listed"], declared, untold),
             "[%s] guard finished: %d con error" % ("PASS" if finished else "FAIL", counts["crashed"]),
             "[%s] guard silent: %s" % ("PASS" if silent else "FAIL", said)]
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
    if request["mode"] in ("run", "clean"):
        unsafe = [why for why in (unsafe_report_path(path, os.getcwd(), tracked_under) for path in request["reports"]) if why]
        if unsafe:
            for why in unsafe:
                print(why)
            print("RESULT: una ruta de informes no se puede vaciar; no se borro ni se corrio nada")
            return 2
        for path in request["reports"]:
            for stale in report_files(path) if os.path.exists(path) else []:
                if is_report(stale):
                    os.remove(stale)
        if request["mode"] == "clean":
            return 0
    sys.stdout.flush()
    if request["mode"] == "run":
        code = subprocess.run(shell_line(request["command"]), shell=True, stdin=subprocess.DEVNULL).returncode
    else:
        code = request["exit_code"]
    texts = []
    for path in request["reports"]:
        for file in report_files(path) if os.path.exists(path) else []:
            with open(file, "rb") as handle:
                texts.append((file, handle.read()))
    counts = counts_of(texts)
    if not texts:
        counts["problems"].append("el comando no escribio ningun informe en %s" % ", ".join(request["reports"]))
    for problem in counts["problems"]:
        print(problem)
    guards = guard_lines(counts, require_assertions=request["require_assertions"])
    for line in guards["lines"]:
        print(line)
    said, refused = "", False
    for flag, cases, what in ((FORBID_SKIPPED_FLAG, counts["skipped_cases"], "saltados"), (FORBID_REPEATED_FLAG, counts["repeated_cases"], "repetidos")):
        forbidden = cases if request[SWITCHES[flag]] else []
        if forbidden:
            more = "" if len(forbidden) <= SHOWN else " y %d mas" % (len(forbidden) - SHOWN)
            print("%s: %d tests %s, y no se admite ninguno: %s%s" % (flag, len(forbidden), what, ", ".join(forbidden[:SHOWN]), more))
            said += ", %d %s que %s no admite" % (len(forbidden), what, flag)
            refused = True
    print("RESULT: %d tests, %d fallidos, %d con error%s, el comando salio con %d" % (counts["listed"], counts["failed"], counts["crashed"], said, code))
    return 0 if code == 0 and guards["hold"] and counts["failed"] == 0 and not refused else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
