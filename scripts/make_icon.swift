// swift scripts/make_icon.swift : draws the app icon into the asset catalog.
import AppKit

let out = URL(fileURLWithPath: "App/Assets.xcassets/AppIcon.appiconset")
var images: [[String: String]] = []
for (points, scale) in [16, 32, 128, 256, 512].flatMap({ p in [1, 2].map { (p, $0) } }) {
    let px = points * scale, s = CGFloat(px)
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: px, pixelsHigh: px, bitsPerSample: 8, samplesPerPixel: 4,
                               hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
    let tile = NSRect(x: s * 0.1, y: s * 0.1, width: s * 0.8, height: s * 0.8)
    NSGradient(starting: NSColor(srgbRed: 0.16, green: 0.47, blue: 0.67, alpha: 1), ending: NSColor(srgbRed: 0.07, green: 0.23, blue: 0.38, alpha: 1))!
        .draw(in: NSBezierPath(roundedRect: tile, xRadius: s * 0.18, yRadius: s * 0.18), angle: -90)
    // A 5 x 3 grid of days, the first ones done; the last one in the row is today.
    let cell = s * 0.095, gap = s * 0.03, left = s * 0.5 - (cell * 5 + gap * 4) / 2, top = s * 0.60
    for i in 0..<15 {
        let r = NSRect(x: left + CGFloat(i % 5) * (cell + gap), y: top - CGFloat(i / 5) * (cell + gap), width: cell, height: cell)
        (i < 7 ? NSColor(srgbRed: 1, green: 0.83, blue: 0.30, alpha: 1) : NSColor.white.withAlphaComponent(i == 7 ? 0.95 : 0.25)).setFill()
        NSBezierPath(roundedRect: r, xRadius: cell * 0.25, yRadius: cell * 0.25).fill()
    }
    NSGraphicsContext.restoreGraphicsState()
    let name = "icon_\(points)x\(points)@\(scale)x.png"
    try! rep.representation(using: .png, properties: [:])!.write(to: out.appendingPathComponent(name))
    images.append(["idiom": "mac", "size": "\(points)x\(points)", "scale": "\(scale)x", "filename": name])
}
let json = try! JSONSerialization.data(withJSONObject: ["images": images, "info": ["author": "xcode", "version": 1]], options: [.prettyPrinted, .sortedKeys])
try! json.write(to: out.appendingPathComponent("Contents.json"))
