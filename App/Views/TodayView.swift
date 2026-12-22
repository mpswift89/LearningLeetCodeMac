import Py150Core
import SwiftUI

struct TodayView: View {
    @Environment(AppModel.self) private var app
    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 28) {
                if app.python.interpreter == nil && app.python != .checking { PythonSetupCard() }
                HeroCard()
                HStack(alignment: .top, spacing: 28) {
                    PaceSection().frame(maxWidth: .infinity)
                    ReviewSection().frame(maxWidth: .infinity)
                }
                PageSection(title: "150 days") { Heatmap() }
                PageSection(title: "18 patterns") { MasteryGrid() }
                BadgeSection()
            }
            .padding(28).frame(maxWidth: 1040, alignment: .leading).frame(maxWidth: .infinity)
        }
        .navigationTitle("Today")
    }
}

private struct HeroCard: View {
    @Environment(AppModel.self) private var app
    var body: some View {
        if app.pace.finished {
            VStack(alignment: .leading, spacing: 8) {
                Text("All 150 problems solved").font(.largeTitle.weight(.bold))
                Text("Keep the reviews going so that the patterns stay with you.")
            }
        } else {
            let p = app.focusProblem, started = app.status(p) == .inProgress
            VStack(alignment: .leading, spacing: 12) {
                Text("Day \(p.day) of 150").font(.title3).foregroundStyle(.secondary)
                Text(p.title).font(.system(size: 34, weight: .bold)).fixedSize(horizontal: false, vertical: true)
                FlowLayout(spacing: 6) {
                    p.difficulty.tag
                    Tag(p.category, symbol: app.curriculum.categories.first { $0.name == p.category }?.symbol)
                    Tag("\(p.estimatedMinutes) min", symbol: "clock")
                    Tag("Python: \(p.pythonConcepts.badge)", symbol: "wrench.adjustable")
                }
                HStack(spacing: 12) {
                    Button(started ? "Continue Today's Lesson" : "Start Today's Lesson") { app.open(p) }
                        .buttonStyle(.borderedProminent).controlSize(.extraLarge).keyboardShortcut(.defaultAction)
                    if app.pace.solvedToday { Label("Today's problem is done. This one is a bonus.", systemImage: "checkmark.circle.fill").foregroundStyle(.good) }
                    else if app.primerProgress.values.filter({ $0.completedAt != nil }).count < 10 && app.solvedCount == 0 {
                        Button("New to Python? Start with the primer") { app.openPrimer(1) }.buttonStyle(.link)
                    }
                }.padding(.top, 6)
            }
        }
    }
}

private struct PaceSection: View {
    @Environment(AppModel.self) private var app
    var body: some View {
        @Bindable var prefs = app.prefs
        PageSection(title: "Pace") {
            HStack(alignment: .firstTextBaseline, spacing: 20) {
                figure(app.pace.streak, "day streak")
                figure(app.pace.longestStreak, "longest")
                figure(app.solvedCount, "solved")
            }
            Picker("Pace", selection: $prefs.strictPace) {
                Text("Flexible: next unsolved day").tag(false)
                Text("Strict: follow the calendar").tag(true)
            }
            .labelsHidden().fixedSize()
            .onChange(of: prefs.strictPace) { app.save(); app.refresh() }
            Toggle("Today is a rest day", isOn: Binding(get: { app.isRestDay }, set: { _ in app.toggleRestDay() }))
                .help("A rest day keeps your streak and moves the calendar back by one day.")
            if !app.pace.catchUp.isEmpty {
                let days = app.pace.catchUp
                Menu("Catch up: \(days.count) open \(days.count == 1 ? "day" : "days")") {
                    ForEach(days.prefix(20), id: \.self) { d in if let p = app.curriculum.problem(day: d) { Button("Day \(d): \(p.title)") { app.open(p) } } }
                }.fixedSize()
            }
        }
    }
    private func figure(_ n: Int, _ label: String) -> some View {
        VStack(alignment: .leading, spacing: 0) {
            Text("\(n)").font(.title.weight(.semibold).monospacedDigit())
            Text(label).font(.callout).foregroundStyle(.secondary)
        }.accessibilityElement(children: .combine)
    }
}

private struct ReviewSection: View {
    @Environment(AppModel.self) private var app
    var body: some View {
        PageSection(title: "Reviews") {
            if app.dueCards.isEmpty {
                Text(app.cards.isEmpty ? "Solved problems come back here for review, first after a day, then at growing intervals." : "Nothing is due. Next review: \(app.cards[0].due.formatted(date: .abbreviated, time: .omitted)).")
                    .foregroundStyle(.secondary).fixedSize(horizontal: false, vertical: true)
            } else {
                Text("\(app.dueCards.count) due").font(.title.weight(.semibold))
                ForEach(app.dueCards.prefix(3), id: \.problemID) { Text($0.front).lineLimit(1) }
                Button("Start Review") { app.route = .review }.controlSize(.large)
            }
        }
    }
}

struct Heatmap: View {
    @Environment(AppModel.self) private var app
    private let columns = Array(repeating: GridItem(.flexible(minimum: 14, maximum: 34), spacing: 4), count: 25)
    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            LazyVGrid(columns: columns, alignment: .leading, spacing: 4) {
                ForEach(app.curriculum.problems) { p in
                    let status = app.status(p), today = p.day == app.pace.focusDay
                    Button { app.open(p) } label: {
                        RoundedRectangle(cornerRadius: 4).fill(fill(status))
                            .aspectRatio(1, contentMode: .fit)
                            .overlay { mark(status) }
                            .overlay { if today { RoundedRectangle(cornerRadius: 4).strokeBorder(Color.accentColor, lineWidth: 3) } }
                            .opacity(app.isOpen(p) ? 1 : 0.4)
                    }
                    .buttonStyle(.plain)
                    .help("Day \(p.day): \(p.title), \(p.difficulty.rawValue), \(status.rawValue.lowercased())")
                    .accessibilityLabel("Day \(p.day), \(p.title), \(status.rawValue)")
                }
            }
            HStack(spacing: 16) {
                ForEach(ProblemStatus.allCases) { s in
                    HStack(spacing: 5) {
                        RoundedRectangle(cornerRadius: 3).fill(fill(s)).frame(width: 14, height: 14).overlay { mark(s) }
                        Text(s.rawValue)
                    }
                }
                HStack(spacing: 5) { RoundedRectangle(cornerRadius: 3).strokeBorder(Color.accentColor, lineWidth: 2.5).frame(width: 14, height: 14); Text("Today") }
            }.font(.callout).foregroundStyle(.secondary)
        }
    }
    private func fill(_ s: ProblemStatus) -> Color {
        switch s {
        case .new: Color.primary.opacity(0.09)
        case .inProgress: Color(nsColor: CodeTheme.dynamic(0xF4C26B, 0x9A6E1F))
        case .due: Color(nsColor: CodeTheme.dynamic(0xB9A2E3, 0x6E55A6))
        case .solved: Color(nsColor: CodeTheme.dynamic(0x6CBF84, 0x35784B))
        }
    }
    @ViewBuilder private func mark(_ s: ProblemStatus) -> some View {      // shape, so colour is not the only signal
        switch s {
        case .new: EmptyView()
        case .inProgress: Image(systemName: "ellipsis").font(.system(size: 9, weight: .black))
        case .due: Image(systemName: "arrow.clockwise").font(.system(size: 9, weight: .black))
        case .solved: Image(systemName: "checkmark").font(.system(size: 9, weight: .black))
        }
    }
}

private struct MasteryGrid: View {
    @Environment(AppModel.self) private var app
    var body: some View {
        LazyVGrid(columns: [GridItem(.adaptive(minimum: 230), spacing: 20)], alignment: .leading, spacing: 14) {
            ForEach(app.curriculum.categories) { c in
                let all = app.curriculum.problems.filter { $0.category == c.name }
                let solved = all.filter { app.progress[$0.id]?.isSolved == true }
                let rated = solved.compactMap { app.progress[$0.id]?.confidence }.filter { $0 > 0 }
                Button { if let next = all.first(where: { app.progress[$0.id]?.isSolved != true }) ?? all.first { app.open(next) } } label: {
                    VStack(alignment: .leading, spacing: 5) {
                        HStack {
                            Label(c.name, systemImage: c.symbol).lineLimit(1)
                            Spacer()
                            Text("\(solved.count)/\(all.count)").monospacedDigit().foregroundStyle(.secondary)
                        }
                        ProgressView(value: Double(solved.count), total: Double(all.count))
                        Text(rated.isEmpty ? "Not rated yet" : "Confidence \((Double(rated.reduce(0, +)) / Double(rated.count)).formatted(.number.precision(.fractionLength(1)))) of 5")
                            .font(.caption).foregroundStyle(.secondary)
                    }.contentShape(.rect)
                }
                .buttonStyle(.plain).help(c.summary)
            }
        }
    }
}

private struct BadgeSection: View {
    @Environment(AppModel.self) private var app
    private var total: Int { Set(app.curriculum.problems.map(\.pythonConcepts.badge) + app.curriculum.primer.map(\.badge)).count }
    var body: some View {
        PageSection(title: "Python concepts unlocked: \(app.badges.count) of \(total)") {
            if app.badges.isEmpty { Text("Every primer module and every solved problem unlocks one.").foregroundStyle(.secondary) }
            else { FlowLayout(spacing: 6) { ForEach(app.badges.reversed(), id: \.name) { Tag($0.name, symbol: "checkmark.seal.fill", color: .good) } } }
        }
    }
}

/// Shown while no usable Python exists.
struct PythonSetupCard: View {
    @Environment(AppModel.self) private var app
    @State private var checking = false
    static func command(hasBrew: Bool = ["/opt/homebrew/bin/brew", "/usr/local/bin/brew"].contains(where: FileManager.default.isExecutableFile(atPath:))) -> String? {
        hasBrew ? "brew install python" : nil
    }
    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            Label { Text(title).font(.title3.weight(.semibold)) } icon: { Image(systemName: "exclamationmark.triangle.fill").foregroundStyle(.warn) }
            Text("Lessons, visualizers and reviews work without it. Running your code needs Python 3.10 or newer.").fixedSize(horizontal: false, vertical: true)
            if let command = Self.command() {
                Text("Paste this into Terminal, then press Check Again:")
                HStack {
                    Text(command).font(.system(.body, design: .monospaced)).textSelection(.enabled).padding(8).background(Color(nsColor: CodeTheme.background), in: .rect(cornerRadius: 6))
                    CopyButton(text: command)
                }
            } else {
                Text("Download the macOS installer from python.org, open it, then press Check Again.")
                Link("Open python.org/downloads/macos", destination: URL(string: "https://www.python.org/downloads/macos/")!)
            }
            HStack {
                Button(checking ? "Checking…" : "Check Again") { checking = true; Task { await app.locatePython(); checking = false } }.disabled(checking)
                SettingsLink { Text("Choose a Path…") }
            }
        }
        .padding(16).frame(maxWidth: .infinity, alignment: .leading)
        .background(Color.orange.opacity(0.12), in: .rect(cornerRadius: 10))
    }
    private var title: String {
        if case .outdated(let i) = app.python { return "Python \(i.version) is too old" }
        return "Python is not installed yet"
    }
}
