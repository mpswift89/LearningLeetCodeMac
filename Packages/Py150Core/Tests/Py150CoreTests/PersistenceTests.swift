import SwiftData
import XCTest
@testable import Py150Core

@MainActor final class PersistenceTests: XCTestCase {
    var clock = Date(timeIntervalSince1970: 1_770_000_000)

    func repository(at url: URL? = nil) throws -> ProgressRepository {
        ProgressRepository(container: try ProgressSchema.container(at: url), now: { self.clock })
    }

    func problem() throws -> Problem {
        let visual = VisualizerSpec(title: "", frames: [])
        let quiz = Quiz(question: "", choices: [], answer: 0, rationale: "")
        return Problem(day: 1, id: 217, slug: "contains-duplicate", title: "Contains Duplicate", difficulty: .easy, category: "Arrays & Hashing",
                       leetcodeURL: URL(string: "https://leetcode.com")!, premium: false, prerequisites: [], estimatedMinutes: 20,
                       pythonConcepts: .init(badge: "set()", toolOfTheDay: "", warmupCode: "", expectedWarmupOutput: "", cStyleComparison: nil),
                       statement: .init(description: "", constraints: [], examples: [], edgeCaseQuiz: quiz), visualizer: visual,
                       starterCode: .init(independent: "", guided: "", blanks: []), hints: [], solutions: .init(bruteForce: nil, bruteForceNote: nil, optimal: "", comparison: ""),
                       complexity: .init(time: "", space: "", rationale: "", distractors: []), takeaway: "Use a set.", tests: .init(spec: .init(), visible: []))
    }

    func testSolvingCreatesCardBadgeAndActivityOnce() throws {
        let r = try repository(), p = try problem()
        r.markSolved(p); r.markSolved(p)
        XCTAssertEqual(r.cards().count, 1); XCTAssertEqual(r.badges().map(\.name), ["set()"])
        XCTAssertEqual(r.activity(on: clock).solved, 1)
        XCTAssertTrue(r.dueCards().isEmpty)
        clock.addTimeInterval(86_400)
        XCTAssertEqual(r.dueCards().count, 1)
        r.grade(r.dueCards()[0], .good)
        XCTAssertTrue(r.dueCards().isEmpty)
        XCTAssertEqual(r.activity(on: clock).reviewed, 1)
        let pace = r.paceStatus(problems: [p])
        XCTAssertEqual(pace.streak, 2); XCTAssertEqual(pace.focusDay, 2)
    }

    func testSnapshotsDeduplicateAndKeepAccepted() throws {
        let r = try repository()
        r.recordRun(problemID: 1, code: "ok", passed: 3, total: 3, accepted: true)
        r.recordRun(problemID: 1, code: "ok", passed: 3, total: 3, accepted: true)
        for i in 0..<70 { clock.addTimeInterval(1); r.recordRun(problemID: 1, code: "v\(i)", passed: 0, total: 3, accepted: false) }
        let all = r.snapshots(for: 1)
        XCTAssertEqual(all.filter(\.accepted).count, 1)
        XCTAssertLessThanOrEqual(all.count, ProgressRepository.snapshotLimit + 2)
        XCTAssertEqual(all.first?.code, "v69")
    }

    func testBackupRoundTrip() throws {
        let a = try repository(), p = try problem()
        a.markSolved(p); a.recordRun(problemID: 217, code: "x = 1", passed: 1, total: 1, accepted: true)
        a.progress(for: 217).draftCode = "draft ñ"; a.preferences().fontSize = 17; a.setRestDay(true, on: clock.addingTimeInterval(-86_400)); a.addTime(90, to: 217)
        let data = try BackupService(repository: a).exportData()
        let b = try repository()
        b.markSolved(p); b.progress(for: 1).draftCode = "old"      // must be replaced, not merged
        try BackupService(repository: b).restore(BackupService.decode(data))
        XCTAssertEqual(BackupService(repository: b).snapshot(), try BackupService.decode(data))
        XCTAssertEqual(b.preferences().fontSize, 17)
    }

    func testBadBackupsAreRejected() {
        XCTAssertThrowsError(try BackupService.decode(Data("{}".utf8)))
        XCTAssertThrowsError(try BackupService.decode(Data("junk".utf8)))
        XCTAssertThrowsError(try BackupService.decode(Data(#"{"app":"Py150","version":99}"#.utf8))) { XCTAssertTrue("\($0.localizedDescription)".contains("99")) }
    }

    func testDataSurvivesReopening() throws {
        let folder = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: folder) }
        let url = folder.appendingPathComponent("t.store")
        do { let r = try repository(at: url); r.progress(for: 5).draftCode = "kept"; try r.save() }
        let reopened = try repository(at: url)
        XCTAssertEqual(reopened.progress(for: 5).draftCode, "kept")
    }
}
