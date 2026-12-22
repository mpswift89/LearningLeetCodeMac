import Foundation
import XCTest
@testable import Py150Core

enum Repo {
    static let root = URL(fileURLWithPath: #filePath).deletingLastPathComponent().deletingLastPathComponent()
        .deletingLastPathComponent().deletingLastPathComponent().deletingLastPathComponent()
    static let resources = root.appendingPathComponent("Resources")
    static let harness = resources.appendingPathComponent("Python/harness.py")
}

func configuration(timeout: TimeInterval = 5) async throws -> RunnerConfiguration {
    let status = await PythonLocator().locate()
    guard let python = status.interpreter else { throw XCTSkip("Python 3.10+ is not installed") }
    return RunnerConfiguration(pythonPath: python.path, timeout: timeout)
}

func runner(timeout: TimeInterval = 5) async throws -> PythonRunnerService {
    PythonRunnerService(harness: Repo.harness, configuration: try await configuration(timeout: timeout))
}

func json(_ text: String) -> JSONValue { try! JSONDecoder().decode(JSONValue.self, from: Data(text.utf8)) }

func test(_ args: String, _ expected: String) -> TestCase { TestCase(name: "t", args: json(args), expected: json(expected)) }
