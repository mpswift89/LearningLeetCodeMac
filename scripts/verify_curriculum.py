#!/usr/bin/env python3
"""Verification gate for the shipped curriculum. Exit code 0 means everything passed.

Reads only Resources/. Every solution runs in a child process through
Resources/Python/harness.py, exactly as the app runs learner code.
Usage: verify_curriculum.py [--partial]   (--partial: check whatever files exist, while authoring)
"""
import concurrent.futures
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "Resources"
HARNESS = RES / "Python" / "harness.py"
TIMEOUT = 5
PLACEHOLDER = re.compile(r"\b(TODO|TBD|FIXME|XXX|lorem ipsum|placeholder|coming soon|fill this in)\b", re.I)
TEXT = (str,)
SCHEMA = {
    "day": int, "id": int, "slug": str, "title": str, "difficulty": str, "category": str, "leetcodeURL": str,
    "premium": bool, "prerequisites": list, "estimatedMinutes": int,
    "pythonConcepts": {"badge": str, "toolOfTheDay": str, "warmupCode": str, "expectedWarmupOutput": str},
    "statement": {"description": str, "constraints": list, "examples": list,
                  "edgeCaseQuiz": {"question": str, "choices": list, "answer": int, "rationale": str}},
    "visualizer": {"title": str, "frames": list},
    "starterCode": {"independent": str, "guided": str, "blanks": list},
    "hints": list, "solutions": {"optimal": str, "comparison": str},
    "complexity": {"time": str, "space": str, "rationale": str, "distractors": list},
    "takeaway": str, "tests": {"spec": dict, "visible": list, "hidden": list},
}
PANELS = {"array": "values", "map": None, "set": None, "stack": None, "queue": None, "heap": None, "callStack": None,
          "vars": "entries", "linkedList": None, "tree": None, "graph": "nodes", "grid": "rows", "intervals": None, "bits": "rows"}
problems_found = []


def fail(where, message):
    problems_found.append("%s: %s" % (where, message))


def check(condition, where, message):
    if not condition:
        fail(where, message)
    return condition


def run_harness(payload, timeout=TIMEOUT):
    """Launch the harness the way PythonRunnerService does. Returns (events, seconds)."""
    payload = dict(payload, nonce="@verify@")
    started = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="py150-verify-") as folder:
        process = subprocess.Popen([sys.executable, "-I", "-B", "-X", "utf8", str(HARNESS)], cwd=folder,
                                   stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            out, _ = process.communicate(json.dumps(payload).encode(), timeout)
        except subprocess.TimeoutExpired:
            process.terminate()
            out, _ = process.communicate()
    events = [json.loads(l[8:]) for l in out.decode("utf-8", "replace").splitlines() if l.startswith("@verify@")]
    return events, time.perf_counter() - started


def script_output(code):
    events, _ = run_harness({"mode": "script", "code": code})
    event = next((e for e in events if e["event"] == "script"), None)
    if event is None or event["error"]:
        return None, (event or {}).get("error")
    return event["stdout"], None


def passed_tests(code, tests, cases):
    events, seconds = run_harness({"mode": "test", "code": code, "spec": tests["spec"], "tests": cases})
    results = [e for e in events if e["event"] == "result"]
    detail = next((e for e in results if not e["passed"]), None) or next((e for e in events if e["event"] in ("loadError", "timeout")), None)
    return sum(e["passed"] for e in results), seconds, detail


def check_shape(value, schema, where):
    for key, kind in schema.items():
        if not check(key in value, where, "missing field " + key):
            continue
        item = value[key]
        if isinstance(kind, dict):
            if check(isinstance(item, dict), where, key + " must be an object"):
                check_shape(item, kind, where + "." + key)
        else:
            check(isinstance(item, kind), where, "%s must be %s" % (key, kind.__name__))
            if kind is str:
                check(item.strip(), where, key + " is empty")


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from strings(v)


def check_quiz(quiz, where, least=3):
    check(len(quiz["choices"]) >= least, where, "quiz needs %d choices" % least)
    check(len(set(quiz["choices"])) == len(quiz["choices"]), where, "quiz has repeated choices")
    check(0 <= quiz["answer"] < len(quiz["choices"]), where, "quiz answer is out of range")


def check_visual(visual, where):
    frames = visual["frames"]
    check(3 <= len(frames) <= 60, where, "visualizer has %d frames" % len(frames))
    captions = [f["caption"] for f in frames]
    check(len(set(captions)) >= min(3, len(captions)), where, "visualizer captions repeat")
    for number, frame in enumerate(frames, 1):
        spot = "%s frame %d" % (where, number)
        check(len(frame["caption"]) > 15 and len(frame["caption"]) < 330, spot, "caption length %d" % len(frame["caption"]))
        check(1 <= len(frame["panels"]) <= 6, spot, "%d panels" % len(frame["panels"]))
        for panel in frame["panels"]:
            if not check(panel["type"] in PANELS, spot, "unknown panel " + panel["type"]):
                continue
            needed = PANELS[panel["type"]]
            check(needed is None or needed in panel or panel["type"] == "vars", spot, "%s panel lacks %s" % (panel["type"], needed))
            size = len(panel.get("values", panel.get("nodes", [])))
            if panel["type"] != "bits":
                for index in panel.get("active", []) + panel.get("done", []) + [p["index"] for p in panel.get("pointers", [])]:
                    check(0 <= index < size, spot, "index %d outside %s" % (index, panel["type"]))
            for edge in panel.get("edges", []):
                check(0 <= edge["from"] < size and 0 <= edge["to"] < size, spot, "edge outside the nodes")


def too_big(value):
    """Integers outside 64 bits lose digits when the Swift app passes tests to Python."""
    if isinstance(value, bool):
        return False
    if isinstance(value, int):
        return not -2**63 <= value < 2**63
    if isinstance(value, dict):
        value = list(value.values())
    return isinstance(value, list) and any(too_big(v) for v in value)


def check_problem(p, listed, day_of):
    where = "Day %s #%s" % (p.get("day"), p.get("id"))
    before = len(problems_found)
    check_shape(p, SCHEMA, where)
    if len(problems_found) > before:
        return
    for field in ("slug", "title", "difficulty", "category"):
        check(p[field] == listed[field], where, "%s differs from the verified list" % field)
    check(p["day"] == listed["day"], where, "wrong day")
    check(p["leetcodeURL"] == "https://leetcode.com/problems/%s/" % p["slug"], where, "wrong URL")
    check(10 <= p["estimatedMinutes"] <= 60, where, "estimatedMinutes out of range")
    check(p["prerequisites"], where, "no prerequisites listed")
    for need in p["prerequisites"]:
        if need.isdigit():
            check(day_of.get(int(need), 999) < p["day"], where, "prerequisite %s is not an earlier day" % need)
    check(not too_big(p["tests"]), where, "a test uses an integer beyond 64 bits")
    for s in strings(p):
        found = PLACEHOLDER.search(s)
        check(not found, where, "placeholder text %r" % (found and found.group(0)))
    check(len(p["statement"]["description"]) > 60, where, "description is too short")
    check(len(p["statement"]["constraints"]) >= 1, where, "no constraints")
    check(len(p["statement"]["examples"]) == len(p["tests"]["visible"]), where, "examples and visible tests differ")
    check(all(e.get("explanation") for e in p["statement"]["examples"]), where, "example without explanation")
    check_quiz(p["statement"]["edgeCaseQuiz"], where)
    check(len(p["hints"]) == 4 and all(len(h.strip()) > 40 for h in p["hints"]), where, "needs 4 real hints")
    check("```" not in p["hints"][0], where, "hint 1 must not contain code")
    check("```" in p["hints"][2] and "```python" in p["hints"][3], where, "hints 3 and 4 need code blocks")
    right = (p["complexity"]["time"], p["complexity"]["space"])
    wrong = [(d["time"], d["space"]) for d in p["complexity"]["distractors"]]
    check(len(wrong) == 3 and len(set(wrong)) == 3 and right not in wrong, where, "needs 3 different wrong complexities")
    visible, hidden = p["tests"]["visible"], p["tests"]["hidden"]
    check(2 <= len(visible) <= 3, where, "%d visible tests" % len(visible))
    check(5 <= len(hidden) <= 10, where, "%d hidden tests" % len(hidden))
    for t in visible + hidden:
        check(("args" in t) != ("argsExpr" in t), where, t["name"] + ": needs exactly one of args/argsExpr")
        check(("expected" in t) != ("expectedHash" in t), where, t["name"] + ": needs exactly one expected value")
    names = [t["name"] for t in visible + hidden]
    check(len(set(names)) == len(names), where, "test names repeat")
    check_visual(p["visualizer"], where)

    guided, blanks = p["starterCode"]["guided"], p["starterCode"]["blanks"]
    check(guided.count("____") == len(blanks) >= 1, where, "blank count mismatch")
    filled = guided
    for b in blanks:
        check(len(b["nudge"]) > 5, where, "nudge too short")
        filled = filled.replace("____", b["answer"], 1)
    out, error = script_output(p["pythonConcepts"]["warmupCode"])
    check(out == p["pythonConcepts"]["expectedWarmupOutput"], where, "warm-up printed %r %s" % (out, error))
    tests = visible + hidden
    total = len(tests)
    ok, seconds, detail = passed_tests(p["solutions"]["optimal"], p["tests"], tests)
    good = check(ok == total, where, "optimal passed %d/%d: %s" % (ok, total, detail))
    check(seconds < TIMEOUT * 0.7, where, "optimal needs %.1fs, too close to the %ds limit" % (seconds, TIMEOUT))
    ok, _, detail = passed_tests(filled, p["tests"], tests)
    check(ok == total, where, "guided template with blanks filled passed %d/%d: %s" % (ok, total, detail))
    ok, _, _ = passed_tests(p["starterCode"]["independent"], p["tests"], tests)
    check(ok < total, where, "the empty starter code passes every test, so the tests prove nothing")
    if p["solutions"].get("bruteForce"):
        ok, _, detail = passed_tests(p["solutions"]["bruteForce"], p["tests"], visible)
        check(ok == len(visible), where, "brute force fails a visible test: %s" % (detail,))
    return good, seconds, total


def check_primer(modules):
    check([m["id"] for m in modules] == list(range(1, 11)), "Primer", "needs modules 1-10")
    for m in modules:
        where = "Primer %d" % m["id"]
        check(len(m["sections"]) >= 2, where, "needs at least 2 sections")
        check(2 <= len(m["challenges"]) <= 3, where, "needs 2-3 challenges")
        for s in strings(m):
            check(not PLACEHOLDER.search(s), where, "placeholder text")
        for s in m["sections"]:
            out, error = script_output(s["code"])
            check(out == s["expectedOutput"], where, "%s printed %r, expected %r %s" % (s["heading"], out, s["expectedOutput"], error))
        for c in m["challenges"]:
            check(c["explanation"], where, "challenge without explanation")
            if c["kind"] == "predict":
                check_quiz(c, where)
                out, _ = script_output(c["code"])
                check(out is not None and out.rstrip("\n") == c["choices"][c["answer"]], where, "predict answer is wrong: %r" % out)
            else:
                broken, _ = script_output(c["code"])
                fixed, _ = script_output(c["fixedCode"])
                check(fixed == c["expectedOutput"], where, "fixed code printed %r" % fixed)
                check(broken != c["expectedOutput"], where, "the bug to fix has no effect")


def main():
    partial = "--partial" in sys.argv
    listing = json.loads((ROOT / "curriculum_src/verified_list.json").read_text())["problems"]
    listed = {p["id"]: p for p in listing}
    day_of = {p["id"]: p["day"] for p in listing}
    problems = []
    files = sorted(RES.glob("Curriculum/[0-9][0-9]_*.json"))
    for f in files:
        entries = json.loads(f.read_text())
        for p in entries:
            check(listed.get(p["id"], {}).get("file") == f.stem, "#%s" % p["id"], "is in the wrong file " + f.name)
        problems += entries
    ids = [p["id"] for p in problems]
    check(len(ids) == len(set(ids)), "Curriculum", "duplicate problem IDs")
    if not partial:
        check(len(files) == 18, "Curriculum", "%d category files, expected 18" % len(files))
        check(len(set(ids)) == 150, "Curriculum", "%d unique problems, expected 150" % len(set(ids)))
        check(set(ids) == set(listed), "Curriculum", "missing IDs: %s" % sorted(set(listed) - set(ids)))
        check(sorted(p["day"] for p in problems) == list(range(1, 151)), "Curriculum", "days are not exactly 1-150")
        manifest = json.loads((RES / "Curriculum/manifest.json").read_text())
        check([(d["day"], d["id"]) for d in manifest["days"]] == [(p["day"], p["id"]) for p in listing], "Manifest", "sequence differs from the verified list")
    for field in ("takeaway",):
        values = [p[field] for p in problems]
        check(len(set(values)) == len(values), "Curriculum", field + " text is reused between problems")
    for pick, name in ((lambda p: p["statement"]["description"], "description"), (lambda p: p["hints"][0], "hint 1"), (lambda p: p["solutions"]["optimal"], "solution")):
        values = [pick(p) for p in problems]
        check(len(set(values)) == len(values), "Curriculum", name + " text is reused between problems")
    solved, slowest, tests = 0, (0, None), 0
    with concurrent.futures.ThreadPoolExecutor(max(2, (os.cpu_count() or 4) // 2)) as pool:
        for p, outcome in zip(problems, pool.map(lambda p: check_problem(p, listed[p["id"]], day_of), problems)):
            if outcome:
                solved += outcome[0]
                tests += outcome[2]
                slowest = max(slowest, (outcome[1], p["title"]))
    if not partial:
        check_primer(json.loads((RES / "Primer/primer.json").read_text())["modules"])
        sheet = json.loads((RES / "Reference/cheatsheet.json").read_text())
        for e in sheet["entries"]:
            out, error = script_output(e["code"])
            check(out == e["expectedOutput"], "Cheat sheet " + e["title"], "printed %r %s" % (out, error))
        print("primer: 10 modules checked; cheat sheet: %d entries checked" % len(sheet["entries"]))
    print("reference solutions passing all their tests: %d/%d  (%d tests, slowest run %.2fs: %s)" % (solved, len(problems), tests, slowest[0], slowest[1]))
    for line in problems_found:
        print("  ✗", line)
    print("FAILED: %d problem(s) found" % len(problems_found) if problems_found else "OK")
    return 1 if problems_found else 0


if __name__ == "__main__":
    sys.exit(main())
