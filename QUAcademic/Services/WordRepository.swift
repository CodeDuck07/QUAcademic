import Foundation

@MainActor
final class WordRepository: ObservableObject {
    @Published private(set) var allWords: [Word] = []
    @Published private(set) var loadError: String?

    init() { load() }

    func load() {
        guard let url = Bundle.main.url(forResource: "words", withExtension: "json") else {
            loadError = "words.json not found"
            return
        }
        do {
            let data = try Data(contentsOf: url)
            allWords = try JSONDecoder().decode([Word].self, from: data)
            loadError = nil
        } catch {
            loadError = error.localizedDescription
        }
    }

    func words(forDay dayIndex: Int) -> [Word] {
        allWords.filter { $0.dayIndex == dayIndex }
    }

    func word(id: Int) -> Word? {
        allWords.first { $0.id == id }
    }

    func learnedWords(beforeDay currentDay: Int) -> [Word] {
        allWords.filter { $0.dayIndex < currentDay }
    }

    func futureWords(afterDay day: Int, excluding ids: Set<Int>, limit: Int) -> [Word] {
        Array(
            allWords
                .filter { $0.dayIndex > day && !ids.contains($0.id) }
                .sorted { ($0.dayIndex, $0.id) < ($1.dayIndex, $1.id) }
                .prefix(limit)
        )
    }
}
