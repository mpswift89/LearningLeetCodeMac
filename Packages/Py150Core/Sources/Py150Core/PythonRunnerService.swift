import Foundation

public struct PythonError: Codable, Hashable, Sendable {
    public var type: String
    public var message: String
    public var line: Int?
    public var traceback: String
    public init(type: String, message: String, line: Int? = nil, traceback: String = "") {
        self.type = type; self.message = message; self.line = line; self.traceback = traceback
    }
}

public struct TestResult: Codable, Hashable, Identifiable, Sendable {
    public var index: Int
    public var name: String
    public var hidden: Bool
    public var passed: Bool
    public var input: String
    public var expected: String
    public var actual: String
    public var ms: Double?
    public var stdout: String?
    public var note: String?
    public var error: PythonError?
    public var timedOut: Bool?
    public var id: Int { index }
}

public struct RunReport: Hashable, Sendable {
    public var results: [TestResult] = []
    public var loadError: PythonError?
    public var loadOutput = ""
    public var stderr = ""
    public var totalTests = 0
    public var timedOut = false
    public var stuckLine: Int?
    public init() {}
    public var passedCount: Int { results.filter(\.passed).count }
    public var allPassed: Bool { totalTests > 0 && passedCount == totalTests }
    public var firstFailure: TestResult? { results.first { !$0.passed } }
}

public struct ScriptResult: Hashable, Sendable {
    public var stdout: String
    public var error: PythonError?
    public var timedOut: Bool
    public init(stdout: String, error: PythonError? = nil, timedOut: Bool = false) {
        self.stdout = stdout; self.error = error; self.timedOut = timedOut
    }
}

public enum RunnerError: LocalizedError {
    case noPython, harnessMissing, crashed(String)
    public var errorDescription: String? {
        switch self {
        case .noPython: "Python 3.10 or newer was not found. Open Settings to set it up."
        case .harnessMissing: "The app's Python runner file is missing. Reinstall or rebuild Py150."
        case .crashed(let detail): "Python stopped unexpectedly. \(detail)"
        }
    }
}

public struct RunnerConfiguration: Sendable {
    public var pythonPath: String?
    public var timeout: TimeInterval = 5
    public var useSandbox = true
    /// Parent of the per-run folders.
    public var workFolder = FileManager.default.temporaryDirectory
    public init(pythonPath: String?, timeout: TimeInterval = 5, useSandbox: Bool = true) {
        self.pythonPath = pythonPath; self.timeout = timeout; self.useSandbox = useSandbox
    }
}

public enum TestScope: Sendable { case visible, all }

public protocol PythonRunning: Sendable {
    func runTests(code: String, suite: TestSuite, scope: TestScope) async throws -> RunReport
    func runScript(code: String) async throws -> ScriptResult
}

/// Shared plumbing: one temp directory, one harness process, one list of events.
struct HarnessLauncher: Sendable {
    struct Payload: Encodable {
        var mode: String
        var nonce: String
        var code: String
        var spec: TestSpec?
        var tests: [TestCase]?
        var maxSteps: Int?
        var maxOutput = 65_536
    }

    let harness: URL
    let configuration: RunnerConfiguration

    static func sandboxProfile(writable path: String) -> String {
        """
        (version 1)(allow default)(deny network*)(deny process-fork)\
        (deny file-write*)(allow file-write* (subpath "\(path)") (literal "/dev/null"))
        """
    }

    func launch(_ payload: Payload, timeout: TimeInterval? = nil) async throws -> (events: [Data], outcome: ProcessOutcome) {
        guard let python = configuration.pythonPath else { throw RunnerError.noPython }
        guard FileManager.default.isExecutableFile(atPath: python) else { throw RunnerError.noPython }
        let fm = FileManager.default
        let folder = configuration.workFolder.resolvingSymlinksInPath()
            .appendingPathComponent("Py150-\(UUID().uuidString)", isDirectory: true)
        try fm.createDirectory(at: folder, withIntermediateDirectories: true)
        defer { try? fm.removeItem(at: folder) }
        let script = folder.appendingPathComponent("harness.py")
        do { try fm.copyItem(at: harness, to: script) } catch { throw RunnerError.harnessMissing }
        try payload.code.write(to: folder.appendingPathComponent("solution.py"), atomically: true, encoding: .utf8)

        // realpath: the sandbox matches /private/var, not the /var symlink.
        let real = realpath(folder.path, nil).map { p in defer { free(p) }; return String(cString: p) } ?? folder.path
        let pythonArguments = ["-I", "-B", "-X", "utf8", script.path]
        let sandbox = "/usr/bin/sandbox-exec"
        let sandboxed = configuration.useSandbox && fm.isExecutableFile(atPath: sandbox)
        let outcome = try await ProcessExecutor.run(
            executable: URL(fileURLWithPath: sandboxed ? sandbox : python),
            arguments: sandboxed
                ? ["-p", Self.sandboxProfile(writable: real), python] + pythonArguments
                : pythonArguments,
            environment: ["PATH": "/usr/bin:/bin", "HOME": real, "TMPDIR": real, "LANG": "en_US.UTF-8"],
            directory: folder, input: try JSONEncoder().encode(payload),
            timeout: timeout ?? configuration.timeout)
        let prefix = Data(payload.nonce.utf8)
        let events = outcome.stdout.split(separator: 0x0A)
            .filter { $0.starts(with: prefix) }
            .map { Data($0.dropFirst(prefix.count)) }
        return (events, outcome)
    }
}

public struct PythonRunnerService: PythonRunning {
    private let launcher: HarnessLauncher

    public init(harness: URL, configuration: RunnerConfiguration) {
        launcher = HarnessLauncher(harness: harness, configuration: configuration)
    }

    struct Event: Decodable {
        var event: String
        var index: Int?
        var line: Int?
        var stdout: String?
        var error: PythonError?
        var name: String?
        var hidden: Bool?
        var input: String?
        var expected: String?
    }

    public func runTests(code: String, suite: TestSuite, scope: TestScope) async throws -> RunReport {
        let tests = scope == .visible ? suite.visible : suite.all
        let (events, outcome) = try await launcher.launch(
            .init(mode: "test", nonce: "@\(UUID().uuidString)@", code: code, spec: suite.spec, tests: tests))
        var report = RunReport()
        report.totalTests = tests.count
        report.stderr = String(decoding: outcome.stderr, as: UTF8.self)
        report.timedOut = outcome.timedOut
        let decoder = JSONDecoder()
        var started: Event?, finished = false, partialOutput: String?
        for data in events {
            guard let event = try? decoder.decode(Event.self, from: data) else { continue }
            switch event.event {
            case "start": started = event
            case "result":
                report.results.append(try decoder.decode(TestResult.self, from: data))
                started = nil
            case "loadError":
                report.loadError = event.error
                report.loadOutput = event.stdout ?? ""
            case "timeout":
                report.stuckLine = event.line
                partialOutput = event.stdout
            case "done": finished = true
            default: break
            }
        }
        if let started, !finished {     // the test that was running when the process ended
            let seconds = launcher.configuration.timeout.formatted()
            report.results.append(TestResult(
                index: started.index ?? 0, name: started.name ?? "", hidden: started.hidden ?? false,
                passed: false, input: started.input ?? "", expected: started.expected ?? "", actual: "",
                ms: nil, stdout: partialOutput,
                note: outcome.timedOut
                    ? "Stopped after \(seconds) seconds" + (report.stuckLine.map { " while running line \($0)." } ?? ".")
                        + " This is either an infinite loop or an approach that is too slow for this input."
                    : "Python stopped during this test (exit code \(outcome.exitCode)).",
                error: nil, timedOut: outcome.timedOut))
        } else if !finished && report.loadError == nil && report.results.count < tests.count {
            if outcome.timedOut {
                report.loadError = PythonError(
                    type: "Timeout", message: "The code at the top level of your file never finished.",
                    line: report.stuckLine)
            } else {
                throw RunnerError.crashed(String(report.stderr.suffix(600)))
            }
        }
        return report
    }

    public func runScript(code: String) async throws -> ScriptResult {
        let (events, outcome) = try await launcher.launch(
            .init(mode: "script", nonce: "@\(UUID().uuidString)@", code: code))
        for data in events {
            guard let event = try? JSONDecoder().decode(Event.self, from: data) else { continue }
            if event.event == "script" { return ScriptResult(stdout: event.stdout ?? "", error: event.error) }
            if event.event == "timeout" {
                return ScriptResult(stdout: event.stdout ?? "", error: PythonError(
                    type: "Timeout", message: "Stopped after \(launcher.configuration.timeout.formatted()) seconds.",
                    line: event.line), timedOut: true)
            }
        }
        if outcome.timedOut {
            return ScriptResult(stdout: "", error: PythonError(type: "Timeout", message: "The code never finished."), timedOut: true)
        }
        throw RunnerError.crashed(String(decoding: outcome.stderr.suffix(600), as: UTF8.self))
    }
}

// MARK: - Trace debugger

public struct TraceValue: Codable, Hashable, Sendable {
    public var k: String            // scalar | list | set | dict | linkedList | tree | object
    public var type: String
    public var text: String?
    public var items: [TraceValue]?
    public var keys: [TraceValue]?
    public var count: Int?

    /// One-line rendering, e.g. `{2: 0, 7: 1}`.
    public var inline: String {
        let parts = (items ?? []).map(\.inline)
        let more = (count ?? 0) > parts.count ? ", …" : ""
        switch k {
        case "list": return (type == "tuple" ? "(" : "[") + parts.joined(separator: ", ") + more + (type == "tuple" ? ")" : "]")
        case "set": return parts.isEmpty ? "set()" : "{" + parts.joined(separator: ", ") + more + "}"
        case "dict", "object":
            let pairs = zip(keys ?? [], parts).map { "\($0.inline): \($1)" }.joined(separator: ", ")
            return (k == "object" ? type : "") + "{" + pairs + more + "}"
        case "linkedList": return parts.joined(separator: " → ")
        case "tree": return "tree [" + parts.joined(separator: ", ") + "]"
        default: return text ?? ""
        }
    }
}

public struct TraceVariable: Codable, Hashable, Sendable {
    public var name: String
    public var value: TraceValue
}

public struct TraceStep: Codable, Hashable, Sendable {
    public var line: Int
    public var event: String        // line | return
    public var function: String
    public var depth: Int
    public var stack: [String]
    public var changed: [String]
    public var locals: [TraceVariable]
    public var returned: TraceValue?
}

public struct TraceReport: Codable, Hashable, Sendable {
    public var steps: [TraceStep]
    public var truncated: Bool
    public var report: TestResult
}

public protocol TraceDebugging: Sendable {
    func trace(code: String, spec: TestSpec, test: TestCase) async throws -> TraceReport
}

public struct TraceDebuggerService: TraceDebugging {
    private let launcher: HarnessLauncher
    public let maxSteps: Int

    public init(harness: URL, configuration: RunnerConfiguration, maxSteps: Int = 500) {
        launcher = HarnessLauncher(harness: harness, configuration: configuration)
        self.maxSteps = maxSteps
    }

    public func trace(code: String, spec: TestSpec, test: TestCase) async throws -> TraceReport {
        let (events, outcome) = try await launcher.launch(
            .init(mode: "trace", nonce: "@\(UUID().uuidString)@", code: code, spec: spec, tests: [test],
                  maxSteps: maxSteps), timeout: max(10, launcher.configuration.timeout))
        for data in events {
            guard let event = try? JSONDecoder().decode(PythonRunnerService.Event.self, from: data) else { continue }
            if event.event == "trace" { return try JSONDecoder().decode(TraceReport.self, from: data) }
            if event.event == "loadError", let error = event.error {
                return TraceReport(steps: [], truncated: false, report: TestResult(
                    index: 0, name: test.name, hidden: false, passed: false, input: "", expected: "",
                    actual: "", error: error))
            }
        }
        throw RunnerError.crashed(outcome.timedOut
            ? "Tracing took too long." : String(decoding: outcome.stderr.suffix(600), as: UTF8.self))
    }
}
