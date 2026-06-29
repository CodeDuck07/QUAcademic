import SwiftUI

struct DifficultWordsView: View {
    @EnvironmentObject private var words: WordRepository
    @EnvironmentObject private var progress: ProgressStore

    var body: some View {
        NavigationStack {
            Group {
                if difficultWords.isEmpty {
                    emptyState
                } else {
                    wordsList
                }
            }
            .background(AppTheme.background)
            .navigationTitle("Сложные")
            .animation(.easeOut(duration: 0.25), value: progress.hiddenCount)
        }
    }

    private var difficultWords: [Word] {
        progress.progress.difficultWordIds
            .compactMap { words.word(id: $0) }
            .filter { !progress.isHidden($0) }
    }

    private var emptyState: some View {
        VStack(spacing: 12) {
            Image(systemName: "star")
                .font(.system(size: 48))
                .foregroundStyle(AppTheme.secondaryText)
            Text("Нет сложных слов")
                .font(.title3.weight(.semibold))
                .foregroundStyle(AppTheme.primaryText)
            Text("Отмечайте слова кнопкой «Сложное слово» на экране «Сегодня» или «Повторение».")
                .font(.subheadline)
                .foregroundStyle(AppTheme.secondaryText)
                .multilineTextAlignment(.center)
                .padding(.horizontal, 32)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
    }

    private var wordsList: some View {
        List {
            ForEach(difficultWords) { word in
                WordRowView(word: word, onHide: { hide(word) }) {
                    Button("Убрать из сложных") {
                        progress.removeDifficult(word)
                    }
                    .font(.caption)
                    .foregroundStyle(AppTheme.danger)
                }
                .listRowBackground(AppTheme.cardBackground)
                .listRowSeparatorTint(Color.white.opacity(0.08))
            }
        }
        .listStyle(.plain)
        .scrollContentBackground(.hidden)
    }

    private func hide(_ word: Word) {
        withAnimation(.easeOut(duration: 0.25)) {
            progress.hideWord(word)
        }
    }
}
