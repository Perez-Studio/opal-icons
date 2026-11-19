import Foundation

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
