import SwiftUI

/// Two resizable panes. Unlike HSplitView it never asks for more room than it is given,
/// so a lesson cannot squeeze the sidebar or run past the window edge.
struct PaneSplit<First: View, Second: View>: View {
    let axis: Axis
    let minFirst: CGFloat
    let minSecond: CGFloat
    private let standard: Double
    private let first: First
    private let second: Second
    @AppStorage private var fraction: Double
    @State private var start: CGFloat?

    init(_ axis: Axis = .horizontal, key: String, fraction: Double, minFirst: CGFloat, minSecond: CGFloat,
         @ViewBuilder first: () -> First, @ViewBuilder second: () -> Second) {
        self.axis = axis; self.minFirst = minFirst; self.minSecond = minSecond
        standard = fraction
        _fraction = AppStorage(wrappedValue: fraction, "split.\(key)")
        self.first = first(); self.second = second()
    }

    static func size(total: CGFloat, fraction: Double, minFirst: CGFloat, minSecond: CGFloat) -> CGFloat {
        guard total > 0 else { return 0 }
        guard total >= minFirst + minSecond else { return total * minFirst / (minFirst + minSecond) }
        return min(max(total * fraction, minFirst), total - minSecond)
    }

    var body: some View {
        GeometryReader { geometry in
            let total = max(0, (axis == .horizontal ? geometry.size.width : geometry.size.height) - 1)
            let a = Self.size(total: total, fraction: fraction, minFirst: minFirst, minSecond: minSecond), b = total - a
            let layout = axis == .horizontal ? AnyLayout(HStackLayout(spacing: 0)) : AnyLayout(VStackLayout(spacing: 0))
            layout {
                first.frame(width: axis == .horizontal ? a : geometry.size.width, height: axis == .vertical ? a : geometry.size.height, alignment: .topLeading).clipped()
                handle(total: total, current: a).zIndex(1)
                second.frame(width: axis == .horizontal ? b : geometry.size.width, height: axis == .vertical ? b : geometry.size.height, alignment: .topLeading).clipped()
            }
        }
    }

    private func handle(total: CGFloat, current: CGFloat) -> some View {
        Rectangle().fill(.separator)
            .frame(width: axis == .horizontal ? 1 : nil, height: axis == .vertical ? 1 : nil)
            .overlay {
                Color.clear
                    .frame(width: axis == .horizontal ? 9 : nil, height: axis == .vertical ? 9 : nil)
                    .contentShape(.rect)
                    .onContinuousHover { phase in
                        if case .active = phase { (axis == .horizontal ? NSCursor.resizeLeftRight : .resizeUpDown).set() } else { NSCursor.arrow.set() }
                    }
                    .gesture(DragGesture(minimumDistance: 1, coordinateSpace: .global)
                        .onChanged { drag in
                            let from = start ?? current
                            start = from
                            let moved = from + (axis == .horizontal ? drag.translation.width : drag.translation.height)
                            if total > 0 { fraction = Self.size(total: total, fraction: moved / total, minFirst: minFirst, minSecond: minSecond) / total }
                        }
                        .onEnded { _ in start = nil })
                    .onTapGesture(count: 2) { fraction = standard }
            }
            .accessibilityElement()
            .accessibilityLabel("Pane divider")
            .accessibilityValue("\(Int(fraction * 100)) percent")
            .accessibilityAdjustableAction { fraction = min(0.9, max(0.1, fraction + ($0 == .increment ? 0.05 : -0.05))) }
    }
}
