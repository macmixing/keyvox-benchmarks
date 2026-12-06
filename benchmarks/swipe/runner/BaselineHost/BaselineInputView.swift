import SwiftUI

/// One text area and the buttons the benchmark runner taps: Clear empties the field between
/// swipes, and Ctx fills it with the next of CONTEXTS (newline separated) followed by a space,
/// so the context diagnostic can swipe after the words its sentence had before it. Neither
/// button takes focus, so the keyboard stays up.
struct BaselineInputView: View {
    @State private var text = ""
    @State private var contextIndex = 0

    var body: some View {
        VStack(spacing: 12) {
            HStack {
                Button("Clear") { text = "" }
                    .accessibilityIdentifier("clear")
                Button("Ctx") {
                    let contexts = (ProcessInfo.processInfo.environment["CONTEXTS"] ?? "").components(separatedBy: "\n")
                    text = contextIndex < contexts.count ? contexts[contextIndex] + " " : ""
                    contextIndex += 1
                }
                .accessibilityIdentifier("context")
                Spacer()
            }
            TypingTextView(text: $text)
                .frame(maxWidth: .infinity, minHeight: 160)
                .border(Color.secondary)
            Spacer()
        }
        .padding()
    }
}
