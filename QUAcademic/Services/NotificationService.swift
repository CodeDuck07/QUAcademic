import Foundation
import UserNotifications

enum NotificationService {
    static let categoryId = "WORDDAILY_REMINDER"
    static let snoozeActionId = "SNOOZE_30"
    static let disableActionId = "DISABLE"

    static func requestAuthorization() async -> Bool {
        let center = UNUserNotificationCenter.current()
        return (try? await center.requestAuthorization(options: [.alert, .sound, .badge])) ?? false
    }

    static func registerCategories() {
        let snooze = UNNotificationAction(
            identifier: snoozeActionId,
            title: "Отложить на 30 минут",
            options: []
        )
        let disable = UNNotificationAction(
            identifier: disableActionId,
            title: "Отключить напоминания",
            options: [.destructive]
        )
        let category = UNNotificationCategory(
            identifier: categoryId,
            actions: [snooze, disable],
            intentIdentifiers: [],
            options: []
        )
        UNUserNotificationCenter.current().setNotificationCategories([category])
    }

    static func scheduleDaily(at hour: Int = 12, minute: Int = 0) {
        let center = UNUserNotificationCenter.current()
        center.removePendingNotificationRequests(withIdentifiers: ["worddaily.daily"])

        var date = DateComponents()
        date.hour = hour
        date.minute = minute

        let content = UNMutableNotificationContent()
        content.title = "QUAcademic"
        content.body = "Time to learn today's 30 new words!"
        content.sound = .default
        content.categoryIdentifier = categoryId

        let trigger = UNCalendarNotificationTrigger(dateMatching: date, repeats: true)
        let request = UNNotificationRequest(identifier: "worddaily.daily", content: content, trigger: trigger)
        center.add(request)
    }

    static func scheduleSnooze() {
        let content = UNMutableNotificationContent()
        content.title = "QUAcademic"
        content.body = "Your 30 words are waiting."
        content.sound = .default
        content.categoryIdentifier = categoryId

        let trigger = UNTimeIntervalNotificationTrigger(timeInterval: 30 * 60, repeats: false)
        let request = UNNotificationRequest(identifier: "worddaily.snooze", content: content, trigger: trigger)
        UNUserNotificationCenter.current().add(request)
    }

    static func cancelAll() {
        UNUserNotificationCenter.current().removeAllPendingNotificationRequests()
    }
}
