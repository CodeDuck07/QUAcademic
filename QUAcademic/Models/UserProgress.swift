import Foundation

struct UserProgress: Codable {
    var startDate: Date
    var difficultWordIds: [Int]
    var notificationsEnabled: Bool
    var hiddenWordIds: [Int]
    var bonusWordIds: [Int]
    var consumedFutureWordIds: [Int]
    var bonusForDayIndex: Int

    init(
        startDate: Date,
        difficultWordIds: [Int],
        notificationsEnabled: Bool,
        hiddenWordIds: [Int] = [],
        bonusWordIds: [Int] = [],
        consumedFutureWordIds: [Int] = [],
        bonusForDayIndex: Int = 0
    ) {
        self.startDate = startDate
        self.difficultWordIds = difficultWordIds
        self.notificationsEnabled = notificationsEnabled
        self.hiddenWordIds = hiddenWordIds
        self.bonusWordIds = bonusWordIds
        self.consumedFutureWordIds = consumedFutureWordIds
        self.bonusForDayIndex = bonusForDayIndex
    }

    init(from decoder: Decoder) throws {
        let container = try decoder.container(keyedBy: CodingKeys.self)
        startDate = try container.decode(Date.self, forKey: .startDate)
        difficultWordIds = try container.decode([Int].self, forKey: .difficultWordIds)
        notificationsEnabled = try container.decode(Bool.self, forKey: .notificationsEnabled)
        hiddenWordIds = try container.decodeIfPresent([Int].self, forKey: .hiddenWordIds) ?? []
        bonusWordIds = try container.decodeIfPresent([Int].self, forKey: .bonusWordIds) ?? []
        consumedFutureWordIds = try container.decodeIfPresent([Int].self, forKey: .consumedFutureWordIds) ?? []
        bonusForDayIndex = try container.decodeIfPresent(Int.self, forKey: .bonusForDayIndex) ?? 0
    }

    static let `default` = UserProgress(
        startDate: Calendar.current.startOfDay(for: Date()),
        difficultWordIds: [],
        notificationsEnabled: false,
        hiddenWordIds: [],
        bonusWordIds: [],
        consumedFutureWordIds: [],
        bonusForDayIndex: 0
    )
}

struct ProgressBackup: Codable {
    let version: Int
    let exportedAt: Date
    let progress: UserProgress

    static let currentVersion = 3
}

enum BonusLoadResult {
    case added(Int)
    case dictionaryExhausted
}
