import Observation
import Py150Core
import SwiftUI

enum Stage: Int, CaseIterable, Identifiable {
    case tool, understand, visualize, code, test, debrief
    var id: Int { rawValue }
    var title: String { ["Python Tool", "Understand", "Visualize", "Code", "Test", "Debrief"][rawValue] }
    var symbol: String { ["wrench.adjustable", "text.magnifyingglass", "play.rectangle", "pencil.and.list.clipboard", "checklist", "flag.checkered"][rawValue] }
}

enum PaneTab: String, CaseIterable, Identifiable {
    case results = "Tests", debugger = "Debugger", history = "History", compare = "Compare", tutor = "Tutor"
    var id: String { rawValue }
}

/// One open lesson: code, runs, debugger, time.
@MainActor @Observable final class LessonModel {
    enum RunState { case idle, running(TestScope), finished(RunReport, TestScope), failed(String) }

    let problem: Problem
    private let app: AppModel
    let progress: ProblemProgress

    var stage: Stage { didSet { if stage.rawValue > progress.stage { progress.stage = stage.rawValue } } }
    var tab: PaneTab = .results
    var run: RunState = .idle
    var notice: String?
    var confirmingReset = false
    var selectBlank = 0                 // bumped to make the editor jump to the next blank

    private(set) var trace: TraceReport?
    private(set) var traceTitle = ""
    private(set) var traceError: String?
    private(set) var isTracing = false
    var traceIndex = 0
    var isPlaying = false { didSet { if isPlaying { play() } else { player?.cancel() } } }

    private var saver: Task<Void, Never>?
    private var clock: Task<Void, Never>?
    private var player: Task<Void, Never>?
    private var work: Task<Void, Never>?
    private var pendingSeconds = 0
    private(set) var editedSinceRun = false

    init(problem: Problem, app: AppModel) {
        self.problem = problem
        self.app = app
        progress = app.repository.progress(for: problem.id)
        if progress.firstOpenedAt == nil { progress.firstOpenedAt = app.repository.now() }
        stage = Stage(rawValue: progress.stage) ?? .tool
        app.save()
        clock = Task { [weak self] in
            while !Task.isCancelled {
                try? await Task.sleep(for: .seconds(1))
                guard let self, !Task.isCancelled else { return }
                self.tick()
            }
        }
    }

    // MARK: Code

    var isGuided: Bool {
        get { progress.usesGuided }
        set { progress.usesGuided = newValue; clearResults(); app.save() }
    }
    var starter: String { isGuided ? problem.starterCode.guided : problem.starterCode.independent }
    var code: String {
        get { (isGuided ? progress.guidedDraft : progress.draftCode) ?? starter }
        set {
            guard newValue != code else { return }
            if isGuided { progress.guidedDraft = newValue } else { progress.draftCode = newValue }
            clearTrace()
            editedSinceRun = true
            saver?.cancel()
            saver = Task { [weak self] in
                try? await Task.sleep(for: .seconds(1))
                if !Task.isCancelled { self?.app.save() }
            }
        }
    }
    var openBlanks: Int { code.components(separatedBy: "____").count - 1 }

    func reset() { code = starter; clearResults() }
    func load(_ text: String) { code = text; clearResults() }

    private func clearResults() { run = .idle; notice = nil; clearTrace() }
    private func clearTrace() { isPlaying = false; trace = nil; traceIndex = 0; traceError = nil }

    // MARK: Running

    var isBusy: Bool { if case .running = run { true } else { isTracing } }
    var report: RunReport? { if case .finished(let r, _) = run { r } else { nil } }
    var errorLine: Int? { editedSinceRun ? nil : report?.loadError?.line ?? report?.firstFailure?.error?.line ?? report?.stuckLine }

    func runTests(_ scope: TestScope) {
        guard !isBusy else { return }
        work = Task { await performRun(scope) }
    }

    func performRun(_ scope: TestScope) async {
        guard !isBusy, blanksFilled() else { return }
        clearTrace()
        tab = .results
        run = .running(scope)
        editedSinceRun = false
        let source = code
        do {
            let report = try await app.runner.runTests(code: source, suite: problem.tests, scope: scope)
            guard !Task.isCancelled else { run = .idle; return }
            run = .finished(report, scope)
            let accepted = scope == .all && report.allPassed
            app.repository.recordRun(problemID: problem.id, code: source, passed: report.passedCount, total: report.totalTests, accepted: accepted)
            if accepted {
                let first = !progress.isSolved
                app.repository.markSolved(problem)
                app.refresh()
                if first { app.celebrate() }
                stage = .debrief
            }
        } catch { run = Task.isCancelled ? .idle : .failed(error.localizedDescription) }
    }

    /// Ends the running Python process. The task itself then resets the state.
    func stop() { work?.cancel() }

    private func blanksFilled() -> Bool {
        notice = nil
        guard isGuided, openBlanks > 0 else { return true }
        notice = openBlanks == 1 ? "One blank (____) is still open." : "\(openBlanks) blanks (____) are still open."
        selectBlank += 1
        return false
    }

    // MARK: Debugger

    /// Without an index: the first failing test, otherwise the first example.
    func startTrace(testIndex: Int? = nil) {
        guard !isBusy else { return }
        work = Task { await performTrace(testIndex) }
    }

    func performTrace(_ testIndex: Int?) async {
        guard !isBusy, blanksFilled() else { return }
        clearTrace()
        tab = .debugger
        isTracing = true
        defer { isTracing = false }
        let tests = problem.tests.all, index = testIndex ?? report?.firstFailure?.index ?? 0
        guard tests.indices.contains(index) else { return }
        traceTitle = tests[index].name
        do {
            let result = try await app.tracer.trace(code: code, spec: problem.tests.spec, test: tests[index])
            guard !Task.isCancelled else { return }
            trace = result
            if result.steps.isEmpty {
                traceError = result.report.error.map { TracebackTranslator.translate($0, code: code).title } ?? "Your code finished without running a line of its own."
            }
        } catch { if !Task.isCancelled { traceError = error.localizedDescription } }
    }

    var step: TraceStep? { trace.flatMap { $0.steps.indices.contains(traceIndex) ? $0.steps[traceIndex] : nil } }
    var traceLine: Int? { tab == .debugger ? step?.line : nil }
    func moveTrace(_ delta: Int) {
        guard let count = trace?.steps.count, count > 0 else { return }
        traceIndex = min(max(0, traceIndex + delta), count - 1)
    }

    private func play() {
        player?.cancel()
        guard let count = trace?.steps.count, count > 0 else { isPlaying = false; return }
        if traceIndex >= count - 1 { traceIndex = 0 }
        player = Task { [weak self] in
            while !Task.isCancelled {
                try? await Task.sleep(for: .milliseconds(650))
                guard let self, !Task.isCancelled else { return }
                self.moveTrace(1)
                if self.traceIndex >= count - 1 { self.isPlaying = false; return }
            }
        }
    }

    // MARK: Hints, quizzes, debrief

    func revealHint(_ level: Int) {
        progress.hintsUsed = max(progress.hintsUsed, level)
        if level >= problem.hints.count { progress.solutionUnlocked = true }
        app.save()
    }
    var canCompare: Bool { progress.isSolved || progress.solutionUnlocked }

    /// The first rating belongs to the lesson; later ones happen in the review queue.
    func rate(_ grade: ReviewGrade, confidence: Int) {
        progress.confidence = confidence
        if let card = app.repository.card(for: problem.id) {
            // Rated twice in a row (a changed mind): start again from a fresh state instead of counting two reviews.
            if card.repetitions <= 1 && !hasReviews(card) { card.state = ReviewState(due: app.repository.now()) }
            app.repository.grade(card, grade, countsAsReview: false)
        }
        app.save()
        app.refresh()
    }
    private func hasReviews(_ card: ReviewCard) -> Bool {
        guard let last = card.lastReviewed, let done = progress.completedAt else { return false }
        return !Calendar.current.isDate(last, inSameDayAs: done)
    }

    // MARK: Time

    private func tick() {
        guard NSApp.isActive else { return }
        pendingSeconds += 1
        if pendingSeconds >= 30 { flush() }
    }
    var secondsSpent: Int { progress.secondsSpent + pendingSeconds }

    func flush() {
        app.repository.addTime(pendingSeconds, to: problem.id)
        pendingSeconds = 0
        app.save()
    }

    func close() {
        isPlaying = false
        [clock, saver, player, work].forEach { $0?.cancel() }
        flush()
    }
}
