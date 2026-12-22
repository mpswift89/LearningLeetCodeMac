#!/usr/bin/env python3
"""Compile curriculum_src/ into Resources/. Expected values of hidden tests are computed
by the optimal solution and must match the independent brute-force solution."""
import ast
import concurrent.futures
import copy
import importlib
import inspect
import json
import os
import pathlib
import random
import re
import signal
import sys
import textwrap
import traceback

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "curriculum_src"), str(ROOT / "Resources" / "Python"), str(ROOT / "scripts")]
sys.dont_write_bytecode = True
import dsl  # noqa: E402
import harness  # noqa: E402

BLANK = re.compile(r"«(.+?)¦(.+?)»")
LITERAL_LIMIT = 1500
SYMBOLS = {
    "Arrays & Hashing": ("number.square", "Trade memory for speed: remember what you have seen."),
    "Two Pointers": ("arrow.left.and.right", "Walk two indexes through the data and discard work at each step."),
    "Sliding Window": ("rectangle.lefthalf.inset.filled.arrow.left", "Grow and shrink one range instead of checking every range."),
    "Stack": ("square.stack.3d.up", "Last in, first out: the newest open item is resolved first."),
    "Binary Search": ("arrow.triangle.branch", "Halve what is left whenever a test tells you which side to drop."),
    "Linked List": ("link", "Rewire next pointers without losing the rest of the list."),
    "Trees": ("tree", "Solve the children, then combine their answers."),
    "Heap / Priority Queue": ("triangle", "Keep the smallest or largest item one step away."),
    "Backtracking": ("arrow.uturn.backward", "Choose, explore, undo."),
    "Tries": ("textformat.abc", "Share common prefixes in a tree of letters."),
    "Graphs": ("point.3.connected.trianglepath.dotted", "Visit each node once, by depth or by distance."),
    "Advanced Graphs": ("map", "Weighted paths, spanning trees and orderings."),
    "1-D Dynamic Programming": ("chart.bar", "Write each answer in terms of smaller answers."),
    "2-D Dynamic Programming": ("tablecells", "The same idea with two changing inputs."),
    "Greedy": ("hare", "Take the best local step when you can prove it is safe."),
    "Intervals": ("calendar", "Sort by time, then sweep once."),
    "Math & Geometry": ("function", "Index arithmetic, digits and coordinates."),
    "Bit Manipulation": ("cpu", "Work directly on binary digits."),
}


class TooSlow(BaseException):
    pass


def alarm(signum, frame):
    raise TooSlow()


def clean(code):
    return textwrap.dedent(code).strip("\n") + "\n"


def prose(value):
    """Join hard-wrapped lines into paragraphs; keep blank lines, bullets and code fences."""
    lines, out, fenced = inspect.cleandoc(value).split("\n"), [], False
    for line in lines:
        fence = line.startswith("```")
        joins = out and out[-1] and line.strip() and not fenced and not fence \
            and not line.startswith(("- ", "• ")) and not re.match(r"\d+\. ", line) and not out[-1].startswith("```")
        if fence:
            fenced = not fenced
        if joins:
            out[-1] += " " + line.strip()
        else:
            out.append(line)
    return "\n".join(out)


def optimal_code(marked):
    return BLANK.sub(lambda m: m.group(1), clean(marked))


def guided_code(marked):
    lines, blanks = [], []
    for line in clean(marked).split("\n"):
        found = BLANK.findall(line)
        if found:
            blanks += [{"answer": a, "nudge": n} for a, n in found]
            line = BLANK.sub("____", line)
            line = re.sub(r"\s+# .*$", "", line) + "  # " + " / ".join(n for _, n in found)
        lines.append(line)
    return "\n".join(lines), blanks


def public_methods(cls):
    return [n for n in cls.body if isinstance(n, ast.FunctionDef) and (n.name == "__init__" or not n.name.startswith("_"))]


NODE_NOTES = {
    "list": "# Provided for you:\n# class ListNode:\n#     def __init__(self, val=0, next=None):\n#         self.val, self.next = val, next\n\n",
    "tree": "# Provided for you:\n# class TreeNode:\n#     def __init__(self, val=0, left=None, right=None):\n#         self.val, self.left, self.right = val, left, right\n\n",
    "randomList": "# Provided for you:\n# class Node:\n#     def __init__(self, x, next=None, random=None):\n#         self.val, self.next, self.random = x, next, random\n\n",
    "graph": "# Provided for you:\n# class Node:\n#     def __init__(self, val=0, neighbors=None):\n#         self.val, self.neighbors = val, neighbors or []\n\n",
}


def starter(code, main_class, only, codecs):
    """The learner's stub: public methods of the graded class, bodies replaced by pass."""
    note = ""
    for codec in codecs:
        key = {"lists": "list", "cycleList": "list", "treeNode": "tree"}.get(codec, codec)
        note = note or NODE_NOTES.get(key, "")
    cls = next(n for n in ast.parse(code).body if isinstance(n, ast.ClassDef) and n.name == main_class)
    out = ["class %s:" % main_class]
    for i, method in enumerate(m for m in public_methods(cls) if only is None or m.name in only):
        returns = " -> " + ast.unparse(method.returns) if method.returns else ""
        out += ([""] if i else []) + ["    def %s(%s)%s:" % (method.name, ast.unparse(method.args), returns), "        pass"]
    return note + "\n".join(out) + "\n"


def solve(code, spec, test, limit=None):
    """Run one solution in this process and return its JSON answer."""
    space = harness.load_solution(code, spec)
    codecs = spec.get("params", [])
    args = harness.decode_args(harness.raw_arguments(test), codecs)
    sys.stdout = harness.CappedWriter(1000)
    try:
        if limit:
            signal.setitimer(signal.ITIMER_REAL, limit)
        value = harness.call_solution(space, spec, args)
        return harness.encode_result(value, spec.get("returns", "json"), args, codecs)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        sys.stdout = sys.__stdout__


def has_whole_float(value):
    if isinstance(value, float):
        return value.is_integer()
    return isinstance(value, list) and any(map(has_whole_float, value))


def make_test(name, args, hidden):
    test = {"name": name}
    if hidden:
        test["hidden"] = True
    if isinstance(args, str):
        test["argsExpr"] = args
    elif has_whole_float(args):
        test["argsExpr"] = repr(args)    # JSON readers may turn 2.0 into 2
    else:
        test["args"] = args
    return test


def shuffled_quiz(quiz, seed):
    """Authored as [question, correct, wrong…, rationale]; the correct choice gets a stable random slot."""
    question, correct, *wrong, rationale = quiz
    choices = [correct] + wrong
    random.Random(seed).shuffle(choices)
    return {"question": question, "choices": choices, "answer": choices.index(correct), "rationale": rationale}


def short(value, limit=220):
    s = repr(value)
    return s if len(s) <= limit else s[:limit] + "…"


def example_input(spec, args):
    if spec["kind"] == "design":
        ops, values = args
        return "\n".join("%s(%s)" % (o, ", ".join(map(repr, a))) for o, a in zip(ops, values))
    return ", ".join("%s = %s" % (n, short(v)) for n, v in zip(spec["paramNames"], args))


def compile_problem(meta, p):
    code = optimal_code(p["best"])
    guided, blanks = guided_code(p["best"])
    module = ast.parse(code)
    classes = [n for n in module.body if isinstance(n, ast.ClassDef)]
    kind = p.get("kind", "function")
    main = p.get("cls") or ("Solution" if kind == "function" else None)
    cls = next(c for c in classes if c.name == main)
    only = None
    if kind == "function":
        method = next(m for m in public_methods(cls) if m.name == p["method"]) if "method" in p else public_methods(cls)[0]
        only = [method.name]
        names = [a.arg for a in method.args.args if a.arg != "self"]
        spec = {"kind": kind, "method": method.name, "paramNames": names}
    elif kind == "roundtrip":
        spec = {"kind": kind, "className": main, "encode": p["encode"], "decode": p["decode"], "paramNames": p["names"]}
    else:
        spec = {"kind": kind, "className": main}
    for key in ("params", "returns", "compare"):
        if key in p:
            spec[key] = p[key]

    visible, hidden, examples, checked, slow = [], [], [], 0, []
    brute = clean(p["brute"]) if p.get("brute") else None
    for i, item in enumerate(p["vis"]):
        args, expected, why = item
        test = make_test("Example %d" % (i + 1), args, False)
        test["expected"] = expected
        visible.append(test)
        examples.append({"input": example_input(spec, args), "output": short(expected), "explanation": prose(why)})
    for name, args in p["hid"]:
        test = make_test(name, args, True)
        answer = solve(code, spec, test)
        if len(json.dumps(answer)) <= LITERAL_LIMIT:
            test["expected"] = answer
        else:
            test["expectedHash"] = harness.digest(answer, spec.get("compare", "exact"))
            test["expectedPreview"] = harness.show(answer, 300)
        hidden.append(test)
    for test in visible + hidden:
        raw = harness.raw_arguments(test)
        if "expected" in test and test in visible:
            got = solve(code, spec, test)
            assert harness.grade(got, test, spec, raw), "%d optimal: %s got %s, authored %s" % (meta["id"], test["name"], short(got), short(test["expected"]))
        if brute:
            try:
                got = solve(brute, spec, test, limit=1.5)
            except (TooSlow, RecursionError):
                slow.append(test["name"])
                continue
            assert harness.grade(got, test, spec, raw), "%d brute force disagrees on %s: got %s, expected %s" % (
                meta["id"], test["name"], short(got), short(test.get("expected", test.get("expectedPreview"))))
            checked += 1

    title, draw = dsl.VISUALS[meta["id"]]
    frames = dsl.Frames()
    draw(frames)
    intuition, blueprint, pseudo = map(prose, p["hints"])
    entry = {
        "day": meta["day"], "id": meta["id"], "slug": meta["slug"], "title": meta["title"],
        "difficulty": meta["difficulty"], "category": meta["category"],
        "leetcodeURL": "https://leetcode.com/problems/%s/" % meta["slug"], "premium": meta["paidOnly"],
        "prerequisites": p["pre"], "estimatedMinutes": p["mins"],
        "pythonConcepts": {
            "badge": p["badge"], "toolOfTheDay": prose(p["tool"]), "warmupCode": clean(p["warm"]),
            "expectedWarmupOutput": run_script(clean(p["warm"])), "cStyleComparison": prose(p["swift"]) if p.get("swift") else None},
        "statement": {"description": prose(p["desc"]), "constraints": p["cons"], "examples": examples,
                      "edgeCaseQuiz": shuffled_quiz(p["quiz"], meta["id"])},
        "visualizer": {"title": title, "frames": frames.frames},
        "starterCode": {"independent": starter(code, main, only, spec.get("params", [])), "guided": guided, "blanks": blanks},
        "hints": [intuition, blueprint, pseudo, "Read the comments from top to bottom. Then close this hint and write it again from memory.\n\n```python\n" + code + "```"],
        "solutions": {"bruteForce": brute, "bruteForceNote": prose(p["slow"]) if p.get("slow") else None,
                      "optimal": code, "comparison": prose(p["idiom"])},
        "complexity": {"time": p["time"], "space": p["space"], "rationale": prose(p["big"]),
                       "distractors": [{"time": t, "space": s} for t, s in p["wrong"]]},
        "takeaway": prose(p["take"]),
        "tests": {"spec": spec, "visible": visible, "hidden": hidden},
    }
    return entry, checked, slow


def run_script(code):
    writer = harness.CappedWriter(5000)
    sys.stdout = writer
    try:
        exec(compile(code, "warmup.py", "exec"), {"__name__": "__main__", "ListNode": harness.ListNode, "TreeNode": harness.TreeNode})
    finally:
        sys.stdout = sys.__stdout__
    return writer.take()


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def build_extras():
    primer = importlib.import_module("primer").MODULES
    modules = []
    for m in copy.deepcopy(primer):
        for s in m["sections"]:
            s["text"], s["code"] = prose(s["text"]), clean(s["code"])
            s["expectedOutput"] = run_script(s["code"])
        for i, c in enumerate(m["challenges"]):
            c["code"] = clean(c["code"])
            if c["kind"] == "predict":
                real = run_script(c["code"]).rstrip("\n")
                quiz = shuffled_quiz(["", real] + c.pop("wrong") + [""], m["id"] * 10 + i)
                c["choices"], c["answer"], c["expectedOutput"] = quiz["choices"], quiz["answer"], real
            else:
                c["fixedCode"] = clean(c["fixedCode"])
                c["expectedOutput"] = run_script(c["fixedCode"])
        modules.append(m)
    write(ROOT / "Resources/Primer/primer.json", {"modules": modules})
    sheet = importlib.import_module("cheatsheet")
    entries = []
    for e in copy.deepcopy(sheet.ENTRIES):
        e["text"], e["code"] = prose(e["text"]), clean(e["code"])
        e["expectedOutput"] = run_script(e["code"])
        entries.append(e)
    write(ROOT / "Resources/Reference/cheatsheet.json", {"entries": entries, "bigO": sheet.BIG_O})
    print("primer: %d modules, cheat sheet: %d entries" % (len(modules), len(entries)))


def prepare_worker():
    signal.signal(signal.SIGALRM, alarm)
    sys.setrecursionlimit(20000)


def compile_job(meta):
    """Runs in a worker process. Returns (entry, checked, slow, error) and never raises."""
    try:
        importlib.import_module("c" + meta["file"])
        return compile_problem(meta, dsl.PROBLEMS[meta["id"]]) + (None,)
    except BaseException as error:
        where = traceback.extract_tb(error.__traceback__)[-1]
        return None, 0, [], "%s: %s (%s:%s)" % (type(error).__name__, error, pathlib.Path(where.filename).name, where.lineno)


def main():
    """No arguments: build everything. With file prefixes (e.g. `01 02`): build only those, for quick checks."""
    wanted = sys.argv[1:]
    listing = json.loads((ROOT / "curriculum_src/verified_list.json").read_text())
    files, categories, failures = {}, [], 0
    for meta in listing["problems"]:
        files.setdefault(meta["file"], []).append(meta)
    for file, metas in files.items():
        symbol, summary = SYMBOLS[metas[0]["category"]]
        categories.append({"file": file, "name": metas[0]["category"], "symbol": symbol, "summary": summary,
                           "firstDay": metas[0]["day"], "lastDay": metas[-1]["day"]})
    todo = [f for f in files if not wanted or any(f.startswith(w) for w in wanted)]
    # Half the cores: brute-force time limits stay meaningful and the Mac stays usable.
    with concurrent.futures.ProcessPoolExecutor(max(2, (os.cpu_count() or 4) // 2), initializer=prepare_worker) as pool:
        jobs = {file: [pool.submit(compile_job, meta) for meta in files[file]] for file in todo}
        for file in todo:
            entries = []
            for meta, job in zip(files[file], jobs[file]):
                entry, checked, slow, error = job.result()
                if error:
                    failures += 1
                    print("%3d %-52s FAILED %s" % (meta["day"], meta["title"], error))
                    continue
                total = len(entry["tests"]["visible"] + entry["tests"]["hidden"])
                entries.append(entry)
                print("%3d %-52s %2d frames  cross-checked %d/%d%s" % (
                    meta["day"], meta["title"], len(entry["visualizer"]["frames"]), checked, total,
                    "  brute too slow: " + ", ".join(slow) if slow else ""))
            if len(entries) == len(files[file]):    # never ship a half-built category
                write(ROOT / "Resources/Curriculum" / (file + ".json"), entries)
    write(ROOT / "Resources/Curriculum/manifest.json", {
        "source": listing["source"], "categories": categories,
        "days": [{"day": m["day"], "id": m["id"], "file": m["file"]} for m in listing["problems"]]})
    if not wanted or "extras" in wanted:
        prepare_worker()
        build_extras()
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
