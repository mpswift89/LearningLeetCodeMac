import Py150Core
import SwiftUI

struct RootView: View {
    @Environment(AppModel.self) private var app
    var body: some View {
        @Bindable var app = app
        NavigationSplitView {
            Sidebar().navigationSplitViewColumnWidth(min: 210, ideal: 250, max: 340)
        } detail: {
            if app.primerPinned && app.route != .primer {
                PaneSplit(key: "drawer", fraction: 0.7, minFirst: 480, minSecond: 280) { detail } second: { drawer }
            } else { detail }
        }
        .toolbar {
            ToolbarItemGroup(placement: .primaryAction) {
                PomodoroButton(timer: app.pomodoro)
                Button("Search", systemImage: "magnifyingglass") { app.paletteOpen = true }.help("Search and cheat sheet (⌘K)")
                Toggle("Primer", systemImage: "graduationcap", isOn: $app.primerPinned).help("Show the primer next to the lesson (⌥⌘P)")
            }
        }
        .sheet(isPresented: $app.paletteOpen) { PaletteView() }
        .sheet(isPresented: Binding(get: { !app.prefs.seenWelcome }, set: { if !$0 { app.prefs.seenWelcome = true; app.save() } })) { WelcomeView() }
        .alert(item: $app.alert) { Alert(title: Text($0.title), message: Text($0.text)) }
        .confirmationDialog("Replace everything with this backup?", isPresented: Binding(get: { app.pendingImport != nil }, set: { if !$0 { app.pendingImport = nil } }), presenting: app.pendingImport) { _ in
            Button("Import Backup", role: .destructive) { app.importPending() }
        } message: { b in Text("The backup is from \(b.exportedAt.formatted(date: .abbreviated, time: .shortened)) and contains \(b.solvedCount) solved problems. Your current state is saved to the Backups folder first.") }
        .onReceive(NotificationCenter.default.publisher(for: NSApplication.didBecomeActiveNotification)) { _ in app.refresh() }     // a new day may have begun
        .onReceive(NotificationCenter.default.publisher(for: NSApplication.willTerminateNotification)) { _ in app.lesson?.close(); app.save() }
    }

    private var drawer: some View {
        @Bindable var app = app
        return VStack(spacing: 0) {
            HStack {
                Picker("Module", selection: $app.primerModule) { ForEach(app.curriculum.primer) { Text("\($0.id). \($0.title)").tag($0.id) } }.labelsHidden()
                Spacer(minLength: 0)
                Button("Close Primer", systemImage: "xmark") { app.primerPinned = false }.labelStyle(.iconOnly)
            }.padding(8)
            Divider()
            PrimerModuleView(compact: true)
        }
    }

    @ViewBuilder private var detail: some View {
        switch app.route ?? .today {
        case .today: TodayView()
        case .review: ReviewView()
        case .primer: PrimerView()
        case .library: CheatSheetView()
        case .problems: ProblemsView()
        case .lesson: if let lesson = app.lesson { LessonView(lesson: lesson).id(lesson.problem.id).navigationTitle(lesson.problem.title) }
        }
    }
}

struct Sidebar: View {
    @Environment(AppModel.self) private var app
    @State private var open: Set<String> = []
    var body: some View {
        @Bindable var app = app
        @Bindable var prefs = app.prefs
        ScrollViewReader { proxy in
            List(selection: $app.route) {
                Section {
                    Label("Today", systemImage: "sun.max").tag(Route.today)
                    Label("Review", systemImage: "arrow.clockwise").badge(app.dueCards.count).tag(Route.review)
                    Label("Python Primer", systemImage: "graduationcap").tag(Route.primer)
                    Label("Pattern Library", systemImage: "books.vertical").tag(Route.library)
                    Label("All Problems", systemImage: "list.bullet").tag(Route.problems)
                }
                Section("Curriculum") {
                    ForEach(app.curriculum.categories) { category in
                        let problems = app.curriculum.problems.filter { $0.category == category.name && app.isOpen($0) }
                        DisclosureGroup(isExpanded: Binding(get: { open.contains(category.id) }, set: { if $0 { open.insert(category.id) } else { open.remove(category.id) } })) {
                            ForEach(problems) { p in
                                let status = app.status(p)
                                HStack(spacing: 6) {
                                    Image(systemName: status.symbol).foregroundStyle(status.color).accessibilityLabel(status.rawValue)
                                    Text("\(p.day)").monospacedDigit().foregroundStyle(.secondary)
                                    Text(p.title).lineLimit(1)
                                }
                                .help(p.title).tag(Route.lesson(p.id))
                            }
                            if problems.isEmpty { Text("From Day \(category.firstDay)").foregroundStyle(.secondary) }
                        } label: { Label(category.name, systemImage: category.symbol).lineLimit(1) }
                    }
                }
            }
            .onChange(of: app.route, initial: true) {
                let day = if case .lesson(let id) = app.route { app.curriculum.problem(id: id)?.day ?? 1 } else { app.pace.focusDay }
                if let c = app.curriculum.categories.first(where: { $0.firstDay...$0.lastDay ~= day }) { open.insert(c.id) }
                if case .lesson(let id) = app.route {       // after the group has opened
                    DispatchQueue.main.async { proxy.scrollTo(id) }
                }
            }
        }
        .safeAreaInset(edge: .bottom) {
            Toggle("Explore all days", isOn: $prefs.exploreAll).toggleStyle(.switch).controlSize(.mini)
                .onChange(of: prefs.exploreAll) { app.save() }
                .help("Off: only days up to today's lesson are listed. You can switch it on at any time.")
                .padding(10).frame(maxWidth: .infinity, alignment: .leading)
                .background(Color(nsColor: .windowBackgroundColor))
                .overlay(alignment: .top) { Divider() }
        }
    }
}

private struct PomodoroButton: View {
    let timer: PomodoroTimer
    @Environment(AppModel.self) private var app
    var body: some View {
        Button { timer.toggle(sound: app.prefs.soundEnabled) } label: {
            Label { Text(timer.label).monospacedDigit() } icon: { Image(systemName: timer.isRunning ? "pause.circle" : "timer") }.labelStyle(.titleAndIcon)
        }
        .help("25-minute focus timer. Click to start or pause, right-click to reset.")
        .contextMenu { Button("Reset Timer") { timer.reset() } }
        .accessibilityLabel(timer.isRunning ? "Pause focus timer, \(timer.label) left" : "Start focus timer, \(timer.label)")
    }
}

struct WelcomeView: View {
    @Environment(AppModel.self) private var app
    @Environment(\.dismiss) private var dismiss
    var body: some View {
        VStack(alignment: .leading, spacing: 18) {
            Text("Learn Python by solving one problem a day").font(.title.weight(.bold)).fixedSize(horizontal: false, vertical: true)
            Text("150 problems in 150 days, each about 25 to 50 minutes. You need no Python knowledge: the primer covers the basics, and every lesson teaches one new tool before you use it.").fixedSize(horizontal: false, vertical: true)
            Text("Everything runs on this Mac. Your progress stays here.").foregroundStyle(.secondary)
            if app.python.interpreter == nil && app.python != .checking { PythonSetupCard() }
            HStack {
                Button("Go to Today") { dismiss() }
                Spacer()
                Button("Start With the Primer") { dismiss(); app.openPrimer(1) }.buttonStyle(.borderedProminent).keyboardShortcut(.defaultAction)
            }.controlSize(.large)
        }
        .padding(28).frame(width: 520)
    }
}
