import SwiftUI

struct ContentView: View {
    var body: some View {
        TabView {
            TodayView()
                .tabItem { Label("Сегодня", systemImage: "sun.max.fill") }
            DifficultWordsView()
                .tabItem { Label("Сложные", systemImage: "star.fill") }
            ReviewView()
                .tabItem { Label("Повторение", systemImage: "arrow.triangle.2.circlepath") }
            SettingsView()
                .tabItem { Label("Настройки", systemImage: "gearshape.fill") }
        }
        .tint(AppTheme.accent)
        .preferredColorScheme(.dark)
    }
}

#Preview {
    ContentView()
        .environmentObject(WordRepository())
        .environmentObject(ProgressStore())
}
