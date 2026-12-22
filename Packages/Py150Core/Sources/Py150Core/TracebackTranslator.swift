import Foundation

public struct FriendlyError: Hashable, Sendable {
    public let title: String
    public let explanation: String
    public let fix: String
}

/// Turns a Python exception into what it means and what to change.
public enum TracebackTranslator {
    static let imports: [String: String] = [
        "defaultdict": "from collections import defaultdict", "Counter": "from collections import Counter",
        "deque": "from collections import deque", "OrderedDict": "from collections import OrderedDict",
        "collections": "import collections", "heapq": "import heapq", "heappush": "from heapq import heappush",
        "heappop": "from heapq import heappop", "heapify": "from heapq import heapify",
        "bisect": "import bisect", "bisect_left": "from bisect import bisect_left",
        "bisect_right": "from bisect import bisect_right", "math": "import math", "inf": "from math import inf",
        "cache": "from functools import cache", "lru_cache": "from functools import lru_cache",
        "reduce": "from functools import reduce", "itertools": "import itertools", "random": "import random",
        "accumulate": "from itertools import accumulate", "combinations": "from itertools import combinations",
        "string": "import string", "re": "import re", "copy": "import copy", "deepcopy": "from copy import deepcopy",
    ]
    static let otherLanguages: [String: String] = [
        "true": "True", "false": "False", "null": "None", "nil": "None", "undefined": "None", "this": "self",
        "NULL": "None", "Math": "math (after `import math`)", "nullptr": "None", "String": "str",
        "Int": "int", "Integer": "int", "println": "print", "printf": "print", "length": "len(...)",
    ]

    public static func translate(_ error: PythonError, code: String = "") -> FriendlyError {
        let m = error.message
        let lines = code.components(separatedBy: "\n")
        let source = error.line.flatMap { lines.indices.contains($0 - 1) ? lines[$0 - 1].trimmingCharacters(in: .whitespaces) : nil } ?? ""
        let at = error.line.map { "line \($0)" } ?? "your code"
        switch error.type {
        case "TabError":
            return .init(title: "Tabs and spaces are mixed",
                         explanation: "Python uses indentation to know which lines belong together. Around \(at), some lines are indented with tabs and others with spaces, so it cannot tell.",
                         fix: "Turn on Show Whitespace in the editor, then replace each tab arrow with 4 spaces.")
        case "IndentationError":
            if m.contains("expected an indented block") {
                return .init(title: "A block is empty or not indented",
                             explanation: "A line ending in `:` (such as `if`, `for` or `def`) must be followed by an indented line. Nothing indented was found at \(at).",
                             fix: "Indent the body by 4 spaces, or write `pass` there if it should do nothing yet.")
            }
            if m.contains("unindent") {
                return .init(title: "The indentation does not line up",
                             explanation: "\(at.capitalizedFirst) moves left, but not to a level used by any earlier line.",
                             fix: "Line it up exactly with the start of the block it belongs to: 0, 4, 8… spaces.")
            }
            return .init(title: "Unexpected indentation",
                         explanation: "\(at.capitalizedFirst) is indented further than the line above, but the line above did not open a block with `:`.",
                         fix: "Remove the extra spaces, or add the missing `:` on the previous line.")
        case "SyntaxError":
            return syntax(m, source: source, at: at)
        case "NameError", "UnboundLocalError":
            return name(error, at: at)
        case "IndexError":
            let what = m.contains("pop from an empty deque") || m.contains("pop from empty list")
            if what {
                return .init(title: "You popped from something empty",
                             explanation: "\(at.capitalizedFirst) removes an item, but nothing was left to remove.",
                             fix: "Check first: `if stack:` or `while queue:` is False when the container is empty.")
            }
            return .init(title: "That index does not exist",
                         explanation: "\(at.capitalizedFirst) asks for a position past the end. A list of length n has indexes 0 to n - 1.",
                         fix: "Check your loop bounds. `range(len(nums))` stops at the last valid index; reading `nums[i + 1]` needs `range(len(nums) - 1)`.")
        case "KeyError":
            return .init(title: "The key \(m) is not in the dictionary",
                         explanation: "\(at.capitalizedFirst) reads `d[key]`, which fails when the key was never stored.",
                         fix: "Use `d.get(key, 0)` for a default, test with `if key in d:`, or use `defaultdict`.")
        case "TypeError":
            return type(m, at: at)
        case "AttributeError":
            return attribute(m, at: at)
        case "RecursionError":
            return .init(title: "The function kept calling itself",
                         explanation: "The recursion never reached a stopping point, so Python gave up.",
                         fix: "Put the base case first (for example `if node is None: return 0`), and check that every recursive call gets a smaller input.")
        case "ZeroDivisionError":
            return .init(title: "Division by zero",
                         explanation: "\(at.capitalizedFirst) divides (or takes `%`) by a value that is 0 for this input.",
                         fix: "Guard the case first, for example `if divisor == 0:`, and check which variable reached 0.")
        case "ValueError":
            if m.contains("unpack") {
                return .init(title: "Unpacking got the wrong number of values",
                             explanation: "\(at.capitalizedFirst) assigns several names at once, but the right side has a different number of items (\(m)).",
                             fix: "Make both sides match. `for i, x in nums` usually needs `enumerate(nums)`; `for k, v in d` needs `d.items()`.")
            }
            return .init(title: "The value has the right type but cannot be used",
                         explanation: "At \(at) Python said: \(m).",
                         fix: "Check the value just before this line with `print(...)`. For `.remove(x)` or `.index(x)`, x must be present.")
        case "RuntimeError" where m.contains("changed size during iteration"):
            return .init(title: "The collection changed while you looped over it",
                         explanation: "\(at.capitalizedFirst) loops over a dict or set that the loop body adds to or removes from.",
                         fix: "Loop over a copy instead: `for key in list(d):`.")
        case "ModuleNotFoundError", "ImportError":
            return .init(title: "That import does not exist",
                         explanation: "\(m). Only Python's standard library is available here.",
                         fix: "Check the spelling, for example `from collections import deque`.")
        case "EOFError":
            return .init(title: "`input()` is not available here",
                         explanation: "Tests pass data as function arguments. Nobody is typing at a keyboard.",
                         fix: "Use the function's parameters and `return` the answer.")
        case "Timeout":
            return .init(title: "The code did not finish",
                         explanation: "It was still running at \(at) when time ran out.",
                         fix: "Check that every `while` loop changes the variable in its condition.")
        case "MemoryError", "OverflowError":
            return .init(title: "A value grew too large", explanation: "At \(at): \(m.isEmpty ? error.type : m).",
                         fix: "Look for a loop that keeps growing a list or a number.")
        case "AssertionError":
            return .init(title: "An `assert` was false", explanation: "The condition at \(at) did not hold.",
                         fix: "Print the values used in the assert to see which one surprised you.")
        default:
            return .init(title: error.type, explanation: m.isEmpty ? "Python stopped at \(at)." : "Python stopped at \(at): \(m).",
                         fix: "Read the last line of the traceback, then trace the failing test to watch the values change.")
        }
    }

    private static func quoted(_ text: String, _ n: Int = 0) -> String? {
        let parts = text.components(separatedBy: "'")
        return parts.count > n * 2 + 1 ? parts[n * 2 + 1] : nil
    }

    private static func syntax(_ m: String, source s: String, at: String) -> FriendlyError {
        let start = at.capitalizedFirst
        if s.hasPrefix("else if") {
            return .init(title: "Python spells it `elif`", explanation: "\(start) uses `else if`, which Python does not have.",
                         fix: "Write `elif condition:`.")
        }
        if s.contains("&&") || s.contains("||") {
            return .init(title: "Use words for logic", explanation: "\(start) uses `&&` or `||`.",
                         fix: "Write `and`, `or` and `not` instead.")
        }
        if s.contains("++") || s.contains("--") {
            return .init(title: "Python has no ++ or --", explanation: "\(start) tries to increment with `++` or `--`.",
                         fix: "Write `i += 1` or `i -= 1` on its own line.")
        }
        if m.contains("expected ':'") {
            return .init(title: "Missing colon", explanation: "\(start) opens a block but does not end in `:`.",
                         fix: "Add `:` at the end of the `if`, `for`, `while`, `def` or `class` line.")
        }
        if m.contains("was never closed") {
            return .init(title: "A bracket was never closed", explanation: "The bracket opened on \(at) has no partner.",
                         fix: "Count the brackets on that line. The editor highlights the matching one.")
        }
        if m.contains("unmatched") || m.contains("does not match") {
            return .init(title: "Brackets do not match", explanation: "\(start) closes a bracket that was not opened, or closes the wrong kind.",
                         fix: "Pair every ( with ), [ with ] and { with }.")
        }
        if m.contains("string literal") {
            return .init(title: "A string is missing its closing quote", explanation: "The text starting on \(at) never ends.",
                         fix: "Add the same quote character that opened it.")
        }
        if m.contains("Maybe you meant '=='") || m.contains("cannot assign") {
            return .init(title: "`=` stores, `==` compares", explanation: "\(start) uses a single `=` where a comparison belongs, or assigns to something that is not a variable.",
                         fix: "Use `==` in conditions. Keep `=` for `name = value`.")
        }
        if m.contains("outside function") {
            return .init(title: "`return` is outside the function", explanation: "\(start) is not indented inside a `def`.",
                         fix: "Indent it so it lines up with the rest of the function body.")
        }
        if s.contains("____") {
            return .init(title: "A blank is still empty", explanation: "\(start) still contains `____`.",
                         fix: "Replace it with Python code. The comment on that line is your nudge.")
        }
        return .init(title: "Python could not read this line", explanation: "The problem is at \(at), or just before it: \(m).",
                     fix: "Look for a missing `:`, bracket, quote or comma on this line and the one above.")
    }

    private static func name(_ e: PythonError, at: String) -> FriendlyError {
        let n = quoted(e.message) ?? "that name"
        if e.type == "UnboundLocalError" || e.message.contains("local variable") {
            return .init(title: "`\(n)` was read before it had a value",
                         explanation: "Because the function assigns to `\(n)` somewhere, Python treats it as local everywhere in that function. At \(at) it has no value yet.",
                         fix: "Give it a starting value at the top of the function. If it belongs to the enclosing function, declare `nonlocal \(n)` first.")
        }
        if Set(n) == ["_"] {
            return .init(title: "A blank is still empty", explanation: "\(at.capitalizedFirst) still contains `____`.",
                         fix: "Replace it with Python code. The comment on that line is your nudge.")
        }
        if let line = imports[n] {
            return .init(title: "`\(n)` needs an import", explanation: "`\(n)` is in the standard library, but this file has not imported it.",
                         fix: "Add `\(line)` at the top.")
        }
        if let python = otherLanguages[n] {
            return .init(title: "`\(n)` is not Python", explanation: "That word comes from another language.",
                         fix: "Use `\(python)`.")
        }
        return .init(title: "Python does not know `\(n)`",
                     explanation: "\(at.capitalizedFirst) uses `\(n)`, but nothing with that name exists there.",
                     fix: "Check the spelling and capitals. If it is a method or attribute of your class, write `self.\(n)`. If it is text, put quotes around it.")
    }

    private static func type(_ m: String, at: String) -> FriendlyError {
        let start = at.capitalizedFirst
        if m.contains("NoneType") {
            return .init(title: "Something is None here", explanation: "\(start) uses a value as if it held data, but it is `None` (\(m)).",
                         fix: "Find where it was set. Common causes: a function without `return`, or `x = nums.sort()`, since `.sort()` returns None.")
        }
        if m.contains("unhashable") {
            let kind = quoted(m) ?? "list"
            return .init(title: "A \(kind) cannot be a dict key or set item", explanation: "\(start) stores a \(kind) where a fixed value is required. Lists, dicts and sets can change, so Python refuses.",
                         fix: "Convert it first: `tuple(my_list)`.")
        }
        if m.contains("not subscriptable") {
            return .init(title: "Square brackets on the wrong thing", explanation: "\(start) uses `[...]` on a value that has no items (\(m)).",
                         fix: "Call functions with `( )`, not `[ ]`, and check that the variable is a list, string or dict.")
        }
        if m.contains("concatenate") || m.contains("unsupported operand") {
            return .init(title: "These two types do not combine", explanation: "At \(at): \(m).",
                         fix: "Convert one side: `str(n)` to join text, `int(s)` to do arithmetic. An f-string also works: `f\"{name}{n}\"`.")
        }
        if m.contains("positional argument") || m.contains("keyword argument") {
            return .init(title: "Wrong number of arguments", explanation: "At \(at): \(m).",
                         fix: "Compare the call with the `def` line. Inside a class every method needs `self` first, and you call it as `self.method(...)`.")
        }
        if m.contains("not iterable") {
            return .init(title: "You cannot loop over that", explanation: "\(start) loops over a single value (\(m)).",
                         fix: "To repeat n times, write `for i in range(n):`.")
        }
        if m.contains("not callable") {
            return .init(title: "That is not a function", explanation: "\(start) puts `( )` after a value that cannot be called (\(m)).",
                         fix: "Use `[ ]` to index. Also check that you did not reuse a built-in name such as `list`, `max` or `sum` for a variable.")
        }
        if m.contains("indices must be integers") {
            return .init(title: "An index must be a whole number", explanation: "At \(at): \(m).",
                         fix: "Use `//` rather than `/`, since `/` always gives a float. In `for x in nums`, x is the item, not its position.")
        }
        if m.contains("not supported between") {
            return .init(title: "These two values cannot be ordered", explanation: "At \(at): \(m).",
                         fix: "Compare values of the same type. In a heap of tuples, add a counter as a tie-breaker so Python never compares the objects.")
        }
        if m.contains("does not support item assignment") {
            return .init(title: "This value cannot be changed in place", explanation: "\(start) assigns to a position of a string or tuple. Both are immutable.",
                         fix: "Make a list with `list(s)`, change that, then `\"\".join(chars)`.")
        }
        return .init(title: "A value has the wrong type", explanation: "At \(at): \(m).",
                     fix: "Check with `print(type(x))` just before this line.")
    }

    private static func attribute(_ m: String, at: String) -> FriendlyError {
        let start = at.capitalizedFirst
        let owner = quoted(m) ?? "that object", member = quoted(m, 1) ?? "that"
        if owner == "NoneType" {
            return .init(title: "You used `.\(member)` on None", explanation: "\(start) expected a node or object, but the variable is `None`.",
                         fix: "Check first: `while node:` or `if node and node.\(member):`.")
        }
        let swaps = ["length": "len(x)", "size": "len(x)", "count": "len(x)", "push": ".append(x)", "add": ".append(x) on a list (`.add` is for sets)",
                     "contains": "`item in x`", "indexOf": ".index(x)", "isEmpty": "`if not x:`", "removeLast": ".pop()",
                     "toString": "str(x)", "push_back": ".append(x)", "popleft": "a `deque` instead of a list", "has": "`key in x`",
                     "append": ".add(x) for a set, `+` for a string", "sort": "sorted(x)", "charAt": "s[i]", "substring": "s[a:b]"]
        if let swap = swaps[member] {
            return .init(title: "A \(owner) has no `.\(member)`", explanation: "\(start) uses a name from another type or language.",
                         fix: "Use \(swap).")
        }
        return .init(title: "`\(owner)` has no `.\(member)`", explanation: "\(start) asks for something this object does not have.",
                     fix: "Check the spelling. If it is your own attribute, set it in `__init__` as `self.\(member) = ...`.")
    }
}

extension String {
    var capitalizedFirst: String { prefix(1).uppercased() + dropFirst() }
}
