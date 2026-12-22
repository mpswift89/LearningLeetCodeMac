import Foundation

public enum Difficulty: String, Codable, CaseIterable, Sendable, Comparable {
    case easy = "Easy", medium = "Medium", hard = "Hard"
    var rank: Int { self == .easy ? 0 : self == .medium ? 1 : 2 }
    public static func < (a: Difficulty, b: Difficulty) -> Bool { a.rank < b.rank }
}

public struct Quiz: Codable, Hashable, Sendable {
    public let question: String
    public let choices: [String]
    public let answer: Int
    public let rationale: String
    public init(question: String, choices: [String], answer: Int, rationale: String) {
        self.question = question; self.choices = choices; self.answer = answer; self.rationale = rationale
    }
}

public struct PythonConcepts: Codable, Hashable, Sendable {
    public let badge: String
    public let toolOfTheDay: String
    public let warmupCode: String
    public let expectedWarmupOutput: String
    public let cStyleComparison: String?
}

public struct Example: Codable, Hashable, Sendable {
    public let input: String
    public let output: String
    public let explanation: String?
}

public struct Statement: Codable, Hashable, Sendable {
    public let description: String
    public let constraints: [String]
    public let examples: [Example]
    public let edgeCaseQuiz: Quiz
}

public struct GuidedBlank: Codable, Hashable, Sendable {
    public let answer: String
    public let nudge: String
}

public struct StarterCode: Codable, Hashable, Sendable {
    public let independent: String
    public let guided: String
    public let blanks: [GuidedBlank]
}

public struct Solutions: Codable, Hashable, Sendable {
    public let bruteForce: String?
    public let bruteForceNote: String?
    public let optimal: String
    public let comparison: String
}

public struct ComplexityChoice: Codable, Hashable, Sendable {
    public let time: String
    public let space: String
    public init(time: String, space: String) { self.time = time; self.space = space }
    public var label: String { "Time \(time)  ·  Space \(space)" }
}

public struct Complexity: Codable, Hashable, Sendable {
    public let time: String
    public let space: String
    public let rationale: String
    public let distractors: [ComplexityChoice]
    public var correct: ComplexityChoice { .init(time: time, space: space) }
}

public struct TestSpec: Codable, Hashable, Sendable {
    public var kind: String                 // function | design | roundtrip
    public var method: String?
    public var className: String?
    public var encode: String?
    public var decode: String?
    public var params: [String]?
    public var paramNames: [String]?
    public var returns: String?
    public var compare: String?

    public init(kind: String = "function", method: String? = nil, className: String? = nil,
                params: [String]? = nil, paramNames: [String]? = nil,
                returns: String? = nil, compare: String? = nil) {
        self.kind = kind; self.method = method; self.className = className
        self.params = params; self.paramNames = paramNames
        self.returns = returns; self.compare = compare
    }
}

public struct TestCase: Codable, Hashable, Sendable {
    public var name: String
    public var hidden: Bool?
    public var args: JSONValue?
    public var argsExpr: String?
    public var expected: JSONValue?
    public var expectedHash: String?
    public var expectedPreview: String?

    public init(name: String, hidden: Bool? = nil, args: JSONValue? = nil,
                argsExpr: String? = nil, expected: JSONValue? = nil) {
        self.name = name; self.hidden = hidden; self.args = args
        self.argsExpr = argsExpr; self.expected = expected
    }

    enum CodingKeys: String, CodingKey { case name, hidden, args, argsExpr, expected, expectedHash, expectedPreview }

    // `expected: null` is a real answer (None), so its presence must survive decoding and encoding.
    public init(from decoder: Decoder) throws {
        let c = try decoder.container(keyedBy: CodingKeys.self)
        name = try c.decode(String.self, forKey: .name)
        hidden = try c.decodeIfPresent(Bool.self, forKey: .hidden)
        args = try c.decodeIfPresent(JSONValue.self, forKey: .args)
        argsExpr = try c.decodeIfPresent(String.self, forKey: .argsExpr)
        expected = c.contains(.expected) ? try c.decode(JSONValue.self, forKey: .expected) : nil
        expectedHash = try c.decodeIfPresent(String.self, forKey: .expectedHash)
        expectedPreview = try c.decodeIfPresent(String.self, forKey: .expectedPreview)
    }
}

public struct TestSuite: Codable, Hashable, Sendable {
    public let spec: TestSpec
    public let visible: [TestCase]
    public let hidden: [TestCase]
    public init(spec: TestSpec, visible: [TestCase], hidden: [TestCase] = []) {
        self.spec = spec; self.visible = visible; self.hidden = hidden
    }
    public var all: [TestCase] { visible + hidden }
}

public struct Problem: Codable, Hashable, Identifiable, Sendable {
    public let day: Int
    public let id: Int
    public let slug: String
    public let title: String
    public let difficulty: Difficulty
    public let category: String
    public let leetcodeURL: URL
    public let premium: Bool
    public let prerequisites: [String]
    public let estimatedMinutes: Int
    public let pythonConcepts: PythonConcepts
    public let statement: Statement
    public let visualizer: VisualizerSpec
    public let starterCode: StarterCode
    public let hints: [String]
    public let solutions: Solutions
    public let complexity: Complexity
    public let takeaway: String
    public let tests: TestSuite
}

// MARK: Visualizer

public struct VisualizerSpec: Codable, Hashable, Sendable {
    public let title: String
    public let frames: [VizFrame]
}

public struct VizFrame: Codable, Hashable, Sendable {
    public let caption: String
    public let panels: [VizPanel]
}

public struct VizPointer: Codable, Hashable, Sendable {
    public let name: String
    public let index: Int
}

public struct VizNode: Codable, Hashable, Sendable {
    public let id: Int
    public let label: String
    public let x: Double?
    public let y: Double?
    public let badge: String?
}

public struct VizEdge: Codable, Hashable, Sendable {
    public let from: Int
    public let to: Int
    public let label: String?
    public let style: String?      // nil | active | random
}

public struct VizEntry: Codable, Hashable, Sendable {
    public let key: String
    public let value: String?
}

public struct VizInterval: Codable, Hashable, Sendable {
    public let start: Double
    public let end: Double
    public let style: String?      // nil | active | done | removed
    public let label: String?
}

public enum VizKind: String, Codable, Sendable, CaseIterable {
    case array, map, set, stack, queue, linkedList, tree, grid, graph, heap, callStack, vars, intervals, bits
}

/// One drawable structure. Only the fields its `type` needs are present.
public struct VizPanel: Codable, Hashable, Sendable {
    public let type: VizKind
    public let title: String
    public let values: [String]?
    public let pointers: [VizPointer]?
    public let window: [Int]?
    public let active: [Int]?
    public let done: [Int]?
    public let entries: [VizEntry]?
    public let activeKey: String?
    public let nodes: [VizNode]?
    public let edges: [VizEdge]?
    public let directed: Bool?
    public let rows: [[String]]?
    public let rowLabels: [String]?
    public let colLabels: [String]?
    public let activeCells: [[Int]]?
    public let depCells: [[Int]]?
    public let doneCells: [[Int]]?
    public let intervals: [VizInterval]?
    public let marker: Double?
}

// MARK: Manifest, primer, reference

public struct CategoryInfo: Codable, Hashable, Identifiable, Sendable {
    public let file: String
    public let name: String
    public let symbol: String
    public let summary: String
    public let firstDay: Int
    public let lastDay: Int
    public var id: String { file }
}

public struct Manifest: Codable, Hashable, Sendable {
    public struct Entry: Codable, Hashable, Sendable {
        public let day: Int
        public let id: Int
        public let file: String
    }
    public let source: String
    public let categories: [CategoryInfo]
    public let days: [Entry]
}

public struct PrimerSection: Codable, Hashable, Sendable {
    public let heading: String
    public let text: String
    public let code: String
    public let expectedOutput: String
    public let cStyleComparison: String?
}

public struct PrimerChallenge: Codable, Hashable, Sendable {
    public let kind: String        // predict | fix
    public let prompt: String
    public let code: String
    public let choices: [String]?
    public let answer: Int?
    public let expectedOutput: String
    public let fixedCode: String?
    public let explanation: String
}

public struct PrimerModule: Codable, Hashable, Identifiable, Sendable {
    public let id: Int
    public let title: String
    public let symbol: String
    public let badge: String
    public let intro: String
    public let sections: [PrimerSection]
    public let challenges: [PrimerChallenge]
}

public struct Primer: Codable, Sendable { public let modules: [PrimerModule] }

public struct ReferenceEntry: Codable, Hashable, Identifiable, Sendable {
    public let title: String
    public let group: String
    public let keywords: String
    public let text: String
    public let code: String
    public let expectedOutput: String
    public var id: String { group + "/" + title }
}

public struct BigORow: Codable, Hashable, Identifiable, Sendable {
    public let operation: String
    public let time: String
    public let note: String
    public var id: String { operation }
}

public struct CheatSheet: Codable, Sendable {
    public let entries: [ReferenceEntry]
    public let bigO: [BigORow]
}
