import Py150Core
import SwiftUI

struct LessonView: View {
    @Bindable var lesson: LessonModel
    @Environment(AppModel.self) private var app

    var body: some View {
        PaneSplit(key: "lesson", fraction: 0.5, minFirst: 360, minSecond: 360) {
            VStack(spacing: 0) {
                StageStrip(lesson: lesson)
                Divider()
                ScrollView {
                    VStack(alignment: .leading, spacing: 24) {
                        LessonHeader(problem: lesson.problem)
                        LessonStageContent(lesson: lesson)
                        StageFooter(lesson: lesson)
                    }
                    .padding(24).frame(maxWidth: 780, alignment: .leading).frame(maxWidth: .infinity)
                }
                .id(lesson.stage)           // start each stage at the top
            }
        } second: {
            WorkspaceView(lesson: lesson)
        }
        .confirmationDialog("Reset to the starter code?", isPresented: $lesson.confirmingReset) {
            Button("Reset Code", role: .destructive) { lesson.reset() }
        } message: { Text("Your current draft is replaced. You can undo this with ⌘Z, and earlier runs stay in History.") }
    }

}

/// What the current stage shows. Its width must fit the narrowest pane.
struct LessonStageContent: View {
    @Bindable var lesson: LessonModel
    var body: some View {
        switch lesson.stage {
        case .tool: ToolStage(problem: lesson.problem)
        case .understand: UnderstandStage(lesson: lesson)
        case .visualize: PageSection(title: lesson.problem.visualizer.title) { VisualizerPlayer(spec: lesson.problem.visualizer) }
        case .code: CodeStage(lesson: lesson)
        case .test: TestStage(lesson: lesson)
        case .debrief: DebriefStage(lesson: lesson)
        }
    }
}

private struct StageStrip: View {
    @Bindable var lesson: LessonModel
    var body: some View {
        HStack(spacing: 2) {
            ForEach(Stage.allCases) { stage in
                let selected = lesson.stage == stage, visited = stage.rawValue < lesson.progress.stage || lesson.progress.isSolved
                Button { lesson.stage = stage } label: {
                    VStack(spacing: 3) {
                        Image(systemName: visited && !selected ? "checkmark" : stage.symbol).frame(height: 16)
                        Text(stage.title).font(.caption).lineLimit(1).minimumScaleFactor(0.8)
                    }
                    .frame(maxWidth: .infinity).padding(.vertical, 7)
                    .foregroundStyle(selected ? Color.accentColor : visited ? .primary : .secondary)
                    .background(selected ? Color.accentColor.opacity(0.12) : .clear, in: .rect(cornerRadius: 6))
                    .contentShape(.rect)
                }
                .buttonStyle(.plain)
                .accessibilityLabel("Stage \(stage.rawValue + 1): \(stage.title)")
                .accessibilityAddTraits(selected ? .isSelected : [])
            }
        }
        .padding(6)
    }
}

private struct LessonHeader: View {
    let problem: Problem
    @Environment(AppModel.self) private var app
    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("Day \(problem.day)").font(.callout.weight(.medium)).foregroundStyle(.secondary)
            Text(problem.title).font(.largeTitle.weight(.bold)).fixedSize(horizontal: false, vertical: true)
            FlowLayout(spacing: 6) {
                problem.difficulty.tag
                Tag(problem.category, symbol: app.curriculum.categories.first { $0.name == problem.category }?.symbol)
                Tag("\(problem.estimatedMinutes) min", symbol: "clock")
                Link(destination: problem.leetcodeURL) { Label(problem.premium ? "Open on LeetCode (Premium)" : "Open on LeetCode", systemImage: "arrow.up.right.square") }
                    .padding(.vertical, 3)
            }
            if !problem.prerequisites.isEmpty { prerequisites }
        }
    }
    private var prerequisites: some View {
        FlowLayout(spacing: 6) {
            Text("Builds on").foregroundStyle(.secondary).padding(.vertical, 2)
            ForEach(problem.prerequisites, id: \.self) { item in
                if let id = Int(item), let other = app.curriculum.problem(id: id) {
                    Button("Day \(other.day): \(other.title)") { app.open(other) }.buttonStyle(.link)
                } else if let module = item.split(separator: ":").first?.split(separator: " ").last.flatMap({ Int($0) }) {
                    Button(item) { app.primerModule = module; app.primerPinned = true }.buttonStyle(.link)
                }
            }
            .padding(.vertical, 2)
        }.font(.callout)
    }
}

private struct StageFooter: View {
    @Bindable var lesson: LessonModel
    @Environment(AppModel.self) private var app
    var body: some View {
        HStack {
            if let previous = Stage(rawValue: lesson.stage.rawValue - 1) { Button("Back") { lesson.stage = previous } }
            Spacer()
            if let next = Stage(rawValue: lesson.stage.rawValue + 1) {
                Button("Continue: \(next.title)") { lesson.stage = next }.buttonStyle(.borderedProminent)
            } else if let next = app.curriculum.problem(day: lesson.problem.day + 1), lesson.progress.isSolved {
                Button("Next: Day \(next.day), \(next.title)") { app.open(next) }.buttonStyle(.borderedProminent)
            }
        }
        .controlSize(.large)
    }
}

// MARK: Stages

private struct ToolStage: View {
    let problem: Problem
    var body: some View {
        PageSection(title: "Python tool of the day: \(problem.pythonConcepts.badge)") {
            Prose(problem.pythonConcepts.toolOfTheDay)
            ComparisonNote(text: problem.pythonConcepts.cStyleComparison)
        }
        PageSection(title: "Try it") {
            Text("Run it, then change something and run it again.").foregroundStyle(.secondary)
            RunnableSnippet(code: problem.pythonConcepts.warmupCode, expected: problem.pythonConcepts.expectedWarmupOutput)
        }
    }
}

private struct UnderstandStage: View {
    let lesson: LessonModel
    @Environment(AppModel.self) private var app
    var body: some View {
        let s = lesson.problem.statement
        PageSection(title: "The task") { Prose(s.description) }
        PageSection(title: "Examples") {
            ForEach(s.examples.indices, id: \.self) { i in
                VStack(alignment: .leading, spacing: 4) {
                    Grid(alignment: .leadingFirstTextBaseline, horizontalSpacing: 10, verticalSpacing: 4) {
                        GridRow { Text("Input").foregroundStyle(.secondary); Text(s.examples[i].input).font(.system(.body, design: .monospaced)) }
                        GridRow { Text("Output").foregroundStyle(.secondary); Text(s.examples[i].output).font(.system(.body, design: .monospaced)) }
                    }
                    if let why = s.examples[i].explanation { Text(Prose.inline(why)).foregroundStyle(.secondary) }
                }
                .textSelection(.enabled).padding(12).frame(maxWidth: .infinity, alignment: .leading)
                .background(Color.primary.opacity(0.04), in: .rect(cornerRadius: 8))
            }
        }
        PageSection(title: "Limits") {
            ForEach(s.constraints, id: \.self) { c in Label { Text(Prose.inline(c)) } icon: { Image(systemName: "ruler").foregroundStyle(.secondary) } }
        }
        PageSection(title: "Spot the edge case") {
            QuizView(quiz: s.edgeCaseQuiz) { right in
                if lesson.progress.edgeQuizCorrect == nil { lesson.progress.edgeQuizCorrect = right; app.save() }
            }
        }
    }
}

private struct CodeStage: View {
    @Bindable var lesson: LessonModel
    var body: some View {
        PageSection(title: "Write it") {
            Picker("Mode", selection: $lesson.isGuided) {
                Text("Guided").tag(true)
                Text("Independent").tag(false)
            }
            .pickerStyle(.segmented).labelsHidden()
            Text(lesson.isGuided ? "Fill in the blanks: replace every ____ in the editor. Each mode keeps its own draft." : "An empty function: only the signature is given. Each mode keeps its own draft.").foregroundStyle(.secondary)
        }
        if lesson.isGuided { BlankList(lesson: lesson) }
        HintDrawer(lesson: lesson)
    }
}

private struct BlankList: View {
    let lesson: LessonModel
    @State private var shown: Set<Int> = []
    var body: some View {
        let blanks = lesson.problem.starterCode.blanks
        PageSection(title: "The blanks") {
            ForEach(blanks.indices, id: \.self) { i in
                HStack(alignment: .firstTextBaseline) {
                    Text("\(i + 1).").monospacedDigit().foregroundStyle(.secondary).frame(width: 22, alignment: .trailing)
                    Text(Prose.inline(blanks[i].nudge)).fixedSize(horizontal: false, vertical: true)
                    Spacer()
                    if shown.contains(i) { Text(CodeTheme.attributed(blanks[i].answer, size: 12)).textSelection(.enabled) }
                    else { Button("Show") { shown.insert(i); lesson.revealHint(max(1, lesson.progress.hintsUsed)) }.controlSize(.small).accessibilityLabel("Show answer \(i + 1)") }
                }
            }
            Button("Go to Next Blank", systemImage: "arrow.right.to.line") { lesson.selectBlank += 1 }.disabled(lesson.openBlanks == 0)
        }
    }
}

struct HintDrawer: View {
    let lesson: LessonModel
    @State private var open: Set<Int> = []
    @State private var confirming = false
    private let names = ["Intuition", "Blueprint", "Pseudocode", "Full solution"]
    var body: some View {
        PageSection(title: "Hints") {
            ForEach(lesson.problem.hints.indices, id: \.self) { i in
                let level = i + 1, used = lesson.progress.hintsUsed >= level
                DisclosureGroup(isExpanded: Binding(get: { open.contains(i) }, set: { show in
                    if !show { open.remove(i) }
                    else if level == lesson.problem.hints.count && !lesson.canCompare { confirming = true }
                    else { open.insert(i); lesson.revealHint(level) }
                })) {
                    Prose(lesson.problem.hints[i]).padding(.vertical, 6).frame(maxWidth: .infinity, alignment: .leading)
                } label: {
                    Label("\(level). \(names.indices.contains(i) ? names[i] : "Hint")", systemImage: used ? "lightbulb.fill" : "lightbulb")
                }
            }
        }
        .confirmationDialog("Show the full solution?", isPresented: $confirming) {
            Button("Show Solution") { open.insert(lesson.problem.hints.count - 1); lesson.revealHint(lesson.problem.hints.count) }
        } message: { Text("It also becomes available under Compare. You can still solve the problem yourself afterwards.") }
    }
}

private struct TestStage: View {
    let lesson: LessonModel
    var body: some View {
        let tests = lesson.problem.tests
        PageSection(title: "Run and debug") {
            Text("\(tests.visible.count) example tests are visible. \(tests.hidden.count) more check edge cases and speed. Passing all \(tests.all.count) marks the problem as solved.").fixedSize(horizontal: false, vertical: true)
            FlowLayout {
                Button("Run Examples", systemImage: "play.fill") { lesson.runTests(.visible) }
                Button("Run All Tests", systemImage: "checkmark.seal.fill") { lesson.runTests(.all) }.buttonStyle(.borderedProminent)
                Button("Trace", systemImage: "ladybug") { lesson.startTrace() }
            }
            .controlSize(.large).disabled(lesson.isBusy)
        }
        if let report = lesson.report {
            PageSection(title: "Last run") {
                Label("\(report.passedCount) of \(report.totalTests) passed", systemImage: report.allPassed ? "checkmark.circle.fill" : "xmark.circle.fill")
                    .foregroundStyle(report.allPassed ? .good : .bad).font(.headline)
                if let failed = report.firstFailure {
                    Text("The first failure is “\(failed.name)”. Trace it to watch your variables line by line.")
                    Button("Trace This Test", systemImage: "ladybug") { lesson.startTrace(testIndex: failed.index) }.disabled(lesson.isBusy)
                }
            }
        }
        PageSection(title: "Stuck?") {
            Text("1. Read the last line of the error first: it names the problem.\n2. Compare expected and actual for the smallest failing test.\n3. Trace that test and stop where a variable is not what you expected.").lineSpacing(4)
        }
        HintDrawer(lesson: lesson)
    }
}

private struct DebriefStage: View {
    let lesson: LessonModel
    @Environment(AppModel.self) private var app
    @State private var confidence = 3
    @State private var rated: ReviewGrade?
    var body: some View {
        let p = lesson.problem
        if !lesson.progress.isSolved {
            ContentUnavailableView {
                Label("Not solved yet", systemImage: "flag.checkered")
            } description: { Text("Pass all tests to rate this problem and add it to your reviews.") } actions: {
                Button("Go to Test") { lesson.stage = .test }
            }
        } else {
            Label("Solved. Badge unlocked: \(p.pythonConcepts.badge)", systemImage: "checkmark.seal.fill").font(.headline).foregroundStyle(.good)
        }
        PageSection(title: "How fast is the optimal solution?") {
            ComplexityQuiz(problem: p, answered: lesson.progress.complexityQuizCorrect != nil) { right in
                if lesson.progress.complexityQuizCorrect == nil { lesson.progress.complexityQuizCorrect = right; app.save() }
            }
        }
        if lesson.canCompare {
            PageSection(title: "Two ways to solve it") {
                if let brute = p.solutions.bruteForce {
                    Text("Brute force").font(.headline)
                    CodeBlock(code: brute, copyable: true)
                    if let note = p.solutions.bruteForceNote { Prose(note) }
                }
                Text("Optimal").font(.headline)
                CodeBlock(code: p.solutions.optimal, copyable: true)
                Prose(p.solutions.comparison)
            }
        }
        if lesson.progress.isSolved {
            PageSection(title: "Your flashcard") {
                VStack(alignment: .leading, spacing: 8) {
                    Text(p.title).font(.headline)
                    Divider()
                    Text(Prose.inline(p.takeaway))
                }
                .padding(14).frame(maxWidth: 460, alignment: .leading)
                .background(Color(nsColor: CodeTheme.background), in: .rect(cornerRadius: 8))
                .overlay(RoundedRectangle(cornerRadius: 8).strokeBorder(.separator))
            }
            PageSection(title: "How well did it go?") {
                Picker("Confidence", selection: $confidence) { ForEach(1...5, id: \.self) { Text("\($0)").tag($0) } }
                    .pickerStyle(.segmented).frame(maxWidth: 320)
                    .help("1 = could not repeat it, 5 = could explain it to someone")
                GradeButtons(card: app.repository.card(for: p.id)) { grade in lesson.rate(grade, confidence: confidence); rated = grade }
                if let rated, let card = app.repository.card(for: p.id) {
                    Text(rated == .again ? "Added to today's review queue." : "Rated \(rated.label). Next review: \(card.due.formatted(date: .abbreviated, time: .omitted)).").foregroundStyle(.secondary)
                }
            }
            .onAppear { if lesson.progress.confidence > 0 { confidence = lesson.progress.confidence } }
        }
    }
}

private struct ComplexityQuiz: View {
    let problem: Problem
    let answered: Bool
    let onAnswer: (Bool) -> Void
    var body: some View {
        // Fixed order per problem, so the right answer does not always come first.
        let c = problem.complexity
        var rng = SeededGenerator(seed: UInt64(problem.id))
        let options = ([c.correct] + c.distractors).shuffled(using: &rng)
        QuizView(quiz: Quiz(question: "", choices: options.map(\.label), answer: options.firstIndex(of: c.correct) ?? 0, rationale: c.rationale), onAnswer: onAnswer)
    }
}

/// Again, Hard, Good, Easy with the resulting interval.
struct GradeButtons: View {
    let card: ReviewCard?
    let action: (ReviewGrade) -> Void
    @Environment(AppModel.self) private var app
    var body: some View {
        LazyVGrid(columns: [GridItem(.adaptive(minimum: 96, maximum: 120))], alignment: .leading) {
            ForEach(ReviewGrade.allCases, id: \.self) { grade in
                Button { action(grade) } label: {
                    VStack(spacing: 2) {
                        Text(grade.label).fontWeight(.semibold)
                        Text(interval(grade)).font(.caption).foregroundStyle(.secondary)
                    }.frame(minWidth: 64)
                }
                .keyboardShortcut(KeyEquivalent(Character("\(grade.rawValue + 1)")), modifiers: [.command])
                .help("⌘\(grade.rawValue + 1)")
            }
        }.controlSize(.large)
    }
    private func interval(_ grade: ReviewGrade) -> String {
        let days = app.repository.previewInterval(card, grade: grade)
        return days == 0 ? "today" : days == 1 ? "1 day" : "\(days) days"
    }
}
