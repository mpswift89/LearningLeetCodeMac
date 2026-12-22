import Foundation

public enum ReviewGrade: Int, Codable, CaseIterable, Sendable {
    case again, hard, good, easy
    public var label: String { ["Again", "Hard", "Good", "Easy"][rawValue] }
    /// SM-2 quality, 0–5.
    var quality: Double { [1, 3, 4, 5][rawValue] }
}

public struct ReviewState: Codable, Hashable, Sendable {
    public var ease: Double
    public var intervalDays: Int
    public var repetitions: Int
    public var lapses: Int
    public var due: Date
    public init(ease: Double = 2.5, intervalDays: Int = 0, repetitions: Int = 0, lapses: Int = 0, due: Date) {
        self.ease = ease; self.intervalDays = intervalDays; self.repetitions = repetitions
        self.lapses = lapses; self.due = due
    }
}

/// SM-2: 1 day, 6 days, then the interval times the ease factor.
public struct SpacedRepetitionEngine: Sendable {
    public static let minimumEase = 1.3
    public var calendar: Calendar
    public init(calendar: Calendar = .current) { self.calendar = calendar }

    public func review(_ state: ReviewState, grade: ReviewGrade, now: Date) -> ReviewState {
        var next = state
        let q = grade.quality
        next.ease = max(Self.minimumEase, state.ease + 0.1 - (5 - q) * (0.08 + (5 - q) * 0.02))
        if grade == .again {
            next.repetitions = 0
            next.intervalDays = 0
            next.lapses += 1
            next.due = now                      // stays in today's queue until recalled
            return next
        }
        next.repetitions += 1
        switch next.repetitions {
        case 1: next.intervalDays = 1
        case 2: next.intervalDays = grade == .hard ? 3 : 6
        default:
            let factor = grade == .hard ? 1.2 : next.ease
            next.intervalDays = max(state.intervalDays + 1, Int((Double(state.intervalDays) * factor).rounded()))
        }
        let today = calendar.startOfDay(for: now)
        next.due = calendar.date(byAdding: .day, value: next.intervalDays, to: today) ?? now
        return next
    }

    public func isDue(_ state: ReviewState, now: Date) -> Bool { state.due <= now }
}

public struct PaceStatus: Hashable, Sendable {
    public var scheduledDay: Int        // where the calendar says you are
    public var focusDay: Int            // the lesson to do now
    public var catchUp: [Int]           // unsolved days before scheduledDay
    public var streak: Int
    public var longestStreak: Int
    public var solvedToday: Bool
    public var finished: Bool
}

public struct PaceEngine: Sendable {
    public static let totalDays = 150
    public var calendar: Calendar
    public init(calendar: Calendar = .current) { self.calendar = calendar }

    public func dayKey(_ date: Date) -> String {
        let c = calendar.dateComponents([.year, .month, .day], from: date)
        return String(format: "%04d-%02d-%02d", c.year ?? 0, c.month ?? 0, c.day ?? 0)
    }

    /// Strict mode follows the calendar. Flexible mode simply continues with the first unsolved day.
    public func status(start: Date, now: Date, solvedDays: Set<Int>, activeKeys: Set<String>,
                       restKeys: Set<String>, solvedTodayCount: Int, strict: Bool) -> PaceStatus {
        let first = calendar.startOfDay(for: start), today = calendar.startOfDay(for: now)
        let elapsed = max(0, calendar.dateComponents([.day], from: first, to: today).day ?? 0)
        let startKey = dayKey(first), todayKey = dayKey(today)
        let rests = restKeys.filter { $0 >= startKey && $0 < todayKey }.count
        let scheduled = min(Self.totalDays, max(1, elapsed - rests + 1))
        let unsolved = (1...Self.totalDays).filter { !solvedDays.contains($0) }
        let firstOpen = unsolved.first ?? Self.totalDays
        let focus = strict && !solvedDays.contains(scheduled) ? scheduled : firstOpen
        let streaks = streaks(active: activeKeys, rest: restKeys, today: today)
        return PaceStatus(scheduledDay: scheduled, focusDay: focus,
                          catchUp: unsolved.filter { $0 < scheduled && $0 != focus },
                          streak: streaks.current, longestStreak: streaks.longest,
                          solvedToday: solvedTodayCount > 0, finished: unsolved.isEmpty)
    }

    /// Rest days bridge a streak without adding to it. Today only counts once you have worked.
    func streaks(active: Set<String>, rest: Set<String>, today: Date) -> (current: Int, longest: Int) {
        guard let earliest = active.min(), let begin = date(earliest) else { return (0, 0) }
        var run = 0, longest = 0, day = begin
        let todayKey = dayKey(today)
        while true {
            let key = dayKey(day)
            if active.contains(key) { run += 1; longest = max(longest, run) }
            else if !rest.contains(key) && key != todayKey { run = 0 }
            if key >= todayKey { break }
            guard let next = calendar.date(byAdding: .day, value: 1, to: day) else { break }
            day = next
        }
        return (run, longest)
    }

    private func date(_ key: String) -> Date? {
        let p = key.split(separator: "-").compactMap { Int($0) }
        guard p.count == 3 else { return nil }
        return calendar.date(from: DateComponents(year: p[0], month: p[1], day: p[2]))
    }
}
