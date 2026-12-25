---
name: windows
description: Windows file-system, shell and Python traps that this repository's tests and scripts meet
metadata:
  type: reference
---

# Windows

- `python3` can be the Microsoft Store stub, which exits 49 with "Python was not found".
- Never name a folder `aux`, `con`, `nul`, `prn` or `com1`.
- Creating a symlink needs a privilege; a junction does not. Cover link handling with a junction test
  (`_winapi.CreateJunction`). `os.walk` can enter junctions.
- `Path.write_text` writes CRLF. Check bytes, and edit `.ps1` files as bytes, because they keep CRLF.
- CI keeps the checkout on `D:` and temporary files on `C:`. Test drive-relative paths with `subst`.
- Paths past 260 characters break git in the PowerShell installer tests. Use a short temporary folder.
- Codex runs Windows hooks through `%COMSPEC% /C` with one extra pair of quotes around the command.
- `git` from PowerShell is a launcher that waits for another `git.exe`; stopping it leaves the child running.
- `Path.resolve()` and `Path.exists()` call `self.stat()` on Python 3.10 to 3.12. Patch `Path.stat`, and work out paths
  before you patch.
- An install skips a harness whose tool is absent, so a test that installs one sets `APOTHEM_INCLUDE_ABSENT=1`.
