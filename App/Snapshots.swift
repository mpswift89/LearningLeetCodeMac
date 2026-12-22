#if DEBUG
import AppKit
import Py150Core
import SwiftUI

/// Development aid: PY150_IN_MEMORY=1 PY150_SNAPSHOTS=/folder saves pictures of the app's own window, then quits.
@MainActor enum Snapshots {
    static func runIfRequested(_ app: AppModel) async {
        let environment = ProcessInfo.processInfo.environment
        guard let path = environment["PY150_SNAPSHOTS"], environment["PY150_IN_MEMORY"] != nil else { return }
        let folder = URL(fileURLWithPath: path)
        while app.python == .checking { try? await Task.sleep(for: .milliseconds(50)) }
        try? await Task.sleep(for: .milliseconds(400))
        let part = environment["PY150_PART"] ?? "all"
        if let size = environment["PY150_SIZE"]?.split(separator: "x").compactMap({ Double($0) }), size.count == 2 {
            NSApp.windows.first { $0.isVisible }?.setContentSize(NSSize(width: size[0], height: size[1]))
        }
        if part != "lesson" && part != "viz" { await shoot("00-welcome", folder, sheet: true) }
        app.prefs.seenWelcome = true
        seed(app)
        if part == "viz" { return await visualizers(app, folder, environment["PY150_VIZ"] ?? "") }
        if part != "lesson" {
        await each("01-today", folder) { app.route = .today }
        app.route = .review; await each("02-review", folder)
        app.route = .primer; await each("03-primer", folder)
        app.route = .library; await each("04-library", folder)
        app.route = .problems; await each("05-problems", folder)
        app.route = .today; app.paletteOpen = true
        await shoot("30-palette", folder, sheet: true)
        app.paletteOpen = false
        }
        if part == "pages" { return finish() }
        guard let first = app.curriculum.problem(day: 3), app.python.interpreter != nil else { return finish() }
        app.open(first)
        for stage in Stage.allCases.dropLast() { app.lesson?.stage = stage; await each("1\(stage.rawValue)-\(stage)", folder) }
        app.lesson?.isGuided = false
        app.lesson?.code = "class Solution:\n    def twoSum(self, nums: list[int], target: int) -> list[int]:\n        seen = {}\n        for i, n in enumerate(nums):\n            if target - n in seen:\n                return [i, seen[target - n]]\n            seen[n] = j\n"
        await app.lesson?.performRun(.visible); await each("20-error", folder)
        app.lesson?.code = first.solutions.optimal
        await app.lesson?.performTrace(0)
        app.lesson?.moveTrace(6); await each("21-debugger", folder)
        await app.lesson?.performRun(.all); await each("22-debrief", folder)
        app.lesson?.tab = .compare; await each("23-compare", folder)
        app.lesson?.tab = .history; app.primerPinned = true; await each("24-history-primer", folder)
        app.primerPinned = false
        finish()
    }

    private static func visualizers(_ app: AppModel, _ folder: URL, _ ids: String) async {
        for id in ids.split(separator: ",").compactMap({ Int($0) }) {
            if let p = app.curriculum.problem(id: id) { app.open(p); app.lesson?.stage = .visualize; await shoot("viz-\(id)", folder) }
        }
        finish()
    }

    private static func finish() { NSApp.terminate(nil) }

    private static func seed(_ app: AppModel) {
        for (i, p) in app.curriculum.problems.prefix(2).enumerated() {
            app.repository.markSolved(p)
            app.repository.progress(for: p.id).confidence = 3 + i
            app.repository.card(for: p.id)?.due = Date().addingTimeInterval(-60)
        }
        app.refresh()
    }

    private static func each(_ name: String, _ folder: URL, _ change: () -> Void = {}) async {
        change()
        for (suffix, appearance) in [("light", NSAppearance.Name.aqua), ("dark", .darkAqua)] {
            NSApp.appearance = NSAppearance(named: appearance)
            await shoot("\(name)-\(suffix)", folder)
        }
    }

    private static func shoot(_ name: String, _ folder: URL, sheet: Bool = false) async {
        try? await Task.sleep(for: .milliseconds(500))
        guard let main = NSApp.windows.first(where: { $0.identifier?.rawValue.contains("main") == true }) ?? NSApp.windows.first(where: \.isVisible) else { return }
        let window = sheet ? main.attachedSheet ?? main : main
        // The window server's own picture. An app may always capture its own windows.
        typealias Capture = @convention(c) (CGRect, UInt32, UInt32, UInt32) -> Unmanaged<CGImage>?
        guard let symbol = dlsym(UnsafeMutableRawPointer(bitPattern: -2), "CGWindowListCreateImage") else { return }
        guard let image = unsafeBitCast(symbol, to: Capture.self)(.null, 8, UInt32(window.windowNumber), 1 | 16)?.takeRetainedValue() else { return }
        try? NSBitmapImageRep(cgImage: image).representation(using: .png, properties: [:])?.write(to: folder.appendingPathComponent(name + ".png"))
    }
}
#endif
