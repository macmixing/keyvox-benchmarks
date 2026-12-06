import SwiftUI
import UIKit

/// A plain UITextView with system autocorrection and spell checking on and every other text
/// helper that could rewrite input off: no auto-capitalization, smart quotes or dashes, or inline
/// predictions, so the recorded text is what the keyboard typed. `SMART_INSERT_DEFAULT=1`, which
/// the benchmark sets, restores the system's default smart insert and delete.
struct TypingTextView: UIViewRepresentable {
    @Binding var text: String

    func makeUIView(context: Context) -> UITextView {
        let view = UITextView()
        view.font = .preferredFont(forTextStyle: .body)
        view.autocorrectionType = .yes
        view.spellCheckingType = .yes
        view.autocapitalizationType = .none
        view.smartQuotesType = .no
        view.smartDashesType = .no
        view.smartInsertDeleteType = ProcessInfo.processInfo.environment["SMART_INSERT_DEFAULT"] == "1" ? .default : .no
        view.inlinePredictionType = .no
        view.accessibilityIdentifier = "input"
        view.delegate = context.coordinator
        return view
    }

    func updateUIView(_ view: UITextView, context: Context) {
        if view.text != text {
            view.text = text
            view.selectedRange = NSRange(location: (text as NSString).length, length: 0)
        }
    }

    func makeCoordinator() -> Coordinator {
        Coordinator(text: $text)
    }

    final class Coordinator: NSObject, UITextViewDelegate {
        private let text: Binding<String>

        init(text: Binding<String>) {
            self.text = text
        }

        func textViewDidChange(_ textView: UITextView) {
            text.wrappedValue = textView.text
        }
    }
}
