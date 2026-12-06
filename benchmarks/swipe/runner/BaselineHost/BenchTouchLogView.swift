import SwiftUI
import UIKit

/// Scratch, measurement only. With TOUCH_LOG=1 the host shows this full-screen view instead of the
/// text area and writes every touch it receives, one line per gesture, to Documents/touch-log.jsonl:
/// each delivered touch event (phase, location in screen points, timestamps, radius, force) and every
/// coalesced touch inside it, so a replayed path can be compared with what UIKit delivered.
struct BenchTouchLogView: UIViewRepresentable {
    func makeUIView(context: Context) -> TouchLogUIView { TouchLogUIView() }
    func updateUIView(_ view: TouchLogUIView, context: Context) {}
}

final class TouchLogUIView: UIView {
    private var events: [[String: Any]] = []
    private var gesture = 0
    private let url = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask)[0]
        .appendingPathComponent("touch-log.jsonl")

    override init(frame: CGRect) {
        super.init(frame: frame)
        backgroundColor = .systemBackground
        isMultipleTouchEnabled = false
        accessibilityIdentifier = "touchlog"
        try? FileManager.default.removeItem(at: url)
        FileManager.default.createFile(atPath: url.path, contents: nil)
    }

    required init?(coder: NSCoder) { fatalError() }

    private func record(_ touches: Set<UITouch>, _ event: UIEvent?, phase: String) {
        guard let touch = touches.first else { return }
        let coalesced = (event?.coalescedTouches(for: touch) ?? [touch]).map { c -> [Double] in
            let p = c.location(in: nil)
            return [Double(p.x), Double(p.y), c.timestamp]
        }
        let p = touch.location(in: nil)
        events.append(["phase": phase, "x": Double(p.x), "y": Double(p.y), "t": touch.timestamp,
                       "eventT": event?.timestamp ?? 0, "radius": Double(touch.majorRadius),
                       "force": Double(touch.force), "coalesced": coalesced])
        if phase == "ended" || phase == "cancelled" {
            let line: [String: Any] = ["gesture": gesture, "events": events]
            if let data = try? JSONSerialization.data(withJSONObject: line), let handle = try? FileHandle(forWritingTo: url) {
                handle.seekToEndOfFile()
                handle.write(data + Data("\n".utf8))
                try? handle.close()
            }
            gesture += 1
            events = []
        }
    }

    override func touchesBegan(_ touches: Set<UITouch>, with event: UIEvent?) { record(touches, event, phase: "began") }
    override func touchesMoved(_ touches: Set<UITouch>, with event: UIEvent?) { record(touches, event, phase: "moved") }
    override func touchesEnded(_ touches: Set<UITouch>, with event: UIEvent?) { record(touches, event, phase: "ended") }
    override func touchesCancelled(_ touches: Set<UITouch>, with event: UIEvent?) { record(touches, event, phase: "cancelled") }
}
