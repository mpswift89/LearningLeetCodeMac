import AppKit
import Py150Core
import SwiftUI

/// The Python editor: an NSTextView (TextKit 1) with gutter, highlighting and editing helpers.
struct CodeEditor: NSViewRepresentable {
    struct Style: Equatable {
        var fontSize: CGFloat = 13
        var tabWidth = 4
        var showWhitespace = false
        var vim = false
        var showGutter = true
        var isEditable = true
    }

    @Binding var text: String
    var style = Style()
    var traceLine: Int?
    var errorLine: Int?
    var selectBlank = 0
    var label = "Python code editor"
    var onVimMode: ((VimEngine.Mode) -> Void)?

    func makeCoordinator() -> Coordinator { Coordinator(self) }

    func makeNSView(context: Context) -> NSScrollView {
        let view = PythonTextView.make()
        view.delegate = context.coordinator
        view.string = text
        let scroll = PassthroughScrollView()
        scroll.hasVerticalScroller = true
        scroll.hasHorizontalScroller = true
        scroll.autohidesScrollers = true
        scroll.borderType = .noBorder
        scroll.documentView = view
        scroll.verticalRulerView = LineGutter(textView: view, scrollView: scroll)
        scroll.hasVerticalRuler = true
        context.coordinator.view = view
        apply(to: view, scroll, context)
        view.selectFirstBlank()
        DispatchQueue.main.async {      // selecting a blank must not leave long lines scrolled sideways
            // The start lies left of zero when the gutter is shown, so let the clip view work it out.
            let clip = scroll.contentView
            clip.scroll(to: clip.constrainBoundsRect(NSRect(origin: NSPoint(x: -10_000, y: -10_000), size: clip.bounds.size)).origin)
            scroll.reflectScrolledClipView(scroll.contentView)
        }
        return scroll
    }

    func updateNSView(_ scroll: NSScrollView, context: Context) {
        context.coordinator.parent = self
        guard let view = context.coordinator.view else { return }
        if view.string != text { view.replaceAll(with: text) }
        apply(to: view, scroll, context)
        if context.coordinator.blankRequest != selectBlank {
            context.coordinator.blankRequest = selectBlank
            view.selectNextBlank()
            DispatchQueue.main.async { view.window?.makeFirstResponder(view) }
        }
    }

    private func apply(to view: PythonTextView, _ scroll: NSScrollView, _ context: Context) {
        view.setAccessibilityLabel(label)
        view.isEditable = style.isEditable
        view.onVimMode = onVimMode
        if view.style != style {
            view.style = style
        }
        if scroll.rulersVisible != style.showGutter { scroll.rulersVisible = style.showGutter }
        if view.errorLine != errorLine { view.errorLine = errorLine }
        if view.traceLine != traceLine { view.traceLine = traceLine }
    }

    @MainActor final class Coordinator: NSObject, NSTextViewDelegate {
        var parent: CodeEditor
        weak var view: PythonTextView?
        var blankRequest: Int
        init(_ parent: CodeEditor) { self.parent = parent; blankRequest = parent.selectBlank }

        func textDidChange(_ notification: Notification) {
            guard let view else { return }
            view.highlight()
            if parent.text != view.string { parent.text = view.string }
        }
        func textViewDidChangeSelection(_ notification: Notification) { view?.selectionMoved() }
    }
}

/// Hands scrolling to the page around it when the code itself does not need to scroll.
final class PassthroughScrollView: NSScrollView {
    override func scrollWheel(with event: NSEvent) {
        let content = documentView?.frame.size ?? .zero, visible = contentView.bounds.size
        let vertical = abs(event.scrollingDeltaY) >= abs(event.scrollingDeltaX)
        if vertical ? content.height <= visible.height + 1 : content.width <= visible.width + 1 {
            nextResponder?.scrollWheel(with: event)
        } else { super.scrollWheel(with: event) }
    }
}

final class PythonTextView: NSTextView {
    private var ownedStorage: NSTextStorage?        // a hand-built TextKit 1 stack needs an owner
    private var vim = VimEngine()
    var onVimMode: ((VimEngine.Mode) -> Void)?
    var style = CodeEditor.Style() { didSet { styleChanged(from: oldValue) } }
    var errorLine: Int? { didSet { needsDisplay = true; enclosingScrollView?.verticalRulerView?.needsDisplay = true } }
    var traceLine: Int? {
        didSet {
            needsDisplay = true
            enclosingScrollView?.verticalRulerView?.needsDisplay = true
            if let traceLine, let range = lineRange(traceLine) { scrollRangeToVisible(range) }
        }
    }

    static func make() -> PythonTextView {
        let storage = NSTextStorage(), layout = NSLayoutManager()
        let container = NSTextContainer(size: NSSize(width: CGFloat.greatestFiniteMagnitude, height: .greatestFiniteMagnitude))
        container.widthTracksTextView = false
        storage.addLayoutManager(layout)
        layout.addTextContainer(container)
        let view = PythonTextView(frame: NSRect(x: 0, y: 0, width: 400, height: 200), textContainer: container)
        view.ownedStorage = storage
        view.isHorizontallyResizable = true
        view.isVerticallyResizable = true
        view.maxSize = NSSize(width: CGFloat.greatestFiniteMagnitude, height: .greatestFiniteMagnitude)
        view.autoresizingMask = [.width, .height]
        view.textContainerInset = NSSize(width: 4, height: 8)
        view.isRichText = false
        view.allowsUndo = true
        view.usesFindBar = true
        view.isIncrementalSearchingEnabled = true
        view.clipsToBounds = true
        view.backgroundColor = CodeTheme.background
        view.insertionPointColor = .controlAccentColor
        view.isAutomaticQuoteSubstitutionEnabled = false
        view.isAutomaticDashSubstitutionEnabled = false
        view.isAutomaticTextReplacementEnabled = false
        view.isAutomaticSpellingCorrectionEnabled = false
        view.isContinuousSpellCheckingEnabled = false
        view.isGrammarCheckingEnabled = false
        view.isAutomaticTextCompletionEnabled = false
        view.inlinePredictionType = .no
        return view
    }

    // MARK: Appearance

    private func styleChanged(from old: CodeEditor.Style) {
        if old.vim != style.vim {
            vim = VimEngine()
            onVimMode?(vim.mode)
        }
        highlight()
        needsDisplay = true
    }

    func highlight() {
        guard let storage = textStorage else { return }
        let font = CodeTheme.font(style.fontSize), full = NSRange(location: 0, length: storage.length)
        let paragraph = NSMutableParagraphStyle()
        paragraph.lineHeightMultiple = 1.15
        paragraph.tabStops = []
        paragraph.defaultTabInterval = CGFloat(style.tabWidth) * (" " as NSString).size(withAttributes: [.font: font]).width
        let base: [NSAttributedString.Key: Any] = [.font: font, .foregroundColor: NSColor.textColor, .paragraphStyle: paragraph]
        storage.beginEditing()
        storage.setAttributes(base, range: full)
        for token in PythonHighlighter.tokens(storage.string) where NSMaxRange(token.range) <= storage.length {
            storage.addAttribute(.foregroundColor, value: CodeTheme.color(token.kind), range: token.range)
            if token.kind == .blank { storage.addAttribute(.backgroundColor, value: CodeTheme.blankFill, range: token.range) }
        }
        storage.endEditing()
        typingAttributes = base
        enclosingScrollView?.verticalRulerView?.needsDisplay = true
    }

    func lineRange(_ line: Int) -> NSRange? {
        let ns = string as NSString
        var at = 0
        for _ in 1..<max(1, line) {
            let next = NSMaxRange(ns.lineRange(for: NSRange(location: at, length: 0)))
            if next >= ns.length { return nil }
            at = next
        }
        return ns.lineRange(for: NSRange(location: at, length: 0))
    }

    private func rect(for range: NSRange) -> NSRect? {
        guard let layout = layoutManager, textContainer != nil else { return nil }
        if range.length == 0 && range.location >= (string as NSString).length {
            return layout.extraLineFragmentRect.isEmpty ? (string.isEmpty ? NSRect(x: 0, y: 0, width: 1, height: 18) : nil) : layout.extraLineFragmentRect
        }
        let glyphs = layout.glyphRange(forCharacterRange: range, actualCharacterRange: nil)
        guard glyphs.length > 0 else { return nil }
        return layout.lineFragmentRect(forGlyphAt: glyphs.location, effectiveRange: nil)
            .union(layout.lineFragmentRect(forGlyphAt: NSMaxRange(glyphs) - 1, effectiveRange: nil))
    }

    override func drawBackground(in dirty: NSRect) {
        super.drawBackground(in: dirty)
        func fill(_ range: NSRange, _ color: NSColor, bar: NSColor? = nil) {
            guard var r = rect(for: range) else { return }
            r.origin.y += textContainerOrigin.y
            r.origin.x = 0
            r.size.width = bounds.width
            color.setFill()
            NSBezierPath(rect: r).fill()
            if let bar { bar.setFill(); NSBezierPath(rect: NSRect(x: 0, y: r.minY, width: 3, height: r.height)).fill() }
        }
        if style.isEditable && window?.firstResponder === self && selectedRange().length == 0 {
            fill((string as NSString).lineRange(for: selectedRange()), CodeTheme.activeLine)
        }
        if let errorLine, let range = lineRange(errorLine) { fill(range, CodeTheme.errorLine, bar: .systemRed) }
        if let traceLine, let range = lineRange(traceLine) { fill(range, CodeTheme.traceLine, bar: .systemOrange) }
        if style.showWhitespace { drawWhitespace(in: dirty) }
    }

    private func drawWhitespace(in dirty: NSRect) {
        guard let layout = layoutManager, let container = textContainer else { return }
        let ns = string as NSString, origin = textContainerOrigin
        let visible = layout.characterRange(forGlyphRange: layout.glyphRange(forBoundingRect: dirty, in: container), actualGlyphRange: nil)
        let attributes: [NSAttributedString.Key: Any] = [.font: CodeTheme.font(style.fontSize), .foregroundColor: NSColor.tertiaryLabelColor]
        for i in visible.location..<NSMaxRange(visible) {
            let c = ns.character(at: i)
            guard c == 32 || c == 9 else { continue }
            let glyph = layout.glyphIndexForCharacter(at: i)
            let line = layout.lineFragmentRect(forGlyphAt: glyph, effectiveRange: nil), spot = layout.location(forGlyphAt: glyph)
            ((c == 9 ? "→" : "·") as NSString).draw(at: NSPoint(x: origin.x + line.minX + spot.x, y: origin.y + line.minY), withAttributes: attributes)
        }
    }

    func selectionMoved() {
        needsDisplay = true
        enclosingScrollView?.verticalRulerView?.needsDisplay = true
        guard let layout = layoutManager else { return }
        layout.removeTemporaryAttribute(.backgroundColor, forCharacterRange: NSRange(location: 0, length: (string as NSString).length))
        let caret = selectedRange()
        guard caret.length == 0 else { return }
        for index in [caret.location - 1, caret.location] where index >= 0 {
            if let other = PythonEditing.matchingBracket(in: string, at: index) {
                for i in [index, other] {
                    layout.addTemporaryAttribute(.backgroundColor, value: CodeTheme.bracket, forCharacterRange: NSRange(location: i, length: 1))
                }
                return
            }
        }
    }

    override func becomeFirstResponder() -> Bool { needsDisplay = true; return super.becomeFirstResponder() }
    override func resignFirstResponder() -> Bool { needsDisplay = true; return super.resignFirstResponder() }
    override func viewDidChangeEffectiveAppearance() { super.viewDidChangeEffectiveAppearance(); highlight() }

    // MARK: Editing. Everything goes through shouldChangeText, so undo works.

    @discardableResult func perform(_ edit: PythonEditing.Edit) -> Bool {
        guard isEditable, shouldChangeText(in: edit.range, replacementString: edit.text) else { return false }
        textStorage?.replaceCharacters(in: edit.range, with: edit.text)
        didChangeText()
        setSelectedRange(edit.selection)
        scrollRangeToVisible(edit.selection)
        return true
    }

    func replaceAll(with text: String) {
        let editable = isEditable
        isEditable = true
        perform(.init(range: NSRange(location: 0, length: (string as NSString).length), text: text, selection: NSRange(location: 0, length: 0)))
        isEditable = editable
        selectFirstBlank()
    }

    func selectFirstBlank() {
        let blank = (string as NSString).range(of: "____")
        if blank.location != NSNotFound { setSelectedRange(blank) }
    }
    func selectNextBlank() {
        let ns = string as NSString, from = NSMaxRange(selectedRange())
        var blank = ns.range(of: "____", range: NSRange(location: from, length: ns.length - from))
        if blank.location == NSNotFound { blank = ns.range(of: "____") }
        if blank.location != NSNotFound { setSelectedRange(blank); scrollRangeToVisible(blank) }
    }

    override func insertNewline(_ sender: Any?) {
        perform(PythonEditing.newline(in: string, selection: selectedRange(), width: style.tabWidth))
    }
    override func insertTab(_ sender: Any?) {
        let selection = selectedRange(), ns = string as NSString
        if selection.length > 0 && ns.substring(with: selection) != "____" {
            perform(PythonEditing.indentLines(in: string, selection: selection, width: style.tabWidth))
        } else {
            let column = selection.location - ns.lineRange(for: NSRange(location: selection.location, length: 0)).location
            let spaces = String(repeating: " ", count: style.tabWidth - column % style.tabWidth)
            perform(.init(range: selection, text: spaces, selection: NSRange(location: selection.location + spaces.count, length: 0)))
        }
    }
    override func insertBacktab(_ sender: Any?) {
        perform(PythonEditing.dedentLines(in: string, selection: selectedRange(), width: style.tabWidth))
    }
    @objc func toggleComment(_ sender: Any?) {
        perform(PythonEditing.toggleComment(in: string, selection: selectedRange()))
    }

    private static let pairs: [String: String] = ["(": ")", "[": "]", "{": "}", "\"": "\"", "'": "'"]

    override func insertText(_ value: Any, replacementRange: NSRange) {
        guard let typed = value as? String, typed.count == 1, replacementRange.location == NSNotFound, !hasMarkedText() else {
            return super.insertText(value, replacementRange: replacementRange)
        }
        let ns = string as NSString, selection = selectedRange()
        func character(_ i: Int) -> String { i >= 0 && i < ns.length ? ns.substring(with: NSRange(location: i, length: 1)) : "" }
        let next = character(selection.location), previous = character(selection.location - 1)
        if selection.length == 0 && next == typed && Self.pairs.values.contains(typed) {   // type over the closing one
            return setSelectedRange(NSRange(location: selection.location + 1, length: 0))
        }
        guard let closer = Self.pairs[typed] else { return super.insertText(value, replacementRange: replacementRange) }
        if selection.length > 0 && ns.substring(with: selection) != "____" {
            let inner = ns.substring(with: selection)
            perform(.init(range: selection, text: typed + inner + closer, selection: NSRange(location: selection.location + 1, length: selection.length)))
            return
        }
        let isQuote = typed == closer
        let roomAfter = next.isEmpty || " \n\t)]},:".contains(next)
        let wordBefore = previous == typed || previous.rangeOfCharacter(from: .alphanumerics) != nil && !["f", "r", "b"].contains(previous)
        guard roomAfter && !(isQuote && wordBefore) else { return super.insertText(value, replacementRange: replacementRange) }
        perform(.init(range: selection, text: typed + closer, selection: NSRange(location: selection.location + 1, length: 0)))
    }

    override func deleteBackward(_ sender: Any?) {
        let ns = string as NSString, selection = selectedRange()
        guard selection.length == 0, selection.location > 0 else { return super.deleteBackward(sender) }
        let previous = ns.substring(with: NSRange(location: selection.location - 1, length: 1))
        if selection.location < ns.length, Self.pairs[previous] == ns.substring(with: NSRange(location: selection.location, length: 1)) {
            perform(.init(range: NSRange(location: selection.location - 1, length: 2), text: "", selection: NSRange(location: selection.location - 1, length: 0)))
            return
        }
        let start = ns.lineRange(for: NSRange(location: selection.location, length: 0)).location
        let before = ns.substring(with: NSRange(location: start, length: selection.location - start))
        if !before.isEmpty && before.allSatisfy({ $0 == " " }) {        // one indent level at a time
            let count = (before.count - 1) % style.tabWidth + 1
            perform(.init(range: NSRange(location: selection.location - count, length: count), text: "", selection: NSRange(location: selection.location - count, length: 0)))
            return
        }
        super.deleteBackward(sender)
    }

    // MARK: Vim

    override func keyDown(with event: NSEvent) {
        guard style.vim, isEditable, !event.modifierFlags.contains(.command) else { return super.keyDown(with: event) }
        if event.keyCode == 53 {
            let caret = vim.escape(text: string, caret: selectedRange().location)
            setSelectedRange(NSRange(location: caret, length: 0))
            onVimMode?(vim.mode)
            return
        }
        guard vim.mode == .normal else { return super.keyDown(with: event) }
        if event.modifierFlags.contains(.control) {
            if event.charactersIgnoringModifiers == "r" { undoManager?.redo() } else { super.keyDown(with: event) }
            return
        }
        guard let key = event.characters?.first, !event.modifierFlags.contains(.function) else { return super.keyDown(with: event) }
        vimKey(key == "\r" ? "j" : key == "\u{7F}" ? "h" : key)
    }

    func vimKey(_ key: Character) {
        let result = vim.key(key, text: string, selection: selectedRange())
        if let edit = result.edit { perform(edit) }
        else if let caret = result.caret { setSelectedRange(NSRange(location: caret, length: 0)); scrollRangeToVisible(selectedRange()) }
        if result.undo { undoManager?.undo() }
        onVimMode?(vim.mode)
    }
}

/// Line numbers, with markers for the error line and the debugger line.
final class LineGutter: NSRulerView {
    init(textView: PythonTextView, scrollView: NSScrollView) {
        super.init(scrollView: scrollView, orientation: .verticalRuler)
        clientView = textView
        ruleThickness = 36
        clipsToBounds = true
    }
    @available(*, unavailable) required init(coder: NSCoder) { fatalError("not used") }

    override func draw(_ dirtyRect: NSRect) {
        CodeTheme.gutter.setFill()
        bounds.fill()
        drawHashMarksAndLabels(in: dirtyRect)
    }

    override func drawHashMarksAndLabels(in rect: NSRect) {
        guard let view = clientView as? PythonTextView, let layout = view.layoutManager, let container = view.textContainer else { return }
        let ns = view.string as NSString, offset = convert(NSPoint.zero, from: view).y + view.textContainerOrigin.y
        let current = ns.lineRange(for: view.selectedRange()).location
        let size = max(9, view.style.fontSize - 2)
        func label(_ line: Int, _ fragment: NSRect, active: Bool) {
            let isError = view.errorLine == line, isTrace = view.traceLine == line
            let color: NSColor = isError ? .systemRed : isTrace ? .systemOrange : active ? .labelColor : .secondaryLabelColor
            let text = "\(line)" as NSString
            let attributes: [NSAttributedString.Key: Any] = [
                .font: NSFont.monospacedDigitSystemFont(ofSize: size, weight: isError || isTrace ? .bold : .regular), .foregroundColor: color]
            let s = text.size(withAttributes: attributes)
            text.draw(at: NSPoint(x: ruleThickness - 8 - s.width, y: offset + fragment.midY - s.height / 2), withAttributes: attributes)
        }
        let glyphs = layout.glyphRange(forBoundingRect: view.visibleRect, in: container)
        let first = layout.characterRange(forGlyphRange: glyphs, actualGlyphRange: nil).location
        var line = ns.substring(to: min(first, ns.length)).components(separatedBy: "\n").count
        var at = ns.lineRange(for: NSRange(location: min(first, ns.length), length: 0)).location
        while at < ns.length {
            let fragment = layout.lineFragmentRect(forGlyphAt: layout.glyphIndexForCharacter(at: at), effectiveRange: nil)
            if offset + fragment.minY > bounds.maxY { return }
            label(line, fragment, active: at == current)
            at = NSMaxRange(ns.lineRange(for: NSRange(location: at, length: 0)))
            line += 1
        }
        if ns.length == 0 || ns.character(at: ns.length - 1) == 10 {
            let extra = layout.extraLineFragmentRect
            label(line, extra.isEmpty ? NSRect(x: 0, y: 0, width: 1, height: size * 1.5) : extra, active: current == ns.length)
        }
    }
}
