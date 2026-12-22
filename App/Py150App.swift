import Py150Core
import SwiftUI

@main struct Py150App: App {
    @NSApplicationDelegateAdaptor private var delegate: AppDelegate
    var body: some Scene {
        Window("Py150", id: "main") { Launch.shared.root }
            .defaultSize(width: 1380, height: 860)
            .commands { Py150Commands(app: Launch.shared.app) }
        Settings { if let app = Launch.shared.app { SettingsView().environment(app) } }
    }
}

final class AppDelegate: NSObject, NSApplicationDelegate {
    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool { true }
}

/// Creates the model once. A failure is shown and nothing is deleted or replaced.
@MainActor final class Launch {
    static let shared = Launch()
    let app: AppModel?
    let failure: String?

    private init() {
        do {
            let environment = ProcessInfo.processInfo.environment
            // Tests and snapshots must never touch real progress.
            let isolated = environment["XCTestConfigurationFilePath"] != nil || environment["PY150_IN_MEMORY"] != nil
            let candidates = environment["PY150_NO_PYTHON"] != nil ? [] : PythonLocator.standardCandidates
            guard let resources = Bundle.main.resourceURL else { throw CurriculumError.missing("Resources") }
            app = try AppModel(resources: resources, storeURL: isolated ? nil : AppModel.defaultStoreURL, pythonCandidates: candidates)
            failure = nil
        } catch {
            app = nil
            failure = error.localizedDescription
        }
    }

    @ViewBuilder var root: some View {
        if let app {
            RootView().environment(app).frame(minWidth: 1040, minHeight: 640)
                .task { await app.locatePython() }
                #if DEBUG
                .task { await Snapshots.runIfRequested(app) }
                #endif
        } else {
            ContentUnavailableView("Py150 could not start", systemImage: "exclamationmark.triangle",
                                   description: Text("\(failure ?? "")\n\nYour data was not changed. It is in ~/Library/Application Support/Py150."))
                .frame(minWidth: 520, minHeight: 320)
        }
    }
}

struct Py150Commands: Commands {
    let app: AppModel?
    var body: some Commands {
        CommandGroup(replacing: .newItem) {}
        CommandGroup(replacing: .importExport) {
            Button("Export Backup…") { app?.exportBackup() }
            Button("Import Backup…") { app?.chooseBackup() }
        }
        CommandGroup(after: .textEditing) {
            Button("Toggle Comment") { NSApp.sendAction(#selector(PythonTextView.toggleComment(_:)), to: nil, from: nil) }.keyboardShortcut("/", modifiers: .command)
        }
        CommandMenu("Lesson") { if let app { LessonMenu(app: app) } }
        CommandMenu("Go") { if let app { GoMenu(app: app) } }
    }
}

private struct LessonMenu: View {
    let app: AppModel
    // Never disabled: SwiftUI may keep an outdated disabled state after a lesson opens, which would swallow the shortcut.
    private func with(_ action: (LessonModel) -> Void) { if let lesson = app.lesson { action(lesson) } else { NSSound.beep() } }
    private func move(_ delta: Int) { with { $0.isPlaying = false; $0.moveTrace(delta) } }
    var body: some View {
        Button("Run Visible Tests") { with { $0.runTests(.visible) } }.keyboardShortcut(.return, modifiers: .command)
        Button("Run Full Suite & Check Mastery") { with { $0.runTests(.all) } }.keyboardShortcut(.return, modifiers: [.command, .shift])
        Button("Step-Trace My Code") { with { $0.startTrace() } }.keyboardShortcut("d", modifiers: [.command, .shift])
        Button("Stop") { with { $0.stop() } }.keyboardShortcut(".", modifiers: .command)
        Divider()
        Button("Previous Debugger Step") { move(-1) }.keyboardShortcut("[", modifiers: .command)
        Button("Next Debugger Step") { move(1) }.keyboardShortcut("]", modifiers: .command)
        Divider()
        Button("Next Blank") { with { $0.selectBlank += 1 } }.keyboardShortcut("b", modifiers: [.command, .option])
        Button("Reset Starter Code…") { with { $0.confirmingReset = true } }.keyboardShortcut("r", modifiers: .command)
    }
}

private struct GoMenu: View {
    @Bindable var app: AppModel
    var body: some View {
        Button("Quick Search & Cheat Sheet") { app.paletteOpen.toggle() }.keyboardShortcut("k", modifiers: .command)
        Toggle("Primer Beside Lesson", isOn: $app.primerPinned).keyboardShortcut("p", modifiers: [.command, .option])
        Divider()
        Button("Today") { app.route = .today }.keyboardShortcut("t", modifiers: [.command, .shift])
        Button("Review") { app.route = .review }.keyboardShortcut("e", modifiers: [.command, .shift])
        Button("Python Primer") { app.route = .primer }
        Button("Pattern Library") { app.route = .library }
        Button("All Problems") { app.route = .problems }
    }
}
