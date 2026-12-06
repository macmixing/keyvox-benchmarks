import XCTest

/// Scratch, measurement only. Plays BENCH_SCRIPT (JSON array of steps) in the app BENCH_APP
/// (bundle id, default Settings) and prints what it sees, for a device whose files stay on it.
/// Steps: tap:<label>, tapbegins:<prefix>, tapcontains:<text>, back, swipeup, swipedown, wait:<s>,
/// elements:<name> (prints every labeled element as BENCH_EL lines), shot:<name> (attachment),
/// toggle:<label>:<0|1> (sets the switch so labeled, printing before and after),
/// cancel-alert:<button> (taps that alert button if an alert shows, printing the alert).
final class BenchSettingsTests: XCTestCase {
    func testPlay() throws {
        let environment = ProcessInfo.processInfo.environment
        let steps = try JSONDecoder().decode([String].self, from: Data(try XCTUnwrap(environment["BENCH_SCRIPT"]).utf8))
        let app = XCUIApplication(bundleIdentifier: environment["BENCH_APP"] ?? "com.apple.Preferences")
        app.terminate()
        app.launch()
        Thread.sleep(forTimeInterval: 2)

        func find(_ predicate: NSPredicate, named name: String) -> XCUIElement {
            let target = app.descendants(matching: .any).matching(predicate).firstMatch
            var swipes = 0
            while (target.exists == false || target.isHittable == false), swipes < 30 {
                if target.waitForExistence(timeout: 1), target.isHittable { break }
                app.swipeUp(velocity: .slow)
                swipes += 1
            }
            XCTAssertTrue(target.exists && target.isHittable, "\(name) not found")
            return target
        }
        func alerts() {
            for alert in app.alerts.allElementsBoundByIndex {
                print("BENCH_ALERT \(alert.label) | " + alert.staticTexts.allElementsBoundByIndex.map(\.label).joined(separator: " | ")
                      + " | buttons: " + alert.buttons.allElementsBoundByIndex.map(\.label).joined(separator: ", "))
            }
        }

        for step in steps {
            print("BENCH_STEP \(step)")
            let parts = step.split(separator: ":", maxSplits: 1).map(String.init)
            let argument = parts.count > 1 ? parts[1] : ""
            switch parts[0] {
            case "tap":
                find(NSPredicate(format: "label == %@", argument), named: argument).tap()
                Thread.sleep(forTimeInterval: 1.2)
            case "tapbegins":
                find(NSPredicate(format: "label BEGINSWITH %@", argument), named: argument).tap()
                Thread.sleep(forTimeInterval: 1.2)
            case "tapcontains":
                find(NSPredicate(format: "label CONTAINS %@", argument), named: argument).tap()
                Thread.sleep(forTimeInterval: 1.2)
            case "swipeleft":
                find(NSPredicate(format: "label == %@", argument), named: argument).swipeLeft()
                Thread.sleep(forTimeInterval: 1)
            case "kvdeleteall":
                // KeyVox's Dictionary list: swipe the top entry left, Delete, confirm "Delete Entry"; repeat
                // until no entry row is left (at most the given count).
                var deleted = 0
                for _ in 0..<(Int(argument) ?? 500) {
                    let rows = app.staticTexts.allElementsBoundByIndex.filter { $0.frame.minY > 160 && $0.frame.minY < 700 && $0.frame.height > 60 }
                    guard let row = rows.min(by: { $0.frame.minY < $1.frame.minY }) else { break }
                    let label = row.label
                    row.swipeLeft()
                    let delete = app.buttons["Delete"]
                    guard delete.waitForExistence(timeout: 3) else { print("BENCH_KVDELETE no delete button for \(label)"); break }
                    delete.tap()
                    let confirm = app.buttons["Delete Entry"]
                    guard confirm.waitForExistence(timeout: 3) else { print("BENCH_KVDELETE no confirm for \(label)"); break }
                    confirm.tap()
                    deleted += 1
                    Thread.sleep(forTimeInterval: 0.8)
                }
                print("BENCH_KVDELETE deleted=\(deleted)")
            case "back":
                app.navigationBars.buttons.element(boundBy: 0).tap()
                Thread.sleep(forTimeInterval: 1.2)
            case "swipeup":
                app.swipeUp(velocity: .slow)
                Thread.sleep(forTimeInterval: 1)
            case "swipedown":
                app.swipeDown(velocity: .slow)
                Thread.sleep(forTimeInterval: 1)
            case "wait":
                Thread.sleep(forTimeInterval: Double(argument) ?? 1)
            case "shot":
                let attachment = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
                attachment.name = argument
                attachment.lifetime = .keepAlways
                add(attachment)
            case "elements":
                func collect(_ snapshot: XCUIElementSnapshot) {
                    if snapshot.label.isEmpty == false || snapshot.elementType == .switch {
                        let frame = snapshot.frame
                        print("BENCH_EL \(argument)\t\(snapshot.elementType.rawValue)\t\(snapshot.label)\t\(snapshot.identifier)\t\(snapshot.value.map { String(describing: $0) } ?? "")\t\(Int(frame.minX)),\(Int(frame.minY)),\(Int(frame.width)),\(Int(frame.height))")
                    }
                    snapshot.children.forEach(collect)
                }
                collect(try app.snapshot())
            case "toggle":
                let fields = argument.split(separator: ":").map(String.init)
                let label = fields.dropLast().joined(separator: ":")
                let wanted = fields.last ?? "0"
                let toggle = app.switches.matching(NSPredicate(format: "label == %@", label)).firstMatch
                var swipes = 0
                while (toggle.exists == false || toggle.isHittable == false), swipes < 30 {
                    if toggle.waitForExistence(timeout: 1), toggle.isHittable { break }
                    app.swipeUp(velocity: .slow)
                    swipes += 1
                }
                XCTAssertTrue(toggle.exists, "no switch \(label)")
                let before = toggle.value as? String ?? "?"
                if before != wanted {
                    toggle.coordinate(withNormalizedOffset: CGVector(dx: 0.9, dy: 0.5)).tap()
                    Thread.sleep(forTimeInterval: 1.2)
                    alerts()
                }
                print("BENCH_TOGGLE \(label)\tbefore=\(before)\tafter=\(toggle.value as? String ?? "?")")
            case "cancel-alert":
                alerts()
                let button = app.alerts.buttons[argument]
                if button.waitForExistence(timeout: 3) { button.tap() }
                Thread.sleep(forTimeInterval: 1)
            default:
                XCTFail("unknown step \(step)")
            }
        }
    }
}
