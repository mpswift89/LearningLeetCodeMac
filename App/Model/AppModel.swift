import AppKit
import Observation
import Py150Core
import SwiftUI
import UniformTypeIdentifiers

enum Route: Hashable {
    case today, review, primer, library, problems, lesson(Int)
}

enum ProblemStatus: String, CaseIterable, Identifiable {
    case new = "New", inProgress = "In progress", due = "Review due", solved = "Solved"
    var id: String { rawValue }
    var symbol: String {
        switch self {
        case .new: "circle"
        case .inProgress: "circle.lefthalf.filled"
        case .due: "arrow.clockwise.circle.fill"
        case .solved: "checkmark.circle.fill"
        }
    }
}

/// State shared by the whole window. Progress is cached here and reloaded with `refresh()`.
@MainActor @Observable final class AppModel {
    let curriculum: CurriculumStore
    let repository: ProgressRepository
    let harness: URL
    let prefs: UserPreferences
    let pomodoro = PomodoroTimer()

    var route: Route? = .today { didSet { routeChanged(from: oldValue) } }
    private(set) var lesson: LessonModel?
    var paletteOpen = false
    var primerPinned = false
    var primerModule = 1
    var alert: AlertMessage?
    var pendingImport: Backup?
    var python: PythonStatus = .checking

    private(set) var progress: [Int: ProblemProgress] = [:]
    private(set) var cards: [ReviewCard] = []
    private(set) var dueCards: [ReviewCard] = []
    private(set) var badges: [ConceptBadge] = []
    private(set) var primerProgress: [Int: PrimerProgress] = [:]
    private(set) var activity: [String: ActivityDay] = [:]
    private(set) var pace: PaceStatus

    private let pythonCandidates: [String]

    struct AlertMessage: Identifiable { let id = UUID(); let title: String; let text: String }

    init(resources: URL, storeURL: URL?, pythonCandidates: [String] = PythonLocator.standardCandidates,
         now: @escaping () -> Date = Date.init) throws {
        curriculum = try CurriculumStore(resources: resources)
        harness = resources.appendingPathComponent("Python/harness.py")
        repository = ProgressRepository(container: try ProgressSchema.container(at: storeURL), now: now)
        prefs = repository.preferences()
        pace = repository.paceStatus(problems: curriculum.problems)
        self.pythonCandidates = pythonCandidates
        refresh()
    }

    static var defaultStoreURL: URL {
        get throws {
            let folder = try FileManager.default.url(for: .applicationSupportDirectory, in: .userDomainMask, appropriateFor: nil, create: true)
                .appendingPathComponent("Py150", isDirectory: true)
            try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
            return folder.appendingPathComponent("Py150.store")
        }
    }

    // MARK: Progress

    func refresh() {
        progress = repository.allProgress()
        cards = repository.cards()
        dueCards = repository.dueCards()
        badges = repository.badges()
        primerProgress = repository.primerProgress()
        activity = repository.activityDays()
        pace = repository.paceStatus(problems: curriculum.problems)
    }

    /// Saves and reports a failure instead of losing it.
    func save() {
        do { try repository.save() } catch { alert = .init(title: "Your progress could not be saved", text: error.localizedDescription) }
    }

    var solvedCount: Int { progress.values.filter(\.isSolved).count }

    func status(_ problem: Problem) -> ProblemStatus {
        guard let p = progress[problem.id] else { return .new }
        if p.isSolved { return dueCards.contains { $0.problemID == problem.id } ? .due : .solved }
        return p.firstOpenedAt == nil ? .new : .inProgress
    }

    /// With "Explore all" off, only solved days and days up to today's lesson can be opened.
    func isOpen(_ problem: Problem) -> Bool {
        prefs.exploreAll || problem.day <= max(pace.focusDay, pace.scheduledDay) || progress[problem.id]?.firstOpenedAt != nil
    }

    var focusProblem: Problem { curriculum.problem(day: pace.focusDay) ?? curriculum.problems[0] }

    var isRestDay: Bool { repository.activity(on: repository.now()).isRest }
    func toggleRestDay() {
        repository.setRestDay(!isRestDay, on: repository.now())
        refresh()
    }

    // MARK: Navigation

    func open(_ problem: Problem) {
        guard isOpen(problem) else {
            alert = .init(title: "Day \(problem.day) is still ahead", text: "Turn on “Explore all” in the sidebar or in Settings to jump ahead.")
            return
        }
        paletteOpen = false
        route = .lesson(problem.id)
    }

    func openPrimer(_ module: Int) {
        primerModule = module
        paletteOpen = false
        route = .primer
    }

    private func routeChanged(from old: Route?) {
        guard route != old else { return }
        if case .lesson(let id) = route, let problem = curriculum.problem(id: id) {
            if lesson?.problem.id != id {
                lesson?.close()
                lesson = LessonModel(problem: problem, app: self)
            }
        } else {
            lesson?.close()
            lesson = nil
        }
        refresh()
    }

    // MARK: Python

    var configuration: RunnerConfiguration {
        RunnerConfiguration(pythonPath: python.interpreter?.path, timeout: prefs.timeoutSeconds, useSandbox: prefs.useSandbox)
    }
    var runner: PythonRunnerService { PythonRunnerService(harness: harness, configuration: configuration) }
    var tracer: TraceDebuggerService { TraceDebuggerService(harness: harness, configuration: configuration) }

    func locatePython() async {
        python = .checking
        python = await PythonLocator(candidates: pythonCandidates).locate(customPath: prefs.pythonPath)
    }

    func celebrate() { if prefs.soundEnabled { NSSound(named: "Glass")?.play() } }

    // MARK: Backup

    func exportBackup() {
        lesson?.flush()
        do {
            let data = try BackupService(repository: repository).exportData()
            let panel = NSSavePanel()
            panel.allowedContentTypes = [.json]
            panel.nameFieldStringValue = "Py150-backup-\(Date().formatted(.iso8601.year().month().day())).json"
            guard panel.runModal() == .OK, let url = panel.url else { return }
            try data.write(to: url, options: .atomic)
        } catch { alert = .init(title: "Export failed", text: error.localizedDescription) }
    }

    func chooseBackup() {
        let panel = NSOpenPanel()
        panel.allowedContentTypes = [.json]
        guard panel.runModal() == .OK, let url = panel.url else { return }
        do { pendingImport = try BackupService.decode(Data(contentsOf: url)) }
        catch { alert = .init(title: "Import failed", text: error.localizedDescription) }
    }

    /// Writes the current state to Backups/ first, so an import can be undone.
    func importPending(safetyFolder: URL? = nil) {
        guard let backup = pendingImport else { return }
        pendingImport = nil
        route = .today
        do {
            let service = BackupService(repository: repository)
            let folder = try safetyFolder ?? Self.defaultStoreURL.deletingLastPathComponent().appendingPathComponent("Backups")
            try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
            let copy = folder.appendingPathComponent("before-import-\(Int(Date().timeIntervalSince1970)).json")
            try service.exportData().write(to: copy, options: .atomic)
            try service.restore(backup)
            refresh()
            alert = .init(title: "Backup imported", text: "\(backup.solvedCount) solved problems were restored. Your previous state was saved to \(copy.path).")
            Task { await locatePython(); await Reminder.apply(prefs) }
        } catch {
            refresh()
            alert = .init(title: "Import failed", text: error.localizedDescription)
        }
    }
}
