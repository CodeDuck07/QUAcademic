import SwiftUI

struct FlipCardView: View {
    let word: Word
    let isDifficult: Bool
    let onToggleDifficult: () -> Void
    let onHide: () -> Void

    @State private var isFlipped = false
    @State private var flipDegrees: Double = 0

    var body: some View {
        VStack(spacing: 12) {
            ZStack {
                cardFace
                    .opacity(isFlipped ? 0 : 1)
                    .rotation3DEffect(.degrees(flipDegrees), axis: (x: 0, y: 1, z: 0))
                cardBack
                    .opacity(isFlipped ? 1 : 0)
                    .rotation3DEffect(.degrees(flipDegrees - 180), axis: (x: 0, y: 1, z: 0))
            }
            .frame(maxWidth: .infinity)
            .frame(minHeight: 160)
            .onTapGesture { flip() }

            HStack(spacing: 14) {
                Button {
                    SpeechService.shared.speak(word.english)
                } label: {
                    Label("Озвучить", systemImage: "speaker.wave.2.fill")
                        .font(.caption)
                }
                .buttonStyle(.borderless)
                .foregroundStyle(AppTheme.accent)

                Button(action: onToggleDifficult) {
                    Label(
                        isDifficult ? "В сложных" : "Сложное",
                        systemImage: isDifficult ? "star.fill" : "star"
                    )
                    .font(.caption)
                }
                .buttonStyle(.borderless)
                .foregroundStyle(isDifficult ? .yellow : AppTheme.secondaryText)

                Button(action: onHide) {
                    Label("Убрать", systemImage: "eye.slash")
                        .font(.caption)
                }
                .buttonStyle(.borderless)
                .foregroundStyle(AppTheme.danger)
            }
        }
        .padding()
        .background(AppTheme.cardBackground)
        .clipShape(RoundedRectangle(cornerRadius: 16))
    }

    private var cardFace: some View {
        VStack(spacing: 8) {
            if word.isIT {
                itBadge
            }
            HStack(spacing: 8) {
                Text(word.english)
                    .font(.system(size: 28, weight: .semibold, design: .rounded))
                    .foregroundStyle(AppTheme.primaryText)
                    .multilineTextAlignment(.center)
                PartOfSpeechBadge(partOfSpeech: word.partOfSpeech)
            }
            Text("Нажмите, чтобы перевернуть")
                .font(.caption)
                .foregroundStyle(AppTheme.secondaryText)
        }
        .padding()
    }

    private var cardBack: some View {
        VStack(alignment: .leading, spacing: 10) {
            if word.isIT { itBadge }
            HStack(spacing: 8) {
                Text(word.english)
                    .font(.headline)
                    .foregroundStyle(AppTheme.primaryText)
                PartOfSpeechBadge(partOfSpeech: word.partOfSpeech)
            }
            Text(word.translationDisplay)
                .font(.title2.weight(.medium))
                .foregroundStyle(AppTheme.primaryText)
            Text(word.phonetic)
                .font(.subheadline)
                .foregroundStyle(AppTheme.accent)
            Text(word.example)
                .font(.body)
                .foregroundStyle(AppTheme.secondaryText)
                .fixedSize(horizontal: false, vertical: true)
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding()
    }

    private var itBadge: some View {
        Text("IT / AI")
            .font(.caption2.weight(.bold))
            .padding(.horizontal, 8)
            .padding(.vertical, 4)
            .background(AppTheme.itBadge.opacity(0.35))
            .foregroundStyle(AppTheme.itBadge)
            .clipShape(Capsule())
    }

    private func flip() {
        withAnimation(.spring(response: 0.45, dampingFraction: 0.75)) {
            flipDegrees += 180
            isFlipped.toggle()
        }
    }
}
