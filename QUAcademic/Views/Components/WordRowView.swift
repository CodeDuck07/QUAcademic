import SwiftUI

struct WordRowView: View {
    let word: Word
    private let onHide: (() -> Void)?
    private let trailingContent: AnyView?

    @State private var showTranslation = false

    init(word: Word, onHide: (() -> Void)? = nil) {
        self.word = word
        self.onHide = onHide
        self.trailingContent = nil
    }

    init<Content: View>(word: Word, onHide: (() -> Void)? = nil, @ViewBuilder trailing: () -> Content) {
        self.word = word
        self.onHide = onHide
        self.trailingContent = AnyView(trailing())
    }

    var body: some View {
        HStack(alignment: .center, spacing: 12) {
            VStack(alignment: .leading, spacing: 4) {
                HStack(spacing: 8) {
                    Text(word.english)
                        .font(.body.weight(.medium))
                        .foregroundStyle(AppTheme.primaryText)
                    PartOfSpeechBadge(partOfSpeech: word.partOfSpeech)
                    if word.isIT {
                        Text("IT")
                            .font(.caption2.weight(.bold))
                            .foregroundStyle(AppTheme.itBadge)
                    }
                }
                if showTranslation {
                    Text(word.translationDisplay)
                        .font(.subheadline)
                        .foregroundStyle(AppTheme.accent)
                        .transition(.opacity.combined(with: .move(edge: .leading)))
                }
            }
            Spacer()
            HStack(spacing: 8) {
                if let trailingContent { trailingContent }
                if let onHide {
                    Button(action: onHide) {
                        Image(systemName: "eye.slash")
                            .font(.body)
                    }
                    .buttonStyle(.borderless)
                    .foregroundStyle(AppTheme.danger)
                }
            }
        }
        .contentShape(Rectangle())
        .onTapGesture {
            withAnimation(.easeInOut(duration: 0.2)) {
                showTranslation.toggle()
            }
        }
        .padding(.vertical, 10)
        .padding(.horizontal, 16)
    }
}
