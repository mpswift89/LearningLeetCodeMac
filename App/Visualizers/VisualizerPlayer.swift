import Py150Core
import SwiftUI

/// Steps through the frames of one algorithm.
struct VisualizerPlayer: View {
    let spec: VisualizerSpec
    @State private var index = 0
    @State private var isPlaying = false
    @State private var speed = 1.0
    @Environment(\.accessibilityReduceMotion) private var reduceMotion

    private var frame: VizFrame { spec.frames[min(index, spec.frames.count - 1)] }
    private var last: Int { spec.frames.count - 1 }

    var body: some View {
        VStack(alignment: .leading, spacing: 14) {
            Prose(frame.caption, rich: false)
                .frame(maxWidth: .infinity, minHeight: 44, alignment: .topLeading)
            VStack(alignment: .leading, spacing: 18) {
                ForEach(Array(frame.panels.enumerated()), id: \.offset) { _, panel in VizPanelView(panel: panel) }
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(16)
            .background(Color(nsColor: CodeTheme.background), in: .rect(cornerRadius: 8))
            .overlay(RoundedRectangle(cornerRadius: 8).strokeBorder(.separator))
            .animation(reduceMotion ? nil : .easeInOut(duration: 0.25), value: index)
            controls
        }
        .task(id: isPlaying) {
            while isPlaying && !Task.isCancelled {
                // Longer captions get more reading time.
                let seconds = (1.2 + Double(frame.caption.count) * 0.028) / speed
                try? await Task.sleep(for: .seconds(seconds))
                guard !Task.isCancelled else { return }
                if index >= last { isPlaying = false } else { index += 1 }
            }
        }
    }

    private var controls: some View {
        HStack(spacing: 10) {
            Button("Previous Step", systemImage: "backward.frame.fill") { isPlaying = false; index -= 1 }
                .disabled(index == 0)
            Button(isPlaying ? "Pause" : "Play", systemImage: isPlaying ? "pause.fill" : "play.fill") {
                if !isPlaying && index >= last { index = 0 }
                isPlaying.toggle()
            }
            .frame(width: 30)
            Button("Next Step", systemImage: "forward.frame.fill") { isPlaying = false; index += 1 }
                .disabled(index >= last)
            Slider(value: Binding(get: { Double(index) }, set: { isPlaying = false; index = Int($0.rounded()) }), in: 0...Double(max(1, last)))
                .accessibilityLabel("Step")
                .accessibilityValue("\(index + 1) of \(last + 1)")
            Text("\(index + 1) of \(last + 1)").monospacedDigit().foregroundStyle(.secondary)
            Picker("Speed", selection: $speed) {
                Text("0.5×").tag(0.5); Text("1×").tag(1.0); Text("1.5×").tag(1.5); Text("2×").tag(2.0)
            }
            .labelsHidden().fixedSize().help("Playback speed")
        }
        .labelStyle(.iconOnly)
    }
}
