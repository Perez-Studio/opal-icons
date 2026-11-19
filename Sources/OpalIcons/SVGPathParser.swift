import SwiftUI

/// Parses SVG path data (M L H V C S Q T A Z, absolute and relative) into a SwiftUI Path.
enum SVGPathParser {
    static func parse(_ d: String) -> Path {
        var path = Path()
        var tokens = Tokens(d)
        var cmd: Character = "M"
        var cur = CGPoint.zero, start = CGPoint.zero
        var lastControl: CGPoint? = nil
        var lastKind: Character = " "

        while let t = tokens.nextCommand(default: cmd) {
            cmd = t
            let rel = cmd.isLowercase
            let up = Character(cmd.uppercased())
            func pt() -> CGPoint {
                let x = tokens.number(), y = tokens.number()
                return rel ? CGPoint(x: cur.x + x, y: cur.y + y) : CGPoint(x: x, y: y)
            }
            switch up {
            case "M":
                cur = pt(); start = cur; path.move(to: cur)
                cmd = rel ? "l" : "L"; lastKind = "M"
            case "L":
                cur = pt(); path.addLine(to: cur); lastKind = "L"
            case "H":
                let x = tokens.number(); cur.x = rel ? cur.x + x : x; path.addLine(to: cur); lastKind = "L"
            case "V":
                let y = tokens.number(); cur.y = rel ? cur.y + y : y; path.addLine(to: cur); lastKind = "L"
            case "C", "S":
                let c1: CGPoint
                if up == "S" {
                    c1 = (lastKind == "C" ? lastControl.map { CGPoint(x: 2 * cur.x - $0.x, y: 2 * cur.y - $0.y) } : nil) ?? cur
                } else { c1 = pt() }
                let c2 = pt(), end = pt()
                path.addCurve(to: end, control1: c1, control2: c2)
                lastControl = c2; lastKind = "C"; cur = end
            case "Q", "T":
                let c: CGPoint
                if up == "T" {
                    c = (lastKind == "Q" ? lastControl.map { CGPoint(x: 2 * cur.x - $0.x, y: 2 * cur.y - $0.y) } : nil) ?? cur
                } else { c = pt() }
                let end = pt()
                path.addQuadCurve(to: end, control: c)
                lastControl = c; lastKind = "Q"; cur = end
            case "A":
                let rx = tokens.number(), ry = tokens.number(), rot = tokens.number()
                let large = tokens.flag(), sweep = tokens.flag()
                let end = pt()
                addArc(&path, from: cur, to: end, rx: rx, ry: ry, rotation: rot, large: large, sweep: sweep)
                cur = end; lastKind = "A"
            case "Z":
                path.closeSubpath(); cur = start; lastKind = "Z"
            default:
                return path
            }
        }
        return path
    }

    /// Converts an SVG endpoint arc to cubic Béziers (SVG spec, appendix F.6).
    static func addArc(_ path: inout Path, from p1: CGPoint, to p2: CGPoint, rx rxIn: CGFloat, ry ryIn: CGFloat,
                       rotation: CGFloat, large: Bool, sweep: Bool) {
        var rx = abs(rxIn), ry = abs(ryIn)
        if rx == 0 || ry == 0 || p1 == p2 { path.addLine(to: p2); return }
        let phi = rotation * .pi / 180, c = cos(phi), s = sin(phi)
        let dx = (p1.x - p2.x) / 2, dy = (p1.y - p2.y) / 2
        let x1 = c * dx + s * dy, y1 = -s * dx + c * dy
        let lambda = (x1 * x1) / (rx * rx) + (y1 * y1) / (ry * ry)
        if lambda > 1 { rx *= sqrt(lambda); ry *= sqrt(lambda) }
        let num = rx * rx * ry * ry - rx * rx * y1 * y1 - ry * ry * x1 * x1
        let den = rx * rx * y1 * y1 + ry * ry * x1 * x1
        var co = den == 0 ? 0 : sqrt(max(0, num / den))
        if large == sweep { co = -co }
        let cxp = co * rx * y1 / ry, cyp = -co * ry * x1 / rx
        let cx = c * cxp - s * cyp + (p1.x + p2.x) / 2, cy = s * cxp + c * cyp + (p1.y + p2.y) / 2
        func angle(_ ux: CGFloat, _ uy: CGFloat, _ vx: CGFloat, _ vy: CGFloat) -> CGFloat { atan2(ux * vy - uy * vx, ux * vx + uy * vy) }
        let t1 = angle(1, 0, (x1 - cxp) / rx, (y1 - cyp) / ry)
        var dt = angle((x1 - cxp) / rx, (y1 - cyp) / ry, (-x1 - cxp) / rx, (-y1 - cyp) / ry)
        if !sweep && dt > 0 { dt -= 2 * .pi } else if sweep && dt < 0 { dt += 2 * .pi }
        let segments = max(1, Int(ceil(abs(dt) / (.pi / 2))))
        let step = dt / CGFloat(segments)
        let k = 4 / 3 * tan(step / 4)
        func point(_ t: CGFloat) -> CGPoint {
            CGPoint(x: cx + rx * cos(t) * c - ry * sin(t) * s, y: cy + rx * cos(t) * s + ry * sin(t) * c)
        }
        func deriv(_ t: CGFloat) -> CGPoint {
            CGPoint(x: -rx * sin(t) * c - ry * cos(t) * s, y: -rx * sin(t) * s + ry * cos(t) * c)
        }
        var t = t1
        for i in 0..<segments {
            let a = point(t), b = i == segments - 1 ? p2 : point(t + step)
            let da = deriv(t), db = deriv(t + step)
            path.addCurve(to: b, control1: CGPoint(x: a.x + k * da.x, y: a.y + k * da.y),
                          control2: CGPoint(x: b.x - k * db.x, y: b.y - k * db.y))
            t += step
        }
    }

    struct Tokens {
        private let chars: [Character]
        private var i = 0
        init(_ s: String) { chars = Array(s) }

        private mutating func skip() { while i < chars.count, chars[i] == " " || chars[i] == "," || chars[i].isNewline { i += 1 } }

        /// Returns the next command letter, or repeats `default` when numbers follow implicitly.
        mutating func nextCommand(default d: Character) -> Character? {
            skip()
            guard i < chars.count else { return nil }
            if chars[i].isLetter, chars[i] != "e", chars[i] != "E" { defer { i += 1 }; return chars[i] }
            return d == "Z" || d == "z" ? nil : d
        }

        mutating func flag() -> Bool {
            skip()
            guard i < chars.count else { return false }
            defer { i += 1 }
            return chars[i] == "1"
        }

        mutating func number() -> CGFloat {
            skip()
            var s = ""
            var seenDot = false, seenExp = false
            if i < chars.count, chars[i] == "-" || chars[i] == "+" { s.append(chars[i]); i += 1 }
            while i < chars.count {
                let ch = chars[i]
                if ch.isNumber { s.append(ch) }
                else if ch == ".", !seenDot, !seenExp { seenDot = true; s.append(ch) }
                else if ch == "e" || ch == "E", !seenExp {
                    seenExp = true; s.append(ch)
                    if i + 1 < chars.count, chars[i + 1] == "-" || chars[i + 1] == "+" { i += 1; s.append(chars[i]) }
                } else { break }
                i += 1
            }
            return CGFloat(Double(s) ?? 0)
        }
    }
}
