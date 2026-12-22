import Py150Core
import SwiftUI

struct PrimerView: View {
    @Environment(AppModel.self) private var app
    var body: some View {
        @Bindable var app = app
        PaneSplit(key: "primer", fraction: 0.26, minFirst: 210, minSecond: 380) {
            List(app.curriculum.primer, selection: Binding(get: { app.primerModule }, set: { if let v = $0 { app.primerModule = v } })) { m in
                HStack {
                    Label("\(m.id). \(m.title)", systemImage: m.symbol)
                    Spacer()
                    if app.primerProgress[m.id]?.completedAt != nil { Image(systemName: "checkmark.circle.fill").foregroundStyle(.good).accessibilityLabel("Completed") }
                }.tag(m.id)
            }
        } second: {
            PrimerModuleView(compact: false)
        }
        .navigationTitle("Python Primer")
        .toolbar {
            Toggle("Keep Open Beside Lessons", systemImage: "sidebar.right", isOn: $app.primerPinned).help("Pin the primer next to every lesson (⌥⌘P)")
        }
    }
}

/// One module. Also used in the drawer next to a lesson.
struct PrimerModuleView: View {
    let compact: Bool
    @Environment(AppModel.self) private var app
    var body: some View {
        let module = app.curriculum.primer.first { $0.id == app.primerModule } ?? app.curriculum.primer[0]
        ScrollView {
            VStack(alignment: .leading, spacing: 26) {
                VStack(alignment: .leading, spacing: 6) {
                    Text("Module \(module.id) of 10").foregroundStyle(.secondary)
                    Text(module.title).font(compact ? .title2.weight(.bold) : .largeTitle.weight(.bold))
                    Prose(module.intro)
                }
                ForEach(module.sections, id: \.heading) { s in
                    PageSection(title: s.heading) {
                        Prose(s.text)
                        RunnableSnippet(code: s.code, expected: s.expectedOutput)
                        ComparisonNote(text: s.cStyleComparison)
                    }
                }
                PageSection(title: "Challenges") {
                    ForEach(module.challenges.indices, id: \.self) { i in ChallengeView(module: module, index: i) }
                }
                HStack {
                    if module.id > 1 { Button("Previous Module") { app.primerModule -= 1 } }
                    Spacer()
                    if module.id < 10 { Button("Next Module") { app.primerModule += 1 }.buttonStyle(.borderedProminent) }
                    else if !compact { Button("Go to Day 1") { app.open(app.curriculum.problems[0]) }.buttonStyle(.borderedProminent) }
                }.controlSize(.large)
            }
            .padding(compact ? 16 : 28).frame(maxWidth: 720, alignment: .leading).frame(maxWidth: .infinity)
        }
        .id(module.id)
    }
}

private struct ChallengeView: View {
    let module: PrimerModule
    let index: Int
    @Environment(AppModel.self) private var app
    @State private var showFix = false
    @State private var fixed = false
    var body: some View {
        let c = module.challenges[index], solved = app.primerProgress[module.id]?.solvedChallenges.contains(index) == true
        VStack(alignment: .leading, spacing: 10) {
            Label(c.kind == "predict" ? "Predict the output" : "Fix the bug", systemImage: solved ? "checkmark.circle.fill" : c.kind == "predict" ? "eyes" : "wrench.adjustable")
                .font(.headline).foregroundStyle(solved ? .good : .primary)
            Text(Prose.inline(c.prompt)).fixedSize(horizontal: false, vertical: true)
            if c.kind == "predict", let choices = c.choices, let answer = c.answer {
                CodeBlock(code: c.code)
                QuizView(quiz: Quiz(question: "", choices: choices, answer: answer, rationale: c.explanation), monospaced: true) { if $0 { solve() } }
            } else {
                RunnableSnippet(code: c.code) { r in if r.error == nil && r.stdout == c.expectedOutput { fixed = true; solve() } }
                Text("Expected output").font(.callout).foregroundStyle(.secondary)
                OutputBlock(text: c.expectedOutput)
                if fixed { Text(Prose.inline("**Fixed.** " + c.explanation)).fixedSize(horizontal: false, vertical: true) }
                DisclosureGroup("Show the fix", isExpanded: $showFix) {
                    VStack(alignment: .leading, spacing: 8) { CodeBlock(code: c.fixedCode ?? ""); Prose(c.explanation) }.padding(.top, 6)
                }
            }
        }
        .padding(14).background(Color.primary.opacity(0.035), in: .rect(cornerRadius: 8))
    }
    private func solve() { app.repository.solveChallenge(module: module, index: index); app.refresh() }
}
