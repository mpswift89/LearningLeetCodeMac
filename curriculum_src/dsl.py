"""Authoring helpers. See docs/AUTHORING.md."""
import collections
import math

PROBLEMS = {}   # id -> dict of authored fields
VISUALS = {}    # id -> (title, function)


def problem(id, **fields):
    assert id not in PROBLEMS, "problem %d authored twice" % id
    PROBLEMS[id] = fields


def viz(id, title):
    def register(function):
        assert id not in VISUALS, "visual %d authored twice" % id
        VISUALS[id] = (title, function)
        return function
    return register


def text(value):
    if value is None:
        return "None"
    if value == math.inf:
        return "∞"
    if value == -math.inf:
        return "-∞"
    return str(value)


def _pointers(pointers, size):
    return [{"name": n.rstrip("_"), "index": i} for n, i in pointers.items() if i is not None and 0 <= i < size]


def _panel(type, title, **fields):
    panel = {"type": type, "title": title}
    panel.update({k: v for k, v in fields.items() if v is not None and (v or k in ("values", "entries", "nodes", "rows", "marker"))})
    return panel


def _inside(indexes, size):
    return sorted({i for i in (indexes or []) if i is not None and 0 <= i < size})


def arr(values, title="nums", win=None, on=None, done=None, **pointers):
    """Row of boxes. win=(l, r) shades a range, on/done colour indexes, keywords are pointers."""
    values = [text(v) for v in values]
    window = list(win) if win and win[0] <= win[1] and win[1] < len(values) else None
    return _panel("array", title, values=values, window=window, active=_inside(on, len(values)),
                  done=_inside(done, len(values)), pointers=_pointers(pointers, len(values)))


def mp(title, mapping, key=None):
    return _panel("map", title, entries=[{"key": text(k), "value": text(v)} for k, v in mapping.items()],
                  activeKey=None if key is None else text(key))


def st(title, items, key=None):
    return _panel("set", title, entries=[{"key": text(k)} for k in items],
                  activeKey=None if key is None else text(key))


def stack(title, items, on=None):
    """Last item is the top. on defaults to nothing highlighted."""
    items = [text(v) for v in items]
    return _panel("stack", title, values=items, active=_inside(on, len(items)))


def queue(title, items, on=None):
    items = [text(v) for v in items]
    return _panel("queue", title, values=items, active=_inside(on, len(items)))


def heap(values, title="heap", on=None):
    values = [text(v) for v in values]
    return _panel("heap", title, values=values, active=_inside(on, len(values)))


def var(**items):
    return _panel("vars", "Variables", entries=[{"key": k.rstrip("_"), "value": text(v)} for k, v in items.items()])


def calls(frames, title="Call stack"):
    return _panel("callStack", title, values=[text(f) for f in frames])


def ll(values, title="list", edges=None, on=None, done=None, **pointers):
    """Linked list. edges default to i -> i+1; pass [(a, b), ...] to show rewiring."""
    n = len(values)
    if edges is None:
        edges = [(i, i + 1) for i in range(n - 1)]
    return _panel("linkedList", title, nodes=[{"id": i, "label": text(v)} for i, v in enumerate(values)],
                  edges=[dict(zip(("from", "to", "style"), e)) for e in edges],
                  active=_inside(on, n), done=_inside(done, n), pointers=_pointers(pointers, n))


def grid(rows, title="grid", on=None, dep=None, done=None, rl=None, cl=None):
    rows = [[text(v) for v in row] for row in rows]

    def cells(items):
        return sorted([r, c] for r, c in (items or []) if 0 <= r < len(rows) and 0 <= c < len(rows[r]))
    return _panel("grid", title, rows=rows, activeCells=cells(on), depCells=cells(dep), doneCells=cells(done),
                  rowLabels=[text(v) for v in rl] if rl else None, colLabels=[text(v) for v in cl] if cl else None)


def tree(level, title="tree", on=None, done=None, badge=None):
    """Binary tree from LeetCode level order. on/done/badge use node VALUES when unique."""
    nodes, children = [], {}
    if level and level[0] is not None:
        nodes.append(level[0])
        waiting, i = collections.deque([0]), 1
        while waiting and i < len(level):
            parent = waiting.popleft()
            for side in (0, 1):
                if i < len(level):
                    if level[i] is not None:
                        nodes.append(level[i])
                        children[(parent, side)] = len(nodes) - 1
                        waiting.append(len(nodes) - 1)
                    i += 1
    x, y, order = {}, {}, []

    def place(node, depth):
        if node is None:
            return
        place(children.get((node, 0)), depth + 1)
        x[node], y[node] = len(order), depth
        order.append(node)
        place(children.get((node, 1)), depth + 1)
    if nodes:
        place(0, 0)
    return _nodes("tree", title, nodes, [(p, c) for (p, _), c in children.items()], x, y, on, done, badge)


def ntree(labels, edges, title="tree", on=None, done=None, badge=None):
    """Tree with any number of children (tries, recursion trees). Node 0 is the root; on/done use indexes."""
    kids = collections.defaultdict(list)
    for a, b in edges:
        kids[a].append(b)
    x, y, leaf = {}, {}, [0]

    def place(node, depth):
        y[node] = depth
        if not kids[node]:
            x[node] = leaf[0]
            leaf[0] += 1
        else:
            for k in kids[node]:
                place(k, depth + 1)
            x[node] = (x[kids[node][0]] + x[kids[node][-1]]) / 2
    if labels:
        place(0, 0)
    return _nodes("tree", title, labels, edges, x, y, on, done, badge, by_value=False)


def _nodes(kind, title, labels, edges, x, y, on, done, badge, by_value=True, directed=None, edge_labels=None, hot=None):
    n = len(labels)
    wide, tall = max(x.values(), default=0) or 1, max(y.values(), default=0) or 1
    unique = by_value and len(set(map(str, labels))) == n

    def ids(items):
        if items is None:
            return []
        if unique:
            index = {str(v): i for i, v in enumerate(labels)}
            return sorted({index[str(v)] for v in items if v is not None and str(v) in index})
        return _inside(items, n)
    badge = badge or {}
    if unique:
        index = {str(v): i for i, v in enumerate(labels)}
        badge = {index[str(k)]: v for k, v in badge.items() if str(k) in index}
    out = []
    for i, label in enumerate(labels):
        node = {"id": i, "label": text(label), "x": round(x[i] / wide, 4) if n > 1 else 0.5, "y": round(y[i] / tall, 4)}
        if i in badge:
            node["badge"] = text(badge[i])
        out.append(node)
    lines = []
    for k, (a, b) in enumerate(edges):
        edge = {"from": a, "to": b}
        if edge_labels:
            edge["label"] = text(edge_labels[k])
        if hot and (a, b) in hot:
            edge["style"] = "active"
        lines.append(edge)
    return _panel(kind, title, nodes=out, edges=lines, directed=directed, active=ids(on), done=ids(done))


def graph(labels, edges, title="graph", on=None, done=None, badge=None, directed=False, w=None, hot=None, pos=None):
    """Nodes on a circle (or at pos). edges use indexes; on/done/badge use labels when unique; w = edge labels."""
    n = len(labels)
    if pos is None:
        pos = [(0.5 + 0.5 * math.sin(2 * math.pi * i / n), 0.5 - 0.5 * math.cos(2 * math.pi * i / n)) for i in range(n)]
    low_x, low_y = min(p[0] for p in pos), min(p[1] for p in pos)
    x = {i: p[0] - low_x for i, p in enumerate(pos)}
    y = {i: p[1] - low_y for i, p in enumerate(pos)}
    return _nodes("graph", title, labels, edges, x, y, on, done, badge, directed=directed or None, edge_labels=w, hot=hot)


def ivs(items, title="intervals", marker=None):
    """items: (start, end), (start, end, style) or (start, end, style, label). Styles: active, done, removed."""
    return _panel("intervals", title, marker=marker,
                  intervals=[dict(zip(("start", "end", "style", "label"), [v for v in item])) for item in items])


def bits(rows, width=8, title="bits", on=None):
    """rows: (label, non-negative int). on: highlighted bit positions, 0 = rightmost."""
    return _panel("bits", title, rows=[[label] + list(format(v & ((1 << width) - 1), "0%db" % width)) + [str(v)] for label, v in rows],
                  active=[width - 1 - b for b in (on or []) if 0 <= b < width])


class Frames:
    """The `v` passed to a visual function: v("caption", panel, panel…) adds one frame."""

    def __init__(self):
        self.frames = []

    def __call__(self, caption, *panels):
        assert panels, "a frame needs a panel: " + caption
        self.frames.append({"caption": caption, "panels": list(panels)})
