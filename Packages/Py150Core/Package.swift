// swift-tools-version: 5.10
import PackageDescription

let package = Package(
    name: "Py150Core",
    platforms: [.macOS(.v14)],
    products: [.library(name: "Py150Core", targets: ["Py150Core"])],
    targets: [
        .target(name: "Py150Core"),
        .testTarget(name: "Py150CoreTests", dependencies: ["Py150Core"]),
    ]
)
