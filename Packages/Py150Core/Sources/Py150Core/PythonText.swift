import Foundation

public enum TokenKind: String, Sendable {
    case keyword, builtin, string, interpolation, comment, number, decorator, definition, type, selfName, blank
}

public struct Token: Hashable, Sendable {
    public let kind: TokenKind
    public let range: NSRange       // UTF-16, ready for NSTextStorage
}

/// A small Python lexer. Good enough to colour code on every keystroke.
public enum PythonHighlighter {
    static let keywords: Set<String> = [
        "False", "None", "True", "and", "as", "assert", "async", "await", "break", "class", "continue", "def", "del",
        "elif", "else", "except", "finally", "for", "from", "global", "if", "import", "in", "is", "lambda", "nonlocal",
        "not", "or", "pass", "raise", "return", "try", "while", "with", "yield", "match", "case"]
    static let builtins: Set<String> = [
        "abs", "all", "any", "bin", "chr", "divmod", "enumerate", "filter", "hash", "hex", "id", "input", "isinstance",
        "iter", "len", "map", "max", "min", "next", "ord", "pow", "print", "range", "repr", "reversed", "round",
        "sorted", "sum", "super", "type", "zip"]
    static let types: Set<String> = [
        "bool", "bytes", "dict", "float", "frozenset", "int", "list", "object", "set", "str", "tuple",
        "Optional", "List", "Dict", "Set", "Tuple", "ListNode", "TreeNode", "Node"]

    public static func tokens(_ text: String) -> [Token] {
        let s = Array(text.utf16)
        var out: [Token] = [], i = 0, previousWord = ""
        let quote: UInt16 = 34, apostrophe: UInt16 = 39, backslash: UInt16 = 92, newline: UInt16 = 10
        func isWord(_ c: UInt16) -> Bool { c == 95 || (c >= 48 && c <= 57) || (c >= 65 && c <= 90) || (c >= 97 && c <= 122) || c > 127 }
        func isDigit(_ c: UInt16) -> Bool { c >= 48 && c <= 57 }
        func add(_ kind: TokenKind, _ a: Int, _ b: Int) { if b > a { out.append(Token(kind: kind, range: NSRange(location: a, length: b - a))) } }

        func scanString(from start: Int, quoteAt q: Int, formatted: Bool, raw: Bool) -> Int {
            let mark = s[q]
            let triple = q + 2 < s.count && s[q + 1] == mark && s[q + 2] == mark
            var j = q + (triple ? 3 : 1), segment = start
            while j < s.count {
                let c = s[j]
                if c == backslash { j += 2; continue }
                if c == newline && !triple { break }
                if c == mark && (!triple || (j + 2 < s.count && s[j + 1] == mark && s[j + 2] == mark)) {
                    j += triple ? 3 : 1
                    add(.string, segment, min(j, s.count))
                    return min(j, s.count)
                }
                if formatted && c == 123 {
                    if j + 1 < s.count && s[j + 1] == 123 { j += 2; continue }
                    add(.string, segment, j)
                    var depth = 0, k = j
                    while k < s.count && s[k] != newline {
                        if s[k] == 123 { depth += 1 } else if s[k] == 125 { depth -= 1; if depth == 0 { k += 1; break } }
                        else if s[k] == mark && depth > 0 && !triple && s[j..<k].allSatisfy({ $0 != 91 && $0 != 40 }) { break }
                        k += 1
                    }
                    add(.interpolation, j, k)
                    segment = k; j = k
                    continue
                }
                j += 1
            }
            add(.string, segment, min(j, s.count))
            return min(j, s.count)
        }

        while i < s.count {
            let c = s[i]
            if c == 35 {                                        // comment
                var j = i; while j < s.count && s[j] != newline { j += 1 }
                add(.comment, i, j); i = j
            } else if c == quote || c == apostrophe {
                i = scanString(from: i, quoteAt: i, formatted: false, raw: false)
            } else if isDigit(c) {
                var j = i; while j < s.count && (isWord(s[j]) || s[j] == 46) { j += 1 }
                add(.number, i, j); i = j
            } else if c == 64 && (i == 0 || s[..<i].last(where: { $0 != 32 && $0 != 9 }) == newline || s[..<i].allSatisfy({ $0 == 32 })) {
                var j = i + 1; while j < s.count && (isWord(s[j]) || s[j] == 46) { j += 1 }
                add(.decorator, i, j); i = j
            } else if isWord(c) {
                var j = i; while j < s.count && isWord(s[j]) { j += 1 }
                let word = String(decoding: s[i..<j], as: UTF16.self)
                if j < s.count, s[j] == quote || s[j] == apostrophe, word.count <= 2,
                   word.lowercased().allSatisfy({ "rbfu".contains($0) }) {
                    let lower = word.lowercased()
                    i = scanString(from: i, quoteAt: j, formatted: lower.contains("f"), raw: lower.contains("r"))
                    continue
                }
                let afterDot = i > 0 && s[i - 1] == 46
                if word.count >= 3 && word.allSatisfy({ $0 == "_" }) { add(.blank, i, j) }
                else if previousWord == "def" || previousWord == "class" { add(.definition, i, j) }
                else if afterDot { }
                else if keywords.contains(word) { add(.keyword, i, j) }
                else if word == "self" || word == "cls" { add(.selfName, i, j) }
                else if types.contains(word) { add(.type, i, j) }
                else if builtins.contains(word) { add(.builtin, i, j) }
                previousWord = word
                i = j
                continue
            } else {
                if c != 32 { previousWord = "" }
                i += 1
                continue
            }
            previousWord = ""
        }
        return out
    }
}

/// Pure text transformations behind the editor's keys.
public enum PythonEditing {
    public struct Edit: Equatable, Sendable {
        public var range: NSRange           // what to replace
        public var text: String
        public var selection: NSRange       // where the caret goes afterwards
        public init(range: NSRange, text: String, selection: NSRange) {
            self.range = range; self.text = text; self.selection = selection
        }
    }

    /// Indentation for the line after `line` when Enter is pressed at its end.
    public static func indent(after line: String, width: Int = 4) -> String {
        let leading = String(line.prefix { $0 == " " || $0 == "\t" })
        let code = stripComment(line).trimmingCharacters(in: .whitespaces)
        if code.hasSuffix(":") || code.hasSuffix("(") || code.hasSuffix("[") || code.hasSuffix("{") {
            return leading + String(repeating: " ", count: width)
        }
        let first = code.split(separator: " ").first.map(String.init) ?? ""
        if ["return", "pass", "break", "continue", "raise"].contains(first) { return String(leading.dropLast(width)) }
        return leading
    }

    static func stripComment(_ line: String) -> String {
        var quote: Character?, out = ""
        for c in line {
            if let q = quote { if c == q { quote = nil } }
            else if c == "\"" || c == "'" { quote = c }
            else if c == "#" { break }
            out.append(c)
        }
        return out
    }

    public static func newline(in text: String, selection: NSRange, width: Int = 4) -> Edit {
        let ns = text as NSString
        let lineStart = ns.lineRange(for: NSRange(location: selection.location, length: 0)).location
        let before = ns.substring(with: NSRange(location: lineStart, length: selection.location - lineStart))
        let insert = "\n" + indent(after: before, width: width)
        return Edit(range: selection, text: insert,
                    selection: NSRange(location: selection.location + (insert as NSString).length, length: 0))
    }

    /// Applies `change` to each selected line and keeps those lines selected.
    static func mapLines(_ text: String, _ selection: NSRange, _ change: ([String]) -> [String]) -> Edit {
        let ns = text as NSString
        let range = ns.lineRange(for: selection)
        var block = ns.substring(with: range)
        let trailing = block.hasSuffix("\n")
        if trailing { block.removeLast() }
        let result = change(block.components(separatedBy: "\n")).joined(separator: "\n")
        let length = (result as NSString).length
        if selection.length == 0 {
            let delta = length - (range.length - (trailing ? 1 : 0))
            let caret = min(max(range.location, selection.location + delta), range.location + length)
            return Edit(range: range, text: result + (trailing ? "\n" : ""), selection: NSRange(location: caret, length: 0))
        }
        return Edit(range: range, text: result + (trailing ? "\n" : ""), selection: NSRange(location: range.location, length: length))
    }

    public static func indentLines(in text: String, selection: NSRange, width: Int = 4) -> Edit {
        mapLines(text, selection) { $0.map { $0.isEmpty ? $0 : String(repeating: " ", count: width) + $0 } }
    }

    public static func dedentLines(in text: String, selection: NSRange, width: Int = 4) -> Edit {
        mapLines(text, selection) { lines in
            lines.map { line in
                if line.hasPrefix("\t") { return String(line.dropFirst()) }
                return String(line.dropFirst(min(width, line.prefix { $0 == " " }.count)))
            }
        }
    }

    public static func toggleComment(in text: String, selection: NSRange) -> Edit {
        mapLines(text, selection) { lines in
            let filled = lines.filter { !$0.trimmingCharacters(in: .whitespaces).isEmpty }
            guard !filled.isEmpty else { return lines }
            let isCommented = filled.allSatisfy { $0.trimmingCharacters(in: .whitespaces).hasPrefix("#") }
            let margin = filled.map { $0.prefix { $0 == " " }.count }.min() ?? 0
            return lines.map { line in
                guard !line.trimmingCharacters(in: .whitespaces).isEmpty else { return line }
                if isCommented, let hash = line.firstIndex(of: "#") {
                    var rest = line[line.index(after: hash)...]
                    if rest.first == " " { rest = rest.dropFirst() }
                    return String(line[..<hash]) + rest
                }
                return String(line.prefix(margin)) + "# " + line.dropFirst(margin)
            }
        }
    }

    /// Index of the bracket that pairs with the one at `index`, ignoring brackets in strings and comments.
    public static func matchingBracket(in text: String, at index: Int) -> Int? {
        let s = Array(text.utf16)
        guard s.indices.contains(index) else { return nil }
        let pairs: [UInt16: UInt16] = [40: 41, 91: 93, 123: 125]
        let closers = Dictionary(uniqueKeysWithValues: pairs.map { ($1, $0) })
        let skipped = PythonHighlighter.tokens(text).filter { $0.kind == .string || $0.kind == .comment }.map(\.range)
        func ignored(_ i: Int) -> Bool { skipped.contains { NSLocationInRange(i, $0) } }
        guard !ignored(index) else { return nil }
        let c = s[index]
        guard let partner = pairs[c] ?? closers[c] else { return nil }
        let step = pairs[c] != nil ? 1 : -1
        var depth = 0, i = index
        while s.indices.contains(i) {
            if !ignored(i) {
                if s[i] == c { depth += 1 } else if s[i] == partner { depth -= 1; if depth == 0 { return i } }
            }
            i += step
        }
        return nil
    }

    public static func mixesTabsAndSpaces(_ text: String) -> Bool {
        let leading = text.components(separatedBy: "\n").map { $0.prefix { $0 == " " || $0 == "\t" } }
        return leading.contains { $0.contains("\t") } && leading.contains { $0.contains(" ") }
    }
}

public struct DiffRow: Hashable, Identifiable, Sendable {
    public enum Kind: Sendable { case same, removed, added, changed }
    public let id: Int
    public let left: String?
    public let right: String?
    public let kind: Kind
}

public enum LineDiff {
    /// Side-by-side rows. Adjacent removals and additions are paired as one changed row.
    public static func rows(_ a: String, _ b: String) -> [DiffRow] {
        let left = a.trimmingCharacters(in: .newlines).components(separatedBy: "\n")
        let right = b.trimmingCharacters(in: .newlines).components(separatedBy: "\n")
        var gone = Set<Int>(), new = Set<Int>()
        for change in right.difference(from: left) {
            switch change {
            case .remove(let offset, _, _): gone.insert(offset)
            case .insert(let offset, _, _): new.insert(offset)
            }
        }
        var rows: [DiffRow] = [], i = 0, j = 0
        func add(_ l: String?, _ r: String?, _ kind: DiffRow.Kind) { rows.append(DiffRow(id: rows.count, left: l, right: r, kind: kind)) }
        while i < left.count || j < right.count {
            let l = i < left.count && gone.contains(i), r = j < right.count && new.contains(j)
            if l && r { add(left[i], right[j], .changed); i += 1; j += 1 }
            else if l { add(left[i], nil, .removed); i += 1 }
            else if r { add(nil, right[j], .added); j += 1 }
            else { add(left[i], right[j], .same); i += 1; j += 1 }
        }
        return rows
    }

    /// Splits two values around the part that differs, for expected-vs-actual highlighting.
    public static func split(_ a: String, _ b: String) -> (prefix: String, a: String, b: String, suffix: String) {
        let x = Array(a), y = Array(b)
        var start = 0
        while start < min(x.count, y.count) && x[start] == y[start] { start += 1 }
        var end = 0
        while end < min(x.count, y.count) - start && x[x.count - 1 - end] == y[y.count - 1 - end] { end += 1 }
        return (String(x[..<start]), String(x[start..<(x.count - end)]), String(y[start..<(y.count - end)]), String(x[(x.count - end)...]))
    }

    /// Code without comments, docstrings aside, so a diff compares logic rather than notes.
    public static func withoutComments(_ code: String) -> String {
        let ns = NSMutableString(string: code)
        for token in PythonHighlighter.tokens(code).reversed() where token.kind == .comment { ns.deleteCharacters(in: token.range) }
        return (ns as String).components(separatedBy: "\n")
            .map { line in String(line.reversed().drop { $0 == " " }.reversed()) }
            .filter { !$0.isEmpty }.joined(separator: "\n")
    }
}
