import CoreGraphics
import Foundation
import KeyVoxPredictiveKeyboard

// Hex's SwipeDecoder (anomalyco/hex, MIT) scored exactly as KeyVoxTypingHarness swipe-accuracy
// scores KeyVox: same swipes (FutoSwipes.swift is the harness's own file), same layout file,
// same target form (SwipeLetterForm with the language's swipe letters), same distinct-form
// ranking, top-1/3/10 over every swipe in the file.
//
// Hex is set up as its keyboard sets it up (SwipeTyping.syncWords / finish): default
// Parameters, the language's never-suggest words with swearing off, English contractions as
// extra words, the word before, and its rare-name cost outside English.

enum HarnessError: Error { case unreadableCorpus(String) }

var arguments = Array(CommandLine.arguments.dropFirst())
func value(_ flag: String) -> String? {
    guard let i = arguments.firstIndex(of: flag), i + 1 < arguments.count else { return nil }
    return arguments[i + 1]
}
let required = ["--swipes", "--layout", "--model", "--never-suggest"]
if arguments.contains("--help") || arguments.contains("-h") || required.contains(where: { value($0) == nil }) {
    print("usage: HexSwipeAccuracy --swipes PATH --layout PATH --model PATH --never-suggest PATH [--per-swipe PATH] [--language ID] [--letter-layout ID] [--limit COUNT] [--no-context]")
    exit(arguments.contains("--help") || arguments.contains("-h") ? 0 : 2)
}

let swipesPath = value("--swipes")!
let layoutPath = value("--layout")!
let modelPath = value("--model")!
let neverSuggestPath = value("--never-suggest")!
let languageIdentifier = value("--language") ?? "en"
let letterLayout = value("--letter-layout")
let usesContext = !arguments.contains("--no-context")
let limit = value("--limit").flatMap(Int.init)

let futo = try FutoSwipes(path: swipesPath, layoutPath: layoutPath, limit: limit)
let language = try TypingLanguage.bundled(identifier: languageIdentifier, letterLayout: letterLayout)
let formLetters = try SwipeModelSettings.bundled(for: language).formLetters

guard let model = TypingDecoderModel(url: URL(fileURLWithPath: modelPath)) else { fatalError("model") }
var decoder = SwipeDecoder(model: model)
let offensive = OffensiveWords(tsv: try String(contentsOfFile: neverSuggestPath, encoding: .utf8), language: model.language)
decoder.neverSuggest = TypingDecoder.NeverSuggest(offensive.blocked(allowSwearing: false), model: model)
var extra = SwipeDecoder.ExtraWords()
if model.language == "en" {
    extra.add(AutocorrectEngine.englishContractions, cost: { SwipeDecoder.costOfContraction($0) }, model: model, contractions: true)
}
decoder.extraWords = extra

/// Hex's decoder keys for the layout on a canvas: letter centres, and the pitch as the distance
/// between neighbouring keys' centres across a row and between rows.
func hexKeys(_ geometry: [PredictionKeyGeometry]) -> TypingDecoder.Keys {
    var centres: [Character: CGPoint] = [:]
    for key in geometry { centres[Character(key.character.lowercased())] = CGPoint(x: key.frame.midX, y: key.frame.midY) }
    let points = Array(centres.values)
    let rowTolerance = (geometry.map(\.frame.height).min() ?? 1) / 2
    var across: [CGFloat] = []
    for p in points {
        let sameRow = points.filter { $0 != p && abs($0.y - p.y) < rowTolerance }.map { abs($0.x - p.x) }
        if let nearest = sameRow.min() { across.append(nearest) }
    }
    across.sort()
    var rows: [CGFloat] = []
    for y in points.map(\.y).sorted() where rows.last.map({ y - $0 >= rowTolerance }) ?? true { rows.append(y) }
    let down = zip(rows.dropFirst(), rows).map { $0 - $1 }.sorted()
    return TypingDecoder.Keys(
        centres: centres,
        pitch: CGSize(width: across[across.count / 2], height: down[down.count / 2]),
        bottomRowY: rows.last ?? 0
    )
}

let commonNameCost = 10.0, nameCost = 4.0
/// SwipeTyping.ranked: outside English, a rare word the model capitalises costs `nameCost` more.
/// Hex asks its engine whether a reading is a name; here a model word whose capitals form differs
/// is not available, so this is left as Hex's English path for every language (no name cost).
func ranked(_ candidates: [SwipeDecoder.Candidate]) -> [String] { candidates.map(\.text) }

let workers = max(1, ProcessInfo.processInfo.activeProcessorCount - 4)
let ranks = UnsafeMutableBufferPointer<Int>.allocate(capacity: futo.swipes.count)
let seconds = UnsafeMutableBufferPointer<Double>.allocate(capacity: futo.swipes.count)
ranks.initialize(repeating: Int.max)
let empties = UnsafeMutableBufferPointer<Bool>.allocate(capacity: futo.swipes.count)
empties.initialize(repeating: false)
let unknown = UnsafeMutableBufferPointer<Bool>.allocate(capacity: futo.swipes.count)
unknown.initialize(repeating: false)
seconds.initialize(repeating: 0)
let started = ContinuousClock.now
nonisolated(unsafe) let sharedDecoder = decoder
DispatchQueue.concurrentPerform(iterations: workers) { worker in
    var canvas = CGSize.zero
    var keys: TypingDecoder.Keys?
    for index in stride(from: worker, to: futo.swipes.count, by: workers) {
        let swipe = futo.swipes[index]
        if swipe.canvas != canvas {
            canvas = swipe.canvas
            keys = hexKeys(futo.keyGeometry(for: canvas))
        }
        let target = SwipeLetterForm.form(of: swipe.word, letters: formLetters)
        let previous = usesContext ? swipe.previousWords.first?.lowercased() : nil
        let decodeStart = ContinuousClock.now
        let candidates = sharedDecoder.decode(
            swipe.samples.map(\.location), times: swipe.samples.map(\.timestamp),
            keys: keys!, previous: previous, limit: 10
        )
        let elapsed = ContinuousClock.now - decodeStart
        empties[index] = candidates.isEmpty
        let lower = target.lowercased()
        unknown[index] = model.index(of: lower) == nil && !extra.texts.contains(where: { $0.lowercased() == lower })
        if unknown[index], index < 400, ProcessInfo.processInfo.environment["SHOW_UNKNOWN"] != nil { print("unknown:", swipe.word, "encodes:", model.encode(lower) != nil) }
        seconds[index] = Double(elapsed.components.seconds) + Double(elapsed.components.attoseconds) / 1e18
        var forms: [String] = []
        for text in ranked(candidates) {
            let form = SwipeLetterForm.form(of: text, letters: formLetters)
            if forms.contains(form) == false { forms.append(form) }
            if form == target { ranks[index] = forms.count - 1; break }
        }
    }
}
if let perSwipe = value("--per-swipe") {
    var out = ""
    for i in 0..<futo.swipes.count {
        out += "\(i)\t\(futo.swipes[i].word)\t\(ranks[i] == Int.max ? -1 : ranks[i])\t\(unknown[i] ? 1 : 0)\t\(empties[i] ? 1 : 0)\n"
    }
    try out.write(toFile: perSwipe, atomically: true, encoding: .utf8)
}
let count = Double(futo.swipes.count)
let wall = ContinuousClock.now - started
print("Hex SwipeDecoder  swipes: \(futo.swipes.count)  context: \(usesContext ? "on" : "off")  wall: \(wall.components.seconds) s")
let top = { (k: Int) in Double(ranks.filter { $0 < k }.count) / count * 100 }
print(String(format: "  top1 %.2f%%  top3 %.2f%%  top10 %.2f%%", top(1), top(3), top(10)))
let single = (0..<futo.swipes.count).filter { SwipeLetterForm.form(of: futo.swipes[$0].word, letters: formLetters).count == 1 }
let singleSet = Set(single)
let multi = (0..<futo.swipes.count).filter { !singleSet.contains($0) }
print("  one-letter words: \(single.count), of them no reading: \(single.filter { empties[$0] }.count)")
print(String(format: "  without one-letter words (%d swipes): top1 %.2f%%  top3 %.2f%%  top10 %.2f%%", multi.count,
    Double(multi.filter { ranks[$0] < 1 }.count) / Double(multi.count) * 100,
    Double(multi.filter { ranks[$0] < 3 }.count) / Double(multi.count) * 100,
    Double(multi.filter { ranks[$0] < 10 }.count) / Double(multi.count) * 100))
print("  no reading: \(empties.filter { $0 }.count)  word not in Hex's model: \(unknown.filter { $0 }.count)")
if let k = Optional(hexKeys(futo.keyGeometry(for: futo.swipes[0].canvas))) { print("  first canvas \(futo.swipes[0].canvas) pitch \(k.pitch) q \(k.centres["q"]!) w \(k.centres["w"]!) a \(k.centres["a"]!)") }
let sorted = seconds.sorted()
print(String(format: "  decode ms p50 %.2f  p95 %.2f  max %.2f",
             sorted[sorted.count / 2] * 1_000, sorted[sorted.count * 95 / 100] * 1_000, sorted[sorted.count - 1] * 1_000))
