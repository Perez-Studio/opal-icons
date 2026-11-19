import SwiftUI

/// One Opal icon: a soft fill layer under a rounded outline, drawn on a 24-unit grid.
public struct OpalIcon: Hashable, Identifiable, Sendable {
    public enum Status: String, Sendable {
        /// Reviewed and part of the set.
        case set
        /// Drawn in a batch, waiting for design review.
        case draft
        /// Found in a mockup, not yet added to the set.
        case mockup
    }

    public let name: String
    public let status: Status
    /// SVG path data for the fill layer; empty for line-only icons.
    public let fill: String
    /// SVG path data for the outline layer.
    public let stroke: String
    public var id: String { name }

    init(name: String, status: Status, fill: String, stroke: String) {
        self.name = name
        self.status = status
        self.fill = fill
        self.stroke = stroke
    }

    private static let byName: [String: OpalIcon] = Dictionary(uniqueKeysWithValues: all.map { ($0.name, $0) })

    /// Looks an icon up by its kebab-case name, for example `"new-session"`.
    public static func named(_ name: String) -> OpalIcon? { byName[name] }
}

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

    public init(_ data: String) { path = SVGPathParser.parse(data) }

    public func path(in rect: CGRect) -> Path {
        let s = min(rect.width, rect.height) / 24
        return path.applying(CGAffineTransform(translationX: rect.minX, y: rect.minY).scaledBy(x: s, y: s))
    }
}
