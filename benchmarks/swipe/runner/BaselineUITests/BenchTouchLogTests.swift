import XCTest

/// Scratch, measurement only. Plays BENCH_SWIPES (same lines as BenchSwipeTests) onto the host's
/// touch logger (TOUCH_LOG=1), so what UIKit delivers can be compared with what was sent.
/// BENCH_GAP: seconds between paths (default 0.4).
final class BenchTouchLogTests: XCTestCase {
    func testPlayOntoLogger() throws {
        let environment = ProcessInfo.processInfo.environment
        let app = XCUIApplication()
        app.launchEnvironment["TOUCH_LOG"] = "1"
        app.launch()
        XCTAssertTrue(app.otherElements["touchlog"].waitForExistence(timeout: 15))
        Thread.sleep(forTimeInterval: 1)
        let gap = Double(environment["BENCH_GAP"] ?? "") ?? 0.4
        for line in try XCTUnwrap(environment["BENCH_SWIPES"]).split(separator: "\n") {
            let fields = line.split(separator: "\t", omittingEmptySubsequences: false)
            let samples: [(point: CGPoint, offset: TimeInterval)] = fields[2].split(separator: " ").map { triple in
                let v = triple.split(separator: ",").map { Double($0)! }
                return (CGPoint(x: v[0], y: v[1]), v[2] / 1000)
            }
            let started = Date()
            try SyntheticTouchPath.perform(samples)
            print("BENCH_PLAYED \(fields[0])\t\(Date().timeIntervalSince(started))")
            Thread.sleep(forTimeInterval: gap)
        }
        print("BENCH_DONE")
    }
}
