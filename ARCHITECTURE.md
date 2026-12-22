# Py150 architecture

Native macOS 14+ app (SwiftUI, AppKit where needed) that teaches Python 3 through the NeetCode 150, one problem a day. Fully offline; the only network feature is an opt-in local Ollama tutor.

```
curriculum_src/*.py ──build_curriculum.py──▶ Resources/Curriculum/*.json ──▶ App bundle
                                                      │
                                   verify_curriculum.py (same harness.py as the app)
```

| Path | Role |
|---|---|
| `Packages/Py150Core` | All logic, no UI. Unit-tested with `swift test`. |
| `App/` | SwiftUI views, the `NSTextView` editor, visualizers. |
| `AppTests/` | Hosted tests: real key presses, layout at several window sizes, colours, editor, all 150 solutions through the app's runner. Run with `scripts/test_app.sh`. |
| `Resources/Python/harness.py` | The one Python runner: tests, scripts, `sys.settrace` tracing. |
| `Resources/Curriculum/` | `01_…18_*.json` (150 problems) + `manifest.json` (Day 1–150). Generated. |
| `Resources/Primer/primer.json`, `Resources/Reference/cheatsheet.json` | Day 0 course and ⌘K reference. Generated. |
| `curriculum_src/` | Human-edited source for all of the above. |

## Services (protocol-driven, in Py150Core)

- `CurriculumStore`: loads and indexes the JSON.
- `PythonLocator`: finds `python3` >= 3.10. Never runs the `/usr/bin/python3` shim unless developer tools exist, because that shim opens an install dialog.
- `PythonRunnerService`: one temp directory per run, payload on stdin, JSON events on stdout.
- `TraceDebuggerService`: same path with `mode: trace`, capped at 500 steps.
- `TracebackTranslator`: Python error to plain English plus a fix.
- `SpacedRepetitionEngine`: SM-2. `PaceEngine`: day number, streak, catch-up.
- `ProgressRepository`: the only code that touches SwiftData. `BackupService`: JSON export and import.
- `VimEngine`: optional Vim keys as a pure state machine.
- `OllamaClient`: off by default, loopback addresses only.

## UI rules

- Use `PaneSplit`, not `HSplitView`, `VSplitView` or `.inspector`. Those demanded more width than the window had, squeezed the sidebar and crashed during layout.
- Lesson menu items are never disabled: a stale disabled state swallows the shortcut.
- Test values must fit in 64 bits; larger integers lose digits between Swift and Python. The verifier checks this.

## Running learner code

1. Swift writes `harness.py` and `solution.py` to a fresh temp directory, deleted afterwards.
2. It starts `python3 -I harness.py` under `sandbox-exec`: no network, no writes outside that directory, no child processes.
3. The payload (code, test spec, tests) goes to stdin. Events come back as nonce-prefixed JSON lines, so a learner's `print` can never be mistaken for a result.
4. On timeout: SIGTERM first (the harness reports which line was stuck and what had been printed), then SIGKILL after 0.5 s.
5. Output is capped twice: 64 KB inside the harness, 4 MB in Swift.

## Test integrity

Expected values are not trusted just because the reference solution produced them. Visible tests have hand-written answers; for hidden tests `build_curriculum.py` computes the answer with the optimal solution and requires the independent brute-force solution to agree on every test it can finish. `verify_curriculum.py` then re-runs everything from the shipped JSON.

## Data

SwiftData store: `~/Library/Application Support/Py150/Py150.store`.
