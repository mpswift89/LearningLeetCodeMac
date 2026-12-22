import Foundation

public protocol CurriculumProviding: Sendable {
    var problems: [Problem] { get }
    var categories: [CategoryInfo] { get }
    var primer: [PrimerModule] { get }
    var cheatSheet: CheatSheet { get }
    func problem(id: Int) -> Problem?
    func problem(day: Int) -> Problem?
}

public enum CurriculumError: LocalizedError {
    case missing(String), inconsistent(String)
    public var errorDescription: String? {
        switch self {
        case .missing(let f): "The lesson file \(f) is missing from the app. Reinstall or rebuild Py150."
        case .inconsistent(let m): "The lesson data is inconsistent: \(m)"
        }
    }
}

/// Loads `Resources/` once and keeps it in day order.
public final class CurriculumStore: CurriculumProviding {
    public let problems: [Problem]
    public let categories: [CategoryInfo]
    public let primer: [PrimerModule]
    public let cheatSheet: CheatSheet
    private let byID: [Int: Problem]

    public init(resources root: URL) throws {
        func load<T: Decodable>(_ type: T.Type, _ path: String) throws -> T {
            let url = root.appendingPathComponent(path)
            guard let data = try? Data(contentsOf: url) else { throw CurriculumError.missing(path) }
            return try JSONDecoder().decode(type, from: data)
        }
        let manifest = try load(Manifest.self, "Curriculum/manifest.json")
        var loaded: [Int: Problem] = [:]
        for category in manifest.categories {
            for problem in try load([Problem].self, "Curriculum/\(category.file).json") {
                guard loaded.updateValue(problem, forKey: problem.id) == nil else {
                    throw CurriculumError.inconsistent("problem \(problem.id) appears twice")
                }
            }
        }
        problems = try manifest.days.sorted { $0.day < $1.day }.map { entry in
            guard let p = loaded[entry.id], p.day == entry.day else {
                throw CurriculumError.inconsistent("day \(entry.day) has no matching problem")
            }
            return p
        }
        byID = loaded
        categories = manifest.categories
        primer = try load(Primer.self, "Primer/primer.json").modules
        cheatSheet = try load(CheatSheet.self, "Reference/cheatsheet.json")
    }

    public func problem(id: Int) -> Problem? { byID[id] }
    public func problem(day: Int) -> Problem? {
        problems.indices.contains(day - 1) ? problems[day - 1] : nil
    }
}

/// "Which pattern fits?" questions for review sessions, built from the curriculum itself.
public enum RecallQuizBuilder {
    public static func quiz(for problem: Problem, in all: [Problem], seed: Int) -> Quiz {
        var rng = SeededGenerator(seed: UInt64(truncatingIfNeeded: seed &* 1_000_003 &+ problem.id))
        // One distractor per other category, so exactly one option can describe this problem.
        var usedCategories: Set<String> = [problem.category]
        var options = [problem.takeaway]
        for other in all.shuffled(using: &rng) where options.count < 4 {
            if usedCategories.insert(other.category).inserted { options.append(other.takeaway) }
        }
        options.shuffle(using: &rng)
        return Quiz(question: "Which idea solves “\(problem.title)”?", choices: options,
                    answer: options.firstIndex(of: problem.takeaway) ?? 0,
                    rationale: problem.takeaway)
    }
}

public struct SeededGenerator: RandomNumberGenerator {
    private var state: UInt64
    public init(seed: UInt64) { state = seed &+ 0x9E37_79B9_7F4A_7C15 }
    public mutating func next() -> UInt64 {     // SplitMix64
        state &+= 0x9E37_79B9_7F4A_7C15
        var z = state
        z = (z ^ (z >> 30)) &* 0xBF58_476D_1CE4_E5B9
        z = (z ^ (z >> 27)) &* 0x94D0_49BB_1331_11EB
        return z ^ (z >> 31)
    }
}
