import SwiftUI

struct HiddenWordsView: View {
    @EnvironmentObject private var words: WordRepository
    @EnvironmentObject private var progress: ProgressStore

    var body: some View {
        Group {
            if hiddenWords.isEmpty {
                emptyState
            } else {
                List {
                    ForEach(hiddenWords) { word in
                        WordRowView(word: word) {
                            Button("Вернуть") {
                                withAnimation {
                                    progress.unhideWord(word)
                                }
                            }
                            .font(.caption)
                            .foregroundStyle(AppTheme.accent)
                        }
                        .listRowBackground(AppTheme.cardBackground)
                        .listRowSeparatorTint(Color.white.opacity(0.08))
                    }
                }
                .listStyle(.plain)
                .scrollContentBackground(.hidden)
            }
        }
        .background(AppTheme.background)
        .navigationTitle("Скрытые слова")
        .navigationBarTitleDisplayMode(.inline)
    }

    private var hiddenWords: [Word] {
        progress.progress.hiddenWordIds.compactMap { words.word(id: $0) }
    }

    private var emptyState: some View {
        VStack(spacing: 12) {
            Image(systemName: "eye.slash")
                .font(.system(size: 48))
                .foregroundStyle(AppTheme.secondaryText)
            Text("Нет скрытых слов")
                .font(.title3.weight(.semibold))
                .foregroundStyle(AppTheme.primaryText)
            Text("Скрытые слова можно вернуть здесь в любой момент.")
                .font(.subheadline)
                .foregroundStyle(AppTheme.secondaryText)
                .multilineTextAlignment(.center)
                .padding(.horizontal, 32)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
    }
}
