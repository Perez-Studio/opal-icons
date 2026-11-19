#if canImport(SwiftUI)
import SwiftUI

public extension Image {
    /// An Opal icon as a symbol image: `Image(opal: .session).font(.body)`.
    init(opal icon: OpalIcon) {
        self.init(icon.name, bundle: .module)
    }
}

@available(iOS 16.0, macOS 13.0, tvOS 16.0, watchOS 9.0, *)
public extension Label where Title == Text, Icon == Image {
    /// A label with an Opal icon: `Label("Sessions", opal: .session)`.
    init(_ title: some StringProtocol, opal icon: OpalIcon) {
        self.init { Text(title) } icon: { Image(opal: icon) }
    }
}
#endif

#if canImport(UIKit)
import UIKit

public extension UIImage {
    /// An Opal icon as a symbol image that follows symbol configurations.
    convenience init?(opal icon: OpalIcon, with configuration: UIImage.Configuration? = nil) {
        self.init(named: icon.name, in: .module, with: configuration)
    }
}
#elseif canImport(AppKit)
import AppKit

public extension NSImage {
    /// An Opal icon as a template symbol image.
    static func opal(_ icon: OpalIcon) -> NSImage? {
        Bundle.module.image(forResource: icon.name)
    }
}
#endif
