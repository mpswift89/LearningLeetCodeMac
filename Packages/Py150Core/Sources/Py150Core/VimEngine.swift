import Foundation

/// A small Vim: counts, the common motions, d/c/y with motions, x r p P o O i a I A D C u and Ctrl-R.
public struct VimEngine: Sendable {
    public enum Mode: String, Sendable { case normal = "NORMAL", insert = "INSERT" }

    public struct Outcome: Equatable, Sendable {
        public var edit: PythonEditing.Edit?
        public var caret: Int?
        public var undo = false
        public var redo = false
    }

    public private(set) var mode: Mode = .normal
    public private(set) var pending = ""
    private var register = ""
    private var registerIsLines = false
    private var column: Int?            // remembered while moving with j and k

    public init() {}

    public mutating func enterInsert() { mode = .insert; pending = "" }

    /// Escape: back to normal mode, one step to the left as in Vim.
    public mutating func escape(text: String, caret: Int) -> Int {
        let start = Self.lineStart(text as NSString, caret)
        defer { mode = .normal; pending = ""; column = nil }
        return mode == .insert ? max(start, caret - 1) : caret
    }

    public mutating func redo() -> Outcome { pending = ""; return Outcome(redo: true) }

    /// Handles one key in normal mode.
    public mutating func key(_ key: Character, text: String, selection: NSRange) -> Outcome {
        let ns = text as NSString, caret = selection.location
        if pending.hasSuffix("r") {
            pending = ""
            guard caret < Self.lineEnd(ns, caret) else { return Outcome() }
            return Outcome(edit: .init(range: NSRange(location: caret, length: 1), text: String(key),
                                       selection: NSRange(location: caret, length: 0)))
        }
        if selection.length > 0, "dxcy".contains(key) {
            pending = ""
            return apply(key == "x" ? "d" : key, range: selection, lines: false, ns: ns)
        }
        pending.append(key)
        let digits = pending.filter(\.isNumber), given = Int(digits)
        // "0" is a motion unless it continues a count.
        if key.isNumber && !(key == "0" && !(pending.dropLast().last?.isNumber ?? false)) { return Outcome() }
        let count = min(max(1, key == "0" ? 1 : given ?? 1), 9999)
        let command = pending.filter { !$0.isNumber } + (key == "0" ? "0" : "")
        if ["g", "d", "c", "y", "dg", "cg", "yg", "r"].contains(command) { return Outcome() }
        pending = ""
        if !["j", "k"].contains(command) { column = nil }

        if let op = command.first, "dcy".contains(op), command.count > 1 {
            let motion = String(command.dropFirst())
            if motion == String(op) { return apply(op, range: Self.lines(ns, caret, count), lines: true, ns: ns) }
            if ["j", "k", "G", "gg"].contains(motion), let target = move(motion, ns, caret, count, given) {
                let low = Self.lineStart(ns, min(caret, target)), high = NSMaxRange(ns.lineRange(for: NSRange(location: max(caret, target), length: 0)))
                return apply(op, range: NSRange(location: low, length: high - low), lines: true, ns: ns)
            }
            // "cw" keeps the space behind the word, as in Vim.
            let real = op == "c" && motion == "w" ? "e" : motion
            guard var target = move(real, ns, caret, count, given) else { return Outcome() }
            if real == "e" { target = min(ns.length, target + 1) }
            if real == "w" { target = min(target, max(caret, Self.lineEnd(ns, caret))) }
            if real == "$" { target = Self.lineEnd(ns, caret) }
            return apply(op, range: NSRange(location: min(caret, target), length: abs(target - caret)), lines: false, ns: ns)
        }

        let end = Self.lineEnd(ns, caret), start = Self.lineStart(ns, caret)
        switch command {
        case "i": enterInsert(); return Outcome(caret: caret)
        case "a": enterInsert(); return Outcome(caret: min(end, caret + 1))
        case "I": enterInsert(); return Outcome(caret: Self.firstText(ns, caret))
        case "A": enterInsert(); return Outcome(caret: end)
        case "o":
            enterInsert()
            return Outcome(edit: PythonEditing.newline(in: text, selection: NSRange(location: end, length: 0)))
        case "O":
            enterInsert()
            let indent = ns.substring(with: NSRange(location: start, length: Self.firstText(ns, caret) - start))
            return Outcome(edit: .init(range: NSRange(location: start, length: 0), text: indent + "\n",
                                       selection: NSRange(location: start + (indent as NSString).length, length: 0)))
        case "x": return apply("d", range: NSRange(location: caret, length: min(count, end - caret)), lines: false, ns: ns)
        case "D": return apply("d", range: NSRange(location: caret, length: end - caret), lines: false, ns: ns)
        case "C": return apply("c", range: NSRange(location: caret, length: end - caret), lines: false, ns: ns)
        case "u": return Outcome(undo: true)
        case "p", "P": return paste(before: command == "P", count: count, ns: ns, caret: caret)
        default: return Outcome(caret: move(command, ns, caret, count, given))
        }
    }

    // MARK: Operators

    private mutating func apply(_ op: Character, range: NSRange, lines: Bool, ns: NSString) -> Outcome {
        guard range.length > 0 || op == "c" else { return Outcome() }
        register = ns.substring(with: range)
        registerIsLines = lines
        if lines && !register.hasSuffix("\n") { register += "\n" }
        if op == "y" { return Outcome(caret: range.location) }
        var cut = range, caret = range.location, insert = ""
        if op == "c" {
            enterInsert()
            if lines {                      // keep the line itself and its indentation
                let first = Self.firstText(ns, range.location)
                insert = ns.substring(with: NSRange(location: range.location, length: first - range.location))
                if ns.substring(with: range).hasSuffix("\n") { cut.length -= 1 }
                caret = range.location + (insert as NSString).length
            }
        } else if lines && NSMaxRange(range) == ns.length && range.location > 0 && !ns.substring(with: range).hasSuffix("\n") {
            cut = NSRange(location: range.location - 1, length: range.length + 1)       // last line: take the break before it
            caret = Self.lineStart(ns, range.location - 1)
        }
        return Outcome(edit: .init(range: cut, text: insert, selection: NSRange(location: caret, length: 0)))
    }

    private func paste(before: Bool, count: Int, ns: NSString, caret: Int) -> Outcome {
        guard !register.isEmpty else { return Outcome() }
        var text = String(repeating: register, count: min(count, 100))
        if registerIsLines {
            let line = ns.lineRange(for: NSRange(location: caret, length: 0))
            let at = before ? line.location : NSMaxRange(line)
            let needsBreak = !before && !ns.substring(with: line).hasSuffix("\n")
            if needsBreak { text = "\n" + text.dropLast() }
            return Outcome(edit: .init(range: NSRange(location: at, length: 0), text: text,
                                       selection: NSRange(location: at + (needsBreak ? 1 : 0), length: 0)))
        }
        let at = before ? caret : min(Self.lineEnd(ns, caret), caret + 1)
        return Outcome(edit: .init(range: NSRange(location: at, length: 0), text: text,
                                   selection: NSRange(location: at + max(0, (text as NSString).length - 1), length: 0)))
    }

    // MARK: Motions

    private mutating func move(_ motion: String, _ ns: NSString, _ caret: Int, _ count: Int, _ given: Int?) -> Int? {
        switch motion {
        case "h": return max(Self.lineStart(ns, caret), caret - count)
        case "l": return min(Self.lineEnd(ns, caret), caret + count)
        case "0": return Self.lineStart(ns, caret)
        case "^": return Self.firstText(ns, caret)
        case "$": return max(Self.lineStart(ns, caret), Self.lineEnd(ns, caret) - 1)
        case "gg", "G":
            if given == nil { return Self.firstText(ns, motion == "gg" ? 0 : ns.length) }
            var at = 0
            for _ in 1..<max(1, count) {
                let next = NSMaxRange(ns.lineRange(for: NSRange(location: at, length: 0)))
                if next >= ns.length { break }
                at = next
            }
            return Self.firstText(ns, at)
        case "j", "k":
            let wanted = column ?? caret - Self.lineStart(ns, caret)
            column = wanted
            var start = Self.lineStart(ns, caret)
            for _ in 0..<count {
                if motion == "j" {
                    let next = NSMaxRange(ns.lineRange(for: NSRange(location: start, length: 0)))
                    if next == start || (next == ns.length && !(ns.length > 0 && ns.character(at: ns.length - 1) == 10)) { break }
                    start = next
                } else {
                    if start == 0 { break }
                    start = Self.lineStart(ns, start - 1)
                }
            }
            return min(Self.lineEnd(ns, start), start + wanted)
        case "w", "b", "e":
            var at = caret
            for _ in 0..<count { at = Self.word(motion, ns, at) }
            return at
        default: return nil
        }
    }

    private static func kind(_ c: unichar) -> Int {     // 0 space, 1 word, 2 punctuation
        if c == 32 || c == 9 || c == 10 { return 0 }
        if c == 95 || (48...57).contains(c) || (65...90).contains(c) || (97...122).contains(c) || c > 127 { return 1 }
        return 2
    }

    private static func word(_ motion: String, _ ns: NSString, _ from: Int) -> Int {
        var i = from
        func k(_ i: Int) -> Int { kind(ns.character(at: i)) }
        if motion == "w" {
            guard i < ns.length else { return i }
            let first = k(i)
            while i < ns.length, first != 0, k(i) == first { i += 1 }
            while i < ns.length, k(i) == 0 { i += 1 }
        } else if motion == "b" {
            i -= 1
            while i > 0, k(i) == 0 { i -= 1 }
            while i > 0, k(i - 1) == k(i) { i -= 1 }
            i = max(0, i)
        } else {
            i += 1
            while i < ns.length, k(i) == 0 { i += 1 }
            guard i < ns.length else { return max(from, ns.length - 1) }
            while i + 1 < ns.length, k(i + 1) == k(i) { i += 1 }
        }
        return i
    }

    static func lineStart(_ ns: NSString, _ at: Int) -> Int { ns.lineRange(for: NSRange(location: min(at, ns.length), length: 0)).location }
    static func lineEnd(_ ns: NSString, _ at: Int) -> Int {
        let line = ns.lineRange(for: NSRange(location: min(at, ns.length), length: 0)), end = NSMaxRange(line)
        return line.length > 0 && ns.character(at: end - 1) == 10 ? end - 1 : end
    }
    static func firstText(_ ns: NSString, _ at: Int) -> Int {
        var i = lineStart(ns, at)
        let end = lineEnd(ns, at)
        while i < end, ns.character(at: i) == 32 || ns.character(at: i) == 9 { i += 1 }
        return i
    }
    static func lines(_ ns: NSString, _ at: Int, _ count: Int) -> NSRange {
        var range = ns.lineRange(for: NSRange(location: at, length: 0))
        for _ in 1..<max(1, count) where NSMaxRange(range) < ns.length {
            range = NSUnionRange(range, ns.lineRange(for: NSRange(location: NSMaxRange(range), length: 0)))
        }
        return range
    }
}
