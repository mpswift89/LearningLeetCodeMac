import Py150Core
import SwiftUI

/// Colours shared by all visualizers. Meaning is also carried by borders and weight, not by colour alone.
enum VizStyle {
    enum Role { case plain, active, dep, done, window }
    static func fill(_ role: Role) -> Color {
        switch role {
        case .plain: Color(nsColor: CodeTheme.dynamic(0xF1F3F6, 0x2A2F37))
        case .active: Color(nsColor: CodeTheme.dynamic(0xFFD766, 0xE0B13A))
        case .dep: Color(nsColor: CodeTheme.dynamic(0xCFE6F6, 0x2C516B))
        case .done: Color(nsColor: CodeTheme.dynamic(0xCDEBD3, 0x2A5439))
        case .window: Color(nsColor: CodeTheme.dynamic(0xDCEBF6, 0x2A4357))
        }
    }
    static func ink(_ role: Role) -> Color { role == .active ? .black : .primary }
    static func border(_ role: Role) -> Color {
        switch role {
        case .active: Color(nsColor: CodeTheme.dynamic(0x8A6100, 0xFFE08A))
        case .dep, .window: Color(nsColor: CodeTheme.dynamic(0x4C8DB8, 0x6FA9CC))
        case .done: Color(nsColor: CodeTheme.dynamic(0x3F8F55, 0x67B77D))
        case .plain: Color(nsColor: CodeTheme.dynamic(0xC3C9D1, 0x4A515C))
        }
    }
}

struct VizCell: View {
    let text: String
    var role = VizStyle.Role.plain
    var minWidth: CGFloat = 34
    var body: some View {
        Text(text.isEmpty ? " " : text)
            .font(.system(.body, design: .monospaced).weight(role == .active ? .bold : .regular))
            .foregroundStyle(VizStyle.ink(role))
            .lineLimit(1).fixedSize()
            .padding(.horizontal, 7)
            .frame(minWidth: minWidth, minHeight: 32)
            .background(VizStyle.fill(role), in: .rect(cornerRadius: 5))
            .overlay(RoundedRectangle(cornerRadius: 5).strokeBorder(VizStyle.border(role), lineWidth: role == .active ? 2 : 1))
    }
}

struct VizPanelView: View {
    let panel: VizPanel

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(panel.title).font(.callout.weight(.medium)).foregroundStyle(.secondary)
            content
        }
        .accessibilityElement(children: .ignore)
        .accessibilityLabel(summary)
    }

    private func role(_ i: Int) -> VizStyle.Role {
        if panel.active?.contains(i) == true { return .active }
        if panel.done?.contains(i) == true { return .done }
        if let w = panel.window, w.count == 2, w[0]...max(w[0], w[1]) ~= i, w[1] >= w[0] { return .window }
        return .plain
    }

    @ViewBuilder private var content: some View {
        switch panel.type {
        case .array: ScrollView(.horizontal, showsIndicators: false) { array(indexes: true) }
        case .queue: ScrollView(.horizontal, showsIndicators: false) {
            HStack(spacing: 8) { side("front"); array(indexes: false); side("back") } }
        case .stack, .callStack: stack
        case .map: entries(arrow: true)
        case .set: entries(arrow: false)
        case .vars: entries(arrow: true, separator: "=")
        case .grid: ScrollView(.horizontal, showsIndicators: false) { grid }
        case .bits: ScrollView(.horizontal, showsIndicators: false) { bits }
        case .linkedList: ScrollView(.horizontal, showsIndicators: false) { LinkedListPanel(panel: panel, role: role) }
        case .tree, .graph: NodeDiagram(panel: panel, role: role)
        case .heap: HeapPanel(panel: panel, role: role)
        case .intervals: IntervalPanel(panel: panel)
        }
    }

    private func side(_ text: String) -> some View { Text(text).font(.caption).foregroundStyle(.secondary) }
    private var empty: some View { Text("empty").font(.callout).foregroundStyle(.secondary).frame(minHeight: 32) }

    @ViewBuilder private func array(indexes: Bool) -> some View {
        let values = panel.values ?? []
        if values.isEmpty { empty } else {
            HStack(alignment: .top, spacing: 4) {
                ForEach(values.indices, id: \.self) { i in
                    VStack(spacing: 2) {
                        VizCell(text: values[i], role: role(i))
                        if indexes { Text("\(i)").font(.caption2.monospacedDigit()).foregroundStyle(.secondary) }
                        pointers(at: i)
                    }
                }
                if let after = panel.pointers?.filter({ $0.index >= values.count }), !after.isEmpty {   // one past the end
                    VStack(spacing: 2) {
                        Color.clear.frame(width: 34, height: 32)
                        Text("\(values.count)").font(.caption2.monospacedDigit()).foregroundStyle(.tertiary)
                        ForEach(after, id: \.name) { pointer($0.name) }
                    }
                }
            }
        }
    }

    private func pointers(at i: Int) -> some View {
        ForEach((panel.pointers ?? []).filter { $0.index == i }, id: \.name) { pointer($0.name) }
    }
    private func pointer(_ name: String) -> some View {
        VStack(spacing: -1) {
            Image(systemName: "arrowtriangle.up.fill").font(.system(size: 6))
            Text(name).font(.caption.weight(.semibold)).fixedSize()
        }.foregroundStyle(Color.accentColor)
    }

    @ViewBuilder private var stack: some View {
        let values = panel.values ?? []
        if values.isEmpty { empty } else {
            VStack(alignment: .leading, spacing: 3) {
                ForEach(values.indices.reversed(), id: \.self) { i in
                    HStack(spacing: 8) {
                        VizCell(text: values[i], role: i == values.count - 1 && panel.type == .callStack ? .active : role(i), minWidth: 90)
                        if i == values.count - 1 { side(panel.type == .callStack ? "running now" : "top") }
                    }
                }
            }
        }
    }

    @ViewBuilder private func entries(arrow: Bool, separator: String = "→") -> some View {
        let items = panel.entries ?? []
        if items.isEmpty { empty } else {
            FlowLayout(spacing: 6) {
                ForEach(Array(items.enumerated()), id: \.offset) { i, entry in
                    VizCell(text: arrow && entry.value != nil ? "\(entry.key) \(separator) \(entry.value!)" : entry.key,
                            role: entry.key == panel.activeKey ? .active : role(i))
                }
            }
        }
    }

    private var grid: some View {
        let rows = panel.rows ?? []
        func has(_ cells: [[Int]]?, _ r: Int, _ c: Int) -> Bool { cells?.contains([r, c]) == true }
        return Grid(horizontalSpacing: 3, verticalSpacing: 3) {
            if let labels = panel.colLabels {
                GridRow {
                    if panel.rowLabels != nil { Text("") }
                    ForEach(labels.indices, id: \.self) { axis(labels[$0]) }
                }
            }
            ForEach(rows.indices, id: \.self) { r in
                GridRow {
                    if let labels = panel.rowLabels { axis(labels.indices.contains(r) ? labels[r] : "") }
                    ForEach(rows[r].indices, id: \.self) { c in
                        VizCell(text: rows[r][c], role: has(panel.activeCells, r, c) ? .active : has(panel.depCells, r, c) ? .dep : has(panel.doneCells, r, c) ? .done : .plain)
                    }
                }
            }
        }
    }
    private func axis(_ text: String) -> some View {
        Text(text).font(.caption.monospaced().weight(.semibold)).foregroundStyle(.secondary).frame(minWidth: 16)
    }

    /// Row format: label, one column per bit, value.
    private var bits: some View {
        Grid(horizontalSpacing: 3, verticalSpacing: 4) {
            ForEach(Array((panel.rows ?? []).enumerated()), id: \.offset) { _, row in
                GridRow {
                    Text(row.first ?? "").font(.callout.monospaced()).foregroundStyle(.secondary).gridColumnAlignment(.trailing)
                    ForEach(Array(row.dropFirst().dropLast().enumerated()), id: \.offset) { i, bit in
                        VizCell(text: bit, role: panel.active?.contains(i) == true ? .active : bit == "1" ? .dep : .plain, minWidth: 28)
                    }
                    Text("= \(row.last ?? "")").font(.callout.monospaced()).gridColumnAlignment(.leading)
                }
            }
        }
    }

    // MARK: VoiceOver

    private var summary: String {
        var parts = [panel.title]
        if let v = panel.values { parts.append(v.isEmpty ? "empty" : v.joined(separator: ", ")) }
        if let e = panel.entries { parts.append(e.isEmpty ? "empty" : e.map { item in item.value.map { "\(item.key): \($0)" } ?? item.key }.joined(separator: ", ")) }
        if let n = panel.nodes { parts.append("nodes " + n.map { node in node.badge.map { "\(node.label) (\($0))" } ?? node.label }.joined(separator: ", ")) }
        if let r = panel.rows { parts.append(r.map { $0.joined(separator: " ") }.joined(separator: "; ")) }
        if let i = panel.intervals { parts.append(i.map { "\($0.start.formatted()) to \($0.end.formatted())" }.joined(separator: ", ")) }
        if let p = panel.pointers, !p.isEmpty { parts.append(p.map { "\($0.name) at \($0.index)" }.joined(separator: ", ")) }
        let labels = panel.values ?? panel.nodes?.map(\.label) ?? []
        if let a = panel.active?.filter(labels.indices.contains), !a.isEmpty { parts.append("highlighted: " + a.map { labels[$0] }.joined(separator: ", ")) }
        return parts.joined(separator: ". ")
    }
}

// MARK: Diagrams

private func arrow(_ context: GraphicsContext, from a: CGPoint, to b: CGPoint, bend: CGFloat = 0, color: Color, width: CGFloat, head: Bool) {
    let mid = CGPoint(x: (a.x + b.x) / 2, y: (a.y + b.y) / 2), length = max(1, hypot(b.x - a.x, b.y - a.y))
    let control = CGPoint(x: mid.x - (b.y - a.y) / length * bend, y: mid.y + (b.x - a.x) / length * bend)
    var path = Path()
    path.move(to: a)
    path.addQuadCurve(to: b, control: control)
    context.stroke(path, with: .color(color), lineWidth: width)
    guard head else { return }
    let from = bend == 0 ? a : control, angle = atan2(b.y - from.y, b.x - from.x)
    var tip = Path()
    tip.move(to: b)
    for side in [-0.45, 0.45] { tip.addLine(to: CGPoint(x: b.x - 9 * cos(angle + side), y: b.y - 9 * sin(angle + side))) }
    tip.closeSubpath()
    context.fill(tip, with: .color(color))
}

/// Trees and graphs. Positions come from the lesson data, 0…1 in both directions.
struct NodeDiagram: View {
    let panel: VizPanel
    let role: (Int) -> VizStyle.Role

    private var nodes: [VizNode] { panel.nodes ?? [] }
    private var levels: Int { Set(nodes.map { (($0.y ?? 0) * 100).rounded() }).count }
    private var height: CGFloat { min(330, CGFloat(max(1, levels)) * 58 + 24) }
    private func width(_ node: VizNode) -> CGFloat { max(34, CGFloat(node.label.count) * 8.4 + 16) }

    var body: some View {
        GeometryReader { geometry in
            let w = min(geometry.size.width, 560)
            let margin = max(24, (nodes.map(width).max() ?? 34) / 2 + 4)
            let place = { (n: VizNode) in CGPoint(x: margin + (n.x ?? 0.5) * max(1, w - margin * 2), y: 22 + (n.y ?? 0) * (height - 50)) }
            Canvas { context, _ in
                let at = Dictionary(uniqueKeysWithValues: nodes.map { ($0.id, $0) })
                for edge in panel.edges ?? [] {
                    guard let from = at[edge.from], let to = at[edge.to] else { continue }
                    let a = place(from), b = place(to), hot = edge.style == "active"
                    let twoWay = panel.directed == true && (panel.edges ?? []).contains { $0.from == edge.to && $0.to == edge.from }
                    let length = max(1, hypot(b.x - a.x, b.y - a.y)), dx = (b.x - a.x) / length, dy = (b.y - a.y) / length
                    let trimA = trim(width(from), dx, dy), trimB = trim(width(to), dx, dy)
                    let color = hot ? VizStyle.border(.active) : Color.secondary.opacity(0.7)
                    arrow(context, from: CGPoint(x: a.x + dx * trimA, y: a.y + dy * trimA), to: CGPoint(x: b.x - dx * trimB, y: b.y - dy * trimB),
                          bend: twoWay ? 22 : 0, color: color, width: hot ? 3 : 1.5, head: panel.directed == true)
                    if let label = edge.label {
                        let mid = CGPoint(x: (a.x + b.x) / 2 - dy * 11, y: (a.y + b.y) / 2 + dx * 11)
                        context.draw(Text(label).font(.caption.monospacedDigit().weight(.semibold)), at: mid)
                    }
                }
            }
            ForEach(nodes, id: \.id) { node in
                VStack(spacing: 1) {
                    Text(node.label).font(.system(.callout, design: .monospaced).weight(.semibold)).lineLimit(1).fixedSize()
                        .foregroundStyle(VizStyle.ink(role(node.id)))
                        .frame(width: width(node), height: 30)
                        .background(VizStyle.fill(role(node.id)), in: .capsule)
                        .overlay(Capsule().strokeBorder(VizStyle.border(role(node.id)), lineWidth: role(node.id) == .active ? 2.5 : 1.2))
                    if let badge = node.badge { Text(badge).font(.caption2.monospacedDigit().weight(.semibold)).foregroundStyle(Color.accentColor).fixedSize() }
                }
                .frame(height: 46, alignment: .top)
                .position(x: place(node).x, y: place(node).y + 8)
            }
        }
        .frame(height: height + 6)
    }
    /// Distance from a capsule's centre to its edge in the given direction.
    private func trim(_ width: CGFloat, _ dx: CGFloat, _ dy: CGFloat) -> CGFloat {
        min(width / 2 / max(0.001, abs(dx)), 15 / max(0.001, abs(dy))) + 2
    }
}

struct LinkedListPanel: View {
    let panel: VizPanel
    let role: (Int) -> VizStyle.Role
    private let gap: CGFloat = 34

    var body: some View {
        let nodes = panel.nodes ?? []
        if nodes.isEmpty { Text("None (empty list)").font(.callout).foregroundStyle(.secondary) } else {
            let widths = nodes.map { max(36, CGFloat($0.label.count) * 8.4 + 18) }
            let left = widths.indices.map { i in widths[..<i].reduce(0, +) + gap * CGFloat(i) }
            let far = (panel.edges ?? []).contains { abs($0.to - $0.from) != 1 }
            let top: CGFloat = far ? 34 : 4
            let names = Dictionary(grouping: (panel.pointers ?? []).filter { nodes.indices.contains($0.index) }, by: \.index)
            let depth = names.values.map(\.count).max() ?? 0
            let ends = Set((panel.edges ?? []).filter { $0.style != "random" }.map(\.from))
            ZStack(alignment: .topLeading) {
                Canvas { context, _ in
                    for e in panel.edges ?? [] {
                        guard nodes.indices.contains(e.from), nodes.indices.contains(e.to) else { continue }
                        let hot = e.style == "active", random = e.style == "random"
                        let color = hot ? VizStyle.border(.active) : random ? Color.purple : Color.secondary
                        let y = top + 16
                        if e.to == e.from + 1 && !random {
                            arrow(context, from: CGPoint(x: left[e.from] + widths[e.from] + 2, y: y), to: CGPoint(x: left[e.to] - 3, y: y), color: color, width: hot ? 2.5 : 1.6, head: true)
                        } else if e.to == e.from - 1 && !random {
                            arrow(context, from: CGPoint(x: left[e.from] - 2, y: y), to: CGPoint(x: left[e.to] + widths[e.to] + 3, y: y), color: color, width: hot ? 2.5 : 1.6, head: true)
                        } else {        // arcs above the row
                            let a = CGPoint(x: left[e.from] + widths[e.from] / 2, y: top), b = CGPoint(x: left[e.to] + widths[e.to] / 2 + (e.from == e.to ? 10 : 0), y: top - 1)
                            arrow(context, from: a, to: b, bend: (b.x >= a.x ? -1 : 1) * 52, color: color, width: hot ? 2.5 : 1.6, head: true)
                        }
                    }
                }
                ForEach(nodes.indices, id: \.self) { i in
                    VStack(spacing: 2) {
                        VizCell(text: nodes[i].label, role: role(i), minWidth: widths[i])
                        ForEach(names[i] ?? [], id: \.name) { p in
                            Text("↑ \(p.name)").font(.caption.weight(.semibold)).foregroundStyle(Color.accentColor).fixedSize()
                        }
                    }
                    .frame(width: widths[i], alignment: .center)
                    .offset(x: left[i], y: top)
                    if !ends.contains(i) {
                        Text("None").font(.caption2).foregroundStyle(.secondary).offset(x: left[i] + widths[i] + 5, y: top + 9)
                    }
                }
            }
            .frame(width: (left.last ?? 0) + (widths.last ?? 0) + 40, height: top + 36 + CGFloat(depth) * 17, alignment: .topLeading)
        }
    }
}

/// The same heap twice: as the list Python stores and as the tree it stands for.
struct HeapPanel: View {
    let panel: VizPanel
    let role: (Int) -> VizStyle.Role
    var body: some View {
        let values = panel.values ?? []
        if values.isEmpty { Text("empty").font(.callout).foregroundStyle(.secondary).frame(minHeight: 32) } else {
            HStack(spacing: 4) { ForEach(values.indices, id: \.self) { VizCell(text: values[$0], role: $0 == 0 && panel.active == nil ? .dep : role($0)) } }
            if values.count > 1 {
                let level = { (i: Int) in Int(log2(Double(i + 1))) }, depth = level(values.count - 1)
                GeometryReader { geometry in
                    let w = min(geometry.size.width, 360)
                    let place = { (i: Int) -> CGPoint in
                        let l = level(i), slots = CGFloat(1 << l), slot = CGFloat(i + 1 - (1 << l))
                        return CGPoint(x: w * (slot + 0.5) / slots, y: 18 + CGFloat(l) * 46)
                    }
                    Canvas { context, _ in
                        for i in 1..<values.count {
                            arrow(context, from: place((i - 1) / 2), to: place(i), color: .secondary.opacity(0.7), width: 1.5, head: false)
                        }
                    }
                    ForEach(values.indices, id: \.self) { i in
                        VizCell(text: values[i], role: i == 0 && panel.active == nil ? .dep : role(i)).position(place(i))
                    }
                }
                .frame(height: CGFloat(depth) * 46 + 38)
            }
        }
    }
}

struct IntervalPanel: View {
    let panel: VizPanel
    var body: some View {
        let items = panel.intervals ?? []
        let low = min(items.map(\.start).min() ?? 0, panel.marker ?? .infinity), high = max(items.map(\.end).max() ?? 1, panel.marker ?? -.infinity, low + 1)
        let row: CGFloat = 26
        GeometryReader { geometry in
            let w = min(geometry.size.width, 560) - 30, x = { (v: Double) in 15 + CGFloat((v - low) / (high - low)) * w }
            ForEach(items.indices, id: \.self) { i in
                let item = items[i], role: VizStyle.Role = item.style == "active" ? .active : item.style == "done" ? .done : .plain
                Text(item.label ?? "\(item.start.formatted())–\(item.end.formatted())")
                    .font(.caption.monospacedDigit().weight(role == .active ? .bold : .regular)).foregroundStyle(VizStyle.ink(role))
                    .lineLimit(1).fixedSize()
                    .frame(width: max(8, x(item.end) - x(item.start)), height: 20)
                    .background(VizStyle.fill(role), in: .rect(cornerRadius: 4))
                    .overlay(RoundedRectangle(cornerRadius: 4).strokeBorder(VizStyle.border(role), lineWidth: role == .active ? 2 : 1))
                    .offset(x: x(item.start), y: CGFloat(i) * row)
            }
            Path { p in
                p.move(to: CGPoint(x: 15, y: CGFloat(items.count) * row + 2)); p.addLine(to: CGPoint(x: 15 + w, y: CGFloat(items.count) * row + 2))
            }.stroke(.secondary)
            let step = max(1, ((high - low) / 10).rounded(.up))
            ForEach(Array(stride(from: low, through: high, by: step)), id: \.self) { v in
                Text(v.formatted()).font(.caption2.monospacedDigit()).foregroundStyle(.secondary)
                    .position(x: x(v), y: CGFloat(items.count) * row + 12)
            }
            if let marker = panel.marker {
                Path { p in p.move(to: CGPoint(x: x(marker), y: -2)); p.addLine(to: CGPoint(x: x(marker), y: CGFloat(items.count) * row + 2)) }
                    .stroke(Color.red, style: StrokeStyle(lineWidth: 2, dash: [4, 3]))
            }
        }
        .frame(height: CGFloat(items.count) * row + 22)
    }
}

/// Wraps its children onto new lines.
struct FlowLayout: Layout {
    var spacing: CGFloat = 8
    func sizeThatFits(proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) -> CGSize {
        let (_, size) = arrange(subviews, width: proposal.width ?? .infinity)
        return size
    }
    func placeSubviews(in bounds: CGRect, proposal: ProposedViewSize, subviews: Subviews, cache: inout ()) {
        for (view, point) in zip(subviews, arrange(subviews, width: bounds.width).0) {
            view.place(at: CGPoint(x: bounds.minX + point.x, y: bounds.minY + point.y), proposal: .unspecified)
        }
    }
    private func arrange(_ subviews: Subviews, width: CGFloat) -> ([CGPoint], CGSize) {
        var points: [CGPoint] = [], x: CGFloat = 0, y: CGFloat = 0, line: CGFloat = 0, widest: CGFloat = 0
        for view in subviews {
            let size = view.sizeThatFits(.unspecified)
            if x > 0 && x + size.width > width { x = 0; y += line + spacing; line = 0 }
            points.append(CGPoint(x: x, y: y))
            x += size.width + spacing
            line = max(line, size.height)
            widest = max(widest, x - spacing)
        }
        return (points, CGSize(width: widest, height: y + line))
    }
}
