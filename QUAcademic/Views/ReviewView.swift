import SwiftUI

struct ReviewView: View {
    @EnvironmentObject private var words: WordRepository
    @EnvironmentObject private var progress: ProgressStore

    @State private var shuffled: [Word] = []
    @State private var index = 0

    var body: some View {
        NavigationStack {
            Group {
                if reviewPool.isEmpty {
                    emptyState
                } else if let word = currentWord {
                    VStack(spacing: 20) {
                        FlipCardView(
                            word: word,
                            isDifficult: progress.isDifficult(word),
                            onToggleDifficult: { progress.toggleDifficult(word) },
                            onHide: { hide(word) }
                        )
                        .padding(.horizontal)
                        .transition(.opacity)

                        Button(action: nextWord) {
                            Label("Следующее", systemImage: "shuffle")
                                .frame(maxWidth: .infinity)
                                .padding()
                                .background(AppTheme.accent)
                                .foregroundStyle(.white)
                                .clipShape(RoundedRectangle(cornerRadius: 12))
                        }
                        .padding(.horizontal)
                    }
                    .gesture(
                        DragGesture(minimumDistance: 40, coordinateSpace: .local)
                            .onEnded { value in
                                if abs(value.translation.width) > 60 {
                                    nextWord()
                                }
                            }
                    )
                } else {
                    emptyState
                        .onAppear { rebuildDeck() }
                }
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity)
            .background(AppTheme.background)
            .navigationTitle("Повторение")
            .onAppear { rebuildDeck() }
            .task(id: reviewPoolKey) { rebuildDeck() }
        }
    }

    private var reviewPool: [Word] {
        progress.reviewWords(from: words)
    }

    private var reviewPoolKey: String {
        reviewPool.map(\.id).map(String.init).joined(separator: ",")
    }

    private var currentWord: Word? {
        guard !shuffled.isEmpty, index < shuffled.count else { return nil }
        return shuffled[index]
    }

    private var emptyState: some View {
        VStack(spacing: 12) {
            Image(systemName: "arrow.triangle.2.circlepath")
                .font(.system(size: 48))
                .foregroundStyle(AppTheme.secondaryText)
            Text("Нечего повторять")
                .font(.title3.weight(.semibold))
                .foregroundStyle(AppTheme.primaryText)
            Text("Скройте меньше слов или дождитесь новых.")
                .font(.subheadline)
                .foregroundStyle(AppTheme.secondaryText)
                .multilineTextAlignment(.center)
                .padding(.horizontal, 32)
        }
    }

    private func rebuildDeck() {
        let pool = reviewPool
        guard !pool.isEmpty else {
            shuffled = []
            index = 0
            return
        }
        shuffled = pool.shuffled()
        if index >= shuffled.count {
            index = 0
        }
    }

    private func nextWord() {
        guard !shuffled.isEmpty else {
            rebuildDeck()
            return
        }
        if index >= shuffled.count - 1 {
            shuffled = reviewPool.shuffled()
            index = 0
        } else {
            index += 1
        }
    }

    private func hide(_ word: Word) {
        withAnimation(.easeOut(duration: 0.25)) {
            progress.hideWord(word)
            shuffled.removeAll { $0.id == word.id }
            if shuffled.isEmpty {
                index = 0
            } else if index >= shuffled.count {
                index = 0
            }
        }
    }
}
