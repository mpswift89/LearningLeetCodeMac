import XCTest
@testable import Py150Core

private var utc: Calendar { var c = Calendar(identifier: .gregorian); c.timeZone = TimeZone(identifier: "UTC")!; return c }
private func day(_ n: Int, hour: Int = 10) -> Date { utc.date(from: DateComponents(year: 2026, month: 1, day: n, hour: hour))! }

final class SpacedRepetitionTests: XCTestCase {
    let engine = SpacedRepetitionEngine(calendar: utc)

    func testGoodSequence() {
        var s = ReviewState(due: day(1)), intervals: [Int] = []
        for _ in 0..<4 { s = engine.review(s, grade: .good, now: s.due); intervals.append(s.intervalDays) }
        XCTAssertEqual(intervals, [1, 6, 15, 38])
        XCTAssertEqual(s.ease, 2.5, accuracy: 0.001)
    }

    func testAgainResetsAndStaysDue() {
        var s = ReviewState(ease: 2.5, intervalDays: 15, repetitions: 3, due: day(1))
        s = engine.review(s, grade: .again, now: day(2))
        XCTAssertEqual(s.repetitions, 0); XCTAssertEqual(s.lapses, 1)
        XCTAssertTrue(engine.isDue(s, now: day(2)))
        XCTAssertLessThan(s.ease, 2.5)
        s = engine.review(s, grade: .good, now: day(2))
        XCTAssertEqual(s.intervalDays, 1)
        XCTAssertFalse(engine.isDue(s, now: day(2, hour: 23)))
        XCTAssertTrue(engine.isDue(s, now: day(3, hour: 0)))
    }

    func testEaseFloorAndGradeOrder() {
        var s = ReviewState(due: day(1))
        for _ in 0..<20 { s = engine.review(s, grade: .again, now: day(1)) }
        XCTAssertEqual(s.ease, SpacedRepetitionEngine.minimumEase)
        let base = ReviewState(ease: 2.5, intervalDays: 10, repetitions: 3, due: day(1))
        let spans = ReviewGrade.allCases.map { engine.review(base, grade: $0, now: day(1)).intervalDays }
        XCTAssertEqual(spans, spans.sorted())
        XCTAssertEqual(Set(spans).count, 4)
    }
}

final class PaceTests: XCTestCase {
    let engine = PaceEngine(calendar: utc)
    func status(now: Int, solved: Set<Int> = [], active: [Int] = [], rest: [Int] = [], strict: Bool = false) -> PaceStatus {
        engine.status(start: day(1), now: day(now), solvedDays: solved, activeKeys: Set(active.map { engine.dayKey(day($0)) }),
                      restKeys: Set(rest.map { engine.dayKey(day($0)) }), solvedTodayCount: 0, strict: strict)
    }

    func testFlexibleAndStrict() {
        XCTAssertEqual(status(now: 1).focusDay, 1)
        let flexible = status(now: 5, solved: [1, 2])
        XCTAssertEqual(flexible.focusDay, 3)
        XCTAssertEqual(flexible.catchUp, [4])
        let strict = status(now: 5, solved: [1, 2], strict: true)
        XCTAssertEqual(strict.scheduledDay, 5); XCTAssertEqual(strict.focusDay, 5); XCTAssertEqual(strict.catchUp, [3, 4])
    }

    func testRestDaysPauseTheScheduleAndBridgeTheStreak() {
        let s = status(now: 5, solved: [1, 2, 3], active: [1, 2, 4], rest: [3])
        XCTAssertEqual(s.scheduledDay, 4)
        XCTAssertEqual(s.streak, 3)             // today is not lost yet
        XCTAssertEqual(status(now: 6, active: [1, 2, 4]).streak, 0)
        XCTAssertEqual(status(now: 6, active: [1, 2, 4]).longestStreak, 2)
    }

    func testBounds() {
        XCTAssertEqual(status(now: 1, solved: Set(1...150)).finished, true)
        XCTAssertEqual(engine.status(start: day(1), now: day(400), solvedDays: [], activeKeys: [], restKeys: [], solvedTodayCount: 0, strict: true).scheduledDay, 150)
        XCTAssertEqual(engine.status(start: day(9), now: day(2), solvedDays: [], activeKeys: [], restKeys: [], solvedTodayCount: 0, strict: true).scheduledDay, 1)
    }
}

final class EditingTests: XCTestCase {
    func testIndentAfterColonAndReturn() {
        XCTAssertEqual(PythonEditing.indent(after: "def f():"), "    ")
        XCTAssertEqual(PythonEditing.indent(after: "    if x:  # why: not"), "        ")
        XCTAssertEqual(PythonEditing.indent(after: "    x = 'a:'"), "    ")
        XCTAssertEqual(PythonEditing.indent(after: "        return x"), "    ")
        let edit = PythonEditing.newline(in: "for x in y:", selection: NSRange(location: 11, length: 0))
        XCTAssertEqual(edit.text, "\n    "); XCTAssertEqual(edit.selection.location, 16)
    }

    func testIndentDedentComment() {
        let text = "a\n    b\n\nc"
        let all = NSRange(location: 0, length: (text as NSString).length)
        XCTAssertEqual(PythonEditing.indentLines(in: text, selection: all).text, "    a\n        b\n\n    c")
        XCTAssertEqual(PythonEditing.dedentLines(in: "    a\n  b\n\tc", selection: NSRange(location: 0, length: 11)).text, "a\nb\nc")
        let commented = PythonEditing.toggleComment(in: text, selection: all).text
        XCTAssertEqual(commented, "# a\n#     b\n\n# c")
        XCTAssertEqual(PythonEditing.toggleComment(in: commented, selection: NSRange(location: 0, length: (commented as NSString).length)).text, text)
    }

    func testCaretStaysInsideAfterDedentAtLineStart() {
        let e = PythonEditing.dedentLines(in: "x\n    y", selection: NSRange(location: 2, length: 0))
        XCTAssertEqual(e.selection.location, 2)
    }

    func testBrackets() {
        let s = "f(a[0], ')')"
        XCTAssertEqual(PythonEditing.matchingBracket(in: s, at: 1), 11)
        XCTAssertEqual(PythonEditing.matchingBracket(in: s, at: 11), 1)
        XCTAssertEqual(PythonEditing.matchingBracket(in: s, at: 3), 5)
        XCTAssertNil(PythonEditing.matchingBracket(in: s, at: 9))
        XCTAssertNil(PythonEditing.matchingBracket(in: "((", at: 0))
        XCTAssertTrue(PythonEditing.mixesTabsAndSpaces("\ta\n    b"))
    }

    func testHighlighter() {
        let code = "@cache\ndef go(self, n: int) -> str:  # note\n    return f\"{n + 1} items\" + 'it\\'s' + ____ + x.sum"
        let found = PythonHighlighter.tokens(code).map { ($0.kind, (code as NSString).substring(with: $0.range)) }
        func has(_ k: TokenKind, _ t: String) -> Bool { found.contains { $0.0 == k && $0.1 == t } }
        XCTAssertTrue(has(.decorator, "@cache")); XCTAssertTrue(has(.definition, "go")); XCTAssertTrue(has(.selfName, "self"))
        XCTAssertTrue(has(.type, "int")); XCTAssertTrue(has(.comment, "# note")); XCTAssertTrue(has(.interpolation, "{n + 1}"))
        XCTAssertTrue(has(.string, "'it\\'s'")); XCTAssertTrue(has(.blank, "____")); XCTAssertFalse(has(.builtin, "sum"))
    }

    func testHighlighterNeverLeavesTheText() {
        for code in ["", "'", "f'{", "f\"{a[\"", "'''x", "\\", "\"\\", "é = 'ñ'", "@", "f'{{x}}'", "#"] {
            let n = (code as NSString).length
            for t in PythonHighlighter.tokens(code) { XCTAssertLessThanOrEqual(NSMaxRange(t.range), n, code) }
        }
    }

    func testDiff() {
        let rows = LineDiff.rows("a\nb\nc", "a\nB\nc\nd")
        XCTAssertEqual(rows.map(\.kind), [.same, .changed, .same, .added])
        let s = LineDiff.split("[1, 2, 3]", "[1, 5, 3]")
        XCTAssertEqual(s.prefix, "[1, "); XCTAssertEqual(s.a, "2"); XCTAssertEqual(s.b, "5"); XCTAssertEqual(s.suffix, ", 3]")
        XCTAssertEqual(LineDiff.withoutComments("x = 1  # one\n# all\ny = '#'"), "x = 1\ny = '#'")
    }
}

final class OllamaTests: XCTestCase {
    func testOnlyLoopbackIsAllowed() {
        XCTAssertNoThrow(try OllamaClient(endpoint: "http://localhost:11434"))
        XCTAssertNoThrow(try OllamaClient(endpoint: "http://127.0.0.1:11434"))
        for bad in ["http://example.com", "http://localhost.evil.com:11434", "ftp://localhost", "", "http://192.168.1.4:11434"] {
            XCTAssertThrowsError(try OllamaClient(endpoint: bad), bad)
        }
    }
}
