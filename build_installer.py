"""Build the self-contained Windows release. Run build.bat for automatic setup."""

import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from PyInstaller.archive.readers import CArchiveReader

from build import RENDERERS, TRANSLATIONS, read_translations
from validate_strings import validate_strings


def main():
    validate_strings()
    root = Path(__file__).resolve().parent
    textures = sorted(TRANSLATIONS.rglob('*.csv'))
    missing = set(RENDERERS) - {path.stem for path in textures}
    if missing:
        raise SystemExit(f'Missing PNG translation tables: {", ".join(sorted(missing))}')
    for path in textures:
        if path.stem not in RENDERERS:
            raise SystemExit(f'{path}: missing renderer')
        read_translations(path)

    tables = textures + sorted((root / 'strings').rglob('*.csv'))
    args = [sys.executable, '-m', 'PyInstaller', '--onefile', '--noconfirm',
            '--name', 'nabla_en', '--workpath', 'build/work',
            '--specpath', 'build', '--log-level', 'WARN', '--add-data', f'{root / "LICENSE"};.']
    for path in tables:
        args.extend(['--add-data', f'{path};{path.parent.relative_to(root)}'])
    for package in ('ifstools', 'kbinxml', 'pillow', 'lxml', 'tqdm', 'colorama'):
        args.extend(['--copy-metadata', package])

    # keep the previous release until the frozen app contains the exact validated tables.
    output = root / 'build'
    output.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=output) as tmp:
        subprocess.run([*args, '--distpath', tmp, str(root / 'installer.py')], cwd=root, check=True)
        exe = Path(tmp) / 'nabla_en.exe'
        bundle = CArchiveReader(str(exe))
        embedded = {Path(name) for name in bundle.toc if name.endswith('.csv')}
        if embedded != {path.relative_to(root) for path in tables}:
            raise ValueError('Unexpected CSV inventory in the frozen installer')
        for path in tables:
            if bundle.extract(str(path.relative_to(root))) != path.read_bytes():
                raise ValueError(f'Embedded CSV differs from {path}')
        if any(name.lower().endswith(('.ifs', '.png', 'soundvoltex.dll', 'ifstools.exe'))
               for name in bundle.toc):
            raise ValueError('Unexpected game data or external extractor in the frozen installer')
        exe.replace(output / exe.name)
    print(f'Verified {len(tables)} embedded CSVs.')


if __name__ == '__main__':
    main()
