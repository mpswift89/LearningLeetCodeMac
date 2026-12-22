import Py150Core
import SwiftUI

/// All 150 problems with filters.
struct ProblemsView: View {
    @Environment(AppModel.self) private var app
    @State private var search = ""
    @State private var status: ProblemStatus?
    @State private var difficulty: Difficulty?
    @State private var category: String?
    @State private var confidence: Int?
    @State private var selection: Problem.ID?
    @State private var order = [KeyPathComparator(\Problem.day)]

    private var rows: [Problem] {
        app.curriculum.problems.filter { p in
            (status == nil || app.status(p) == status) && (difficulty == nil || p.difficulty == difficulty)
                && (category == nil || p.category == category) && (confidence == nil || (app.progress[p.id]?.confidence ?? 0) == confidence)
                && (search.isEmpty || p.title.localizedCaseInsensitiveContains(search) || "\(p.id)" == search || p.pythonConcepts.badge.localizedCaseInsensitiveContains(search))
        }.sorted(using: order)
    }

    var body: some View {
        let rows = rows
        VStack(spacing: 0) {
            HStack {
                Picker("Status", selection: $status) { Text("Any status").tag(ProblemStatus?.none); ForEach(ProblemStatus.allCases) { Text($0.rawValue).tag(Optional($0)) } }
                Picker("Difficulty", selection: $difficulty) { Text("Any difficulty").tag(Difficulty?.none); ForEach(Difficulty.allCases, id: \.self) { Text($0.rawValue).tag(Optional($0)) } }
                Picker("Pattern", selection: $category) { Text("Any pattern").tag(String?.none); ForEach(app.curriculum.categories) { Text($0.name).tag(Optional($0.name)) } }
                Picker("Confidence", selection: $confidence) { Text("Any confidence").tag(Int?.none); Text("Not rated").tag(Optional(0)); ForEach(1...5, id: \.self) { Text("\($0) of 5").tag(Optional($0)) } }
                Spacer()
                Text("\(rows.count) of 150").foregroundStyle(.secondary).monospacedDigit()
            }
            .labelsHidden().padding(10)
            Divider()
            Table(rows, selection: $selection, sortOrder: $order) {
                TableColumn("Day", value: \.day) { Text("\($0.day)").monospacedDigit() }.width(40)
                TableColumn("Status") { p in Label(app.status(p).rawValue, systemImage: app.status(p).symbol).foregroundStyle(app.status(p).color) }.width(min: 90, ideal: 110)
                TableColumn("Problem", value: \.title).width(min: 180, ideal: 280)
                TableColumn("Difficulty", value: \.difficulty) { Text($0.difficulty.rawValue) }.width(70)
                TableColumn("Pattern", value: \.category).width(min: 110, ideal: 160)
                TableColumn("Python", value: \.pythonConcepts.badge).width(min: 110, ideal: 170)
                TableColumn("Confidence") { p in Text((app.progress[p.id]?.confidence).flatMap { $0 > 0 ? "\($0) of 5" : nil } ?? "–") }.width(75)
            }
            .contextMenu(forSelectionType: Problem.ID.self) { ids in Button("Open Lesson") { open(ids.first) } } primaryAction: { open($0.first) }
            .overlay { if rows.isEmpty { ContentUnavailableView("No problem matches", systemImage: "line.3.horizontal.decrease.circle", description: Text("Change the filters or the search text.")) } }
        }
        .searchable(text: $search, prompt: "Title, number or concept")
        .navigationTitle("All Problems")
        .toolbar { Button("Open Lesson", systemImage: "arrow.right.circle") { open(selection) }.disabled(selection == nil) }
    }
    private func open(_ id: Problem.ID?) { if let id, let p = app.curriculum.problem(id: id) { app.open(p) } }
}

/// Templates, Python snippets and the Big-O table.
struct CheatSheetView: View {
    @Environment(AppModel.self) private var app
    @State private var search = ""
    var body: some View {
        let entries = app.curriculum.cheatSheet.entries.filter { search.isEmpty || $0.matches(search) }
        let groups = ["Patterns", "Data structures", "Python"]
        ScrollView {
            LazyVStack(alignment: .leading, spacing: 28) {
                ForEach(groups, id: \.self) { group in
                    let items = entries.filter { $0.group == group }
                    if !items.isEmpty {
                        PageSection(title: group) { ForEach(items) { ReferenceCard(entry: $0) } }
                    }
                }
                let rows = app.curriculum.cheatSheet.bigO.filter { search.isEmpty || $0.matches(search) }
                if !rows.isEmpty { PageSection(title: "Big-O") { BigOTable(rows: rows) } }
                if entries.isEmpty && rows.isEmpty { ContentUnavailableView.search(text: search) }
            }
            .padding(28).frame(maxWidth: 780, alignment: .leading).frame(maxWidth: .infinity)
        }
        .searchable(text: $search, prompt: "Pattern or Python topic")
        .navigationTitle("Pattern Library")
    }
}

extension ReferenceEntry {
    func matches(_ q: String) -> Bool { q.split(separator: " ").allSatisfy { w in "\(title) \(group) \(keywords) \(text)".localizedCaseInsensitiveContains(w) } }
}
extension BigORow {
    func matches(_ q: String) -> Bool { q.split(separator: " ").allSatisfy { w in "\(operation) \(time) \(note) big-o complexity".localizedCaseInsensitiveContains(w) } }
}

struct ReferenceCard: View {
    let entry: ReferenceEntry
    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text(entry.title).font(.headline)
            Text(Prose.inline(entry.text)).fixedSize(horizontal: false, vertical: true)
            CodeBlock(code: entry.code, copyable: true)
            OutputBlock(text: entry.expectedOutput)
        }.padding(.bottom, 8)
    }
}

struct BigOTable: View {
    let rows: [BigORow]
    var body: some View {
        Grid(alignment: .leadingFirstTextBaseline, horizontalSpacing: 20, verticalSpacing: 7) {
            ForEach(rows) { r in
                GridRow {
                    Text(r.operation).font(.system(.callout, design: .monospaced))
                    Text(r.time).font(.system(.callout, design: .monospaced).weight(.semibold))
                    Text(r.note).foregroundStyle(.secondary)
                }
                Divider()
            }
        }.textSelection(.enabled)
    }
}

/// ⌘K: one search over problems, snippets, Big-O and primer.
struct PaletteView: View {
    enum Hit: Identifiable, Hashable {
        case problem(Problem), entry(ReferenceEntry), bigO(BigORow), primer(PrimerModule)
        var id: String {
            switch self { case .problem(let p): "p\(p.id)"; case .entry(let e): "e" + e.id; case .bigO(let r): "b" + r.id; case .primer(let m): "m\(m.id)" }
        }
        var title: String {
            switch self { case .problem(let p): "Day \(p.day): \(p.title)"; case .entry(let e): e.title; case .bigO(let r): "\(r.operation)  \(r.time)"; case .primer(let m): "Primer \(m.id): \(m.title)" }
        }
        var symbol: String {
            switch self { case .problem: "number.square"; case .entry: "curlybraces"; case .bigO: "speedometer"; case .primer: "graduationcap" }
        }
    }
    @Environment(AppModel.self) private var app
    @State private var search = ""
    @State private var selected: Hit.ID?
    @FocusState private var focused: Bool

    static func hits(_ q: String, in c: CurriculumStore) -> [Hit] {
        let words = q.lowercased().split(separator: " ")
        func ok(_ text: String) -> Bool { let t = text.lowercased(); return words.allSatisfy { t.contains($0) } }
        let entries = c.cheatSheet.entries.filter { q.isEmpty || $0.matches(q) }.map(Hit.entry)
        guard !words.isEmpty else { return entries }
        let primer = c.primer.filter { ok("primer \($0.title) \($0.badge) " + $0.sections.map(\.heading).joined(separator: " ")) }.map(Hit.primer)
        let problems = c.problems.filter { ok("\($0.title) \($0.id) day \($0.day) \($0.category) \($0.pythonConcepts.badge)") }.map(Hit.problem)
        return Array(problems.prefix(12)) + entries + primer + c.cheatSheet.bigO.filter { $0.matches(q) }.map(Hit.bigO)
    }

    var body: some View {
        let hits = Self.hits(search, in: app.curriculum), current = hits.first { $0.id == selected } ?? hits.first
        VStack(spacing: 0) {
            HStack {
                Image(systemName: "magnifyingglass").foregroundStyle(.secondary)
                TextField("Search patterns, Python, problems", text: $search).textFieldStyle(.plain).font(.title3).focused($focused)
                    .onSubmit { if let current { activate(current) } }
                    .onKeyPress(.downArrow) { move(1, hits); return .handled }
                    .onKeyPress(.upArrow) { move(-1, hits); return .handled }
                Button("Close") { app.paletteOpen = false }.keyboardShortcut(.cancelAction)
            }.padding(14)
            Divider()
            HStack(spacing: 0) {
                ScrollViewReader { proxy in
                    List(hits, selection: $selected) { hit in Label(hit.title, systemImage: hit.symbol).lineLimit(1).tag(hit.id) }
                        .onChange(of: selected) { if let selected { proxy.scrollTo(selected) } }
                }.frame(width: 290)
                Divider()
                ScrollView { Group { if let current { detail(current) } else { ContentUnavailableView.search(text: search) } }.padding(18).frame(maxWidth: .infinity, alignment: .leading) }
            }
        }
        .frame(width: 860, height: 540)
        .onAppear { focused = true }
        .onChange(of: search) { selected = nil }
    }

    private func move(_ d: Int, _ hits: [Hit]) {
        guard !hits.isEmpty else { return }
        let i = hits.firstIndex { $0.id == selected } ?? 0
        selected = hits[min(max(0, i + d), hits.count - 1)].id
    }
    private func activate(_ hit: Hit) {
        switch hit {
        case .problem(let p): app.open(p)
        case .primer(let m): app.openPrimer(m.id)
        case .entry, .bigO: break
        }
    }
    @ViewBuilder private func detail(_ hit: Hit) -> some View {
        switch hit {
        case .entry(let e): ReferenceCard(entry: e)
        case .bigO(let r): BigOTable(rows: [r])
        case .problem(let p):
            VStack(alignment: .leading, spacing: 12) {
                Text(p.title).font(.title2.weight(.bold))
                HStack { p.difficulty.tag; Tag(p.category) }
                if app.progress[p.id]?.isSolved == true { Text(Prose.inline(p.takeaway)) }
                Button("Open Lesson") { activate(hit) }.buttonStyle(.borderedProminent)
            }
        case .primer(let m):
            VStack(alignment: .leading, spacing: 12) {
                Text(m.title).font(.title2.weight(.bold))
                Prose(m.intro)
                ForEach(m.sections, id: \.heading) { Text($0.heading) }
                Button("Open Module") { activate(hit) }.buttonStyle(.borderedProminent)
            }
        }
    }
}
