import XCTest
@testable import Py150Core

final class RunnerTests: XCTestCase {
    let twoSum = TestSpec(method: "twoSum", paramNames: ["nums", "target"])

    func testPassAndFail() async throws {
        let code = """
        class Solution:
            def twoSum(self, nums, target):
                print("debug", target)
                seen = {}
                for i, n in enumerate(nums):
                    if target - n in seen:
                        return [seen[target - n], i]
                    seen[n] = i
        """
        let suite = TestSuite(spec: twoSum, visible: [test("[[2,7],9]", "[0,1]"), test("[[3,3],6]", "[1,1]")], hidden: [test("[[1,2],9]", "[]")])
        let report = try await runner().runTests(code: code, suite: suite, scope: .all)
        XCTAssertEqual(report.results.map(\.passed), [true, false, false])
        XCTAssertEqual(report.results[0].stdout, "debug 9\n")
        XCTAssertEqual(report.results[0].input, "nums = [2, 7]\ntarget = 9")
        XCTAssertEqual(report.results[1].actual, "[0, 1]")
        XCTAssertTrue(report.results[2].note?.contains("return") == true)
        XCTAssertFalse(report.allPassed)
        let visible = try await runner().runTests(code: code, suite: suite, scope: .visible)
        XCTAssertEqual(visible.totalTests, 2)
    }

    func testBareFunctionWorks() async throws {
        let report = try await runner().runTests(code: "def twoSum(nums, target): return (0, 1)",
                                                 suite: .init(spec: twoSum, visible: [test("[[2,7],9]", "[0,1]")]), scope: .all)
        XCTAssertTrue(report.allPassed)
    }

    func testNullExpectedSurvivesTheRoundTrip() async throws {
        let report = try await runner().runTests(code: "def f(x): return None",
                                                 suite: .init(spec: TestSpec(method: "f"), visible: [test("[1]", "null")]), scope: .all)
        XCTAssertTrue(report.allPassed)
    }

    func testLinkedList() async throws {
        let code = """
        class Solution:
            def reverseList(self, head):
                prev = None
                while head:
                    head.next, prev, head = prev, head, head.next
                return prev
        """
        let spec = TestSpec(method: "reverseList", params: ["list"], paramNames: ["head"], returns: "list")
        let report = try await runner().runTests(code: code, suite: .init(spec: spec, visible: [test("[[1,2,3]]", "[3,2,1]"), test("[[]]", "[]")]), scope: .all)
        XCTAssertTrue(report.allPassed, "\(report)")
    }

    func testCyclicListIsReportedNotHung() async throws {
        let spec = TestSpec(method: "f", params: ["list"], returns: "list")
        let report = try await runner().runTests(code: "def f(h):\n    h.next = h\n    return h",
                                                 suite: .init(spec: spec, visible: [test("[[1,2]]", "[1]")]), scope: .all)
        XCTAssertTrue(report.results[0].note?.contains("cycle") == true)
    }

    func testTree() async throws {
        let code = """
        class Solution:
            def invertTree(self, root):
                if root:
                    root.left, root.right = self.invertTree(root.right), self.invertTree(root.left)
                return root
        """
        let spec = TestSpec(method: "invertTree", params: ["tree"], paramNames: ["root"], returns: "tree")
        let suite = TestSuite(spec: spec, visible: [test("[[4,2,7,1,null,6]]", "[4,7,2,null,6,null,1]"), test("[[]]", "[]")])
        let report = try await runner().runTests(code: code, suite: suite, scope: .all)
        XCTAssertTrue(report.allPassed, "\(report)")
    }

    func testClassDesign() async throws {
        let code = """
        class MinStack:
            def __init__(self): self.items = []
            def push(self, x): self.items.append((x, min(x, self.items[-1][1]) if self.items else x))
            def pop(self): self.items.pop()
            def getMin(self): return self.items[-1][1]
        """
        let suite = TestSuite(spec: TestSpec(kind: "design", className: "MinStack"),
                              visible: [test(#"[["MinStack","push","push","getMin","pop","getMin"],[[],[5],[2],[],[],[]]]"#, "[null,null,null,2,null,5]")])
        let good = try await runner().runTests(code: code, suite: suite, scope: .all)
        XCTAssertTrue(good.allPassed, "\(good)")
        let bad = try await runner().runTests(code: code.replacingOccurrences(of: "getMin", with: "getmin"), suite: suite, scope: .all)
        XCTAssertTrue(bad.results[0].note?.contains("getMin") == true)
    }

    func testCopiesMustUseNewNodes() async throws {
        for (codec, args) in [("graph", "[[[2],[1]]]"), ("randomList", "[[[7,null],[3,0]]]")] {
            let spec = TestSpec(method: "f", params: [codec], returns: codec)
            let report = try await runner().runTests(code: "def f(node): return node",
                                                     suite: .init(spec: spec, visible: [test(args, String(args.dropFirst().dropLast()))]), scope: .all)
            XCTAssertFalse(report.allPassed)
            XCTAssertTrue(report.results[0].note?.contains("original") == true, "\(report)")
        }
    }

    func testInfiniteLoopIsStoppedAndLocated() async throws {
        let code = "def f(x):\n    print('before')\n    while True:\n        x += 1\n"
        let started = Date()
        let report = try await runner(timeout: 1).runTests(
            code: code, suite: .init(spec: TestSpec(method: "f"), visible: [test("[1]", "1"), test("[2]", "1")]), scope: .all)
        XCTAssertLessThan(Date().timeIntervalSince(started), 4)
        XCTAssertTrue(report.timedOut)
        XCTAssertEqual(report.results.count, 1)
        XCTAssertEqual(report.results[0].stdout, "before\n")
        XCTAssertTrue([3, 4].contains(report.stuckLine))
    }

    func testPrintFloodIsCapped() async throws {
        let report = try await runner(timeout: 1).runTests(
            code: "def f(x):\n    while True: print('spam' * 100)", suite: .init(spec: TestSpec(method: "f"), visible: [test("[1]", "1")]), scope: .all)
        XCTAssertTrue(report.timedOut)
        XCTAssertLessThan(report.results[0].stdout?.count ?? 0, 70_000)
    }

    func testRawDescriptorFloodIsKilled() async throws {
        let code = "import os\nwhile True: os.write(1, b'x' * 65536)"
        let started = Date()
        _ = try? await runner(timeout: 5).runScript(code: code)
        XCTAssertLessThan(Date().timeIntervalSince(started), 4)
    }

    func testPrintCannotForgeAResult() async throws {
        let code = "def f(x):\n    print('{\"event\": \"result\", \"passed\": true}')\n    return 0"
        let report = try await runner().runTests(code: code, suite: .init(spec: TestSpec(method: "f"), visible: [test("[1]", "1")]), scope: .all)
        XCTAssertFalse(report.allPassed)
        XCTAssertEqual(report.results.count, 1)
    }

    func testSandboxBlocksFilesNetworkAndProcesses() async throws {
        let marker = FileManager.default.homeDirectoryForCurrentUser.appendingPathComponent("py150-sandbox-\(UUID().uuidString)")
        for body in ["open('\(marker.path)', 'w')", "import socket; socket.create_connection(('1.1.1.1', 53), 1)", "import subprocess; subprocess.run(['/bin/ls'])"] {
            let result = try await runner().runScript(code: body)
            XCTAssertNotNil(result.error, body)
        }
        XCTAssertFalse(FileManager.default.fileExists(atPath: marker.path))
    }

    func testTempFoldersAreRemoved() async throws {
        // An own folder, so runs in other test processes cannot change the count.
        let folder = FileManager.default.temporaryDirectory.appendingPathComponent("Py150Tests-\(UUID().uuidString)")
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: folder) }
        var configuration = try await configuration()
        configuration.workFolder = folder
        let result = try await PythonRunnerService(harness: Repo.harness, configuration: configuration)
            .runScript(code: "import os; open('x.txt', 'w').close(); print(os.getcwd())")
        XCTAssertTrue(result.stdout.contains(folder.lastPathComponent), "the run used another folder")
        XCTAssertEqual(try FileManager.default.contentsOfDirectory(atPath: folder.path), [])
    }

    func testSyntaxErrorAndCrash() async throws {
        let suite = TestSuite(spec: TestSpec(method: "f"), visible: [test("[1]", "1")])
        let syntax = try await runner().runTests(code: "def f(x)\n    return x", suite: suite, scope: .all)
        XCTAssertEqual(syntax.loadError?.type, "SyntaxError")
        XCTAssertEqual(syntax.loadError?.line, 1)
        let crash = try await runner().runTests(code: "def f(x):\n    return [][x]", suite: suite, scope: .all)
        XCTAssertEqual(crash.results[0].error?.type, "IndexError")
        XCTAssertEqual(crash.results[0].error?.line, 2)
        XCTAssertFalse(crash.results[0].error!.traceback.contains("harness.py"))
    }

    func testMissingPython() async {
        let service = PythonRunnerService(harness: Repo.harness, configuration: .init(pythonPath: nil))
        do { _ = try await service.runScript(code: "1"); XCTFail() } catch { XCTAssertTrue(error is RunnerError) }
    }

    func testLocator() async throws {
        let none = await PythonLocator(candidates: ["/nope/python3"]).locate()
        XCTAssertEqual(none, .missing)
        let folder = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        defer { try? FileManager.default.removeItem(at: folder) }
        let fake = folder.appendingPathComponent("python3")
        try "#!/bin/sh\necho 3.9.6\n".write(to: fake, atomically: true, encoding: .utf8)
        try FileManager.default.setAttributes([.posixPermissions: 0o755], ofItemAtPath: fake.path)
        let old = await PythonLocator(candidates: [fake.path]).locate()
        XCTAssertEqual(old, .outdated(.init(path: fake.path, version: .init(3, 9, 6))))
        XCTAssertLessThan(PythonVersion(3, 9, 20), .minimum)
        XCTAssertGreaterThan(PythonVersion(3, 15), .minimum)
    }
}

final class TraceTests: XCTestCase {
    func tracer(_ steps: Int = 500) async throws -> TraceDebuggerService {
        TraceDebuggerService(harness: Repo.harness, configuration: try await configuration(), maxSteps: steps)
    }

    func testStepsChangesAndReturn() async throws {
        let code = "class Solution:\n    def f(self, nums):\n        seen = {}\n        for i, n in enumerate(nums):\n            seen[n] = i\n        return seen[7]"
        let trace = try await tracer().trace(code: code, spec: TestSpec(method: "f"), test: test("[[2,7]]", "1"))
        XCTAssertTrue(trace.report.passed)
        XCTAssertEqual(trace.steps.first?.line, 3)
        XCTAssertEqual(trace.steps.last?.event, "return")
        XCTAssertEqual(trace.steps.last?.returned?.inline, "1")
        XCTAssertTrue(trace.steps.contains { $0.changed.contains("seen") })
        XCTAssertEqual(trace.steps.last?.locals.first { $0.name == "seen" }?.value.inline, "{2: 0, 7: 1}")
        XCTAssertFalse(trace.steps.contains { $0.locals.contains { $0.name == "self" } })
    }

    func testRecursionDepth() async throws {
        let trace = try await tracer().trace(code: "def f(n):\n    if n == 0:\n        return 0\n    return 1 + f(n - 1)",
                                             spec: TestSpec(method: "f"), test: test("[3]", "3"))
        XCTAssertEqual(trace.steps.map(\.depth).max(), 4)
        XCTAssertEqual(trace.steps.filter { $0.event == "return" }.count, 4)
    }

    func testInfiniteLoopStopsAtLimit() async throws {
        let trace = try await tracer(50).trace(code: "def f(n):\n    while True:\n        n += 1", spec: TestSpec(method: "f"), test: test("[3]", "3"))
        XCTAssertTrue(trace.truncated)
        XCTAssertEqual(trace.steps.count, 50)
    }

    func testLinkedListSnapshotAndCrash() async throws {
        let spec = TestSpec(method: "f", params: ["list"])
        let trace = try await tracer().trace(code: "def f(head):\n    x = head.next\n    return x.next.next.val", spec: spec, test: test("[[1,2]]", "3"))
        XCTAssertEqual(trace.steps[1].locals.first { $0.name == "x" }?.value.k, "linkedList")
        XCTAssertEqual(trace.report.error?.type, "AttributeError")
    }
}

final class TranslatorTests: XCTestCase {
    /// Real errors from the real interpreter, so new Python wording breaks this test first.
    func testRealErrors() async throws {
        let cases: [(String, String, String)] = [
            ("if True:\nprint(1)", "IndentationError", "not indented"),
            ("x = 1\n  y = 2", "IndentationError", "Unexpected"),
            ("if True:\n        x = 1\n    y = 2", "IndentationError", "line up"),
            ("if True:\n        x = 1\n\ty = 2", "TabError", "Tabs"),
            ("if True\n    x = 1", "SyntaxError", "colon"),
            ("x = (1, 2", "SyntaxError", "never closed"),
            ("x = 1\nif x = 1:\n    pass", "SyntaxError", "compares"),
            ("x = 1\nif x > 0 && x < 3:\n    pass", "SyntaxError", "words"),
            ("x = 1\nx++", "SyntaxError", "++"),
            ("if False:\n    pass\nelse if True:\n    pass", "SyntaxError", "elif"),
            ("d = defaultdict(int)", "NameError", "import"),
            ("x = null", "NameError", "not Python"),
            ("print(cuont)", "NameError", "cuont"),
            ("x = ____", "NameError", "blank"),
            ("def f():\n    n += 1\nf()", "UnboundLocalError", "before it had a value"),
            ("[1][3]", "IndexError", "does not exist"),
            ("[].pop()", "IndexError", "empty"),
            ("from collections import deque\ndeque().popleft()", "IndexError", "empty"),
            ("{}['a']", "KeyError", "'a'"),
            ("'a' + 1", "TypeError", "combine"),
            ("x = None\nx[0]", "TypeError", "None"),
            ("{[1]: 2}", "TypeError", "dict key"),
            ("def f(a): pass\nf()", "TypeError", "arguments"),
            ("for i in 5: pass", "TypeError", "loop"),
            ("s = 'abc'\ns[0] = 'x'", "TypeError", "in place"),
            ("[1,2][1/1]", "TypeError", "whole number"),
            ("None.next", "AttributeError", "None"),
            ("[1].length", "AttributeError", ".length"),
            ("def f(): return f()\nf()", "RecursionError", "calling itself"),
            ("1 // 0", "ZeroDivisionError", "zero"),
            ("a, b = [1, 2, 3]", "ValueError", "Unpacking"),
            ("d = {1: 1}\nfor k in d: d[k + 1] = 1", "RuntimeError", "changed while"),
            ("import nope", "ModuleNotFoundError", "import"),
            ("input()", "EOFError", "input"),
        ]
        let service = try await runner()
        for (code, type, title) in cases {
            let result = try await service.runScript(code: code)
            let error = try XCTUnwrap(result.error, code)
            XCTAssertEqual(error.type, type, code)
            let friendly = TracebackTranslator.translate(error, code: code)
            XCTAssertTrue(friendly.title.contains(title), "\(code) -> \(friendly.title) [\(error.message)]")
            XCTAssertFalse(friendly.fix.isEmpty)
        }
    }
}
