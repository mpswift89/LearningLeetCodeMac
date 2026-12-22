# Authoring the curriculum

Edit `curriculum_src/cNN_<category>.py`, then run `python3 scripts/build_curriculum.py NN` (one category) and `python3 scripts/verify_curriculum.py --partial`. Before finishing, run both with no arguments.

## `problem(id, …)` fields

| Field | Meaning |
|---|---|
| `mins`, `pre` | Minutes; prerequisites. A numeric string is a problem ID and must be an earlier day |
| `badge`, `tool`, `warm`, `swift` | Python tool of the day: name, text, runnable warm-up, optional Swift comparison |
| `desc`, `cons`, `quiz` | Original statement; constraints; `[question, CORRECT, wrong…, rationale]`. Choices are shuffled at build time, so never write "option A" |
| `hints` | Three strings: intuition (no code), blueprint, pseudocode. Hint 4 is the annotated solution |
| `brute`, `slow` | Independent simpler solution and why it is slower |
| `best` | Optimal solution. `«answer¦nudge»` marks a blank in Guided mode |
| `idiom`, `time`, `space`, `big`, `wrong`, `take` | Debrief: comparison, complexity, three wrong pairs, flashcard |
| `vis` | Two or three `(args, expected, why)`, with `expected` worked out by hand |
| `hid` | Five to ten `(name, args)`; `args` may be a Python expression string for large inputs (`random` is seeded) |
| `params`, `returns`, `compare` | Harness codecs, below |
| `kind`, `cls`, `encode`, `decode`, `names`, `method` | For class-design and round-trip problems |

`@viz(id, title)` functions run the real algorithm and call `v(caption, panel, …)` once per frame. Captions say why the step happens. Panels: `arr mp st stack queue heap var calls ll grid tree ntree graph ivs bits` (see `dsl.py`).

## Harness protocol

stdin: `{mode: test|script|trace, nonce, code, spec, tests, maxSteps, maxOutput}`. stdout: one `nonce + JSON` line per event: `start`, `result`, `trace`, `script`, `loadError`, `timeout`, `done`.

- `spec.kind`: `function`, `design` (args = `[operations, arguments]`), `roundtrip` (`decode(encode(x))` on fresh objects)
- `params` codecs: `json list lists cycleList tree treeNode randomList graph`
- `returns` codecs: `json list tree nodeVal randomList graph arg0` (`arg0` grades the mutated first argument)
- `compare`: `exact unordered unorderedDeep float topological alien palindrome`

Whole-number floats are stored as `argsExpr`, because a JSON reader may turn `2.0` into `2`. Large answers are stored as a hash plus a preview.
