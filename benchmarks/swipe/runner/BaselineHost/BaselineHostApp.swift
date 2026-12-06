import SwiftUI

@main
struct BaselineHostApp: App {
    var body: some Scene {
        WindowGroup {
            if ProcessInfo.processInfo.environment["TOUCH_LOG"] == "1" {
                BenchTouchLogView().ignoresSafeArea()
            } else {
                BaselineInputView()
            }
        }
    }
}
