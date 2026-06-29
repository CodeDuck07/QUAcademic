import SwiftUI
import UserNotifications

@main
struct QUAcademicApp: App {
    @UIApplicationDelegateAdaptor(AppDelegate.self) private var appDelegate
    @StateObject private var wordRepository = WordRepository()
    @StateObject private var progressStore = ProgressStore()

    var body: some Scene {
        WindowGroup {
            ContentView()
                .environmentObject(wordRepository)
                .environmentObject(progressStore)
        }
    }
}

final class AppDelegate: NSObject, UIApplicationDelegate, UNUserNotificationCenterDelegate {
    func application(
        _ application: UIApplication,
        didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]? = nil
    ) -> Bool {
        UNUserNotificationCenter.current().delegate = self
        NotificationService.registerCategories()
        return true
    }

    func userNotificationCenter(
        _ center: UNUserNotificationCenter,
        willPresent notification: UNNotification
    ) async -> UNNotificationPresentationOptions {
        [.banner, .sound]
    }

    func userNotificationCenter(
        _ center: UNUserNotificationCenter,
        didReceive response: UNNotificationResponse
    ) async {
        switch response.actionIdentifier {
        case NotificationService.snoozeActionId:
            NotificationService.scheduleSnooze()
        case NotificationService.disableActionId:
            NotificationService.cancelAll()
            if let data = UserDefaults.standard.data(forKey: "worddaily.progress"),
               var progress = try? JSONDecoder().decode(UserProgress.self, from: data) {
                progress.notificationsEnabled = false
                if let encoded = try? JSONEncoder().encode(progress) {
                    UserDefaults.standard.set(encoded, forKey: "worddaily.progress")
                }
            }
        default:
            break
        }
    }
}
