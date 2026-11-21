import Foundation

/// One Opal icon, shipped as a custom SF Symbol in this package's asset catalog.
///
/// Every symbol uses the same 1.6-unit line on the 24-unit grid, centred on the cap height like a
/// system symbol, so it lines up with text and follows `.font`, `.imageScale` and `.foregroundStyle`.
/// The line weight stays the same at every font weight.
public struct OpalIcon: Hashable, Identifiable, Sendable {
    public enum Status: String, Sendable {
        /// Reviewed and part of the set.
        case set
        /// Drawn in a batch, waiting for design review.
        case draft
        /// Found in a mockup, not yet added to the set.
        case mockup
    }

    /// The symbol name in the asset catalog, for example `"new-session"`.
    public let name: String
    public let status: Status
    public var id: String { name }

    init(name: String, status: Status) {
        self.name = name
        self.status = status
    }

    private static let byName: [String: OpalIcon] = Dictionary(uniqueKeysWithValues: all.map { ($0.name, $0) })

    /// Looks an icon up by its name, for example `"new-session"`.
    public static func named(_ name: String) -> OpalIcon? { byName[name] }

    /// The bundle that holds the symbols, for APIs that take a name and a bundle.
    public static var bundle: Bundle { .module }
}
