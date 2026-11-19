// Generates SF Symbol templates from svg/<name>.svg for the OpalIcons Swift package.
//
// Each outline (stroke-width 1.6, round caps and joins) is outlined with CoreGraphics, overlaps are
// merged, and the result is placed on the SF Symbols template grid:
//   - 1 grid unit = `unit` template units, so the 24-unit icon square is the symbol's advance width
//     (left and right margins) and the icon sits centred on the cap height, like a system symbol.
//   - Ultralight, Regular and Black share one drawing, so every icon keeps the same line weight at any
//     font weight; Xcode scales it for the small, medium and large symbol scales.
// The 12% fill layer is left out: symbols render every layer at full strength in monochrome mode.
//
// Run on a Mac from the repo root:  sh tools/make_symbols.sh
import CoreGraphics
import CryptoKit
import Foundation

let repo = URL(fileURLWithPath: CommandLine.arguments.count > 1 ? CommandLine.arguments[1] : FileManager.default.currentDirectoryPath)
let svgDir = repo.appendingPathComponent("svg")
let catalog = repo.appendingPathComponent("Sources/OpalIcons/Resources/OpalIcons.xcassets")
let manifestURL = repo.appendingPathComponent("Sources/OpalIcons/Resources/symbols-manifest.json")

let strokeWidth: CGFloat = 1.6
let baselineS: CGFloat = 696, caplineS: CGFloat = 625.541
let capHeight = baselineS - caplineS            // 70.459 template units at the small scale
let unit: CGFloat = 4.15                        // the 17-unit drawing area ≈ one cap height
let variants: [(name: String, x: CGFloat)] = [("Ultralight-S", 559), ("Regular-S", 1391), ("Black-S", 2224)]

struct Meta: Decodable { struct Icon: Decodable { let name: String }; let icons: [Icon] }
let meta = try JSONDecoder().decode(Meta.self, from: Data(contentsOf: repo.appendingPathComponent("icons.json")))

func strokePath(ofSVG text: String) -> String {
    let tag = try! NSRegularExpression(pattern: "<path\\b([^>]*)/?>")
    let attr = try! NSRegularExpression(pattern: "([\\w:-]+)\\s*=\\s*\"([^\"]*)\"")
    var out = ""
    for m in tag.matches(in: text, range: NSRange(text.startIndex..., in: text)) {
        let body = String(text[Range(m.range(at: 1), in: text)!])
        var a: [String: String] = [:]
        for am in attr.matches(in: body, range: NSRange(body.startIndex..., in: body)) {
            a[String(body[Range(am.range(at: 1), in: body)!])] = String(body[Range(am.range(at: 2), in: body)!])
        }
        if let s = a["stroke"], s != "none" { out += (a["d"] ?? "").trimmingCharacters(in: .whitespaces) }
    }
    return out
}

func cgPath(_ commands: [OpalPathCommand]) -> CGMutablePath {
    let p = CGMutablePath()
    func pt(_ q: OpalPoint) -> CGPoint { CGPoint(x: q.x, y: q.y) }
    for c in commands {
        switch c {
        case .move(let q): p.move(to: pt(q))
        case .line(let q): p.addLine(to: pt(q))
        case let .cubic(q, c1, c2): p.addCurve(to: pt(q), control1: pt(c1), control2: pt(c2))
        case let .quad(q, c1): p.addQuadCurve(to: pt(q), control: pt(c1))
        case .close: p.closeSubpath()
        }
    }
    return p
}

func fmt(_ v: CGFloat) -> String {
    var s = String(format: "%.3f", Double(v))
    while s.hasSuffix("0") { s.removeLast() }
    if s.hasSuffix(".") { s.removeLast() }
    return s == "-0" ? "0" : s
}

func svgData(_ path: CGPath) -> String {
    var d = ""
    path.applyWithBlock { e in
        let p = e.pointee.points
        switch e.pointee.type {
        case .moveToPoint: d += "M\(fmt(p[0].x)) \(fmt(p[0].y))"
        case .addLineToPoint: d += "L\(fmt(p[0].x)) \(fmt(p[0].y))"
        case .addQuadCurveToPoint: d += "Q\(fmt(p[0].x)) \(fmt(p[0].y)) \(fmt(p[1].x)) \(fmt(p[1].y))"
        case .addCurveToPoint: d += "C\(fmt(p[0].x)) \(fmt(p[0].y)) \(fmt(p[1].x)) \(fmt(p[1].y)) \(fmt(p[2].x)) \(fmt(p[2].y))"
        case .closeSubpath: d += "Z"
        @unknown default: break
        }
    }
    return d
}

func template(name: String, outline: String) -> String {
    let width = 24 * unit
    let guide = "fill:none;stroke:#27AAE1;opacity:1;stroke-width:0.5;"
    let margin = "fill:none;stroke:#00AEEF;stroke-width:0.5;opacity:1.0;"
    var guides = """
      <line id="Baseline-S" style="\(guide)" x1="263" x2="3036" y1="696" y2="696"/>
      <line id="Capline-S" style="\(guide)" x1="263" x2="3036" y1="625.541" y2="625.541"/>
      <line id="Baseline-M" style="\(guide)" x1="263" x2="3036" y1="1126" y2="1126"/>
      <line id="Capline-M" style="\(guide)" x1="263" x2="3036" y1="1055.54" y2="1055.54"/>
      <line id="Baseline-L" style="\(guide)" x1="263" x2="3036" y1="1556" y2="1556"/>
      <line id="Capline-L" style="\(guide)" x1="263" x2="3036" y1="1485.54" y2="1485.54"/>

    """
    var symbols = ""
    for v in variants {
        guides += """
          <line id="left-margin-\(v.name)" style="\(margin)" x1="\(fmt(v.x))" x2="\(fmt(v.x))" y1="600.785" y2="720.121"/>
          <line id="right-margin-\(v.name)" style="\(margin)" x1="\(fmt(v.x + width))" x2="\(fmt(v.x + width))" y1="600.785" y2="720.121"/>

        """
        symbols += """
          <g id="\(v.name)" transform="matrix(1 0 0 1 \(fmt(v.x)) \(fmt(baselineS)))">
           <path class="monochrome-0 multicolor-0:tintColor hierarchical-0:primary SFSymbolsPreviewWireframe" d="\(outline)"/>
          </g>

        """
    }
    let text = "stroke:none;fill:black;font-family:sans-serif;font-size:13;"
    return """
    <?xml version="1.0" encoding="UTF-8"?>
    <!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN" "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">
    <svg version="1.1" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="3300" height="2200">
     <!--glyph: "\(name)", point size: 100.0, generated by tools/symbols from svg/\(name).svg-->
     <style>.SFSymbolsPreviewWireframe {fill:none;opacity:1.0;stroke:black;stroke-width:0.5}</style>
     <g id="Notes">
      <rect height="2200" id="artboard" style="fill:white;opacity:1" width="3300" x="0" y="0"/>
      <text style="\(text)font-weight:bold;" transform="matrix(1 0 0 1 263 322)">Weight/Scale Variations</text>
      <text id="template-version" style="\(text)" transform="matrix(1 0 0 1 3036 1933)">Template v.3.0</text>
      <text style="\(text)" transform="matrix(1 0 0 1 3036 1951)">Requires Xcode 13 or greater</text>
      <text id="descriptive-name" style="\(text)" transform="matrix(1 0 0 1 3036 1969)">Generated from \(name)</text>
     </g>
     <g id="Guides">
    \(guides) </g>
     <g id="Symbols">
    \(symbols) </g>
    </svg>

    """
}

let fm = FileManager.default
try? fm.removeItem(at: catalog)
try fm.createDirectory(at: catalog, withIntermediateDirectories: true)
try #"{"info":{"author":"xcode","version":1}}"#.appending("\n").write(to: catalog.appendingPathComponent("Contents.json"), atomically: true, encoding: .utf8)

var manifest: [String: String] = [:]
for icon in meta.icons {
    let svg = try String(contentsOf: svgDir.appendingPathComponent("\(icon.name).svg"), encoding: .utf8)
    let d = strokePath(ofSVG: svg)
    let grid = cgPath(SVGPathParser.parse(d))
    let outlined = grid.copy(strokingWithWidth: strokeWidth, lineCap: .round, lineJoin: .round, miterLimit: 10)
    let merged = outlined.normalized(using: .winding)
    // grid (0...24, centre 12) -> template units, centred vertically on the cap height
    var t = CGAffineTransform(translationX: 0, y: -capHeight / 2)
        .scaledBy(x: unit, y: unit)
        .translatedBy(x: 0, y: -12)
    let placed = merged.copy(using: &t)!
    let dir = catalog.appendingPathComponent("\(icon.name).symbolset")
    try fm.createDirectory(at: dir, withIntermediateDirectories: true)
    try template(name: icon.name, outline: svgData(placed)).write(to: dir.appendingPathComponent("\(icon.name).svg"), atomically: true, encoding: .utf8)
    let contents = #"{"info":{"author":"xcode","version":1},"symbols":[{"filename":"\#(icon.name).svg","idiom":"universal"}]}"#
    try (contents + "\n").write(to: dir.appendingPathComponent("Contents.json"), atomically: true, encoding: .utf8)
    manifest[icon.name] = Insecure.SHA1.hash(data: Data(d.utf8)).map { String(format: "%02x", $0) }.joined().prefix(12).description
}
let enc = JSONEncoder()
enc.outputFormatting = [.prettyPrinted, .sortedKeys]
try (String(decoding: try enc.encode(manifest), as: UTF8.self) + "\n").write(to: manifestURL, atomically: true, encoding: .utf8)
print("Wrote \(manifest.count) SF Symbols to \(catalog.path)")
