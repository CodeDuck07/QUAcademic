import SwiftUI

struct TodayView: View {
    @EnvironmentObject private var words: WordRepository
    @EnvironmentObject private var progress: ProgressStore

    @State private var bonusMessage: String?

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 24) {
                    dayHeader

                    newWordsSection

                    sectionTitle("Ранее изученные")
                    if learnedWords.isEmpty {
                        Text("Пока нет изученных слов — они появятся завтра.")
                            .foregroundStyle(AppTheme.secondaryText)
                            .padding(.horizontal)
                    } else {
                        VStack(spacing: 0) {
                            ForEach(learnedWords) { word in
                                WordRowView(word: word, onHide: { hide(word) })
                                if word.id != learnedWords.last?.id {
                                    Divider().background(Color.white.opacity(0.08))
                                }
                            }
                        }
                        .background(AppTheme.cardBackground)
                        .clipShape(RoundedRectangle(cornerRadius: 12))
                        .padding(.horizontal)
                    }
                }
                .padding(.vertical)
                .animation(.easeOut(duration: 0.25), value: progress.hiddenCount)
                .animation(.easeOut(duration: 0.25), value: todayWords.count)
            }
            .background(AppTheme.background)
            .navigationTitle("Сегодня")
            .navigationBarTitleDisplayMode(.large)
            .onAppear {
                progress.ensureDayRollover()
            }
        }
    }

    private var newWordsSection: some View {
        VStack(alignment: .leading, spacing: 12) {
            sectionTitle("Новые слова сегодня")

            Text("Сегодня: \(todayWords.count) из 30")
                .font(.caption)
                .foregroundStyle(AppTheme.secondaryText)
                .padding(.horizontal)

            if todayWords.count < 10 {
                Text("Осталось мало слов — нажмите «Ещё 30 слов»")
                    .font(.subheadline.weight(.medium))
                    .foregroundStyle(AppTheme.accent)
                    .padding(.horizontal)
            }

            if todayWords.isEmpty {
                Text("Слова для этого дня не найдены.")
                    .foregroundStyle(AppTheme.secondaryText)
                    .padding(.horizontal)
            } else {
                ForEach(todayWords) { word in
                    FlipCardView(
                        word: word,
                        isDifficult: progress.isDifficult(word),
                        onToggleDifficult: { progress.toggleDifficult(word) },
                        onHide: { hide(word) }
                    )
                    .padding(.horizontal)
                    .transition(.opacity.combined(with: .scale(scale: 0.95)))
                }
            }

            Button(action: loadBonusWords) {
                Label("Ещё 30 слов", systemImage: "plus.circle")
                    .frame(maxWidth: .infinity)
                    .padding(.vertical, 12)
                    .background(AppTheme.cardBackground)
                    .foregroundStyle(AppTheme.accent)
                    .clipShape(RoundedRectangle(cornerRadius: 12))
            }
            .padding(.horizontal)

            if let bonusMessage {
                Text(bonusMessage)
                    .font(.caption)
                    .foregroundStyle(AppTheme.secondaryText)
                    .padding(.horizontal)
            }
        }
    }

    private var dayHeader: some View {
        VStack(alignment: .leading, spacing: 4) {
            Text("День \(progress.currentDayIndex)")
                .font(.headline)
                .foregroundStyle(AppTheme.accent)
            Text(formattedDate)
                .font(.subheadline)
                .foregroundStyle(AppTheme.secondaryText)
        }
        .padding(.horizontal)
    }

    private var todayWords: [Word] {
        progress.todayNewWords(from: words)
    }

    private var learnedWords: [Word] {
        progress.excludingHidden(words.learnedWords(beforeDay: progress.currentDayIndex))
    }

    private var formattedDate: String {
        Date().formatted(date: .complete, time: .omitted)
    }

    private func sectionTitle(_ text: String) -> some View {
        Text(text)
            .font(.title3.weight(.semibold))
            .foregroundStyle(AppTheme.primaryText)
            .padding(.horizontal)
    }

    private func hide(_ word: Word) {
        withAnimation(.easeOut(duration: 0.25)) {
            progress.hideWord(word)
        }
    }

    private func loadBonusWords() {
        switch progress.addBonusWords(from: words) {
        case .added(let count):
            bonusMessage = "Добавлено слов: \(count)"
        case .dictionaryExhausted:
            bonusMessage = "Слова закончились"
        }
    }
}
