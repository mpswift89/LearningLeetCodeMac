import AppKit
import Py150Core
import SwiftUI
import XCTest
@testable import Py150

@MainActor private func makeApp(python: [String] = PythonLocator.standardCandidates) throws -> AppModel {
    try AppModel(resources: XCTUnwrap(Bundle.main.resourceURL), storeURL: nil, pythonCandidates: python)
}

/// Puts a view in a real window and lets layout settle.
@MainActor private func host(_ view: some View, _ size: NSSize, dark: Bool = false) async -> NSWindow {
    let window = NSWindow(contentRect: NSRect(origin: .zero, size: size), styleMask: [.titled, .resizable, .fullSizeContentView], backing: .buffered, defer: false)
    window.isReleasedWhenClosed = false
    window.appearance = NSAppearance(named: dark ? .darkAqua : .aqua)
    window.contentViewController = NSHostingController(rootView: view)
    window.setContentSize(size)
    window.orderFront(nil)
    try? await Task.sleep(for: .milliseconds(250))
    window.layoutIfNeeded()
    return window
}

private func descendants<T: NSView>(_ type: T.Type, of view: NSView?) -> [T] {
    guard let view else { return [] }
    return (view as? T).map { [$0] } ?? [] + view.subviews.flatMap { descendants(type, of: $0) }
}

@MainActor final class LayoutTests: XCTestCase {
    /// Regression: opening a lesson squeezed the sidebar and pushed the editor past the window edge.
    func testLessonKeepsSidebarAndStaysInsideWindow() async throws {
        for (width, drawer) in [(1040.0, false), (1040, true), (1380, false), (1380, true), (1640, true)] {
            guard width <= NSScreen.main?.frame.width ?? 0 else { continue }     // macOS limits windows to the screen
            let app = try makeApp()
            app.prefs.seenWelcome = true
            app.open(app.curriculum.problems[2])
            app.lesson?.stage = .code
            app.primerPinned = drawer
            let window = await host(RootView().environment(app), NSSize(width: width, height: 800))
            defer { window.close() }
            XCTAssertEqual(window.frame.width, width, accuracy: 2, "content must not resize the window")
            let split = try XCTUnwrap(descendants(NSSplitView.self, of: window.contentView).first)
            let sidebar = try XCTUnwrap(split.arrangedSubviews.first)
            XCTAssertGreaterThanOrEqual(sidebar.frame.width, 205, "sidebar at \(width), drawer \(drawer)")
            let editors = descendants(PythonTextView.self, of: window.contentView)
            XCTAssertFalse(editors.isEmpty)
            for editor in editors {
                let scroll = try XCTUnwrap(editor.enclosingScrollView), frame = scroll.convert(scroll.bounds, to: nil)
                XCTAssertLessThanOrEqual(frame.maxX, width + 1, "editor past the edge at \(width), drawer \(drawer)")
            }
        }
    }

    /// Regression: with the primer open, wide controls pushed the lesson text under the sidebar.
    func testEveryStageFitsANarrowPane() async throws {
        let app = try makeApp()
        app.prefs.exploreAll = true
        app.repository.markSolved(app.curriculum.problems[2])
        app.refresh()
        app.open(app.curriculum.problems[2])
        let lesson = try XCTUnwrap(app.lesson)
        for guided in [true, false] {
            lesson.isGuided = guided
            for stage in Stage.allCases {
                lesson.stage = stage
                let probe = NSHostingView(rootView: LessonStageContent(lesson: lesson).environment(app).frame(minWidth: 0, maxWidth: 270))
                XCTAssertLessThanOrEqual(probe.fittingSize.width, 271, "\(stage), guided \(guided)")
            }
        }
    }

    func testPaneSplitNeverExceedsSpace() {
        for total in stride(from: CGFloat(0), through: 2000, by: 37) {
            for fraction in [0, 0.1, 0.5, 0.9, 1] {
                let a = PaneSplit<EmptyView, EmptyView>.size(total: total, fraction: fraction, minFirst: 360, minSecond: 300)
                XCTAssertTrue((0...max(0, total)).contains(a))
                if total >= 660 { XCTAssertGreaterThanOrEqual(a, 360); XCTAssertGreaterThanOrEqual(total - a, 300) }
            }
        }
    }

    func testEveryScreenRendersInBothAppearances() async throws {
        let app = try makeApp()
        app.prefs.seenWelcome = true
        app.repository.markSolved(app.curriculum.problems[0])
        app.refresh()
        for dark in [false, true] {
            for route in [Route.today, .review, .primer, .library, .problems] {
                app.route = route
                let window = await host(RootView().environment(app), NSSize(width: 1200, height: 760), dark: dark)
                XCTAssertEqual(window.frame.width, 1200, accuracy: 2, "\(route)")
                window.close()
            }
            let settings = await host(SettingsView().environment(app), NSSize(width: 540, height: 430), dark: dark)
            settings.close()
        }
    }

    /// All 150 visualizers, every panel of every frame.
    func testEveryVisualizerFrameHasASize() throws {
        let app = try makeApp()
        for problem in app.curriculum.problems {
            for (i, frame) in problem.visualizer.frames.enumerated() {
                let view = NSHostingView(rootView: VStack { ForEach(Array(frame.panels.enumerated()), id: \.offset) { VizPanelView(panel: $0.element) } }.frame(width: 480))
                XCTAssertGreaterThan(view.fittingSize.height, 30, "\(problem.title), frame \(i + 1)")
                XCTAssertLessThan(view.fittingSize.height, 1400, "\(problem.title), frame \(i + 1)")
            }
        }
    }
}

@MainActor final class AppearanceTests: XCTestCase {
    private func resolved(_ color: NSColor, dark: Bool) -> NSColor {
        var out = color
        NSAppearance(named: dark ? .darkAqua : .aqua)!.performAsCurrentDrawingAppearance { out = color.usingColorSpace(.sRGB) ?? color }
        return out
    }
    private func contrast(_ a: NSColor, _ b: NSColor) -> CGFloat {
        func luminance(_ c: NSColor) -> CGFloat {
            let v = [c.redComponent, c.greenComponent, c.blueComponent].map { $0 <= 0.03928 ? $0 / 12.92 : pow(($0 + 0.055) / 1.055, 2.4) }
            return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]
        }
        let l = [luminance(a), luminance(b)].sorted()
        return (l[1] + 0.05) / (l[0] + 0.05)
    }

    /// Regression: the accent colour was compiled with an alpha of 1/255.
    func testAccentColorIsOpaque() throws {
        let accent = try XCTUnwrap(NSColor(named: "AccentColor"))
        for dark in [false, true] {
            let c = resolved(accent, dark: dark)
            XCTAssertEqual(c.alphaComponent, 1, accuracy: 0.01)
            XCTAssertGreaterThanOrEqual(contrast(c, resolved(CodeTheme.background, dark: dark)), 4.5)
        }
    }

    func testStatusColorsAreReadable() {
        for dark in [false, true] {
            for (name, color) in [("good", CodeTheme.good), ("bad", CodeTheme.bad), ("warn", CodeTheme.warn), ("due", CodeTheme.due)] {
                XCTAssertGreaterThanOrEqual(contrast(resolved(color, dark: dark), resolved(.windowBackgroundColor, dark: dark)), 4.5, "\(name), dark \(dark)")
            }
        }
    }

    func testSyntaxColorsAreReadable() {
        let kinds: [TokenKind] = [.keyword, .builtin, .string, .interpolation, .comment, .number, .decorator, .definition, .type, .selfName]
        for dark in [false, true] {
            for (name, background) in [("page", CodeTheme.background), ("active line", CodeTheme.activeLine), ("trace line", CodeTheme.traceLine), ("error line", CodeTheme.errorLine)] {
                for kind in kinds {
                    let ratio = contrast(resolved(CodeTheme.color(kind), dark: dark), resolved(background, dark: dark))
                    XCTAssertGreaterThanOrEqual(ratio, 4.5, "\(kind) on \(name), dark \(dark)")
                }
            }
            XCTAssertGreaterThanOrEqual(contrast(resolved(CodeTheme.color(.blank), dark: dark), resolved(CodeTheme.blankFill, dark: dark)), 4.5)
        }
    }
}

@MainActor final class MenuTests: XCTestCase {
    func testShortcuts() throws {
        var found: [String: String] = [:]
        func walk(_ menu: NSMenu) {
            menu.update()
            for item in menu.items {
                if !item.keyEquivalent.isEmpty {
                    let m = item.keyEquivalentModifierMask, key = item.keyEquivalent
                    let shift = m.contains(.shift) || key != key.lowercased()
                    found[(m.contains(.option) ? "opt-" : "") + (shift ? "shift-" : "") + (m.contains(.command) ? "cmd-" : "") + key.lowercased()] = item.title
                }
                if let sub = item.submenu { walk(sub) }
            }
        }
        walk(try XCTUnwrap(NSApp.mainMenu))
        let expected = ["cmd-\r": "Run Visible Tests", "shift-cmd-\r": "Run Full Suite & Check Mastery", "shift-cmd-d": "Step-Trace My Code",
                        "cmd-k": "Quick Search & Cheat Sheet", "cmd-r": "Reset Starter Code…", "cmd-/": "Toggle Comment"]
        for (key, title) in expected { XCTAssertEqual(found[key], title, "\(key.debugDescription) in \(found)") }
    }
}

/// Presses the real shortcuts in the running app (which uses temporary data during tests).
@MainActor final class KeyboardTests: XCTestCase {
    /// Builds the event from a key code, as the keyboard does, and sends it the normal way.
    private func press(_ code: CGKeyCode, _ flags: CGEventFlags) throws {
        let cg = try XCTUnwrap(CGEvent(keyboardEventSource: CGEventSource(stateID: .privateState), virtualKey: code, keyDown: true))
        cg.flags = flags
        NSApp.sendEvent(try XCTUnwrap(NSEvent(cgEvent: cg)))
    }
    private func wait(_ what: String, _ done: () -> Bool) async {
        for _ in 0..<80 where !done() { try? await Task.sleep(for: .milliseconds(50)) }
        XCTAssertTrue(done(), what)
    }

    func testShortcutsDriveALesson() async throws {
        let app = try XCTUnwrap(Launch.shared.app)
        app.prefs.seenWelcome = true
        await wait("Python search ends") { app.python != .checking }
        try XCTSkipIf(app.python.interpreter == nil, "needs Python 3.10+")
        app.open(app.curriculum.problems[2])
        let lesson = try XCTUnwrap(app.lesson)
        lesson.isGuided = false
        lesson.code = lesson.problem.solutions.optimal
        try await Task.sleep(for: .milliseconds(400))
        try press(36, .maskCommand)
        await wait("⌘↩ runs the examples") { lesson.report?.totalTests == lesson.problem.tests.visible.count && !lesson.isBusy }
        XCTAssertFalse(lesson.progress.isSolved)
        try await Task.sleep(for: .milliseconds(300))
        try press(2, [.maskCommand, .maskShift])
        await wait("⇧⌘D traces") { lesson.trace?.steps.isEmpty == false && !lesson.isBusy }
        try await Task.sleep(for: .milliseconds(300))
        try press(36, [.maskCommand, .maskShift])
        await wait("⇧⌘↩ runs everything") { lesson.progress.isSolved && !lesson.isBusy }
        try await Task.sleep(for: .milliseconds(300))
        try press(15, .maskCommand)
        await wait("⌘R asks first") { lesson.confirmingReset }
        XCTAssertEqual(lesson.code, lesson.problem.solutions.optimal, "nothing is reset before confirming")
        lesson.confirmingReset = false
        try await Task.sleep(for: .milliseconds(600))
        try press(40, .maskCommand)
        await wait("⌘K opens search") { app.paletteOpen }
        app.paletteOpen = false
        app.route = .today
    }
}

@MainActor final class EditorTests: XCTestCase {
    private var text = ""
    private var window: NSWindow!
    private var view: PythonTextView!

    private func open(_ start: String, vim: Bool = false) async throws {
        text = start
        let binding = Binding(get: { self.text }, set: { self.text = $0 })
        window = await host(CodeEditor(text: binding, style: .init(vim: vim)), NSSize(width: 600, height: 300))
        view = try XCTUnwrap(descendants(PythonTextView.self, of: window.contentView).first)
        view.setSelectedRange(NSRange(location: (start as NSString).length, length: 0))
    }
    override func tearDown() async throws { window?.close(); window = nil; view = nil }
    private func type(_ s: String) { for c in s { view.insertText(String(c), replacementRange: NSRange(location: NSNotFound, length: 0)) } }

    /// Regression: line numbers never appeared.
    func testGutterIsVisibleBesideText() async throws {
        try await open("a = 1\nb = 2\n")
        let scroll = try XCTUnwrap(view.enclosingScrollView)
        XCTAssertTrue(scroll.rulersVisible)
        XCTAssertGreaterThan(try XCTUnwrap(scroll.verticalRulerView).frame.width, 20)
        XCTAssertGreaterThanOrEqual(view.convert(NSPoint(x: view.visibleRect.minX, y: 0), to: scroll).x, 20, "text must start right of the gutter")
    }
    func testLongLinesOpenAtColumnOne() async throws {
        try await open(String(repeating: " ", count: 150) + "x = ____\n")
        let scroll = try XCTUnwrap(view.enclosingScrollView), gutter = try XCTUnwrap(scroll.verticalRulerView).frame.width
        XCTAssertEqual(view.convert(NSPoint.zero, to: scroll).x, gutter, accuracy: 1.5)
    }
    func testIndentPairsAndBackspace() async throws {
        try await open("")
        type("def f(")
        XCTAssertEqual(view.string, "def f()")
        type("):")
        XCTAssertEqual(view.string, "def f():")
        view.insertNewline(nil)
        XCTAssertEqual(view.string, "def f():\n    ")
        view.insertTab(nil)
        XCTAssertEqual(view.string, "def f():\n        ")
        view.deleteBackward(nil)
        XCTAssertEqual(view.string, "def f():\n    ")
        type("x = [")
        view.deleteBackward(nil)
        XCTAssertEqual(view.string, "def f():\n    x = ")
        XCTAssertEqual(text, view.string)
    }
    func testDedentAndComment() async throws {
        try await open("    x = 1")
        view.insertBacktab(nil)
        XCTAssertEqual(view.string, "x = 1")
        view.toggleComment(nil)
        XCTAssertEqual(view.string, "# x = 1")
        view.toggleComment(nil)
        XCTAssertEqual(view.string, "x = 1")
    }
    func testReplacingTextCanBeUndone() async throws {
        try await open("mine = 1")
        view.replaceAll(with: "starter = ____")
        XCTAssertEqual((view.string as NSString).substring(with: view.selectedRange()), "____")
        view.undoManager?.undo()
        XCTAssertEqual(view.string, "mine = 1")
    }
}

@MainActor final class FlowTests: XCTestCase {
    func testMissingPythonIsExplainedAndNothingRuns() async throws {
        let app = try makeApp(python: [])
        await app.locatePython()
        XCTAssertNil(app.python.interpreter)
        app.open(app.curriculum.problems[0])
        let lesson = try XCTUnwrap(app.lesson)
        lesson.isGuided = false
        lesson.code = lesson.problem.solutions.optimal
        await lesson.performRun(.all)
        guard case .failed = lesson.run else { return XCTFail("\(lesson.run)") }
        XCTAssertFalse(lesson.progress.isSolved)
        XCTAssertEqual(PythonSetupCard.command(hasBrew: true), "brew install python")
        XCTAssertNil(PythonSetupCard.command(hasBrew: false))
    }

    /// Day 1 from wrong code to a rated, scheduled solution.
    func testSolvingALesson() async throws {
        let app = try makeApp()
        await app.locatePython()
        try XCTSkipIf(app.python.interpreter == nil, "needs Python 3.10+")
        app.open(app.curriculum.problems[0])
        let lesson = try XCTUnwrap(app.lesson)
        lesson.isGuided = false
        lesson.code = "class Solution:\n    def containsDuplicate(self, nums):\n        return nope\n"
        await lesson.performRun(.visible)
        XCTAssertEqual(lesson.report?.firstFailure?.error?.type, "NameError")
        XCTAssertEqual(lesson.errorLine, 3)
        lesson.code = lesson.problem.solutions.optimal
        await lesson.performTrace(0)
        XCTAssertFalse(try XCTUnwrap(lesson.trace).steps.isEmpty)
        XCTAssertNotNil(lesson.traceLine)
        await lesson.performRun(.all)
        XCTAssertEqual(lesson.report?.allPassed, true)
        XCTAssertTrue(lesson.progress.isSolved)
        XCTAssertEqual(app.solvedCount, 1)
        XCTAssertEqual(app.focusProblem.day, 2)
        lesson.rate(.good, confidence: 4)
        XCTAssertEqual(app.repository.card(for: lesson.problem.id)?.repetitions, 1)
        XCTAssertEqual(app.repository.snapshots(for: lesson.problem.id).count, 2)
    }

    /// Every optimal solution, through the app's own sandboxed runner.
    func testAll150SolutionsPassInTheApp() async throws {
        let app = try makeApp()
        await app.locatePython()
        try XCTSkipIf(app.python.interpreter == nil, "needs Python 3.10+")
        let runner = app.runner, problems = app.curriculum.problems
        var passed = 0
        try await withThrowingTaskGroup(of: (String, Bool).self) { group in
            var queue = problems.makeIterator()
            func add() {
                guard let p = queue.next() else { return }
                group.addTask { (p.title, try await runner.runTests(code: p.solutions.optimal, suite: p.tests, scope: .all).allPassed) }
            }
            for _ in 0..<6 { add() }
            while let (title, ok) = try await group.next() {
                XCTAssertTrue(ok, title)
                if ok { passed += 1 }
                add()
            }
        }
        XCTAssertEqual(passed, 150)
    }
}
