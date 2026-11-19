// swift-tools-version:5.9
import PackageDescription

let package = Package(
    name: "OpalIcons",
    platforms: [.iOS(.v15), .macOS(.v12), .tvOS(.v15), .watchOS(.v8), .visionOS(.v1)],
    products: [.library(name: "OpalIcons", targets: ["OpalIcons"])],
    targets: [
        .target(name: "OpalIcons", path: "Sources/OpalIcons", exclude: ["Resources/symbols-manifest.json"], resources: [.process("Resources/OpalIcons.xcassets")]),
        .testTarget(name: "OpalIconsTests", dependencies: ["OpalIcons"], path: "Tests/OpalIconsTests"),
    ]
)
