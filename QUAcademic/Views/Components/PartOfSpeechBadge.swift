import SwiftUI

struct PartOfSpeechBadge: View {
    let partOfSpeech: PartOfSpeech

    var body: some View {
        Text(partOfSpeech.label)
            .font(.caption2)
            .foregroundStyle(AppTheme.secondaryText)
            .padding(.horizontal, 6)
            .padding(.vertical, 2)
            .background(Color.white.opacity(0.08))
            .clipShape(Capsule())
    }
}
