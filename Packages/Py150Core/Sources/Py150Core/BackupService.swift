import Foundation
import SwiftData

public struct Backup: Codable, Equatable, Sendable {
    public static let currentVersion = 1
    public struct Item: Codable, Equatable, Sendable {
        var problemID: Int, stage: Int, firstOpenedAt: Date?, completedAt: Date?, secondsSpent: Int, hintsUsed: Int
        var confidence: Int, draftCode: String?, guidedDraft: String?, usesGuided: Bool
        var edgeQuizCorrect: Bool?, complexityQuizCorrect: Bool?, solutionUnlocked: Bool
    }
    public struct Snapshot: Codable, Equatable, Sendable {
        var problemID: Int, createdAt: Date, code: String, accepted: Bool, passed: Int, total: Int
    }
    public struct Card: Codable, Equatable, Sendable {
        var problemID: Int, front: String, back: String, state: ReviewState, lastReviewed: Date?
    }
    public struct Module: Codable, Equatable, Sendable { var moduleID: Int, solvedChallenges: [Int], completedAt: Date? }
    public struct Badge: Codable, Equatable, Sendable { var name: String, unlockedAt: Date }
    public struct Day: Codable, Equatable, Sendable { var key: String, solved: Int, reviewed: Int, seconds: Int, isRest: Bool }
    public struct Settings: Codable, Equatable, Sendable {
        var startDate: Date, fontSize: Double, pythonPath: String, timeoutSeconds: Double, showComparisons: Bool
        var showWhitespace: Bool, vimMode: Bool, tabWidth: Int, strictPace: Bool, exploreAll: Bool, reminderEnabled: Bool
        var reminderHour: Int, reminderMinute: Int, soundEnabled: Bool, useSandbox: Bool
        var tutorEnabled: Bool, tutorEndpoint: String, tutorModel: String
    }
    public var app = "Py150"
    public var version = Backup.currentVersion
    public var exportedAt: Date
    public var problems: [Item]
    public var snapshots: [Snapshot]
    public var cards: [Card]
    public var primer: [Module]
    public var badges: [Badge]
    public var days: [Day]
    public var settings: Settings
    public var solvedCount: Int { problems.filter { $0.completedAt != nil }.count }
}

public enum BackupError: LocalizedError {
    case notABackup, newerVersion(Int)
    public var errorDescription: String? {
        switch self {
        case .notABackup: "This file is not a Py150 backup. Nothing was changed."
        case .newerVersion(let v): "This backup uses format \(v), which needs a newer version of Py150. Nothing was changed."
        }
    }
}

@MainActor public struct BackupService {
    let repository: ProgressRepository
    public init(repository: ProgressRepository) { self.repository = repository }

    public func snapshot() -> Backup {
        let r = repository, p = r.preferences()
        let snapshots = (try? r.context.fetch(FetchDescriptor<CodeSnapshot>(sortBy: [SortDescriptor(\.createdAt)]))) ?? []
        return Backup(
            exportedAt: r.now(),
            problems: r.allProgress().values.sorted { $0.problemID < $1.problemID }.map {
                .init(problemID: $0.problemID, stage: $0.stage, firstOpenedAt: $0.firstOpenedAt, completedAt: $0.completedAt,
                      secondsSpent: $0.secondsSpent, hintsUsed: $0.hintsUsed, confidence: $0.confidence,
                      draftCode: $0.draftCode, guidedDraft: $0.guidedDraft, usesGuided: $0.usesGuided,
                      edgeQuizCorrect: $0.edgeQuizCorrect, complexityQuizCorrect: $0.complexityQuizCorrect,
                      solutionUnlocked: $0.solutionUnlocked) },
            snapshots: snapshots.map { .init(problemID: $0.problemID, createdAt: $0.createdAt, code: $0.code,
                                             accepted: $0.accepted, passed: $0.passed, total: $0.total) },
            cards: r.cards().map { .init(problemID: $0.problemID, front: $0.front, back: $0.back, state: $0.state, lastReviewed: $0.lastReviewed) },
            primer: r.primerProgress().values.sorted { $0.moduleID < $1.moduleID }
                .map { .init(moduleID: $0.moduleID, solvedChallenges: $0.solvedChallenges, completedAt: $0.completedAt) },
            badges: r.badges().map { .init(name: $0.name, unlockedAt: $0.unlockedAt) },
            days: r.activityDays().values.sorted { $0.key < $1.key }
                .map { .init(key: $0.key, solved: $0.solved, reviewed: $0.reviewed, seconds: $0.seconds, isRest: $0.isRest) },
            settings: .init(startDate: p.startDate, fontSize: p.fontSize, pythonPath: p.pythonPath, timeoutSeconds: p.timeoutSeconds,
                            showComparisons: p.showComparisons, showWhitespace: p.showWhitespace, vimMode: p.vimMode, tabWidth: p.tabWidth,
                            strictPace: p.strictPace, exploreAll: p.exploreAll, reminderEnabled: p.reminderEnabled,
                            reminderHour: p.reminderHour, reminderMinute: p.reminderMinute, soundEnabled: p.soundEnabled,
                            useSandbox: p.useSandbox, tutorEnabled: p.tutorEnabled, tutorEndpoint: p.tutorEndpoint, tutorModel: p.tutorModel))
    }

    public func exportData() throws -> Data {
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.prettyPrinted, .sortedKeys]
        encoder.dateEncodingStrategy = .secondsSince1970
        return try encoder.encode(snapshot())
    }

    public static func decode(_ data: Data) throws -> Backup {
        struct Header: Decodable { let app: String; let version: Int }
        guard let header = try? JSONDecoder().decode(Header.self, from: data), header.app == "Py150" else { throw BackupError.notABackup }
        guard header.version <= Backup.currentVersion else { throw BackupError.newerVersion(header.version) }
        let decoder = JSONDecoder()
        decoder.dateDecodingStrategy = .secondsSince1970
        guard let backup = try? decoder.decode(Backup.self, from: data) else { throw BackupError.notABackup }
        return backup
    }

    /// Replaces everything with the backup. Decoding happens first, so a bad file changes nothing.
    public func restore(_ b: Backup) throws {
        let context = repository.context
        func clear<T: PersistentModel>(_ type: T.Type) throws { for x in try context.fetch(FetchDescriptor<T>()) { context.delete(x) } }
        do {
            try clear(ProblemProgress.self); try clear(CodeSnapshot.self); try clear(ReviewCard.self)
            try clear(PrimerProgress.self); try clear(ConceptBadge.self); try clear(ActivityDay.self)
            try context.save()          // frees the unique keys before inserting them again
            for i in b.problems {
                let p = ProblemProgress(problemID: i.problemID)
                p.stage = i.stage; p.firstOpenedAt = i.firstOpenedAt; p.completedAt = i.completedAt
                p.secondsSpent = i.secondsSpent; p.hintsUsed = i.hintsUsed; p.confidence = i.confidence
                p.draftCode = i.draftCode; p.guidedDraft = i.guidedDraft; p.usesGuided = i.usesGuided
                p.edgeQuizCorrect = i.edgeQuizCorrect; p.complexityQuizCorrect = i.complexityQuizCorrect
                p.solutionUnlocked = i.solutionUnlocked
                context.insert(p)
            }
            for s in b.snapshots {
                context.insert(CodeSnapshot(problemID: s.problemID, createdAt: s.createdAt, code: s.code,
                                            accepted: s.accepted, passed: s.passed, total: s.total))
            }
            for c in b.cards {
                let card = ReviewCard(problemID: c.problemID, front: c.front, back: c.back, state: c.state)
                card.lastReviewed = c.lastReviewed
                context.insert(card)
            }
            for m in b.primer {
                let p = PrimerProgress(moduleID: m.moduleID)
                p.solvedChallenges = m.solvedChallenges; p.completedAt = m.completedAt
                context.insert(p)
            }
            for x in b.badges { context.insert(ConceptBadge(name: x.name, unlockedAt: x.unlockedAt)) }
            for d in b.days {
                let day = ActivityDay(key: d.key)
                day.solved = d.solved; day.reviewed = d.reviewed; day.seconds = d.seconds; day.isRest = d.isRest
                context.insert(day)
            }
            let p = repository.preferences(), s = b.settings
            p.startDate = s.startDate; p.fontSize = s.fontSize; p.pythonPath = s.pythonPath; p.timeoutSeconds = s.timeoutSeconds
            p.showComparisons = s.showComparisons; p.showWhitespace = s.showWhitespace; p.vimMode = s.vimMode; p.tabWidth = s.tabWidth
            p.strictPace = s.strictPace; p.exploreAll = s.exploreAll; p.reminderEnabled = s.reminderEnabled
            p.reminderHour = s.reminderHour; p.reminderMinute = s.reminderMinute; p.soundEnabled = s.soundEnabled
            p.useSandbox = s.useSandbox; p.tutorEnabled = s.tutorEnabled; p.tutorEndpoint = s.tutorEndpoint; p.tutorModel = s.tutorModel
            try context.save()
        } catch {
            context.rollback()
            throw error
        }
    }
}
