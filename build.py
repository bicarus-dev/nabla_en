"""Render translated PNGs. Use --deploy to install through LayeredFS."""

import argparse
import csv
import hashlib
import re
import shutil
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from ifstools import IFS
from PIL import Image

from validate_strings import validate_strings
from renderers import (
    arena_station_ja,
    caution_en,
    cmn_sys_ja,
    event_labels,
    game_hud_ja,
    loading_ja,
    matching_mode_ja,
    mode_credit_ja,
    ms_sel_ja,
    result_ja,
    submonitor_achievement_ja,
    submonitor_ja,
    submonitor_megamix_ja,
    submonitor_myroom_ja,
    total_result_ja,
    ver07_panels,
)

ROOT = Path(__file__).resolve().parent
MOD_PATH = Path('data_mods', 'nabla_en')
TRANSLATIONS = ROOT / 'translations'
RENDERERS = {
    **event_labels.RENDERERS,
    **ver07_panels.RENDERERS,
    'arena_station_ja': arena_station_ja.render,
    'caution_en': caution_en.render,
    'cmn_sys_ja': cmn_sys_ja.render,
    'game_hud_ja': game_hud_ja.render,
    'loading_ja': loading_ja.render,
    'matching_mode_ja': matching_mode_ja.render,
    'mode_credit_ja': mode_credit_ja.render,
    'ms_sel_ja': ms_sel_ja.render,
    'result_ja': result_ja.render,
    'submonitor_achievement_ja': submonitor_achievement_ja.render,
    'submonitor_ja': submonitor_ja.render,
    'submonitor_megamix_ja': submonitor_megamix_ja.render,
    'submonitor_myroom_ja': submonitor_myroom_ja.render,
    'total_result_ja': total_result_ja.render,
}


def read_translations(path):
    rows = {}
    filenames = set()
    with path.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f, strict=True)
        if next(reader, None) != ['filename', 'japanese', 'english', 'source_sha256']:
            raise ValueError(f'{path}: expected filename,japanese,english,source_sha256')
        for row in reader:
            if len(row) != 4:
                raise ValueError(f'{path}:{reader.line_num}: expected four columns')
            filename, original, english, digest = row
            if (filename.casefold() in filenames or Path(filename).name != filename
                    or not filename.endswith('.png') or not original.strip()):
                raise ValueError(f'{path}:{reader.line_num}: invalid or duplicate entry: {filename}')
            if not all(part.strip() for part in english.split('|')):
                raise ValueError(f'{path}:{reader.line_num}: missing translation')
            if not re.fullmatch('[0-9a-fA-F]{64}', digest):
                raise ValueError(f'{path}:{reader.line_num}: invalid source_sha256 for {filename}')
            filenames.add(filename.casefold())
            rows[filename] = (original, english, digest.lower())
    if not rows:
        raise ValueError(f'{path}: empty translation table')
    if path.stem == 'variantgate' and set(rows) != {'variantgate.png'}:
        raise ValueError(f'{path}: expected only variantgate.png')
    return rows


def prepare_textures(contents, work, path, mismatches, *, require_all=False):
    relative = path.relative_to(TRANSLATIONS)
    name = path.stem
    if name not in RENDERERS:
        raise ValueError(f'{relative}: no renderer registered for {name}')
    render = RENDERERS[name]
    rows = read_translations(path)
    scratch = work / 'source' / relative.parent
    scratch.mkdir(parents=True, exist_ok=True)

    if name == 'variantgate':
        png = relative.with_suffix('.png')
        texture_dir = relative.parent
        shutil.copyfile(contents / 'data' / png, scratch / png.name)
        files = {png.name: scratch / png.name}
    else:
        archive = relative.with_suffix('.ifs')
        texture_dir = relative.parent / f'{name}_ifs' / 'tex'
        tex = work / 'source' / texture_dir
        with closing(IFS(str(contents / 'data' / archive), super_disable=True)) as ifs:
            ifs.extract(path=str(tex.parent), progress=False)
        files = {p.name: p for p in tex.glob('*.png')}
        if not files:
            raise ValueError(f'{archive}: no textures extracted')

    jobs = []
    for filename, (original, english, expected) in rows.items():
        if filename not in files:
            if require_all:
                mismatches.append(f'{relative}: missing texture {filename}')
            else:
                print(f'{relative}: skipping absent texture {filename}')
            continue
        source = files[filename]
        actual = hashlib.sha256(source.read_bytes()).hexdigest()
        if actual != expected:
            mismatches.append(f'{relative}: {filename}\n  expected {expected}\n  actual   {actual}')
        elif original != english:
            jobs.append((source, english))
    return texture_dir, rows.keys(), render, jobs


def render_textures(output, render, jobs):
    output.mkdir(parents=True, exist_ok=True)
    for source, english in jobs:
        filename = source.name
        image = render(source, english)
        dest = output / filename
        image.save(dest)
        with Image.open(source) as before, Image.open(dest) as after:
            if before.size != after.size or before.mode != after.mode or not after.getbbox():
                raise ValueError(f'{filename}: invalid size, format or empty image')
            if before.tobytes() == after.tobytes():
                raise ValueError(f'{filename}: rendering did not change the image')


def sync_textures(output, folder, managed):
    if folder.resolve() != folder:
        raise ValueError(f'Refusing to write through a redirected path: {folder}')
    folder.mkdir(parents=True, exist_ok=True)
    files = list(output.glob('*.png'))

    # stage on the destination volume so each replacement is atomic.
    with TemporaryDirectory(dir=folder) as staging:
        for path in files:
            dest = folder / path.name
            staged = Path(staging) / path.name
            shutil.copyfile(path, staged)
            staged.replace(dest)
            if dest.read_bytes() != path.read_bytes():
                raise IOError(f'Failed to verify {dest}')

    # never delete another mod's overrides from a shared folder.
    for name in managed:
        if not (output / name).exists():
            (folder / name).unlink(missing_ok=True)
    print(f'{folder}: verified {len(files)} PNGs')


def render_mod(contents, work, *, require_all=False):
    paths = sorted(TRANSLATIONS.rglob('*.csv'))
    if not paths:
        raise ValueError(f'No translation CSVs found in {TRANSLATIONS}')

    mismatches = []
    folders = [prepare_textures(contents, work, path, mismatches, require_all=require_all)
               for path in paths]
    if mismatches:
        raise SystemExit(f'{len(mismatches)} source PNG(s) changed. Review before building:\n'
                         + '\n'.join(mismatches))
    for folder, _, render, jobs in folders:
        render_textures(work / 'translated' / folder, render, jobs)
    return [(folder, managed) for folder, managed, _, _ in folders]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('contents', type=Path, help='game contents folder containing data')
    parser.add_argument('--deploy', action='store_true', help='sync translated PNGs to data_mods')
    args = parser.parse_args()
    validate_strings()
    contents = args.contents.resolve(strict=True)
    root = contents / MOD_PATH if args.deploy else ROOT / 'build'

    # finish all rendering before changing any installed textures.
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        for folder, managed in render_mod(contents, work):
            sync_textures(work / 'translated' / folder, root / folder, managed)


if __name__ == '__main__':
    main()
