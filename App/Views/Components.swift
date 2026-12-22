import AppKit
import Py150Core
import SwiftUI

/// Text with `code`, **bold**, *italic* and ``` blocks. A small parser of its own: full Markdown would misread code such as a*b*c.
struct Prose: View {
    let text: String
    var rich = true
    init(_ text: String, rich: Bool = true) { self.text = text; self.rich = rich }

    var body: some View {
        let parts = text.components(separatedBy: "```")
        VStack(alignment: .leading, spacing: 10) {
            ForEach(parts.indices, id: \.self) { i in
                if i % 2 == 1 { CodeBlock(code: parts[i].trimmingCharacters(in: .newlines).replacingOccurrences(of: "^(python|text)\n", with: "", options: .regularExpression)) }
                else {
                    ForEach(Array(paragraphs(parts[i]).enumerated()), id: \.offset) { _, p in
                        Text(Self.inline(p, rich: rich)).lineSpacing(3).fixedSize(horizontal: false, vertical: true)
                    }
                }
            }
        }
        .textSelection(.enabled)
    }

    private func paragraphs(_ text: String) -> [String] {
        text.components(separatedBy: "\n\n").map { $0.trimmingCharacters(in: .whitespacesAndNewlines) }.filter { !$0.isEmpty }
    }

    static func inline(_ text: String, rich: Bool = true) -> AttributedString {
        var out = AttributedString()
        for (i, piece) in text.components(separatedBy: "`").enumerated() {
            if i % 2 == 1 {
                var code = AttributedString(piece)
                code.font = .system(.body, design: .monospaced)
                code.backgroundColor = Color(nsColor: CodeTheme.dynamic(0xEBEEF2, 0x31363F))
                out += code
            } else { out += rich ? emphasis(piece) : AttributedString(piece) }
        }
        return out
    }

    private static let marks = try! NSRegularExpression(pattern: #"\*\*(.+?)\*\*|(?<![\w*])\*(?=\S)([^*\n]+?)(?<=\S)\*(?![\w*])"#)
    private static func emphasis(_ text: String) -> AttributedString {
        var out = AttributedString(), at = 0
        let ns = text as NSString
        for m in marks.matches(in: text, range: NSRange(location: 0, length: ns.length)) {
            out += AttributedString(ns.substring(with: NSRange(location: at, length: m.range.location - at)))
            let bold = m.range(at: 1).location != NSNotFound
            var inner = AttributedString(ns.substring(with: m.range(at: bold ? 1 : 2)))
            inner.inlinePresentationIntent = bold ? .stronglyEmphasized : .emphasized
            out += inner
            at = NSMaxRange(m.range)
        }
        return out + AttributedString(ns.substring(from: at))
    }
}

struct CodeBlock: View {
    let code: String
    var copyable = false
    @Environment(AppModel.self) private var app
    var body: some View {
        ScrollView(.horizontal, showsIndicators: false) {
            Text(CodeTheme.attributed(code.trimmingCharacters(in: .newlines), size: app.prefs.fontSize)).lineSpacing(3).textSelection(.enabled).fixedSize()
                .padding(12)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(Color(nsColor: CodeTheme.background), in: .rect(cornerRadius: 8))
        .overlay(RoundedRectangle(cornerRadius: 8).strokeBorder(.separator))
        .overlay(alignment: .topTrailing) { if copyable { CopyButton(text: code).padding(6) } }
    }
}

struct CopyButton: View {
    let text: String
    @State private var copied = false
    var body: some View {
        Button(copied ? "Copied" : "Copy", systemImage: copied ? "checkmark" : "doc.on.doc") {
            NSPasteboard.general.clearContents()
            NSPasteboard.general.setString(text, forType: .string)
            copied = true
            Task { try? await Task.sleep(for: .seconds(1.5)); copied = false }
        }
        .controlSize(.small)
    }
}

struct OutputBlock: View {
    let text: String
    var body: some View {
        Text(text.isEmpty ? "(no output)" : text.trimmingCharacters(in: .newlines))
            .font(.system(.callout, design: .monospaced)).foregroundStyle(text.isEmpty ? .secondary : .primary)
            .textSelection(.enabled).frame(maxWidth: .infinity, alignment: .leading).padding(10)
            .background(.quaternary.opacity(0.5), in: .rect(cornerRadius: 6))
    }
}

/// Raw traceback first, then what it means and how to fix it.
struct ErrorCard: View {
    let error: PythonError
    var code = ""
    var body: some View {
        let friendly = TracebackTranslator.translate(error, code: code)
        VStack(alignment: .leading, spacing: 8) {
            if !error.traceback.isEmpty {
                ScrollView(.horizontal, showsIndicators: false) {
                    Text(error.traceback.trimmingCharacters(in: .newlines)).font(.system(.caption, design: .monospaced)).foregroundStyle(.secondary).textSelection(.enabled).fixedSize()
                }
            }
            Label { Text(Prose.inline(friendly.title)).font(.headline) } icon: { Image(systemName: "exclamationmark.triangle.fill").foregroundStyle(.bad) }
            Text(Prose.inline(friendly.explanation)).fixedSize(horizontal: false, vertical: true)
            Label { Text(Prose.inline(friendly.fix)).fixedSize(horizontal: false, vertical: true) } icon: { Image(systemName: "wrench.adjustable.fill").foregroundStyle(Color.accentColor) }
        }
        .textSelection(.enabled)
        .padding(12).frame(maxWidth: .infinity, alignment: .leading)
        .background(Color(nsColor: CodeTheme.errorLine).opacity(0.55), in: .rect(cornerRadius: 8))
    }
}

/// A small editable program with a Run button.
struct RunnableSnippet: View {
    let original: String
    let expected: String?
    var onRun: ((ScriptResult) -> Void)?
    @Environment(AppModel.self) private var app
    @State private var code: String
    @State private var result: ScriptResult?
    @State private var failure: String?
    @State private var running = false

    init(code: String, expected: String? = nil, onRun: ((ScriptResult) -> Void)? = nil) {
        original = code; self.expected = expected; self.onRun = onRun
        _code = State(initialValue: code)
    }

    private var height: CGFloat {
        let lines = max(1, code.components(separatedBy: "\n").count)
        return min(420, CGFloat(lines) * (app.prefs.fontSize * 1.42) + 34)
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            CodeEditor(text: $code, style: .init(fontSize: app.prefs.fontSize, tabWidth: app.prefs.tabWidth, showWhitespace: app.prefs.showWhitespace, showGutter: false), label: "Example code, editable")
                .frame(height: height)
                .clipShape(.rect(cornerRadius: 8))
                .overlay(RoundedRectangle(cornerRadius: 8).strokeBorder(.separator))
            HStack {
                Button(running ? "Running…" : "Run", systemImage: "play.fill") { run() }.disabled(running || app.python.interpreter == nil)
                if code != original { Button("Restore Example") { code = original; result = nil; failure = nil } }
                if let expected, let result, result.error == nil {
                    if result.stdout == expected { Label("Matches the expected output", systemImage: "checkmark.circle.fill").foregroundStyle(.good) }
                    else if code != original { Text("Different from the original output").foregroundStyle(.secondary) }
                }
                if app.python.interpreter == nil { PythonMissingNote() }
            }
            if let failure { Text(failure).foregroundStyle(.bad) }
            if let result {
                if !result.stdout.isEmpty || result.error == nil { OutputBlock(text: result.stdout) }
                if let error = result.error { ErrorCard(error: error, code: code) }
            }
        }
    }

    private func run() {
        running = true
        failure = nil
        Task {
            defer { running = false }
            do { let r = try await app.runner.runScript(code: code); result = r; onRun?(r) }
            catch { failure = error.localizedDescription }
        }
    }
}

struct PythonMissingNote: View {
    @Environment(AppModel.self) private var app
    var body: some View {
        if app.python == .checking { Text("Looking for Python…").foregroundStyle(.secondary) }
        else { SettingsLink { Label("Python setup needed", systemImage: "exclamationmark.triangle.fill") }.buttonStyle(.link) }
    }
}

/// Multiple choice with feedback. A wrong answer can be tried again.
struct QuizView: View {
    let quiz: Quiz
    var monospaced = false
    var onAnswer: (Bool) -> Void = { _ in }
    @State private var chosen: Int?

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            if !quiz.question.isEmpty { Text(Prose.inline(quiz.question)).font(.headline).fixedSize(horizontal: false, vertical: true) }
            ForEach(quiz.choices.indices, id: \.self) { i in
                Button { choose(i) } label: {
                    HStack(alignment: .firstTextBaseline) {
                        Image(systemName: icon(i)).foregroundStyle(tint(i))
                        Text(monospaced ? AttributedString(quiz.choices[i]) : Prose.inline(quiz.choices[i]))
                            .font(monospaced ? .system(.body, design: .monospaced) : .body)
                            .multilineTextAlignment(.leading).fixedSize(horizontal: false, vertical: true)
                        Spacer(minLength: 0)
                    }
                    .padding(.horizontal, 12).padding(.vertical, 8)
                    .contentShape(.rect)
                    .background(chosen == i ? tint(i).opacity(0.14) : Color.primary.opacity(0.04), in: .rect(cornerRadius: 7))
                    .overlay(RoundedRectangle(cornerRadius: 7).strokeBorder(chosen == i ? tint(i) : Color.primary.opacity(0.12)))
                }
                .buttonStyle(.plain)
                .disabled(chosen == quiz.answer)
            }
            if let chosen {
                if chosen == quiz.answer { Text(Prose.inline("**Correct.** " + quiz.rationale)).fixedSize(horizontal: false, vertical: true) }
                else { Text("Not quite. Try another one.").foregroundStyle(.secondary) }
            }
        }
    }
    private func choose(_ i: Int) { chosen = i; onAnswer(i == quiz.answer) }
    private func icon(_ i: Int) -> String { chosen != i ? "circle" : i == quiz.answer ? "checkmark.circle.fill" : "xmark.circle.fill" }
    private func tint(_ i: Int) -> Color { chosen != i ? .secondary : i == quiz.answer ? .good : .bad }
}

extension ShapeStyle where Self == Color {
    static var good: Color { Color(nsColor: CodeTheme.good) }
    static var bad: Color { Color(nsColor: CodeTheme.bad) }
    static var warn: Color { Color(nsColor: CodeTheme.warn) }
    static var due: Color { Color(nsColor: CodeTheme.due) }
}

struct Tag: View {
    let text: String
    var symbol: String?
    var color: Color = .secondary
    init(_ text: String, symbol: String? = nil, color: Color = .secondary) { self.text = text; self.symbol = symbol; self.color = color }
    var body: some View {
        HStack(spacing: 4) {
            if let symbol { Image(systemName: symbol).imageScale(.small).foregroundStyle(color) }
            Text(text)
        }
        .font(.callout).lineLimit(1).fixedSize()
        .padding(.horizontal, 8).padding(.vertical, 3)
        .background(color.opacity(0.13), in: .rect(cornerRadius: 5))
    }
}

extension Difficulty {
    var color: Color { self == .easy ? .good : self == .medium ? .warn : .bad }
    var tag: Tag { Tag(rawValue, symbol: self == .easy ? "1.circle.fill" : self == .medium ? "2.circle.fill" : "3.circle.fill", color: color) }
}
extension ProblemStatus {
    var color: Color {
        switch self { case .new: .secondary; case .inProgress: .warn; case .due: .due; case .solved: .good }
    }
}

/// A titled part of a page.
struct PageSection<Content: View>: View {
    let title: String
    @ViewBuilder var content: Content
    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            Text(title).font(.title3.weight(.semibold)).accessibilityAddTraits(.isHeader)
            content
        }
        .frame(maxWidth: .infinity, alignment: .leading)
    }
}

/// What the same thing looks like in Swift or C-style languages. Hidden when switched off in Settings.
struct ComparisonNote: View {
    let text: String?
    @Environment(AppModel.self) private var app
    var body: some View {
        if let text, app.prefs.showComparisons {
            Label { Text(Prose.inline(text)).fixedSize(horizontal: false, vertical: true) } icon: { Image(systemName: "arrow.left.arrow.right").foregroundStyle(Color.accentColor) }
                .help("Comparison with Swift and C-style languages. Can be switched off in Settings.")
                .padding(10).frame(maxWidth: .infinity, alignment: .leading)
                .background(Color.accentColor.opacity(0.09), in: .rect(cornerRadius: 7))
                .accessibilityLabel("Compared with Swift: \(text)")
        }
    }
}

func minutes(_ seconds: Int) -> String {
    seconds < 60 ? "under 1 min" : seconds < 3600 ? "\(seconds / 60) min" : "\(seconds / 3600) h \(seconds % 3600 / 60) min"
}
