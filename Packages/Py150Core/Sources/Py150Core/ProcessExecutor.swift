import Foundation

public struct ProcessOutcome: Sendable {
    public var stdout: Data
    public var stderr: Data
    public var exitCode: Int32
    public var timedOut: Bool
    public var outputCapped: Bool
}

/// Runs one child process with a hard time limit and a hard output limit.
public enum ProcessExecutor {
    private final class Collector: @unchecked Sendable {
        private let lock = NSLock()
        private var data = Data()
        private let cap: Int
        private(set) var capped = false
        init(cap: Int) { self.cap = cap }
        /// Returns false once the cap has been exceeded.
        func append(_ chunk: Data) -> Bool {
            lock.withLock {
                data.append(chunk.prefix(max(0, cap - data.count)))
                if chunk.count > 0 && data.count >= cap { capped = true }
                return !capped
            }
        }
        var value: Data { lock.withLock { data } }
        var isCapped: Bool { lock.withLock { capped } }
    }

    private final class Flag: @unchecked Sendable {
        private let lock = NSLock()
        private var raised = false
        func raise() { lock.withLock { raised = true } }
        var isRaised: Bool { lock.withLock { raised } }
    }

    private final class ProcessBox: @unchecked Sendable {
        let process = Process()
        /// SIGTERM first so the harness can report where it was stuck, then SIGKILL.
        func stop(grace: TimeInterval) {
            guard process.isRunning else { return }
            process.terminate()
            DispatchQueue.global().asyncAfter(deadline: .now() + grace) { [self] in
                if process.isRunning { kill(process.processIdentifier, SIGKILL) }
            }
        }
    }

    public static func run(executable: URL, arguments: [String], environment: [String: String] = [:],
                           directory: URL? = nil, input: Data = Data(), timeout: TimeInterval,
                           maxOutput: Int = 4_000_000, grace: TimeInterval = 0.5) async throws -> ProcessOutcome {
        let box = ProcessBox()
        let process = box.process
        process.executableURL = executable
        process.arguments = arguments
        process.environment = environment
        if let directory { process.currentDirectoryURL = directory }
        let inPipe = Pipe(), outPipe = Pipe(), errPipe = Pipe()
        process.standardInput = inPipe
        process.standardOutput = outPipe
        process.standardError = errPipe
        let out = Collector(cap: maxOutput), err = Collector(cap: 200_000)
        let timedOut = Flag()

        return try await withTaskCancellationHandler {
            try await withCheckedThrowingContinuation { continuation in
                let group = DispatchGroup()
                for (pipe, sink) in [(outPipe, out), (errPipe, err)] {
                    group.enter()
                    pipe.fileHandleForReading.readabilityHandler = { handle in
                        let chunk = handle.availableData
                        if chunk.isEmpty {
                            handle.readabilityHandler = nil
                            group.leave()
                        } else if !sink.append(chunk) {
                            box.stop(grace: grace)
                        }
                    }
                }
                group.enter()
                process.terminationHandler = { _ in group.leave() }
                do {
                    try process.run()
                } catch {
                    outPipe.fileHandleForReading.readabilityHandler = nil
                    errPipe.fileHandleForReading.readabilityHandler = nil
                    continuation.resume(throwing: error)
                    return
                }
                let deadline = DispatchWorkItem {
                    if process.isRunning { timedOut.raise(); box.stop(grace: grace) }
                }
                DispatchQueue.global().asyncAfter(deadline: .now() + timeout, execute: deadline)
                DispatchQueue.global().async {
                    let handle = inPipe.fileHandleForWriting
                    _ = fcntl(handle.fileDescriptor, F_SETNOSIGPIPE, 1)
                    try? handle.write(contentsOf: input)   // the child may already have exited
                    try? handle.close()
                }
                group.notify(queue: .global()) {
                    deadline.cancel()
                    continuation.resume(returning: ProcessOutcome(
                        stdout: out.value, stderr: err.value, exitCode: process.terminationStatus,
                        timedOut: timedOut.isRaised, outputCapped: out.isCapped))
                }
            }
        } onCancel: {
            box.stop(grace: 0.1)
        }
    }
}
