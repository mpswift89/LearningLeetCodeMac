import AppKit
import Py150Core
import SwiftUI

/// Syntax colours. Each pair keeps at least 4.5:1 contrast on its background (checked by AppTests).
enum CodeTheme {
    static func dynamic(_ light: UInt32, _ dark: UInt32, alpha: CGFloat = 1) -> NSColor {
        NSColor(name: nil) { $0.bestMatch(from: [.aqua, .darkAqua]) == .darkAqua ? hex(dark, alpha) : hex(light, alpha) }
    }
    private static func hex(_ v: UInt32, _ alpha: CGFloat) -> NSColor {
        NSColor(srgbRed: CGFloat(v >> 16 & 255) / 255, green: CGFloat(v >> 8 & 255) / 255, blue: CGFloat(v & 255) / 255, alpha: alpha)
    }

    static let background = dynamic(0xFFFFFF, 0x1C1F24)
    static let gutter = dynamic(0xF6F7F9, 0x181A1F)
    static let activeLine = dynamic(0xEEF4F9, 0x272C34)
    static let traceLine = dynamic(0xFFE9C7, 0x4A3A1C)
    static let errorLine = dynamic(0xFFE4E2, 0x4A2526)
    static let bracket = dynamic(0xBFDDF2, 0x3F5F78)
    static let blankFill = dynamic(0xFFF1B8, 0x4D4420)

    // Status text. The system green and orange are too pale to read on white.
    static let good = dynamic(0x1B7A3A, 0x5FD584)
    static let bad = dynamic(0xC0271D, 0xFF8A80)
    static let warn = dynamic(0x9A5200, 0xFFB454)
    static let due = dynamic(0x7A3FB8, 0xCFA4FF)

    static func font(_ size: CGFloat) -> NSFont { .monospacedSystemFont(ofSize: size, weight: .regular) }

    static func color(_ kind: TokenKind) -> NSColor {
        switch kind {
        case .keyword: dynamic(0x9B2393, 0xFF85BE)
        case .builtin: dynamic(0x0F68A0, 0x6BC7F5)
        case .string: dynamic(0xB3261E, 0xFF9A85)
        case .interpolation: dynamic(0x6B4A00, 0xF0C674)
        case .comment: dynamic(0x56636F, 0x9FADBA)
        case .number: dynamic(0x1C00CF, 0xD9C97C)
        case .decorator: dynamic(0x7A4B00, 0xE5B567)
        case .definition: dynamic(0x0B5C4B, 0x7EDCC0)
        case .type: dynamic(0x3E3399, 0xC3B1FF)
        case .selfName: dynamic(0x7A1E5A, 0xE6A8CF)
        case .blank: dynamic(0x6B4E00, 0xFFE08A)
        }
    }

    static func attributed(_ code: String, size: CGFloat) -> AttributedString {
        var out = AttributedString(code)
        out.font = .system(size: size, design: .monospaced)
        for token in PythonHighlighter.tokens(code) {
            guard let range = Range(token.range, in: code),
                  let low = AttributedString.Index(range.lowerBound, within: out), let high = AttributedString.Index(range.upperBound, within: out) else { continue }
            out[low..<high].foregroundColor = Color(nsColor: color(token.kind))
        }
        return out
    }
}
