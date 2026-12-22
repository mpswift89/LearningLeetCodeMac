# Py150

A native macOS app that teaches Python 3 through the NeetCode 150: one problem a day for 150 days, starting from zero. It works offline. Running code needs Python 3.10 or newer; everything else works without it.

## Launch
Needs macOS 14, Xcode 16 or newer, and `xcodegen` (`brew install xcodegen`).

```
scripts/build_app.sh
open build/Build/Products/Debug/Py150.app
```

Or run `xcodegen generate`, open `Py150.xcodeproj` and press ⌘R. If Python is missing, the Today screen shows the install command.

## Shortcuts
| Keys | Action |
|---|---|
| ⌘↩ | Run the visible tests |
| ⇧⌘↩ | Run all tests and check mastery |
| ⇧⌘D | Step through your code |
| ⌘[ and ⌘] | Previous and next debugger step |
| ⌘K | Search and cheat sheet |
| ⌥⌘P | Primer beside the lesson |
| ⌥⌘B | Next blank |
| ⌘/ | Toggle comment |
| ⌘R | Reset to the starter code, after confirming |

## Your data
Progress is stored in `~/Library/Application Support/Py150/Py150.store`. Back it up with File > Export Backup, and restore with File > Import Backup. An import saves the current state to the `Backups` folder next to the store first.

Your code runs in a temporary folder with a time limit and, by default, a sandbox without network access.

The optional AI tutor uses a local Ollama model. It is off by default (Settings > Tutor).

## Checks
```
python3 scripts/build_curriculum.py    # rebuild lessons from curriculum_src/
python3 scripts/verify_curriculum.py   # must report 150/150
scripts/test_app.sh                    # core and app tests
scripts/snapshots.sh 1280x800          # pictures of every screen, with temporary data
```

`ARCHITECTURE.md` explains the code, `docs/AUTHORING.md` the lesson format.
