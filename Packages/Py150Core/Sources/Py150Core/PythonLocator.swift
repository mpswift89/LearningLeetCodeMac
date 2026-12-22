import Foundation

public struct PythonVersion: Comparable, Hashable, Sendable, CustomStringConvertible {
    public let major: Int, minor: Int, patch: Int
    public init(_ major: Int, _ minor: Int, _ patch: Int = 0) {
        self.major = major; self.minor = minor; self.patch = patch
    }
    public init?(_ text: String) {
        let parts = text.trimmingCharacters(in: .whitespacesAndNewlines).split(separator: ".").compactMap { Int($0) }
        guard parts.count >= 2 else { return nil }
        self.init(parts[0], parts[1], parts.count > 2 ? parts[2] : 0)
    }
    public static let minimum = PythonVersion(3, 10)
    public static func < (a: Self, b: Self) -> Bool { (a.major, a.minor, a.patch) < (b.major, b.minor, b.patch) }
    public var description: String { "\(major).\(minor).\(patch)" }
}

public struct PythonInterpreter: Hashable, Sendable {
    public let path: String
    public let version: PythonVersion
    public init(path: String, version: PythonVersion) { self.path = path; self.version = version }
}

public enum PythonStatus: Hashable, Sendable {
    case checking
    case ready(PythonInterpreter)
    case outdated(PythonInterpreter)
    case missing
    public var interpreter: PythonInterpreter? {
        if case .ready(let i) = self { return i } else { return nil }
    }
}

public struct PythonLocator: Sendable {
    public var candidates: [String]

    public static var standardCandidates: [String] {
        let versions = (10...19).reversed()
        return ["/opt/homebrew/bin/python3", "/usr/local/bin/python3"]
            + versions.map { "/opt/homebrew/bin/python3.\($0)" }
            + versions.map { "/usr/local/bin/python3.\($0)" }
            + ["/Library/Frameworks/Python.framework/Versions/Current/bin/python3",
               NSHomeDirectory() + "/.pyenv/shims/python3", "/usr/bin/python3"]
    }

    public init(candidates: [String] = PythonLocator.standardCandidates) { self.candidates = candidates }

    /// The custom path wins when it works. Otherwise the first candidate that is new enough.
    public func locate(customPath: String? = nil) async -> PythonStatus {
        var outdated: PythonInterpreter?
        let custom = (customPath ?? "").trimmingCharacters(in: .whitespaces)
        for path in (custom.isEmpty ? [] : [custom]) + candidates {
            guard let found = await inspect(path) else { continue }
            if found.version >= .minimum { return .ready(found) }
            if outdated == nil { outdated = found }
        }
        return outdated.map(PythonStatus.outdated) ?? .missing
    }

    public func inspect(_ path: String) async -> PythonInterpreter? {
        guard FileManager.default.isExecutableFile(atPath: path) else { return nil }
        if path == "/usr/bin/python3", await !developerToolsInstalled() { return nil }
        let script = "import sys; print('%d.%d.%d' % sys.version_info[:3])"
        guard let result = try? await ProcessExecutor.run(
                executable: URL(fileURLWithPath: path), arguments: ["-I", "-c", script],
                environment: ["PATH": "/usr/bin:/bin", "HOME": NSHomeDirectory()], timeout: 10),
              result.exitCode == 0,
              let version = PythonVersion(String(decoding: result.stdout, as: UTF8.self)) else { return nil }
        return PythonInterpreter(path: path, version: version)
    }

    /// Without developer tools, /usr/bin/python3 is a shim that opens an install dialog.
    private func developerToolsInstalled() async -> Bool {
        let result = try? await ProcessExecutor.run(
            executable: URL(fileURLWithPath: "/usr/bin/xcode-select"), arguments: ["-p"], timeout: 5)
        return result?.exitCode == 0
    }
}
