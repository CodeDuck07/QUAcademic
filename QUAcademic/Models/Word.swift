import Foundation

struct Word: Codable, Identifiable, Hashable {
    let id: Int
    let english: String
    let partOfSpeech: PartOfSpeech
    let translations: [String]
    let example: String
    let phonetic: String
    let isIT: Bool
    let dayIndex: Int

    var translationDisplay: String {
        translations.joined(separator: ", ")
    }

    enum CodingKeys: String, CodingKey {
        case id, english, partOfSpeech, translations, translation, example, phonetic, isIT, dayIndex
    }

    init(
        id: Int,
        english: String,
        partOfSpeech: PartOfSpeech,
        translations: [String],
        example: String,
        phonetic: String,
        isIT: Bool,
        dayIndex: Int
    ) {
        self.id = id
        self.english = english
        self.partOfSpeech = partOfSpeech
        self.translations = translations
        self.example = example
        self.phonetic = phonetic
        self.isIT = isIT
        self.dayIndex = dayIndex
    }

    init(from decoder: Decoder) throws {
        let container = try decoder.container(keyedBy: CodingKeys.self)
        id = try container.decode(Int.self, forKey: .id)
        english = try container.decode(String.self, forKey: .english)
        partOfSpeech = try container.decode(PartOfSpeech.self, forKey: .partOfSpeech)
        if let list = try container.decodeIfPresent([String].self, forKey: .translations), !list.isEmpty {
            translations = list
        } else if let single = try container.decodeIfPresent(String.self, forKey: .translation) {
            translations = [single]
        } else {
            translations = []
        }
        example = try container.decode(String.self, forKey: .example)
        phonetic = try container.decode(String.self, forKey: .phonetic)
        isIT = try container.decode(Bool.self, forKey: .isIT)
        dayIndex = try container.decode(Int.self, forKey: .dayIndex)
    }

    func encode(to encoder: Encoder) throws {
        var container = encoder.container(keyedBy: CodingKeys.self)
        try container.encode(id, forKey: .id)
        try container.encode(english, forKey: .english)
        try container.encode(partOfSpeech, forKey: .partOfSpeech)
        try container.encode(translations, forKey: .translations)
        try container.encode(example, forKey: .example)
        try container.encode(phonetic, forKey: .phonetic)
        try container.encode(isIT, forKey: .isIT)
        try container.encode(dayIndex, forKey: .dayIndex)
    }
}

enum PartOfSpeech: String, Codable, CaseIterable {
    case noun
    case adjective
    case verb

    var label: String {
        switch self {
        case .noun: return "сущ."
        case .adjective: return "прил."
        case .verb: return "гл."
        }
    }
}
