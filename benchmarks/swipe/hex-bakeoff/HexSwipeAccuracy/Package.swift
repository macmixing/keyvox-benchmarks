// swift-tools-version: 6.0
import Foundation
import PackageDescription

let keyVoxPackage = ProcessInfo.processInfo.environment["KEYVOX_SWIPE_PACKAGE"]
    ?? "../../work/upstream/keyvox/Packages/KeyVoxPredictiveKeyboard"

let package = Package(
    name: "HexSwipeAccuracy",
    platforms: [.macOS("13.3")],
    dependencies: [
        .package(name: "KeyVoxPredictiveKeyboard", path: keyVoxPackage),
    ],
    targets: [
        .executableTarget(
            name: "HexSwipeAccuracy",
            dependencies: [.product(name: "KeyVoxPredictiveKeyboard", package: "KeyVoxPredictiveKeyboard")],
            swiftSettings: [.swiftLanguageMode(.v5)]
        ),
    ]
)
