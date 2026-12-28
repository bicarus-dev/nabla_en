"""Generate local PNG overrides and optionally install the translated DLL."""

import argparse
import hashlib
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from build import MOD_PATH, render_mod, sync_textures
from validate_strings import string_offsets, validate_strings

ORIGINAL_SHA256 = '42e1208b0b2f19d2277b0fa22b410ab8ac7a4993719fdeb9f058ab7e5f476263'

STRING_START = 0x8ca000
STRING_END = 0xb4fa00


def translate(original, entries, *, current=None):
    if hashlib.sha256(original).hexdigest() != ORIGINAL_SHA256:
        raise ValueError('Unsupported soundvoltex.dll. Expected the original 2026102700 DLL.')

    # only replace complete, unique, aligned strings in this build's read-only data.
    data = original[STRING_START:STRING_END]
    changes = []
    for location, encoding, source, english in entries:
        nul = '\0'.encode(encoding)
        key = nul + source + nul
        index = data.find(key)
        if index < 0 or index % len(nul) or data.find(key, index + 1) >= 0:
            raise ValueError(f'{location}: missing, unaligned or ambiguous DLL string')
        start = STRING_START + index + len(nul)
        changes.append((start, start + len(source), english))

    result = bytearray(original)
    # only the original string slots may differ, never their terminators or surrounding data.
    restored = bytearray(current) if current is not None else None
    previous_end = 0
    for start, end, english in sorted(changes):
        if start < previous_end or len(english) > end - start:
            raise ValueError(f'Overlapping or oversized string at {start:#x}')
        if restored is not None:
            restored[start:end] = original[start:end]
        result[start:end] = english.ljust(end - start, b'\0')
        previous_end = end
    if current is not None and (len(current) != len(original) or restored != original):
        raise ValueError(compatibility_report(current, entries))
    return bytes(result)


def compatibility_report(current, entries):
    # unknown builds may move their data, so search the whole file for diagnostics only.
    missing = ambiguous = 0
    details = []
    for location, encoding, source, _ in entries:
        count = sum(1 for _ in string_offsets(current, encoding, source))
        if count == 1:
            continue
        if count == 0:
            missing += 1
        else:
            ambiguous += 1
        path, line = location.rsplit(':', 1)
        details.append(f'{Path(path).name}:{line} ({encoding}): {count} matches')

    summary = ('Unsupported soundvoltex.dll. No files changed.\n'
               f'SHA-256: {hashlib.sha256(current).hexdigest()}\n'
               f'{len(entries) - missing - ambiguous} unique, {missing} missing, '
               f'{ambiguous} ambiguous.\nString matches do not establish compatibility.')
    return '\n'.join([summary, *details])


def prepare_dll(dll, entries):
    backup = dll.with_name(dll.name + '.bak')
    for path in (dll, backup):
        if path.resolve() != path:
            raise ValueError(f'Refusing redirected path: {path}')

    current = dll.read_bytes()
    digest = hashlib.sha256(current).hexdigest()
    if digest == ORIGINAL_SHA256:
        if backup.exists() and backup.read_bytes() != current:
            raise ValueError(f'Existing backup does not match the original DLL: {backup}')
        return current, current, translate(current, entries)

    if not backup.exists():
        raise ValueError(compatibility_report(current, entries) +
                         f'\nCannot update without the original DLL backup: {backup}')
    original = backup.read_bytes()
    if hashlib.sha256(original).hexdigest() != ORIGINAL_SHA256:
        raise ValueError(f'Invalid original DLL backup: {backup}')

    translated = translate(original, entries, current=current)
    if current == translated:
        return None
    print('Only translation strings differ from the verified original backup.')
    return current, original, translated


def install_dll(dll, prepared, count, confirm):
    if prepared is None:
        return 'DLL already translated. Original backup verified.'
    current, original, translated = prepared
    backup = dll.with_name(dll.name + '.bak')

    updating = current != original
    action = 'Update the existing translation in' if updating else 'Install the English translation in'
    prompt = (f'{action} {dll} ({count} strings)?\n\n'
              f'The original will be preserved at {backup}.\n'
              'The translated DLL will no longer have a valid digital signature.\n'
              'Close the game before continuing.')
    if not confirm(prompt):
        return 'DLL unchanged.'

    # publish only complete files, and never replace an existing backup.
    with TemporaryDirectory(dir=dll.parent) as tmp:
        staged = Path(tmp) / dll.name
        if not updating and not backup.exists():
            staged.write_bytes(original)
            os.link(staged, backup)
            staged.unlink()
        if backup.read_bytes() != original:
            raise OSError(f'Backup verification failed: {backup}')
        staged.write_bytes(translated)
        if staged.read_bytes() != translated or dll.read_bytes() != current:
            raise OSError('Staged file verification failed or the active DLL changed.')
        staged.replace(dll)
    if dll.read_bytes() != translated:
        raise OSError(f'Failed to verify {dll}. Original preserved at {backup}')
    return f'Installed {count} strings. Original backup: {backup}'


def install(contents, confirm):
    contents = contents.resolve(strict=True)
    entries = validate_strings()
    dll = contents / 'modules' / 'soundvoltex.dll'
    prepared = prepare_dll(dll, entries)
    print('Checking source images and rendering translations...', flush=True)
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        folders = render_mod(contents, work, require_all=True)
        output = work / 'translated'
        count = sum(1 for _ in output.rglob('*.png'))
        for folder, managed in folders:
            sync_textures(output / folder, contents / MOD_PATH / folder, managed)

    print(f'Installed {count} PNGs.', flush=True)
    return install_dll(dll, prepared, len(entries), confirm)


def confirm_install(message):
    print(f'\n{message}\nPress Enter to confirm, or type N to decline [Y/n]: ', end='', flush=True)
    answer = sys.stdin.readline()
    return bool(answer) and answer.rstrip('\r\n').lower() in ('', 'y', 'yes')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('contents', nargs='?', type=Path, help='game contents directory')
    args = parser.parse_args()
    contents = args.contents
    if contents is None:
        from tkinter import Tk, filedialog
        exe_dir = Path(sys.executable).parent
        initial = exe_dir if getattr(sys, 'frozen', False) else Path.cwd()
        if not (initial / 'data').is_dir() or not (initial / 'modules').is_dir():
            initial = Path.cwd()
        window = Tk()
        window.withdraw()
        window.attributes('-topmost', True)
        try:
            folder = filedialog.askdirectory(parent=window, title='Select the SOUND VOLTEX contents folder',
                                            initialdir=str(initial), mustexist=True)
        finally:
            window.destroy()
        if not folder:
            return
        contents = Path(folder)
        if not confirm_install(f'Install English PNGs in {contents / MOD_PATH}?'):
            return

    try:
        print(install(contents, confirm_install))
    except (OSError, ValueError, SystemExit) as error:
        print(error, file=sys.stderr, flush=True)
        raise SystemExit(1) from error
    finally:
        if args.contents is None and sys.stdin.isatty():
            print('\nPress Enter to exit...', end='', flush=True)
            sys.stdin.readline()


if __name__ == '__main__':
    main()
