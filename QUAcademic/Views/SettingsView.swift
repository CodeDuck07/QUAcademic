import SwiftUI
import UniformTypeIdentifiers

struct SettingsView: View {
    @EnvironmentObject private var progress: ProgressStore

    @State private var showShare = false
    @State private var showImporter = false
    @State private var shareURL: URL?
    @State private var alertMessage: String?
    @State private var showAlert = false

    var body: some View {
        NavigationStack {
            List {
                Section("Уведомления") {
                    Toggle("Ежедневно в 12:00", isOn: notificationsBinding)
                    Text("На уведомлении: «Отложить на 30 минут» и «Отключить напоминания».")
                        .font(.caption)
                        .foregroundStyle(AppTheme.secondaryText)
                }

                Section("Скрытые слова") {
                    LabeledContent("Скрыто слов", value: "\(progress.hiddenCount)")
                    NavigationLink("Показать скрытые") {
                        HiddenWordsView()
                    }
                    Text("Кнопка «Убрать» (иконка глаза) скрывает слово со всех экранов. Вернуть можно здесь.")
                        .font(.caption)
                        .foregroundStyle(AppTheme.secondaryText)
                }

                Section("Резервная копия") {
                    Button("Экспорт прогресса") { exportProgress() }
                    Button("Импорт прогресса") { showImporter = true }
                    Text("Перед переустановкой: сначала экспорт, потом импорт.")
                        .font(.caption)
                        .foregroundStyle(AppTheme.secondaryText)
                }

                Section("О приложении") {
                    LabeledContent("День обучения", value: "\(progress.currentDayIndex)")
                    LabeledContent("Сложных слов", value: "\(progress.progress.difficultWordIds.count)")
                    LabeledContent("Язык слов", value: "American English (en-US)")
                }
            }
            .scrollContentBackground(.hidden)
            .background(AppTheme.background)
            .navigationTitle("Настройки")
            .sheet(isPresented: $showShare, onDismiss: { shareURL = nil }) {
                if let shareURL {
                    ShareSheet(items: [shareURL])
                }
            }
            .fileImporter(
                isPresented: $showImporter,
                allowedContentTypes: [.json],
                allowsMultipleSelection: false
            ) { result in
                importFile(result)
            }
            .alert("QUAcademic", isPresented: $showAlert) {
                Button("OK", role: .cancel) {}
            } message: {
                Text(alertMessage ?? "")
            }
        }
    }

    private var notificationsBinding: Binding<Bool> {
        Binding(
            get: { progress.progress.notificationsEnabled },
            set: { enabled in
                Task {
                    if enabled {
                        let ok = await NotificationService.requestAuthorization()
                        guard ok else {
                            show("Разрешите уведомления в Настройках iPhone.")
                            return
                        }
                        NotificationService.registerCategories()
                        NotificationService.scheduleDaily()
                        progress.setNotificationsEnabled(true)
                    } else {
                        NotificationService.cancelAll()
                        progress.setNotificationsEnabled(false)
                    }
                }
            }
        )
    }

    private func exportProgress() {
        do {
            shareURL = try BackupService.exportURL(from: progress.makeBackup())
            showShare = true
        } catch {
            show("Ошибка экспорта: \(error.localizedDescription)")
        }
    }

    private func importFile(_ result: Result<[URL], Error>) {
        switch result {
        case .failure(let error):
            show("Импорт не удался: \(error.localizedDescription)")
        case .success(let urls):
            guard let url = urls.first else { return }
            guard url.startAccessingSecurityScopedResource() else {
                show("Нет доступа к файлу.")
                return
            }
            defer { url.stopAccessingSecurityScopedResource() }
            do {
                let backup = try BackupService.importBackup(from: url)
                progress.importProgress(backup)
                if backup.progress.notificationsEnabled {
                    NotificationService.registerCategories()
                    NotificationService.scheduleDaily()
                } else {
                    NotificationService.cancelAll()
                }
                show("Прогресс восстановлен.")
            } catch {
                show("Ошибка импорта: \(error.localizedDescription)")
            }
        }
    }

    private func show(_ message: String) {
        alertMessage = message
        showAlert = true
    }
}

struct ShareSheet: UIViewControllerRepresentable {
    let items: [Any]

    func makeUIViewController(context: Context) -> UIActivityViewController {
        UIActivityViewController(activityItems: items, applicationActivities: nil)
    }

    func updateUIViewController(_ uiViewController: UIActivityViewController, context: Context) {}
}
