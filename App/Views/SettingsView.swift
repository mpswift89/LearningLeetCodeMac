import Py150Core
import SwiftUI

struct SettingsView: View {
    var body: some View {
        TabView {
            GeneralSettings().tabItem { Label("General", systemImage: "gearshape") }
            EditorSettings().tabItem { Label("Editor", systemImage: "character.cursor.ibeam") }
            PythonSettings().tabItem { Label("Python", systemImage: "terminal") }
            TutorSettings().tabItem { Label("Tutor", systemImage: "bubble.left.and.text.bubble.right") }
            DataSettings().tabItem { Label("Data", systemImage: "externaldrive") }
        }
        .formStyle(.grouped).frame(width: 540, height: 430)
    }
}

private struct GeneralSettings: View {
    @Environment(AppModel.self) private var app
    @State private var denied = false
    var body: some View {
        @Bindable var p = app.prefs
        Form {
            Section("Schedule") {
                DatePicker("Day 1 was on", selection: $p.startDate, in: ...Date(), displayedComponents: .date)
                Toggle("Strict pace: follow the calendar", isOn: $p.strictPace)
                Toggle("Explore all: open any day", isOn: $p.exploreAll)
            }
            Section("Reminder") {
                Toggle("Remind me every day", isOn: $p.reminderEnabled)
                DatePicker("Time", selection: Binding(
                    get: { Calendar.current.date(from: DateComponents(hour: p.reminderHour, minute: p.reminderMinute)) ?? Date() },
                    set: { let c = Calendar.current.dateComponents([.hour, .minute], from: $0); p.reminderHour = c.hour ?? 19; p.reminderMinute = c.minute ?? 0 }), displayedComponents: .hourAndMinute)
                    .disabled(!p.reminderEnabled)
                if denied { Text("macOS blocks notifications for Py150. Allow them in System Settings, Notifications.").foregroundStyle(.warn) }
            }
            Section("Lessons") {
                Toggle("Compare with Swift and C-style syntax", isOn: $p.showComparisons)
                Toggle("Play a sound when a problem is solved", isOn: $p.soundEnabled)
            }
        }
        .onChange(of: [p.reminderEnabled ? 1 : 0, p.reminderHour, p.reminderMinute]) {
            Task {
                denied = await !Reminder.apply(p)
                if denied { p.reminderEnabled = false }
                app.save()
            }
        }
        .onChange(of: "\(p.startDate)\(p.strictPace)\(p.exploreAll)\(p.showComparisons)\(p.soundEnabled)") { app.save(); app.refresh() }
    }
}

private struct EditorSettings: View {
    @Environment(AppModel.self) private var app
    var body: some View {
        @Bindable var p = app.prefs
        Form {
            Section {
                LabeledContent("Font size") { Stepper("\(Int(p.fontSize)) pt", value: $p.fontSize, in: 10...24, step: 1) }
                Picker("Tab width", selection: $p.tabWidth) { Text("2 spaces").tag(2); Text("4 spaces").tag(4); Text("8 spaces").tag(8) }
                Toggle("Show spaces and tabs", isOn: $p.showWhitespace)
                Toggle("Vim keys", isOn: $p.vimMode)
            } footer: { Text("Vim keys cover counts, the usual motions, and d, c, y, p, x, r, o, u. Search and visual mode are not included.").foregroundStyle(.secondary) }
            Section("Preview") {
                CodeBlock(code: "def greet(name: str) -> str:\n    return f\"Hello, {name}\"  # an f-string")
            }
        }
        .onChange(of: "\(p.fontSize)\(p.tabWidth)\(p.showWhitespace)\(p.vimMode)") { app.save() }
    }
}

private struct PythonSettings: View {
    @Environment(AppModel.self) private var app
    @State private var path = ""
    var body: some View {
        @Bindable var p = app.prefs
        Form {
            Section("Interpreter") {
                switch app.python {
                case .checking: Text("Checking…")
                case .ready(let i): Label("Python \(String(describing: i.version)) at \(i.path)", systemImage: "checkmark.circle.fill").foregroundStyle(.good)
                case .outdated(let i): Label("Only Python \(String(describing: i.version)) was found at \(i.path). 3.10 or newer is needed.", systemImage: "exclamationmark.triangle.fill")
                case .missing: Label("No Python found", systemImage: "exclamationmark.triangle.fill")
                }
                TextField("Custom path", text: $path, prompt: Text("Found automatically")).onSubmit(apply)
                HStack {
                    Button("Choose…") { choose() }
                    Button("Use This Path", action: apply).disabled(path == p.pythonPath)
                    if !p.pythonPath.isEmpty { Button("Find Automatically") { path = ""; apply() } }
                }
                if let i = app.python.interpreter, !p.pythonPath.isEmpty, i.path != p.pythonPath {
                    Text("The custom path does not work, so \(i.path) is used instead.").foregroundStyle(.warn)
                }
                if app.python.interpreter == nil, app.python != .checking, let command = PythonSetupCard.command() {
                    HStack { Text(command).font(.body.monospaced()); CopyButton(text: command); Button("Check Again") { Task { await app.locatePython() } } }
                }
            }
            Section {
                LabeledContent("Time limit per run") { Stepper("\(p.timeoutSeconds.formatted()) seconds", value: $p.timeoutSeconds, in: 3...30, step: 1) }
                Toggle("Run code in a sandbox", isOn: $p.useSandbox)
            } footer: { Text("The sandbox blocks network access, other programs, and writing outside a temporary folder.").foregroundStyle(.secondary) }
        }
        .onAppear { path = p.pythonPath }
        .onChange(of: "\(p.timeoutSeconds)\(p.useSandbox)") { app.save() }
    }
    private func apply() {
        app.prefs.pythonPath = path.trimmingCharacters(in: .whitespaces)
        app.save()
        Task { await app.locatePython() }
    }
    private func choose() {
        let panel = NSOpenPanel()
        panel.showsHiddenFiles = true
        panel.resolvesAliases = false
        panel.directoryURL = URL(fileURLWithPath: "/usr/local/bin")
        if panel.runModal() == .OK, let url = panel.url { path = url.path; apply() }
    }
}

private struct TutorSettings: View {
    @Environment(AppModel.self) private var app
    @State private var models: [String] = []
    @State private var problem: String?
    var body: some View {
        @Bindable var p = app.prefs
        Form {
            Section {
                Toggle("Show the local AI tutor", isOn: $p.tutorEnabled)
            } footer: { Text("Optional. Uses Ollama on this Mac, without an account or key. Everything else works without it.").foregroundStyle(.secondary) }
            Section("Ollama") {
                TextField("Address", text: $p.tutorEndpoint)
                Picker("Model", selection: $p.tutorModel) {
                    Text("Choose a model").tag("")
                    ForEach(Array(Set(models + [p.tutorModel])).filter { !$0.isEmpty }.sorted(), id: \.self) { Text($0).tag($0) }
                }
                Button("Reload Models") { Task { await load() } }
                if let problem { Text(problem).foregroundStyle(.warn) }
            }.disabled(!p.tutorEnabled)
        }
        .task(id: p.tutorEnabled) { if p.tutorEnabled { await load() } }
        .onChange(of: "\(p.tutorEnabled)\(p.tutorEndpoint)\(p.tutorModel)") { app.save() }
    }
    private func load() async {
        problem = nil
        do {
            models = try await OllamaClient(endpoint: app.prefs.tutorEndpoint).models()
            if models.isEmpty { problem = "Ollama has no models yet. Install one, for example with: ollama pull qwen3" }
        } catch { models = []; problem = error.localizedDescription }
    }
}

private struct DataSettings: View {
    @Environment(AppModel.self) private var app
    var body: some View {
        Form {
            Section {
                Button("Export Backup…") { app.exportBackup() }
                Button("Import Backup…") { app.chooseBackup() }
            } footer: { Text("The backup is one JSON file with your progress, code, reviews and settings. An import replaces the current state, which is saved first.").foregroundStyle(.secondary) }
            Section("Location") {
                if let url = try? AppModel.defaultStoreURL {
                    Text(url.path).font(.callout.monospaced()).textSelection(.enabled)
                    Button("Show in Finder") { NSWorkspace.shared.activateFileViewerSelecting([url]) }
                }
            }
        }
    }
}
