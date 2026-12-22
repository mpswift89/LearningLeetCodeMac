# Py150

macOS app teaching Python 3 via the NeetCode 150. Read `ARCHITECTURE.md` first; `docs/AUTHORING.md` before touching curriculum.

## Commands
- Generate project: `xcodegen generate` (`Py150.xcodeproj` is generated from `project.yml`)
- Core tests: `swift test --package-path Packages/Py150Core`
- Build: `xcodebuild -project Py150.xcodeproj -scheme Py150 -destination 'platform=macOS' build`
- All tests: same with `test`
- Curriculum: `python3 scripts/build_curriculum.py && python3 scripts/verify_curriculum.py`

## Rules
- Never edit `Resources/Curriculum/*.json`, `primer.json` or `cheatsheet.json` by hand. Edit `curriculum_src/` and rebuild.
- `verify_curriculum.py` must report 150/150 before anything is called done.
- Problem text is original. Do not paste LeetCode prose.
- The problem list is `curriculum_src/verified_list.json`, checked against LeetCode and NeetCode. Do not change membership.
- `harness.py` is shared by the app and the verifier. Do not fork it.
- No `TODO`, `TBD` or placeholder text in shipped content; the verifier rejects it.
- SwiftData access only through `ProgressRepository`.
- Python in lessons must run on 3.10+.
