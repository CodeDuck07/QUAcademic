import Foundation

enum BackupService {
    static func exportURL(from backup: ProgressBackup) throws -> URL {
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.prettyPrinted, .sortedKeys]
        encoder.dateEncodingStrategy = .iso8601
        let data = try encoder.encode(backup)
        let url = FileManager.default.temporaryDirectory
            .appendingPathComponent("QUAcademic-backup-\(Int(Date().timeIntervalSince1970)).json")
        try data.write(to: url)
        return url
    }

    static func importBackup(from url: URL) throws -> ProgressBackup {
        let data = try Data(contentsOf: url)
        let decoder = JSONDecoder()
        decoder.dateDecodingStrategy = .iso8601
        return try decoder.decode(ProgressBackup.self, from: data)
    }
}
