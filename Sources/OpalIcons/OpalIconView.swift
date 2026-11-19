#if canImport(SwiftUI)
import SwiftUI

/// Draws an Opal icon in the current foreground style.
public struct OpalIconView: View {
    private let icon: OpalIcon
    private let size: CGFloat
    private let strokeWidth: CGFloat
    private let showsFill: Bool

    /// - Parameters:
    ///   - size: width and height in points.
    ///   - strokeWidth: line weight in grid units (the drawing is 24 units wide).
    ///   - showsFill: draw the soft fill layer under the outline.
    public init(_ icon: OpalIcon, size: CGFloat = 24, strokeWidth: CGFloat = 1.6, showsFill: Bool = true) {
        self.icon = icon
        self.size = size
        self.strokeWidth = strokeWidth
        self.showsFill = showsFill
    }

    public var body: some View {
        ZStack {
            if showsFill && !icon.fill.isEmpty {
                SVGPathShape(icon.fill).fill(ForegroundStyle().opacity(0.12))
            }
            SVGPathShape(icon.stroke).stroke(
                ForegroundStyle(),
                style: StrokeStyle(lineWidth: strokeWidth * size / 24, lineCap: .round, lineJoin: .round)
            )
        }
        .frame(width: size, height: size)
        .accessibilityHidden(true)
    }
}

/// A SwiftUI shape from SVG path data on the 24-unit grid, scaled to fit its frame.
public struct SVGPathShape: Shape {
    private let path: Path

    public init(_ data: String) {
        var p = Path()
        for c in SVGPathParser.parse(data) {
            switch c {
            case .move(let pt): p.move(to: CGPoint(pt))
            case .line(let pt): p.addLine(to: CGPoint(pt))
            case let .cubic(pt, c1, c2): p.addCurve(to: CGPoint(pt), control1: CGPoint(c1), control2: CGPoint(c2))
            case let .quad(pt, c1): p.addQuadCurve(to: CGPoint(pt), control: CGPoint(c1))
            case .close: p.closeSubpath()
            }
        }
        path = p
    }

    public func path(in rect: CGRect) -> Path {
        let s = min(rect.width, rect.height) / 24
        return path.applying(CGAffineTransform(translationX: rect.minX, y: rect.minY).scaledBy(x: s, y: s))
    }
}

private extension CGPoint {
    init(_ p: OpalPoint) { self.init(x: p.x, y: p.y) }
}
#endif
