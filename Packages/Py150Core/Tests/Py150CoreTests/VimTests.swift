import XCTest
@testable import Py150Core

final class VimTests: XCTestCase {
    /// Types keys into a fake editor. `|` marks the caret in input and result.
    private func type(_ keys: String, in marked: String, file: StaticString = #filePath, line: UInt = #line) -> (text: String, mode: VimEngine.Mode) {
        var vim = VimEngine()
        var caret = (marked as NSString).range(of: "|").location
        var text = marked.replacingOccurrences(of: "|", with: "")
        for key in keys {
            let r = vim.key(key, text: text, selection: NSRange(location: caret, length: 0))
            if let e = r.edit {
                text = (text as NSString).replacingCharacters(in: e.range, with: e.text)
                caret = e.selection.location
            } else if let c = r.caret { caret = c }
            XCTAssertLessThanOrEqual(caret, (text as NSString).length, file: file, line: line)
        }
        return ((text as NSString).replacingCharacters(in: NSRange(location: caret, length: 0), with: "|"), vim.mode)
    }

    func testMotions() {
        XCTAssertEqual(type("w", in: "|foo bar").text, "foo |bar")
        XCTAssertEqual(type("2w", in: "|a.b c").text, "a.|b c")
        XCTAssertEqual(type("b", in: "foo ba|r").text, "foo |bar")
        XCTAssertEqual(type("e", in: "|foo bar").text, "fo|o bar")
        XCTAssertEqual(type("$", in: "|abc\nd").text, "ab|c\nd")
        XCTAssertEqual(type("0", in: "  ab|c").text, "|  abc")
        XCTAssertEqual(type("^", in: "  ab|c").text, "  |abc")
        XCTAssertEqual(type("jj", in: "ab|c\nd\nxyz").text, "abc\nd\nxy|z")
        XCTAssertEqual(type("j", in: "ab|c").text, "ab|c")
        XCTAssertEqual(type("k", in: "abc\nd|e").text, "a|bc\nde")
        XCTAssertEqual(type("G", in: "|a\nb\nc").text, "a\nb\n|c")
        XCTAssertEqual(type("gg", in: "a\nb|").text, "|a\nb")
        XCTAssertEqual(type("2G", in: "|a\nb\nc").text, "a\n|b\nc")
        XCTAssertEqual(type("10l", in: "|abcdefghijklm").text, "abcdefghij|klm")
        XCTAssertEqual(type("3h", in: "ab|c").text, "|abc")
    }

    func testEditing() {
        XCTAssertEqual(type("x", in: "a|bc").text, "a|c")
        XCTAssertEqual(type("dd", in: "a\nb|b\nc").text, "a\n|c")
        XCTAssertEqual(type("dd", in: "a\nb|b").text, "|a")
        XCTAssertEqual(type("2dd", in: "|a\nb\nc").text, "|c")
        XCTAssertEqual(type("dw", in: "|foo bar").text, "|bar")
        XCTAssertEqual(type("d$", in: "ab|cd\ne").text, "ab|\ne")
        XCTAssertEqual(type("D", in: "ab|cd").text, "ab|")
        XCTAssertEqual(type("rz", in: "a|bc").text, "a|zc")
        XCTAssertEqual(type("yyp", in: "|a\nb").text, "a\n|a\nb")
        XCTAssertEqual(type("yyp", in: "a\n|b").text, "a\nb\n|b")
        XCTAssertEqual(type("ddP", in: "a\n|b\nc").text, "a\n|b\nc")
        XCTAssertEqual(type("dj", in: "|a\nb\nc").text, "|c")
        XCTAssertEqual(type("x", in: "|").text, "|")
        XCTAssertEqual(type("dd", in: "|").text, "|")
    }

    func testInsertMode() {
        let word = type("cw", in: "|foo bar")
        XCTAssertEqual(word.text, "| bar"); XCTAssertEqual(word.mode, .insert)
        XCTAssertEqual(type("cc", in: "  ab|c\nd").text, "  |\nd")
        XCTAssertEqual(type("o", in: "if x|:\ny").text, "if x:\n    |\ny")
        XCTAssertEqual(type("O", in: "  a|b").text, "  |\n  ab")
        XCTAssertEqual(type("A", in: "|ab\nc").text, "ab|\nc")
        XCTAssertEqual(type("I", in: "  ab|c").text, "  |abc")
        var vim = VimEngine()
        vim.enterInsert()
        XCTAssertEqual(vim.escape(text: "abc", caret: 3), 2)
        XCTAssertEqual(vim.mode, .normal)
    }
}
