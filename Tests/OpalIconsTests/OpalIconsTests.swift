import Foundation
import XCTest
@testable import OpalIcons

final class OpalIconsTests: XCTestCase {
    private var catalog: URL {
        URL(fileURLWithPath: #filePath).deletingLastPathComponent().deletingLastPathComponent().deletingLastPathComponent()
            .appendingPathComponent("Sources/OpalIcons/Resources/OpalIcons.xcassets")
    }

    func testEveryIconHasASymbolTemplate() throws {
        XCTAssertGreaterThan(OpalIcon.all.count, 800)
        XCTAssertEqual(Set(OpalIcon.all.map(\.name)).count, OpalIcon.all.count)
        for icon in OpalIcon.all {
            let svg = catalog.appendingPathComponent("\(icon.name).symbolset/\(icon.name).svg")
            let text = try String(contentsOf: svg, encoding: .utf8)
            for id in ["Ultralight-S", "Regular-S", "Black-S", "left-margin-Regular-S", "right-margin-Regular-S", "Baseline-S", "Capline-S"] {
                XCTAssertTrue(text.contains("id=\"\(id)\""), "\(icon.name) is missing \(id)")
            }
        }
    }

    func testLookupByName() {
        XCTAssertEqual(OpalIcon.named("new-session")?.name, "new-session")
        XCTAssertNil(OpalIcon.named("not-an-icon"))
    }

    #if canImport(AppKit) && !targetEnvironment(macCatalyst)
    func testSymbolsLoadFromTheBundle() {
        XCTAssertNotNil(NSImage.opal(.session))
        XCTAssertNotNil(NSImage.opal(.newSession))
    }
    #endif
}
