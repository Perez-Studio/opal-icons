import XCTest
@testable import OpalIcons

final class OpalIconsTests: XCTestCase {
    func testEveryIconParsesInsideTheGrid() {
        XCTAssertGreaterThan(OpalIcon.all.count, 800)
        for icon in OpalIcon.all {
            let b = SVGPathParser.bounds(SVGPathParser.parse(icon.stroke))
            XCTAssertGreaterThan(b.maxX - b.minX + b.maxY - b.minY, 0, icon.name)
            XCTAssertGreaterThanOrEqual(b.minX, 0, icon.name)
            XCTAssertGreaterThanOrEqual(b.minY, 0, icon.name)
            XCTAssertLessThanOrEqual(b.maxX, 24, icon.name)
            XCTAssertLessThanOrEqual(b.maxY, 24, icon.name)
        }
    }

    func testCircleArcBounds() {
        let b = SVGPathParser.bounds(SVGPathParser.parse("M12 4a8 8 0 1 1 0 16 8 8 0 0 1 0-16Z"))
        XCTAssertEqual(b.minX, 4, accuracy: 0.01)
        XCTAssertEqual(b.maxX, 20, accuracy: 0.01)
        XCTAssertEqual(b.minY, 4, accuracy: 0.01)
        XCTAssertEqual(b.maxY, 20, accuracy: 0.01)
    }

    func testLookupByName() {
        XCTAssertEqual(OpalIcon.named("new-session")?.name, "new-session")
        XCTAssertNil(OpalIcon.named("not-an-icon"))
    }
}
