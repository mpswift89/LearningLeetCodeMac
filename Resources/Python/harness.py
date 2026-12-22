"""Py150 harness: runs learner code against JSON-described tests.

The Swift app and scripts/verify_curriculum.py both launch THIS file, so a
reference solution that passes here passes in the app.

stdin   one JSON payload (see docs/AUTHORING.md, "Harness protocol")
stdout  JSON events, one per line, each prefixed with the payload's nonce
exit    0 finished, 124 terminated by SIGTERM (timeout)
"""
import collections
import hashlib
import json
import linecache
import math
import os
import random
import signal
import string
import sys
import threading
import time
import traceback
import typing

FILENAME = "solution.py"
REAL_OUT = os.dup(1)
STATE = {"index": None, "nonce": "", "writer": None, "worker": None}


def emit(event, **fields):
    fields["event"] = event
    line = STATE["nonce"] + json.dumps(fields, default=repr) + "\n"
    data = line.encode("utf-8", "replace")
    while data:
        data = data[os.write(REAL_OUT, data):]


class CappedWriter:
    """Stands in for sys.stdout; keeps the first `cap` characters, drops the rest."""

    encoding = "utf-8"

    def __init__(self, cap):
        self.cap, self.size, self.parts, self.truncated = cap, 0, [], False

    def write(self, text):
        room = self.cap - self.size
        if room > 0:
            self.parts.append(text[:room])
            self.size += min(len(text), room)
        if len(text) > room:
            self.truncated = True
        return len(text)

    def flush(self):
        pass

    def isatty(self):
        return False

    def take(self):
        text = "".join(self.parts)
        if self.truncated:
            text += "\n… output truncated"
        self.parts, self.size, self.truncated = [], 0, False
        return text


# ---------------------------------------------------------------- node types

class ListNode:
    def __init__(self, val=0, next=None):
        self.val, self.next = val, next

    def __repr__(self):
        return "ListNode(%r)" % (self.val,)


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right

    def __repr__(self):
        return "TreeNode(%r)" % (self.val,)


class RandomNode:
    def __init__(self, x=0, next=None, random=None):
        self.val, self.next, self.random = x, next, random

    def __repr__(self):
        return "Node(%r)" % (self.val,)


class GraphNode:
    def __init__(self, val=0, neighbors=None):
        self.val = val
        self.neighbors = neighbors if neighbors is not None else []

    def __repr__(self):
        return "Node(%r)" % (self.val,)


RandomNode.__name__ = GraphNode.__name__ = "Node"


class BadResult(Exception):
    """The learner's return value has the wrong shape; the message is shown as a note."""


# ------------------------------------------------- JSON -> Python arguments

def build_list(values):
    head = None
    for v in reversed(values or []):
        head = ListNode(v, head)
    return head


def build_cycle(spec):
    values, pos = spec
    nodes = [ListNode(v) for v in values]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    if nodes and pos >= 0:
        nodes[-1].next = nodes[pos]
    return nodes[0] if nodes else None


def build_tree(values):
    if not values or values[0] is None:
        return None
    root = TreeNode(values[0])
    queue, i = collections.deque([root]), 1
    while queue and i < len(values):
        node = queue.popleft()
        for side in ("left", "right"):
            if i < len(values):
                if values[i] is not None:
                    child = TreeNode(values[i])
                    setattr(node, side, child)
                    queue.append(child)
                i += 1
    return root


def find_tree_node(root, value):
    stack = [root]
    while stack:
        node = stack.pop()
        if node is None:
            continue
        if node.val == value:
            return node
        stack += [node.left, node.right]
    return None


def build_random_list(pairs):
    nodes = [RandomNode(v) for v, _ in pairs]
    for i, (_, r) in enumerate(pairs):
        nodes[i].next = nodes[i + 1] if i + 1 < len(nodes) else None
        nodes[i].random = nodes[r] if r is not None else None
    return nodes[0] if nodes else None


def build_graph(adjacency):
    nodes = [GraphNode(i + 1) for i in range(len(adjacency))]
    for node, neighbors in zip(nodes, adjacency):
        node.neighbors = [nodes[n - 1] for n in neighbors]
    return nodes[0] if nodes else None


def decode_args(raw, codecs):
    args = []
    for i, value in enumerate(raw):
        codec = codecs[i] if i < len(codecs) else "json"
        if codec == "json":
            args.append(value)
        elif codec == "list":
            args.append(build_list(value))
        elif codec == "lists":
            args.append([build_list(v) for v in value])
        elif codec == "cycleList":
            args.append(build_cycle(value))
        elif codec == "tree":
            args.append(build_tree(value))
        elif codec == "treeNode":
            args.append(find_tree_node(args[0], value))
        elif codec == "randomList":
            args.append(build_random_list(value))
        elif codec == "graph":
            args.append(build_graph(value))
        else:
            raise ValueError("unknown codec " + codec)
    return args


# ------------------------------------------------- Python result -> JSON

def plain(value, depth=0):
    """Turn tuples and dict views into lists; refuse things that are not answers."""
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if depth > 60:
        raise BadResult("The returned value is nested too deeply (does it contain itself?).")
    if isinstance(value, (list, tuple, collections.deque)) or type(value).__name__ in (
            "dict_values", "dict_keys"):
        return [plain(v, depth + 1) for v in value]
    if isinstance(value, (set, frozenset)):
        raise BadResult("You returned a set. Wrap it in list(...) because a list is expected here.")
    if isinstance(value, dict):
        raise BadResult("You returned a dict. This problem expects a plain value or list.")
    if hasattr(value, "__next__"):
        raise BadResult("You returned a generator. Wrap it in list(...) to produce the values.")
    raise BadResult("You returned a %s object, which is not a valid answer here." % type(value).__name__)


def dump_list(head):
    out, seen = [], set()
    while head is not None:
        if id(head) in seen:
            raise BadResult("Your linked list contains a cycle, so it never ends.")
        if not hasattr(head, "next"):
            raise BadResult("Expected a ListNode (or None) but got %s." % type(head).__name__)
        seen.add(id(head))
        out.append(head.val)
        head = head.next
    return out


def dump_tree(root):
    if root is not None and not hasattr(root, "left"):
        raise BadResult("Expected a TreeNode (or None) but got %s." % type(root).__name__)
    out, queue, count = [], collections.deque([root]), 0
    while queue:
        node = queue.popleft()
        if node is None:
            out.append(None)
            continue
        count += 1
        if count > 200000:
            raise BadResult("Your tree contains a cycle, so it never ends.")
        out.append(node.val)
        queue += [node.left, node.right]
    while out and out[-1] is None:
        out.pop()
    return out


def dump_random_list(head, original):
    old, node = set(), original
    while node is not None and id(node) not in old:
        old.add(id(node))
        node = node.next
    nodes, index = [], {}
    while head is not None:
        if id(head) in old:
            raise BadResult("Your copy still contains a node from the original list. Every node must be new.")
        if id(head) in index:
            raise BadResult("Your copied list contains a cycle in its next pointers.")
        index[id(head)] = len(nodes)
        nodes.append(head)
        head = head.next
    out = []
    for node in nodes:
        if node.random is not None and id(node.random) not in index:
            raise BadResult("A random pointer in your copy points outside the copied list.")
        out.append([node.val, None if node.random is None else index[id(node.random)]])
    return out


def walk_graph(start):
    seen, stack = {}, [start] if start is not None else []
    while stack:
        node = stack.pop()
        if id(node) not in seen:
            seen[id(node)] = node
            stack += node.neighbors
    return seen


def dump_graph(start, original):
    old, new = walk_graph(original), walk_graph(start)
    if set(old) & set(new):
        raise BadResult("Your clone still points at a node from the original graph. Every node must be new.")
    by_value = {n.val: n for n in new.values()}
    if len(by_value) != len(new):
        raise BadResult("Your clone contains the same node value more than once.")
    return [[n.val for n in by_value[v].neighbors] for v in sorted(by_value)]


def encode_result(value, codec, args, codecs):
    if codec == "json":
        return plain(value)
    if codec == "list":
        return dump_list(value)
    if codec == "tree":
        return dump_tree(value)
    if codec == "nodeVal":
        if value is not None and not hasattr(value, "val"):
            raise BadResult("Expected a node to be returned, but got %s." % type(value).__name__)
        return None if value is None else value.val
    if codec == "randomList":
        return dump_random_list(value, args[0])
    if codec == "graph":
        return dump_graph(value, args[0])
    if codec == "arg0":  # in-place problems: grade the mutated first argument
        return encode_result(args[0], codecs[0] if codecs else "json", args, codecs)
    raise ValueError("unknown result codec " + codec)


# ------------------------------------------------------------- comparison

def sort_key(value):
    return json.dumps(value, sort_keys=True)


def canonical(value, mode):
    if mode == "unordered" and isinstance(value, list):
        return sorted(value, key=sort_key)
    if mode == "unorderedDeep" and isinstance(value, list):
        inner = [sorted(v, key=sort_key) if isinstance(v, list) else v for v in value]
        return sorted(inner, key=sort_key)
    return value


def normalized(value):
    """4, 4.0 and True-as-1 must hash alike, because == treats them alike."""
    if isinstance(value, list):
        return [normalized(v) for v in value]
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, float):
        value = round(value, 5)
        return int(value) if value.is_integer() else value
    return value


def digest(value, mode):
    value = normalized(value)
    return hashlib.sha256(sort_key(canonical(value, mode)).encode()).hexdigest()


def close(a, b):
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(close(x, y) for x, y in zip(a, b))
    numeric = (int, float)
    if isinstance(a, numeric) and isinstance(b, numeric):
        return math.isclose(a, b, rel_tol=1e-6, abs_tol=1e-5)
    return a == b


def check_topological(args, got, expected):
    """Course Schedule II: any order that respects every prerequisite is right."""
    n, pairs = args[0], args[1]
    if not expected:
        return got == []
    if not isinstance(got, list) or sorted(got) != list(range(n)):
        return False
    position = {course: i for i, course in enumerate(got)}
    return all(position[need] < position[course] for course, need in pairs)


def check_alien(args, got, expected):
    """Alien Dictionary: any letter order under which the words are sorted is right."""
    words = args[0]
    if not expected:
        return got == ""
    if not isinstance(got, str) or sorted(got) != sorted(set("".join(words))):
        return False
    rank = {c: i for i, c in enumerate(got)}
    keys = [[rank[c] for c in w] for w in words]
    return all(a <= b for a, b in zip(keys, keys[1:]))


def check_palindrome(args, got, expected):
    """Longest Palindromic Substring: any longest palindrome is right."""
    return (isinstance(got, str) and got in args[0]
            and got == got[::-1] and len(got) == len(expected))


CHECKERS = {"topological": check_topological, "alien": check_alien, "palindrome": check_palindrome}


def grade(got, test, spec, raw_args):
    mode = spec.get("compare", "exact")
    if "expectedHash" in test:
        return digest(got, mode) == test["expectedHash"]
    expected = test["expected"]
    if mode in CHECKERS:
        return CHECKERS[mode](raw_args, got, expected)
    if mode == "float":
        return close(got, expected)
    return canonical(got, mode) == canonical(expected, mode)


# ---------------------------------------------------------------- display

def show(value, limit=1500):
    text = repr(value)
    return text if len(text) <= limit else text[:limit] + " … (%d characters)" % len(text)


def show_input(raw, spec):
    if spec["kind"] == "design":
        ops, op_args = raw
        calls = ["%s(%s)" % (op, ", ".join(show(a, 200) for a in a_list))
                 for op, a_list in zip(ops[:60], op_args)]
        if len(ops) > 60:
            calls.append("… %d operations in total" % len(ops))
        return "\n".join(calls)
    names = spec.get("paramNames", [])
    return "\n".join("%s = %s" % (names[i] if i < len(names) else "arg%d" % i, show(v))
                     for i, v in enumerate(raw))


def describe_error(error):
    """Traceback limited to the learner's file, plus fields the app translates."""
    if isinstance(error, SyntaxError) and error.filename == FILENAME:
        return {"type": type(error).__name__, "message": error.msg or "", "line": error.lineno,
                "traceback": "".join(traceback.format_exception_only(type(error), error))}
    tb = error.__traceback__
    while tb is not None and tb.tb_frame.f_code.co_filename != FILENAME:
        tb = tb.tb_next
    line, cursor = None, tb
    while cursor is not None:
        if cursor.tb_frame.f_code.co_filename == FILENAME:
            line = cursor.tb_lineno
        cursor = cursor.tb_next
    text = "".join(traceback.format_exception(type(error), error, tb))
    if len(text) > 6000:
        text = text[:3000] + "\n…\n" + text[-2500:]
    message = str(error)
    if isinstance(error, KeyError) and error.args:
        message = repr(error.args[0])
    return {"type": type(error).__name__, "message": message[:1000], "line": line, "traceback": text}


# ---------------------------------------------------------------- running

def load_solution(code, spec):
    lines = code.splitlines(True)
    linecache.cache[FILENAME] = (len(code), None, lines, FILENAME)
    linecache.checkcache = lambda filename=None: None  # keep our in-memory source
    codecs = (spec or {}).get("params", [])
    space = {"__name__": "__main__" if spec is None else "solution", "ListNode": ListNode,
             "TreeNode": TreeNode, "Node": GraphNode if "graph" in codecs else RandomNode}
    for name in ("List", "Dict", "Set", "Tuple", "Optional", "Deque", "DefaultDict"):
        space[name] = getattr(typing, name)
    exec(compile(code, FILENAME, "exec"), space)
    return space


def lookup(space, name, what):
    if name not in space:
        raise BadResult("Your code does not define %s named `%s`. Did the name change?" % (what, name))
    return space[name]


def call_solution(space, spec, args):
    kind = spec["kind"]
    if kind == "design":
        ops, op_args = args
        cls = lookup(space, spec["className"], "a class")
        out, instance = [], None
        for op, values in zip(ops, op_args):
            if op == spec["className"]:
                instance = cls(*values)
                out.append(None)
            else:
                method = getattr(instance, op, None)
                if method is None:
                    raise BadResult("Your class has no method named `%s`." % op)
                out.append(method(*values))
        return out
    if kind == "roundtrip":
        cls = lookup(space, spec["className"], "a class")
        packed = getattr(cls(), spec["encode"])(*args)
        if not isinstance(packed, str):
            raise BadResult("`%s` must return a str, but it returned %s." % (spec["encode"], type(packed).__name__))
        return getattr(cls(), spec["decode"])(packed)  # a fresh object: no hidden state allowed
    method = spec["method"]
    if "Solution" in space:
        bound = getattr(space["Solution"](), method, None)
        if bound is None:
            raise BadResult("Your Solution class has no method named `%s`." % method)
        return bound(*args)
    return lookup(space, method, "a function or a Solution class with a method")(*args)


def raw_arguments(test):
    if "argsExpr" in test:
        return eval(test["argsExpr"], {"random": random.Random(150), "string": string, "math": math})
    return json.loads(json.dumps(test["args"]))


def run_one(space, spec, test, index, tracer=None):
    STATE["index"] = index
    writer = STATE["writer"]
    writer.take()
    raw = raw_arguments(test)
    report = {"index": index, "name": test.get("name", "Test %d" % (index + 1)),
              "hidden": bool(test.get("hidden")), "input": show_input(raw, spec),
              "expected": test.get("expectedPreview") or show(test.get("expected"))}
    emit("start", index=index, input=report["input"], expected=report["expected"],
         name=report["name"], hidden=report["hidden"])
    codecs = spec.get("params", [])
    args = decode_args(raw_arguments(test), codecs)
    started = time.perf_counter()
    try:
        try:
            if tracer:
                sys.settrace(tracer)
            value = call_solution(space, spec, args)
        finally:
            sys.settrace(None)
            report["ms"] = round((time.perf_counter() - started) * 1000, 2)
        got = encode_result(value, spec.get("returns", "json"), args, codecs)
        report["actual"] = show(got)
        report["passed"] = bool(grade(got, test, spec, raw))
        if got is None and not report["passed"]:
            report["note"] = "Your code returned None. Is a `return` missing on some path?"
    except TraceLimit:
        report.update(passed=False, actual="", note="Stopped after the step limit.")
    except BadResult as problem:
        report.update(passed=False, actual="", note=str(problem))
    except BaseException as error:  # SystemExit and KeyboardInterrupt included
        report.update(passed=False, actual="", error=describe_error(error))
    report["stdout"] = writer.take()
    return report


# ---------------------------------------------------------------- tracing

class TraceLimit(BaseException):
    pass


def snapshot(value, depth=0):
    kind = type(value).__name__
    if value is None or isinstance(value, (bool, int, float, str)):
        text = repr(value)
        return {"k": "scalar", "type": kind, "text": text if len(text) < 120 else text[:117] + "…"}
    if depth >= 3:
        return {"k": "scalar", "type": kind, "text": "…"}
    if isinstance(value, (list, tuple, collections.deque)):
        items = [snapshot(v, depth + 1) for v in list(value)[:40]]
        return {"k": "list", "type": kind, "items": items, "count": len(value)}
    if isinstance(value, (set, frozenset)):
        items = [snapshot(v, depth + 1) for v in list(value)[:40]]
        return {"k": "set", "type": kind, "items": items, "count": len(value)}
    if isinstance(value, dict):
        pairs = list(value.items())[:40]
        return {"k": "dict", "type": kind, "count": len(value),
                "keys": [snapshot(k, depth + 1) for k, _ in pairs],
                "items": [snapshot(v, depth + 1) for _, v in pairs]}
    if isinstance(value, (ListNode, RandomNode)) or (hasattr(value, "val") and hasattr(value, "next")):
        items, seen, node = [], set(), value
        while node is not None and len(items) < 25:
            if id(node) in seen:
                items.append({"k": "scalar", "type": "cycle", "text": "↺"})
                break
            seen.add(id(node))
            items.append(snapshot(node.val, depth + 1))
            node = node.next
        return {"k": "linkedList", "type": kind, "items": items, "count": len(items)}
    if hasattr(value, "left") and hasattr(value, "right") and hasattr(value, "val"):
        items, queue = [], collections.deque([value])
        while queue and len(items) < 31:
            node = queue.popleft()
            items.append({"k": "scalar", "type": "node", "text": "∅" if node is None else repr(node.val)})
            if node is not None:
                queue += [node.left, node.right]
        while items and items[-1]["text"] == "∅":
            items.pop()
        return {"k": "tree", "type": kind, "items": items, "count": len(items)}
    attributes = getattr(value, "__dict__", None)
    if attributes and type(value).__module__ in ("solution", "__main__"):
        pairs = list(attributes.items())[:12]
        return {"k": "object", "type": kind, "count": len(attributes),
                "keys": [{"k": "scalar", "type": "str", "text": k} for k, _ in pairs],
                "items": [snapshot(v, depth + 1) for _, v in pairs]}
    text = repr(value)
    return {"k": "scalar", "type": kind, "text": text if len(text) < 80 else text[:77] + "…"}


HIDDEN_TYPES = ("function", "module", "type", "method", "builtin_function_or_method")


class Tracer:
    def __init__(self, limit):
        self.limit, self.steps, self.previous, self.stopped = limit, [], {}, False

    def __call__(self, frame, event, arg):
        if frame.f_code.co_filename != FILENAME:
            return None
        if event in ("line", "return"):
            self.record(frame, event, arg)
        return self

    def record(self, frame, event, arg):
        if len(self.steps) >= self.limit:
            self.stopped = True
            raise TraceLimit()
        names, stack, cursor = {}, [], frame
        while cursor is not None:
            if cursor.f_code.co_filename == FILENAME:
                stack.append(cursor.f_code.co_name)
            cursor = cursor.f_back
        for name, value in list(frame.f_locals.items()):
            if type(value).__name__ in HIDDEN_TYPES or name.startswith("."):
                continue
            if name == "self" and not getattr(value, "__dict__", None):
                continue
            names[name] = snapshot(value)
        before = self.previous.get(id(frame), {})
        changed = [n for n in names if before.get(n) != names[n]]
        step = {"line": frame.f_lineno, "event": event, "function": frame.f_code.co_name,
                "depth": len(stack), "stack": stack[::-1][-40:], "changed": changed,
                "locals": [{"name": n, "value": v} for n, v in names.items()]}
        if event == "return":
            step["returned"] = snapshot(arg)
            self.previous.pop(id(frame), None)
        else:
            self.previous[id(frame)] = names
        self.steps.append(step)


# ---------------------------------------------------------------- entry

def work(payload):
    spec = payload.get("spec") if payload["mode"] != "script" else None
    try:
        space = load_solution(payload["code"], spec)
    except BaseException as error:
        name = "script" if spec is None else "loadError"
        emit(name, stdout=STATE["writer"].take(), error=describe_error(error))
        return
    if spec is None:
        emit("script", stdout=STATE["writer"].take(), error=None)
        return
    if payload["mode"] == "trace":
        tracer = Tracer(payload.get("maxSteps", 500))
        report = run_one(space, spec, payload["tests"][0], 0, tracer)
        emit("trace", steps=tracer.steps, truncated=tracer.stopped, report=report)
        return
    for index, test in enumerate(payload["tests"]):
        emit("result", **run_one(space, spec, test, index))


def on_terminate(signum, frame):
    """The parent hit its time limit: say where the learner's code was stuck."""
    line, worker = None, STATE["worker"]
    cursor = sys._current_frames().get(worker.ident) if worker else None
    while cursor is not None and line is None:
        if cursor.f_code.co_filename == FILENAME:
            line = cursor.f_lineno
        cursor = cursor.f_back
    emit("timeout", index=STATE["index"], line=line, stdout=STATE["writer"].take())
    os._exit(124)


def main():
    payload = json.loads(sys.stdin.read())
    STATE["nonce"] = payload.get("nonce", "")
    STATE["writer"] = sys.stdout = CappedWriter(payload.get("maxOutput", 65536))
    signal.signal(signal.SIGTERM, on_terminate)
    sys.setrecursionlimit(20000)
    threading.stack_size(512 * 1024 * 1024)
    worker = STATE["worker"] = threading.Thread(target=work, args=(payload,), daemon=True)
    worker.start()
    while worker.is_alive():
        worker.join(0.05)
    emit("done")
    os._exit(0)


if __name__ == "__main__":
    main()
