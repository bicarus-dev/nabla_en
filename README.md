# nabla_en

**Knobslop translation project**

Supported version: `2026122101`

## Installation

Set the game to U or A region first.

Close the game and run `nabla_en.exe`. Select the game's `contents` directory
(the one containing `data` and `modules`).

`ifs_hook.dll` from https://github.com/mon/ifs_layeredfs is **required**.

DLL translation is a separate confirmation. Decline to keep just the PNGs.
If you accept, the installer verifies a backup at `modules\soundvoltex.dll.bak`
before replacing `modules\soundvoltex.dll`.

## You missed this text

File a bug.

## Your machine translation sucks

Submit a PR. If you don't know how to do that, file a bug.

## Building

Install Python 3 on Windows with `python` on PATH, then double-click
[build.bat](build.bat). It installs dependencies and builds `build\nabla_en.exe`.
No game files are required.

## Editing translations

Edit the `english` column in the relevant CSV:

- **Textures:** See [translations/](translations/). Use `|` for line breaks.
- **DLL strings:** See [strings/ui.csv](strings/ui.csv). Preserve formatting,
  placeholders and line breaks. Translations must fit the original byte length.

Run `build.bat` again to validate and package your changes.

## Developer tools

After running `build.bat`, open PowerShell in the repository root.
Adjust the example paths and run the commands you need:

```powershell
$python = '.\.venv\Scripts\python.exe'
$contents = 'Z:\nabla\contents'
$dll = "$contents\modules\soundvoltex.dll"

# Audit an original DLL, optionally comparing it with a previous version
& $python scan_dll.py $dll
& $python scan_dll.py $dll --baseline 'Z:\previous\soundvoltex.dll'

# Preview PNGs in build\ or deploy them without changing the DLL
& $python build.py $contents
& $python build.py $contents --deploy
```

Each scan replaces `build\dll_audit.csv`.