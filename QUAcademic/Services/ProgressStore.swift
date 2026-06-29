import Foundation

@MainActor
final class ProgressStore: ObservableObject {
    @Published private(set) var progress: UserProgress

    private let key = "worddaily.progress"

    init() {
        if let data = UserDefaults.standard.data(forKey: key),
           let saved = try? JSONDecoder().decode(UserProgress.self, from: data) {
            progress = saved
        } else {
            progress = .default
            save()
        }
        ensureDayRollover()
    }

    var currentDayIndex: Int {
        let cal = Calendar.current
        let start = cal.startOfDay(for: progress.startDate)
        let today = cal.startOfDay(for: Date())
        let days = cal.dateComponents([.day], from: start, to: today).day ?? 0
        return max(1, days + 1)
    }

    var hiddenCount: Int {
        progress.hiddenWordIds.count
    }

    func ensureDayRollover() {
        let day = currentDayIndex
        if progress.bonusForDayIndex != day {
            progress.bonusWordIds = []
            progress.bonusForDayIndex = day
            save()
        }
    }

    func todayNewWords(from repository: WordRepository) -> [Word] {
        ensureDayRollover()
        let day = currentDayIndex
        let hidden = Set(progress.hiddenWordIds)
        let consumed = Set(progress.consumedFutureWordIds)

        let dayWords = repository.words(forDay: day)
            .filter { !hidden.contains($0.id) && !consumed.contains($0.id) }
            .sorted { $0.id < $1.id }

        let bonus = progress.bonusWordIds
            .compactMap { repository.word(id: $0) }
            .filter { !hidden.contains($0.id) }

        return dayWords + bonus
    }

    func reviewWords(from repository: WordRepository) -> [Word] {
        let today = todayNewWords(from: repository)
        let learned = excludingHidden(repository.learnedWords(beforeDay: currentDayIndex))
        let difficult = progress.difficultWordIds
            .compactMap { repository.word(id: $0) }
            .filter { !isHidden($0) }

        var seen = Set<Int>()
        var result: [Word] = []
        for word in today + learned + difficult {
            if seen.insert(word.id).inserted {
                result.append(word)
            }
        }
        return result
    }

    @discardableResult
    func addBonusWords(from repository: WordRepository, count: Int = 30) -> BonusLoadResult {
        ensureDayRollover()
        let exclude = Set(
            progress.hiddenWordIds
            + progress.consumedFutureWordIds
            + progress.bonusWordIds
        )
        let candidates = repository.futureWords(
            afterDay: currentDayIndex,
            excluding: exclude,
            limit: count
        )
        guard !candidates.isEmpty else { return .dictionaryExhausted }

        let ids = candidates.map(\.id)
        progress.bonusWordIds.append(contentsOf: ids)
        let consumedSet = Set(progress.consumedFutureWordIds)
        progress.consumedFutureWordIds.append(contentsOf: ids.filter { !consumedSet.contains($0) })
        save()
        return .added(ids.count)
    }

    func isDifficult(_ word: Word) -> Bool {
        progress.difficultWordIds.contains(word.id)
    }

    func isHidden(_ word: Word) -> Bool {
        progress.hiddenWordIds.contains(word.id)
    }

    func excludingHidden(_ words: [Word]) -> [Word] {
        words.filter { !isHidden($0) }
    }

    func toggleDifficult(_ word: Word) {
        if let i = progress.difficultWordIds.firstIndex(of: word.id) {
            progress.difficultWordIds.remove(at: i)
        } else {
            progress.difficultWordIds.append(word.id)
        }
        save()
    }

    func removeDifficult(_ word: Word) {
        progress.difficultWordIds.removeAll { $0 == word.id }
        save()
    }

    func hideWord(_ word: Word) {
        if !progress.hiddenWordIds.contains(word.id) {
            progress.hiddenWordIds.append(word.id)
        }
        progress.difficultWordIds.removeAll { $0 == word.id }
        progress.bonusWordIds.removeAll { $0 == word.id }
        save()
    }

    func unhideWord(_ word: Word) {
        progress.hiddenWordIds.removeAll { $0 == word.id }
        save()
    }

    func setNotificationsEnabled(_ enabled: Bool) {
        progress.notificationsEnabled = enabled
        save()
    }

    func importProgress(_ backup: ProgressBackup) {
        progress = backup.progress
        ensureDayRollover()
        save()
    }

    func makeBackup() -> ProgressBackup {
        ProgressBackup(version: ProgressBackup.currentVersion, exportedAt: Date(), progress: progress)
    }

    private func save() {
        if let data = try? JSONEncoder().encode(progress) {
            UserDefaults.standard.set(data, forKey: key)
        }
    }
}
