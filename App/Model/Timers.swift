import AppKit
import Observation
import Py150Core
import UserNotifications

@MainActor @Observable final class PomodoroTimer {
    static let length = 25 * 60
    private(set) var remaining = PomodoroTimer.length
    private(set) var isRunning = false
    private var task: Task<Void, Never>?

    var label: String { String(format: "%d:%02d", remaining / 60, remaining % 60) }

    func toggle(sound: Bool) { isRunning ? pause() : start(sound: sound) }

    private func start(sound: Bool) {
        if remaining == 0 { remaining = Self.length }
        isRunning = true
        let end = Date().addingTimeInterval(TimeInterval(remaining))
        task = Task { [weak self] in
            while !Task.isCancelled {
                try? await Task.sleep(for: .milliseconds(250))
                guard let self, !Task.isCancelled else { return }
                self.remaining = max(0, Int(end.timeIntervalSinceNow.rounded(.up)))
                if self.remaining == 0 {
                    self.isRunning = false
                    if sound { NSSound(named: "Ping")?.play() }
                    NSApp.requestUserAttention(.informationalRequest)
                    return
                }
            }
        }
    }
    func pause() { isRunning = false; task?.cancel() }
    func reset() { pause(); remaining = Self.length }
}

/// One repeating local notification a day.
enum Reminder {
    static let id = "daily-lesson"

    /// Returns false if macOS does not allow notifications for Py150.
    @MainActor @discardableResult static func apply(_ prefs: UserPreferences) async -> Bool {
        let center = UNUserNotificationCenter.current()
        center.removePendingNotificationRequests(withIdentifiers: [id])
        guard prefs.reminderEnabled else { return true }
        guard (try? await center.requestAuthorization(options: [.alert, .sound])) == true else { return false }
        let content = UNMutableNotificationContent()
        content.title = "Today's Python lesson"
        content.body = "One problem a day keeps the streak alive."
        content.sound = .default
        let time = DateComponents(hour: prefs.reminderHour, minute: prefs.reminderMinute)
        let request = UNNotificationRequest(identifier: id, content: content, trigger: UNCalendarNotificationTrigger(dateMatching: time, repeats: true))
        return (try? await center.add(request)) != nil
    }
}
