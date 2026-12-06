// Hex's AutocorrectEngine.englishContractions (AutocorrectEngine.swift), as Hex's keyboard builds it.
extension AutocorrectEngine {
    static let englishContractions: [String] = Set(
        unambiguousFixes.values.filter { $0.contains("'") } + suggestOnlyContractions.values
    ).sorted()
}
