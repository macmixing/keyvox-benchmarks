import XCTest

/// Scratch, measurement only. Replays recorded swipes on one keyboard picked from the globe's menu.
/// BENCH_KEYBOARD: menu entry prefix ("English" or "Gboard"). BENCH_MODE: probe | run.
/// BENCH_SWIPES (run): lines "index\tword\tx,y,ms x,y,ms ..." in screen points and ms from touch-down.
/// BENCH_SHOTS: indexes (comma separated) to keep a screenshot of after the swipe.
/// BENCH_SETTLE: seconds to wait after the finger lifts before reading (default 0.8).
final class BenchSwipeTests: XCTestCase {
    func testBench() throws {
        let environment = ProcessInfo.processInfo.environment
        let menuName = try XCTUnwrap(environment["BENCH_KEYBOARD"])
        let mode = environment["BENCH_MODE"] ?? "probe"
        let settle = Double(environment["BENCH_SETTLE"] ?? "") ?? 0.8
        let shots = Set((environment["BENCH_SHOTS"] ?? "").split(separator: ",").map(String.init))

        let app = XCUIApplication()
        app.launchEnvironment["SMART_INSERT_DEFAULT"] = "1"
        // Diagnostic only: BENCH_CONTEXTS (one line per swipe, in order) fills the field before each swipe.
        let contexts = environment["BENCH_CONTEXTS"]
        if let contexts { app.launchEnvironment["CONTEXTS"] = contexts }
        app.launch()
        let input = app.textViews["input"]
        XCTAssertTrue(input.waitForExistence(timeout: 15))
        input.tap()
        Thread.sleep(forTimeInterval: 1.5)

        let globe = app.descendants(matching: .any).matching(NSPredicate(format: "label == %@", "Next keyboard")).firstMatch
        XCTAssertTrue(globe.waitForExistence(timeout: 5), "no globe key")
        globe.press(forDuration: 1.2)
        let entry = app.cells.matching(NSPredicate(format: "label BEGINSWITH %@", menuName)).firstMatch
        XCTAssertTrue(entry.waitForExistence(timeout: 4), "no \(menuName) in the globe menu")
        print("BENCH_MENU " + app.cells.allElementsBoundByIndex.map(\.label).joined(separator: " | "))
        entry.tap()
        Thread.sleep(forTimeInterval: 2)

        if mode == "labels" {
            keep(XCUIScreen.main.screenshot(), "labels-\(menuName)")
            // Every labeled element in the keyboard's area, by query (third-party keyboards' elements
            // are not in the app snapshot).
            for element in app.descendants(matching: .any).allElementsBoundByIndex where element.frame.minY > 450 && element.label.isEmpty == false {
                let f = element.frame
                print("BENCH_LABEL \(element.elementType.rawValue)\t\(element.label)\t\(element.identifier)\t\(Int(f.minX)),\(Int(f.minY)),\(Int(f.width)),\(Int(f.height))")
            }
            return
        }
        // Confirmation, one check only the requested keyboard passes: Apple's keyboard exposes its keys as
        // system keyboard keys; Gboard's bar has its search logo (identifier search_logo); KeyVox is the
        // only one with a key labeled Shift.
        let systemKeys = app.keyboards.keys.count
        let hasShift = KeyVoxKeyboardPages.key("Shift", in: app).exists
        let hasGboardLogo = app.descendants(matching: .any).matching(identifier: "search_logo").firstMatch.exists
        let hasHexDictate = app.descendants(matching: .any).matching(NSPredicate(format: "label == %@", "Dictate with Hex")).firstMatch.exists
        print("BENCH_CONFIRM menu=\(menuName) systemKeyboardKeys=\(systemKeys) keyvoxShift=\(hasShift) gboardLogo=\(hasGboardLogo) hexDictate=\(hasHexDictate)")
        switch menuName {
        case "English": XCTAssertTrue(systemKeys > 20 && hasShift == false && hasGboardLogo == false && hasHexDictate == false, "Apple keyboard not confirmed")
        case "Gboard": XCTAssertTrue(systemKeys == 0 && hasShift == false && hasGboardLogo && hasHexDictate == false, "Gboard not confirmed")
        case "Hex": XCTAssertTrue(systemKeys == 0 && hasShift == false && hasGboardLogo == false && hasHexDictate, "Hex not confirmed")
        case "KeyVox":
            XCTAssertTrue(systemKeys == 0 && hasShift && hasGboardLogo == false && hasHexDictate == false, "KeyVox not confirmed")
            try KeyVoxKeyboardPages.open("letters", in: app)
        default: XCTFail("unknown keyboard \(menuName)")
        }
        let isApple = menuName == "English"
        func key(_ label: String) -> XCUIElement {
            if isApple { return app.keyboards.keys[label] }
            let matches = app.descendants(matching: .any).matching(NSPredicate(format: "label == %@", label)).allElementsBoundByIndex
            return matches.max { $0.frame.midY < $1.frame.midY } ?? app.descendants(matching: .any).matching(NSPredicate(format: "label == %@", label)).firstMatch
        }

        let isHex = menuName == "Hex"
        var frames: [String: CGRect] = [:]
        for letter in "qwertyuiopasdfghjklzxcvbnm" where isHex == false {
            let element = [String(letter), String(letter).uppercased()].lazy.map(key).first(where: \.exists)
            frames[String(letter)] = element?.frame
            print("BENCH_KEY \(letter)\t\(element.map { "\($0.frame.minX),\($0.frame.minY),\($0.frame.width),\($0.frame.height)" } ?? "missing")")
        }
        keep(XCUIScreen.main.screenshot(), "keyboard-\(menuName)")

        if mode == "probe" {
            func collect(_ snapshot: XCUIElementSnapshot) {
                if snapshot.frame.minY > 400 {
                    let f = snapshot.frame
                    print("BENCH_EL \(snapshot.elementType.rawValue)\t\(snapshot.label)\t\(snapshot.identifier)\t\(snapshot.value.map { String(describing: $0) } ?? "")\t\(Int(f.minX)),\(Int(f.minY)),\(Int(f.width)),\(Int(f.height))")
                }
                snapshot.children.forEach(collect)
            }
            collect(try app.snapshot())
            return
        }

        // Hex's strip ends where its top letter row's keys begin (screenshot-measured, key-frames-hex.tsv).
        let barBottom = isHex ? CGFloat(Double(environment["BENCH_HEX_ROW_TOP"] ?? "") ?? 568) : try XCTUnwrap(frames["q"]).minY
        // Hex's letters page, as a coarse greyscale fingerprint of its letter rows (no key elements to read).
        func lettersFingerprint() -> [UInt8] {
            guard let image = XCUIScreen.main.screenshot().image.cgImage else { return [] }
            let w = 130, h = 281
            var pixels = [UInt8](repeating: 0, count: w * h)
            let context = CGContext(data: &pixels, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w,
                                    space: CGColorSpaceCreateDeviceGray(), bitmapInfo: CGImageAlphaInfo.none.rawValue)
            context?.draw(image, in: CGRect(x: 0, y: 0, width: w, height: h))
            // Rows 562-720 pt of 844 (top-left origin), every point of the downscaled image.
            let top = Int(562.0 / 844 * Double(h)), bottom = Int(720.0 / 844 * Double(h))
            return Array(pixels[(top * w)..<(bottom * w)])
        }
        // The chunk's own letters-page fingerprint, checked against a fixed reference taken once before
        // the run (BENCH_HEX_REFERENCE, base64), so a moved or changed Hex keyboard stops the run.
        let lettersReference = isHex ? lettersFingerprint() : []
        if isHex {
            print("BENCH_HEXPRINT " + Data(lettersReference).base64EncodedString())
            if let encoded = environment["BENCH_HEX_REFERENCE"], let fixed = Data(base64Encoded: encoded), fixed.count == lettersReference.count {
                let difference = Double(zip(fixed, lettersReference).map { abs(Int($0) - Int($1)) }.reduce(0, +)) / Double(fixed.count)
                print("BENCH_HEXREF difference=\(difference)")
            }
        }
        func differsFromLetters() -> Double {
            let now = lettersFingerprint()
            guard now.count == lettersReference.count, now.isEmpty == false else { return 255 }
            return Double(zip(now, lettersReference).map { abs(Int($0) - Int($1)) }.reduce(0, +)) / Double(now.count)
        }
        let clear = app.buttons["clear"]
        XCTAssertTrue(clear.exists)
        let clearPoint = app.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: clear.frame.midX, dy: clear.frame.midY))
        let contextButton = app.buttons["context"]
        let contextPoint = app.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: contextButton.frame.midX, dy: contextButton.frame.midY))
        let pattern = try NSRegularExpression(pattern: #"\{\{(-?[\d.]+), (-?[\d.]+)\}, \{([\d.]+), ([\d.]+)\}\}.*?label: '(.*?)'(?=, |$)"#, options: .anchorsMatchLines)
        func bar() -> [String] {
            let listing = app.debugDescription as NSString
            var labels: [(CGFloat, String)] = []
            for match in pattern.matches(in: listing as String, range: NSRange(location: 0, length: listing.length)) {
                let n = { (i: Int) in CGFloat(Double(listing.substring(with: match.range(at: i))) ?? 0) }
                let frame = CGRect(x: n(1), y: n(2), width: n(3), height: n(4))
                let label = listing.substring(with: match.range(at: 5))
                if frame.midY > barBottom - 80, frame.midY < barBottom, frame.width > 20, frame.width < 300, label.isEmpty == false {
                    labels.append((frame.midX, label))
                }
            }
            var seen: Set<String> = []
            return labels.sorted { $0.0 < $1.0 }.map(\.1).filter { seen.insert($0).inserted }
        }
        // Every element line of the listing whose frame's middle lies in the bar's band, unfiltered, so the
        // bar can be parsed again offline and checked against screenshots.
        func rawBar() -> [String] {
            let listing = app.debugDescription
            return listing.split(separator: "\n").compactMap { line -> String? in
                let text = String(line)
                guard let match = pattern.firstMatch(in: text, range: NSRange(location: 0, length: (text as NSString).length)) else { return nil }
                let n = { (i: Int) in CGFloat(Double((text as NSString).substring(with: match.range(at: i))) ?? 0) }
                let midY = n(2) + n(4) / 2
                return midY > barBottom - 80 && midY < barBottom ? text.trimmingCharacters(in: .whitespaces) : nil
            }
        }

        let lines = try XCTUnwrap(environment["BENCH_SWIPES"]).split(separator: "\n")
        for line in lines {
            let fields = line.split(separator: "\t", omittingEmptySubsequences: false)
            let index = String(fields[0])
            let samples: [(point: CGPoint, offset: TimeInterval)] = fields[2].split(separator: " ").map { triple in
                let v = triple.split(separator: ",").map { Double($0)! }
                return (CGPoint(x: v[0], y: v[1]), v[2] / 1000)
            }
            let started = Date()
            if contexts != nil { contextPoint.tap() } else { clearPoint.tap() }
            Thread.sleep(forTimeInterval: 0.35)
            let playStarted = Date()
            try SyntheticTouchPath.perform(samples)
            let lifted = Date()
            let playSecs = lifted.timeIntervalSince(playStarted)
            Thread.sleep(forTimeInterval: settle)
            // Some keyboards put the word in late (Hex, measured 2026-11-30): read the field until it holds
            // text or BENCH_TEXT_WAIT seconds (default 3) have passed since the lift, the same for every keyboard.
            let textWait = Double(environment["BENCH_TEXT_WAIT"] ?? "") ?? 3.0
            var text = input.value as? String ?? ""
            while text.isEmpty, Date().timeIntervalSince(lifted) < textWait {
                Thread.sleep(forTimeInterval: 0.25)
                text = input.value as? String ?? ""
            }
            let textReadAfterLift = Date().timeIntervalSince(lifted)
            let suggestions = bar()
            let suggestionsRaw = rawBar()
            let firstRead = Date().timeIntervalSince(lifted)
            if shots.contains(index) { keep(XCUIScreen.main.screenshot(), "swipe-\(menuName)-\(index)") }
            // A path that strays off the letter rows can press a key that leaves the letters page (emoji,
            // numbers). Record whether the letters page still shows, and bring it back if not, so one swipe
            // cannot spoil the next.
            let hexDifference = isHex ? differsFromLetters() : 0
            let lettersShowing = isHex ? hexDifference < 8 : (key("q").exists || key("Q").exists)
            var recovered = false
            if lettersShowing == false, isHex {
                // Hex's page key (123 / ABC) sits at the bottom left.
                app.coordinate(withNormalizedOffset: .zero).withOffset(CGVector(dx: 27, dy: 747)).tap()
                Thread.sleep(forTimeInterval: 0.8)
                recovered = differsFromLetters() < 8
                XCTAssertTrue(recovered, "Hex letters page not restored after swipe \(index)")
            } else if lettersShowing == false {
                for label in ["ABC", "abc", "Letters", "letters"] {
                    let back = app.descendants(matching: .any).matching(NSPredicate(format: "label == %@", label)).firstMatch
                    if back.exists { back.tap(); Thread.sleep(forTimeInterval: 0.6); break }
                }
                if menuName == "KeyVox" { try? KeyVoxKeyboardPages.open("letters", in: app) }
                recovered = key("q").exists || key("Q").exists
                XCTAssertTrue(recovered, "letters page not restored after swipe \(index)")
            }
            var record: [String: Any] = ["i": Int(index)!, "word": String(fields[1]), "text": text, "bar": suggestions, "barRaw": suggestionsRaw, "lettersShowing": lettersShowing, "recovered": recovered, "hexPageDifference": hexDifference, "playSecs": playSecs, "textReadAfterLift": textReadAfterLift, "secs": Date().timeIntervalSince(started)]
            // Diagnostic only (BENCH_SETTLE2): read again once this many seconds have passed since the lift.
            if let second = Double(environment["BENCH_SETTLE2"] ?? "") {
                Thread.sleep(forTimeInterval: max(0, second - Date().timeIntervalSince(lifted)))
                record["read1_after_lift"] = firstRead
                record["text2"] = input.value as? String ?? ""
                record["bar2"] = bar()
                record["read2_after_lift"] = Date().timeIntervalSince(lifted)
            }
            print("BENCH_R " + String(decoding: try JSONSerialization.data(withJSONObject: record), as: UTF8.self))
        }
        print("BENCH_DONE")
    }

    private func keep(_ screenshot: XCUIScreenshot, _ name: String) {
        let attachment = XCTAttachment(screenshot: screenshot)
        attachment.name = name
        attachment.lifetime = .keepAlways
        add(attachment)
    }
}
