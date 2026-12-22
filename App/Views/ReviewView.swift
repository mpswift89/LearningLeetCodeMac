import Py150Core
import SwiftUI

/// Works through the due cards: flashcard, recall quiz or solving again.
struct ReviewView: View {
    @Environment(AppModel.self) private var app
    @State private var revealed = false
    @State private var asQuiz = false
    @State private var done = 0

    var body: some View {
        Group {
            if let card = app.dueCards.first, let problem = app.curriculum.problem(id: card.problemID) {
                ScrollView {
                    VStack(alignment: .leading, spacing: 20) {
                        Text("\(app.dueCards.count) due, \(done) done in this session").foregroundStyle(.secondary)
                        Text(problem.title).font(.largeTitle.weight(.bold))
                        HStack { problem.difficulty.tag; Tag("Day \(problem.day)", symbol: "calendar") }
                        Picker("Kind", selection: $asQuiz) { Text("Flashcard").tag(false); Text("Recall quiz").tag(true) }
                            .pickerStyle(.segmented).labelsHidden().fixedSize()
                        if asQuiz {
                            QuizView(quiz: RecallQuizBuilder.quiz(for: problem, in: app.curriculum.problems, seed: card.repetitions + card.lapses)) { if $0 { revealed = true } }
                        } else if !revealed {
                            Text("Say the idea and the running time out loud, then check.")
                            Button("Show Answer") { revealed = true }.controlSize(.large).buttonStyle(.borderedProminent).keyboardShortcut(.space, modifiers: [])
                        }
                        if revealed {
                            VStack(alignment: .leading, spacing: 10) {
                                Text(Prose.inline(card.back)).font(.title3)
                                Text(problem.complexity.correct.label).foregroundStyle(.secondary)
                                DisclosureGroup("Optimal solution") { CodeBlock(code: problem.solutions.optimal, copyable: true).padding(.top, 6) }
                            }
                            Text("How well did you remember it?").font(.headline)
                            GradeButtons(card: card) { grade in
                                app.repository.grade(card, grade)
                                done += 1
                                app.refresh()
                            }
                        }
                        Divider()
                        Button("Solve It Again", systemImage: "arrow.counterclockwise") {
                            app.open(problem)
                            app.lesson?.isGuided = false
                            app.lesson?.reset()
                            app.lesson?.stage = .code
                        }
                        .help("Opens the lesson with an empty function. Your accepted solutions stay in History.")
                    }
                    .padding(28).frame(maxWidth: 720, alignment: .leading).frame(maxWidth: .infinity)
                }
                .id("\(card.problemID)-\(card.repetitions)-\(card.lapses)")
                .onChange(of: "\(card.problemID)-\(card.repetitions)-\(card.lapses)", initial: true) { revealed = false }
            } else {
                ContentUnavailableView {
                    Label(done > 0 ? "Done for today" : "Nothing is due", systemImage: "checkmark.circle")
                } description: {
                    Text(app.cards.first.map { "Next review: \($0.due.formatted(date: .abbreviated, time: .omitted))." } ?? "Solve your first problem and it will come back here tomorrow.")
                } actions: { Button("Back to Today") { app.route = .today } }
            }
        }
        .navigationTitle("Review")
    }
}
