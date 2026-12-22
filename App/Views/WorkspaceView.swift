import Py150Core
import SwiftUI

/// Right side of a lesson: editor on top, results and debugger below.
struct WorkspaceView: View {
    @Bindable var lesson: LessonModel
    @Environment(AppModel.self) private var app
    @State private var vimMode = VimEngine.Mode.normal

    private var style: CodeEditor.Style {
        .init(fontSize: app.prefs.fontSize, tabWidth: app.prefs.tabWidth, showWhitespace: app.prefs.showWhitespace, vim: app.prefs.vimMode)
    }

    var body: some View {
        PaneSplit(.vertical, key: "console", fraction: 0.58, minFirst: 180, minSecond: 160) {
            VStack(spacing: 0) {
                bar
                Divider()
                CodeEditor(text: $lesson.code, style: style, traceLine: lesson.traceLine, errorLine: lesson.errorLine,
                           selectBlank: lesson.selectBlank, label: "Your solution", onVimMode: { mode in
                               if mode != vimMode { DispatchQueue.main.async { vimMode = mode } } })
                    .id("\(lesson.problem.id)-\(lesson.isGuided)")
                Divider()
                statusBar
            }
        } second: {
            VStack(spacing: 0) {
                Picker("Panel", selection: $lesson.tab) {
                    ForEach(PaneTab.allCases.filter { $0 != .tutor || app.prefs.tutorEnabled }) { Text($0.rawValue).tag($0) }
                }
                .pickerStyle(.segmented).labelsHidden().padding(8)
                Divider()
                panel.frame(maxWidth: .infinity, maxHeight: .infinity)
            }
        }
    }

    private var bar: some View {
        HStack {
            if lesson.isBusy {
                Button("Stop", systemImage: "stop.fill") { lesson.stop() }
                ProgressView().controlSize(.small)
            } else {
                Button("Run", systemImage: "play.fill") { lesson.runTests(.visible) }.help("Run the visible tests (⌘↩)")
                Button("Submit", systemImage: "checkmark.seal") { lesson.runTests(.all) }.help("Run all tests and check mastery (⇧⌘↩)")
                Button("Trace", systemImage: "ladybug") { lesson.startTrace() }.help("Step through your code (⇧⌘D)")
            }
            Spacer()
            if app.python.interpreter == nil { PythonMissingNote() }
            Button("Reset", systemImage: "arrow.counterclockwise") { lesson.confirmingReset = true }.help("Reset to the starter code (⌘R)").labelStyle(.iconOnly)
        }
        .padding(8)
    }

    private var statusBar: some View {
        HStack(spacing: 14) {
            if app.prefs.vimMode { Text(vimMode.rawValue).fontWeight(.semibold) }
            if lesson.isGuided { Text(lesson.openBlanks == 0 ? "All blanks filled" : "\(lesson.openBlanks) blanks open") } else { Text("Independent") }
            if PythonEditing.mixesTabsAndSpaces(lesson.code) { Label("Tabs and spaces are mixed", systemImage: "exclamationmark.triangle.fill").foregroundStyle(.warn) }
            Spacer()
            Text("Time on this problem: \(minutes(lesson.secondsSpent))")
        }
        .font(.caption).foregroundStyle(.secondary).lineLimit(1).padding(.horizontal, 10).padding(.vertical, 5)
    }

    @ViewBuilder private var panel: some View {
        switch lesson.tab {
        case .results: ResultsPanel(lesson: lesson)
        case .debugger: DebuggerPanel(lesson: lesson)
        case .history: HistoryPanel(lesson: lesson)
        case .compare: ComparePanel(lesson: lesson)
        case .tutor: TutorPanel(lesson: lesson)
        }
    }
}

// MARK: Results

private struct ResultsPanel: View {
    let lesson: LessonModel
    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 10) {
                if let notice = lesson.notice { Label(notice, systemImage: "rectangle.and.pencil.and.ellipsis").foregroundStyle(.warn) }
                switch lesson.run {
                case .idle:
                    if lesson.notice == nil { Text("Press ⌘↩ to run the example tests, or ⇧⌘↩ to run all of them.").foregroundStyle(.secondary) }
                case .running(let scope): Text(scope == .all ? "Running all tests…" : "Running the example tests…").foregroundStyle(.secondary)
                case .failed(let message): Label(message, systemImage: "exclamationmark.triangle.fill").foregroundStyle(.bad)
                case .finished(let report, let scope): finished(report, scope)
                }
            }
            .padding(12).frame(maxWidth: .infinity, alignment: .leading)
        }
    }

    @ViewBuilder private func finished(_ report: RunReport, _ scope: TestScope) -> some View {
        if let error = report.loadError {
            Label("Your code could not be loaded", systemImage: "xmark.octagon.fill").font(.headline).foregroundStyle(.bad)
            if !report.loadOutput.isEmpty { OutputBlock(text: report.loadOutput) }
            ErrorCard(error: error, code: lesson.code)
        } else {
            Label("\(report.passedCount) of \(report.totalTests) tests passed", systemImage: report.allPassed ? "checkmark.circle.fill" : "xmark.circle.fill")
                .font(.headline).foregroundStyle(report.allPassed ? .good : .bad)
            if report.allPassed && scope == .visible {
                HStack {
                    Text("The examples work. Now try the hidden tests.")
                    Button("Run All Tests") { lesson.runTests(.all) }
                }
            }
            ForEach(report.results) { TestRow(result: $0, lesson: lesson, startOpen: $0.id == report.firstFailure?.id) }
            if report.results.count < report.totalTests { Text("\(report.totalTests - report.results.count) tests were not run.").foregroundStyle(.secondary) }
        }
    }
}

private struct TestRow: View {
    let result: TestResult
    let lesson: LessonModel
    @State private var isOpen: Bool
    init(result: TestResult, lesson: LessonModel, startOpen: Bool) { self.result = result; self.lesson = lesson; _isOpen = State(initialValue: startOpen) }

    var body: some View {
        DisclosureGroup(isExpanded: $isOpen) {
            VStack(alignment: .leading, spacing: 8) {
                Grid(alignment: .topLeading, horizontalSpacing: 10, verticalSpacing: 6) {
                    GridRow { label("Input"); value(AttributedString(result.input)) }
                    if result.passed || result.error != nil || result.actual.isEmpty { GridRow { label("Expected"); value(AttributedString(result.expected)) } }
                    else {
                        let d = LineDiff.split(result.expected, result.actual)
                        GridRow { label("Expected"); value(marked(d.prefix, d.a, d.suffix, .good)) }
                        GridRow { label("Actual"); value(marked(d.prefix, d.b, d.suffix, .bad)) }
                    }
                    if result.passed { GridRow { label("Actual"); value(AttributedString(result.actual)) } }
                }
                if let note = result.note { Text(Prose.inline(note)).fixedSize(horizontal: false, vertical: true) }
                if let out = result.stdout, !out.isEmpty { Text("Printed").font(.caption).foregroundStyle(.secondary); OutputBlock(text: out) }
                if let error = result.error { ErrorCard(error: error, code: lesson.code) }
                if !result.passed { Button("Trace Execution", systemImage: "ladybug") { lesson.startTrace(testIndex: result.index) }.disabled(lesson.isBusy) }
            }
            .padding(.vertical, 6)
        } label: {
            HStack {
                Image(systemName: result.passed ? "checkmark.circle.fill" : result.timedOut == true ? "clock.badge.xmark.fill" : "xmark.circle.fill")
                    .foregroundStyle(result.passed ? .good : .bad).accessibilityLabel(result.passed ? "Passed" : "Failed")
                Text(result.name)
                if result.hidden { Text("hidden").font(.caption).foregroundStyle(.secondary) }
                Spacer()
                if let ms = result.ms { Text(ms < 1 ? "<1 ms" : "\(Int(ms)) ms").font(.caption.monospacedDigit()).foregroundStyle(.secondary) }
            }
            .contentShape(.rect).onTapGesture { isOpen.toggle() }
        }
    }
    private func label(_ text: String) -> some View { Text(text).font(.callout).foregroundStyle(.secondary) }
    private func value(_ text: AttributedString) -> some View {
        Text(text).font(.system(.callout, design: .monospaced)).textSelection(.enabled).fixedSize(horizontal: false, vertical: true).frame(maxWidth: .infinity, alignment: .leading)
    }
    private func marked(_ prefix: String, _ middle: String, _ suffix: String, _ color: Color) -> AttributedString {
        var m = AttributedString(middle)
        m.backgroundColor = color.opacity(0.28)
        m.inlinePresentationIntent = .stronglyEmphasized
        return AttributedString(prefix) + m + AttributedString(suffix)
    }
}

// MARK: Debugger

private struct DebuggerPanel: View {
    @Bindable var lesson: LessonModel
    var body: some View {
        if let trace = lesson.trace, let step = lesson.step {
            VStack(spacing: 0) {
                controls(trace)
                Divider()
                ScrollView {
                    VStack(alignment: .leading, spacing: 12) {
                        Text(headline(step)).font(.headline)
                        if step.stack.count > 1 {
                            Text("Call stack").font(.callout).foregroundStyle(.secondary)
                            FlowLayout(spacing: 4) {
                                ForEach(Array(step.stack.enumerated()), id: \.offset) { i, name in
                                    HStack(spacing: 4) {
                                        VizCell(text: name, role: i == step.stack.count - 1 ? .active : .plain)
                                        if i < step.stack.count - 1 { Image(systemName: "chevron.right").imageScale(.small).foregroundStyle(.secondary) }
                                    }
                                }
                            }
                        }
                        Text("Variables").font(.callout).foregroundStyle(.secondary)
                        if step.locals.isEmpty { Text("None yet").foregroundStyle(.secondary) }
                        Grid(alignment: .topLeading, horizontalSpacing: 12, verticalSpacing: 8) {
                            ForEach(step.locals, id: \.name) { variable in
                                let changed = step.changed.contains(variable.name)
                                GridRow {
                                    HStack(spacing: 4) {
                                        Image(systemName: "circle.fill").font(.system(size: 6)).foregroundStyle(changed ? .warn : .clear)
                                        Text(variable.name).font(.system(.callout, design: .monospaced).weight(changed ? .bold : .regular))
                                    }
                                    .accessibilityLabel(changed ? "\(variable.name), just changed" : variable.name)
                                    Text(variable.value.type).font(.caption).foregroundStyle(.secondary)
                                    TraceValueView(value: variable.value)
                                }
                            }
                        }
                        if trace.truncated && lesson.traceIndex == trace.steps.count - 1 {
                            Text("Recording stopped after \(trace.steps.count) steps. Trace a smaller test to see everything.").foregroundStyle(.secondary)
                        }
                        if lesson.traceIndex == trace.steps.count - 1, let error = trace.report.error { ErrorCard(error: error, code: lesson.code) }
                    }
                    .padding(12).frame(maxWidth: .infinity, alignment: .leading)
                }
            }
        } else if let error = lesson.traceError {
            ScrollView {
                VStack(alignment: .leading, spacing: 10) {
                    Label(error, systemImage: "exclamationmark.triangle.fill")
                    if let e = lesson.trace?.report.error { ErrorCard(error: e, code: lesson.code) }
                }.padding(12).frame(maxWidth: .infinity, alignment: .leading)
            }
        } else if lesson.isTracing { ProgressView("Recording every step…") } else {
            ContentUnavailableView {
                Label("Watch your code run", systemImage: "ladybug")
            } description: { Text("Records up to 500 steps of one test and shows all variables after each line.") } actions: {
                Button("Start Trace") { lesson.startTrace() }
            }
        }
    }

    private func headline(_ step: TraceStep) -> String {
        if step.event == "return" { return "\(step.function) returns \(step.returned?.inline ?? "None")" }
        return "Next: line \(step.line) in \(step.function)"
    }

    private func controls(_ trace: TraceReport) -> some View {
        HStack {
            Button("Reset", systemImage: "backward.end.fill") { lesson.isPlaying = false; lesson.traceIndex = 0 }
            Button("Previous Step", systemImage: "backward.frame.fill") { lesson.isPlaying = false; lesson.moveTrace(-1) }.disabled(lesson.traceIndex == 0)
            Button(lesson.isPlaying ? "Pause" : "Play", systemImage: lesson.isPlaying ? "pause.fill" : "play.fill") { lesson.isPlaying.toggle() }
            Button("Next Step", systemImage: "forward.frame.fill") { lesson.isPlaying = false; lesson.moveTrace(1) }.disabled(lesson.traceIndex >= trace.steps.count - 1)
            Slider(value: Binding(get: { Double(lesson.traceIndex) }, set: { lesson.isPlaying = false; lesson.traceIndex = Int($0.rounded()) }), in: 0...Double(max(1, trace.steps.count - 1)))
                .accessibilityLabel("Step").accessibilityValue("\(lesson.traceIndex + 1) of \(trace.steps.count)")
            Text("\(lesson.traceIndex + 1)/\(trace.steps.count)").font(.callout.monospacedDigit()).foregroundStyle(.secondary)
            Text(lesson.traceTitle).font(.callout).foregroundStyle(.secondary).lineLimit(1)
        }
        .labelStyle(.iconOnly).padding(8)
    }
}

private struct TraceValueView: View {
    let value: TraceValue
    var body: some View {
        let items = value.items ?? []
        let simple = items.allSatisfy { ($0.items ?? []).isEmpty }
        if value.k == "list" && simple && !items.isEmpty && items.count <= 24 {
            FlowLayout(spacing: 3) { ForEach(items.indices, id: \.self) { VizCell(text: items[$0].inline, minWidth: 26) } }
        } else if value.k == "list" && !items.isEmpty && items.allSatisfy({ $0.k == "list" }) && items.count <= 14 {
            VStack(alignment: .leading, spacing: 2) { ForEach(items.indices, id: \.self) { Text(items[$0].inline).font(.system(.callout, design: .monospaced)) } }
        } else {
            Text(value.inline).font(.system(.callout, design: .monospaced)).textSelection(.enabled).fixedSize(horizontal: false, vertical: true)
        }
    }
}

// MARK: History and comparison

private struct HistoryPanel: View {
    let lesson: LessonModel
    @Environment(AppModel.self) private var app
    @State private var selected: Date?
    var body: some View {
        let _ = lesson.report                   // reload after each run
        let items = app.repository.snapshots(for: lesson.problem.id)
        if items.isEmpty {
            ContentUnavailableView("No runs yet", systemImage: "clock.arrow.circlepath", description: Text("Every run saves a version of your code here."))
        } else {
            PaneSplit(key: "history", fraction: 0.32, minFirst: 130, minSecond: 180) {
                List(items, id: \.createdAt, selection: $selected) { s in
                    VStack(alignment: .leading) {
                        Label("\(s.passed) of \(s.total)", systemImage: s.accepted ? "checkmark.seal.fill" : "circle.dotted").foregroundStyle(s.accepted ? .good : .primary)
                        Text(s.createdAt.formatted(date: .abbreviated, time: .shortened)).font(.caption).foregroundStyle(.secondary)
                    }
                }
            } second: {
                let shown = items.first { $0.createdAt == selected } ?? items[0]
                VStack(alignment: .leading) {
                    ScrollView { CodeBlock(code: shown.code, copyable: true).padding(8) }
                    Button("Load Into Editor") { lesson.load(shown.code) }.padding([.leading, .bottom], 8)
                }
                .frame(maxWidth: .infinity, alignment: .leading)
            }
        }
    }
}

private struct ComparePanel: View {
    let lesson: LessonModel
    @State private var hideComments = true
    var body: some View {
        if !lesson.canCompare {
            ContentUnavailableView("Solve it first", systemImage: "lock", description: Text("After you solve the problem or reveal the full solution, your code appears here next to the optimal one."))
        } else {
            let mine = hideComments ? LineDiff.withoutComments(lesson.code) : lesson.code
            let best = hideComments ? LineDiff.withoutComments(lesson.problem.solutions.optimal) : lesson.problem.solutions.optimal
            VStack(spacing: 0) {
                HStack { Text("Yours").frame(maxWidth: .infinity, alignment: .leading); Text("Optimal").frame(maxWidth: .infinity, alignment: .leading); Toggle("Hide comments", isOn: $hideComments) }
                    .font(.callout.weight(.medium)).padding(8)
                Divider()
                ScrollView {
                    VStack(spacing: 0) {
                        ForEach(LineDiff.rows(mine, best)) { row in
                            HStack(alignment: .top, spacing: 1) {
                                cell(row.left, row.kind == .same ? nil : .bad, "minus")
                                cell(row.right, row.kind == .same ? nil : .good, "plus")
                            }
                        }
                    }
                }
            }
        }
    }
    private func cell(_ text: String?, _ color: Color?, _ mark: String) -> some View {
        HStack(alignment: .firstTextBaseline, spacing: 4) {
            Image(systemName: mark).font(.system(size: 8, weight: .bold)).opacity(text != nil && color != nil ? 1 : 0)
            Text(CodeTheme.attributed(text ?? " ", size: 12)).textSelection(.enabled).fixedSize(horizontal: false, vertical: true)
        }
        .padding(.horizontal, 6).padding(.vertical, 1)
        .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
        .background(text == nil ? Color.primary.opacity(0.03) : color?.opacity(0.13) ?? .clear)
    }
}

// MARK: Tutor

private struct TutorPanel: View {
    let lesson: LessonModel
    @Environment(AppModel.self) private var app
    @State private var question = ""
    @State private var answer = ""
    @State private var problem: String?
    @State private var task: Task<Void, Never>?
    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            if app.prefs.tutorModel.isEmpty {
                Text("Choose a model under Settings, Tutor.").foregroundStyle(.secondary)
                SettingsLink { Text("Open Settings") }
            } else {
                ScrollView {
                    VStack(alignment: .leading, spacing: 8) {
                        if let problem { Label(problem, systemImage: "exclamationmark.triangle.fill").foregroundStyle(.bad) }
                        if answer.isEmpty { Text("Runs on this Mac with \(app.prefs.tutorModel). It sees the task, your code and the last result. Answers can be wrong.").foregroundStyle(.secondary) }
                        else { Prose(answer) }
                    }.frame(maxWidth: .infinity, alignment: .leading)
                }
                HStack {
                    TextField("Ask about your code", text: $question).onSubmit(ask)
                    if task == nil { Button("Ask", action: ask).disabled(question.trimmingCharacters(in: .whitespaces).isEmpty) }
                    else { ProgressView().controlSize(.small); Button("Stop") { task?.cancel(); task = nil } }
                }
            }
        }
        .padding(12)
        .onDisappear { task?.cancel() }
    }
    private func ask() {
        guard task == nil, !question.trimmingCharacters(in: .whitespaces).isEmpty else { return }
        problem = nil
        let failure = lesson.report.map { r in
            if let e = r.loadError { return "\(e.type): \(e.message)" }
            guard let f = r.firstFailure else { return "All tests that ran passed." }
            return "Test \(f.name): input \(f.input), expected \(f.expected), actual \(f.actual). \(f.error.map { "\($0.type): \($0.message) in line \($0.line ?? 0)" } ?? f.note ?? "")"
        } ?? "Not run yet."
        task = Task {
            defer { task = nil }
            do {
                answer = try await OllamaClient(endpoint: app.prefs.tutorEndpoint)
                    .ask(model: app.prefs.tutorModel, question: question, problem: lesson.problem.statement.description, code: lesson.code, failure: failure)
            } catch { if !Task.isCancelled { problem = error.localizedDescription } }
        }
    }
}
