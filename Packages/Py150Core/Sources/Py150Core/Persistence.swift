import Foundation
import SwiftData

@Model public final class ProblemProgress {
    @Attribute(.unique) public var problemID: Int
    public var stage: Int = 0                   // furthest lesson stage opened, 0–5
    public var firstOpenedAt: Date?
    public var completedAt: Date?
    public var secondsSpent: Int = 0
    public var hintsUsed: Int = 0               // highest hint level revealed, 0–4
    public var confidence: Int = 0              // 1–5, 0 = not rated
    public var draftCode: String?
    public var guidedDraft: String?
    public var usesGuided: Bool = true
    public var edgeQuizCorrect: Bool?
    public var complexityQuizCorrect: Bool?
    public var solutionUnlocked: Bool = false
    public init(problemID: Int) { self.problemID = problemID }
    public var isSolved: Bool { completedAt != nil }
}

@Model public final class CodeSnapshot {
    public var problemID: Int
    public var createdAt: Date
    public var code: String
    public var accepted: Bool
    public var passed: Int
    public var total: Int
    public init(problemID: Int, createdAt: Date, code: String, accepted: Bool, passed: Int, total: Int) {
        self.problemID = problemID; self.createdAt = createdAt; self.code = code
        self.accepted = accepted; self.passed = passed; self.total = total
    }
}

@Model public final class ReviewCard {
    @Attribute(.unique) public var problemID: Int
    public var front: String
    public var back: String
    public var ease: Double
    public var intervalDays: Int
    public var repetitions: Int
    public var lapses: Int
    public var due: Date
    public var lastReviewed: Date?
    public init(problemID: Int, front: String, back: String, state: ReviewState) {
        self.problemID = problemID; self.front = front; self.back = back
        ease = state.ease; intervalDays = state.intervalDays; repetitions = state.repetitions
        lapses = state.lapses; due = state.due
    }
    public var state: ReviewState {
        get { ReviewState(ease: ease, intervalDays: intervalDays, repetitions: repetitions, lapses: lapses, due: due) }
        set {
            ease = newValue.ease; intervalDays = newValue.intervalDays
            repetitions = newValue.repetitions; lapses = newValue.lapses; due = newValue.due
        }
    }
}

@Model public final class PrimerProgress {
    @Attribute(.unique) public var moduleID: Int
    public var solvedChallenges: [Int] = []
    public var completedAt: Date?
    public init(moduleID: Int) { self.moduleID = moduleID }
}

@Model public final class ConceptBadge {
    @Attribute(.unique) public var name: String
    public var unlockedAt: Date
    public init(name: String, unlockedAt: Date) { self.name = name; self.unlockedAt = unlockedAt }
}

@Model public final class ActivityDay {
    @Attribute(.unique) public var key: String  // yyyy-MM-dd, local time
    public var solved: Int = 0
    public var reviewed: Int = 0
    public var seconds: Int = 0
    public var isRest: Bool = false
    public init(key: String) { self.key = key }
}

@Model public final class UserPreferences {
    public var startDate: Date
    public var fontSize: Double = 13
    public var pythonPath: String = ""
    public var timeoutSeconds: Double = 5
    public var showComparisons: Bool = true
    public var showWhitespace: Bool = false
    public var vimMode: Bool = false
    public var tabWidth: Int = 4
    public var strictPace: Bool = false
    public var exploreAll: Bool = true
    public var reminderEnabled: Bool = false
    public var reminderHour: Int = 19
    public var reminderMinute: Int = 0
    public var soundEnabled: Bool = true
    public var useSandbox: Bool = true
    public var tutorEnabled: Bool = false
    public var tutorEndpoint: String = "http://localhost:11434"
    public var tutorModel: String = ""
    public var seenWelcome: Bool = false
    public init(startDate: Date) { self.startDate = startDate }
}

public enum ProgressSchema {
    public static let models: [any PersistentModel.Type] = [
        ProblemProgress.self, CodeSnapshot.self, ReviewCard.self, PrimerProgress.self,
        ConceptBadge.self, ActivityDay.self, UserPreferences.self,
    ]
    public static func container(at url: URL?) throws -> ModelContainer {
        let schema = Schema(models)
        let configuration = url.map { ModelConfiguration(schema: schema, url: $0, cloudKitDatabase: .none) }
            ?? ModelConfiguration(schema: schema, isStoredInMemoryOnly: true, cloudKitDatabase: .none)
        return try ModelContainer(for: schema, configurations: configuration)
    }
}

/// The only type that reads or writes the store.
@MainActor public final class ProgressRepository {
    public static let snapshotLimit = 50
    public let context: ModelContext
    private let container: ModelContainer       // a context does not keep its container alive
    private let pace: PaceEngine
    private let srs: SpacedRepetitionEngine
    public var now: () -> Date

    public init(container: ModelContainer, calendar: Calendar = .current, now: @escaping () -> Date = Date.init) {
        self.container = container
        context = container.mainContext
        pace = PaceEngine(calendar: calendar)
        srs = SpacedRepetitionEngine(calendar: calendar)
        self.now = now
    }

    public func save() throws { if context.hasChanges { try context.save() } }

    private func all<T: PersistentModel>(_ type: T.Type) -> [T] {
        (try? context.fetch(FetchDescriptor<T>())) ?? []
    }

    // MARK: Problems

    public func allProgress() -> [Int: ProblemProgress] {
        Dictionary(all(ProblemProgress.self).map { ($0.problemID, $0) }, uniquingKeysWith: { a, _ in a })
    }

    public func progress(for id: Int) -> ProblemProgress {
        if let found = try? context.fetch(FetchDescriptor<ProblemProgress>(predicate: #Predicate { $0.problemID == id })).first {
            return found
        }
        let fresh = ProblemProgress(problemID: id)
        context.insert(fresh)
        return fresh
    }

    public func addTime(_ seconds: Int, to id: Int) {
        guard seconds > 0 else { return }
        progress(for: id).secondsSpent += seconds
        activity(on: now()).seconds += seconds
        try? save()
    }

    /// Saves a version of the code unless it is identical to the latest one.
    public func recordRun(problemID: Int, code: String, passed: Int, total: Int, accepted: Bool) {
        let existing = snapshots(for: problemID)
        if let latest = existing.first, latest.code == code, latest.accepted == accepted, latest.passed == passed { return }
        context.insert(CodeSnapshot(problemID: problemID, createdAt: now(), code: code,
                                    accepted: accepted, passed: passed, total: total))
        for old in existing.filter({ !$0.accepted }).dropFirst(Self.snapshotLimit) { context.delete(old) }
        try? save()
    }

    public func snapshots(for id: Int) -> [CodeSnapshot] {
        let query = FetchDescriptor<CodeSnapshot>(predicate: #Predicate { $0.problemID == id },
                                                  sortBy: [SortDescriptor(\.createdAt, order: .reverse)])
        return (try? context.fetch(query)) ?? []
    }

    /// Marks a problem solved, unlocks its Python badge and creates its flashcard. Safe to call again.
    public func markSolved(_ problem: Problem) {
        let progress = progress(for: problem.id)
        if progress.completedAt == nil {
            progress.completedAt = now()
            activity(on: now()).solved += 1
        }
        unlockBadge(problem.pythonConcepts.badge)
        if card(for: problem.id) == nil {
            let tomorrow = pace.calendar.date(byAdding: .day, value: 1, to: pace.calendar.startOfDay(for: now())) ?? now()
            context.insert(ReviewCard(problemID: problem.id, front: problem.title, back: problem.takeaway,
                                      state: ReviewState(due: tomorrow)))
        }
        try? save()
    }

    // MARK: Reviews

    public func cards() -> [ReviewCard] { all(ReviewCard.self).sorted { ($0.due, $0.problemID) < ($1.due, $1.problemID) } }
    public func dueCards() -> [ReviewCard] { cards().filter { srs.isDue($0.state, now: now()) } }

    public func card(for id: Int) -> ReviewCard? {
        try? context.fetch(FetchDescriptor<ReviewCard>(predicate: #Predicate { $0.problemID == id })).first
    }

    public func previewInterval(_ card: ReviewCard?, grade: ReviewGrade) -> Int {
        srs.review(card?.state ?? ReviewState(due: now()), grade: grade, now: now()).intervalDays
    }

    /// `countsAsReview` is false for the first rating, given in the lesson itself.
    public func grade(_ card: ReviewCard, _ grade: ReviewGrade, countsAsReview: Bool = true) {
        card.state = srs.review(card.state, grade: grade, now: now())
        card.lastReviewed = now()
        if countsAsReview { activity(on: now()).reviewed += 1 }
        try? save()
    }

    // MARK: Primer and badges

    public func primerProgress() -> [Int: PrimerProgress] {
        Dictionary(all(PrimerProgress.self).map { ($0.moduleID, $0) }, uniquingKeysWith: { a, _ in a })
    }

    public func solveChallenge(module: PrimerModule, index: Int) {
        let record: PrimerProgress
        if let found = primerProgress()[module.id] { record = found } else {
            record = PrimerProgress(moduleID: module.id)
            context.insert(record)
        }
        if !record.solvedChallenges.contains(index) { record.solvedChallenges.append(index) }
        if record.completedAt == nil && record.solvedChallenges.count >= module.challenges.count {
            record.completedAt = now()
            unlockBadge(module.badge)
        }
        let today = activity(on: now())
        if today.solved == 0 && today.reviewed == 0 { today.reviewed = 1 }   // primer work keeps a streak alive
        try? save()
    }

    public func unlockBadge(_ name: String) {
        guard !badges().contains(where: { $0.name == name }) else { return }
        context.insert(ConceptBadge(name: name, unlockedAt: now()))
    }

    public func badges() -> [ConceptBadge] { all(ConceptBadge.self).sorted { $0.unlockedAt < $1.unlockedAt } }

    // MARK: Activity and pace

    public func activityDays() -> [String: ActivityDay] {
        Dictionary(all(ActivityDay.self).map { ($0.key, $0) }, uniquingKeysWith: { a, _ in a })
    }

    public func activity(on date: Date) -> ActivityDay {
        let key = pace.dayKey(date)
        if let found = try? context.fetch(FetchDescriptor<ActivityDay>(predicate: #Predicate { $0.key == key })).first { return found }
        let fresh = ActivityDay(key: key)
        context.insert(fresh)
        return fresh
    }

    public func setRestDay(_ rest: Bool, on date: Date) {
        activity(on: date).isRest = rest
        try? save()
    }

    public func paceStatus(problems: [Problem]) -> PaceStatus {
        let progress = allProgress(), days = activityDays().values
        return pace.status(start: preferences().startDate, now: now(),
                           solvedDays: Set(problems.filter { progress[$0.id]?.isSolved == true }.map(\.day)),
                           activeKeys: Set(days.filter { $0.solved + $0.reviewed > 0 }.map(\.key)),
                           restKeys: Set(days.filter(\.isRest).map(\.key)),
                           solvedTodayCount: activityDays()[pace.dayKey(now())]?.solved ?? 0,
                           strict: preferences().strictPace)
    }

    // MARK: Preferences

    public func preferences() -> UserPreferences {
        if let found = all(UserPreferences.self).first { return found }
        let fresh = UserPreferences(startDate: now())
        context.insert(fresh)
        try? save()
        return fresh
    }
}
