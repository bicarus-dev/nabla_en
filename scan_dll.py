"""Inventory Japanese text in a game DLL without modifying it or the translation CSVs."""

import argparse
import csv
import hashlib
import re
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

import pefile

from validate_strings import string_offsets, validate_strings

REPORT = Path(__file__).resolve().parent / 'build' / 'dll_audit.csv'
KANA = re.compile(r'[ぁ-ゖァ-ヺー]')
KANJI = re.compile(r'[一-龯々]')


def candidate(text, encoding, raw):
    if not all(c.isprintable() or c in '\r\n\t　\xa0' for c in text):
        return False
    if re.search(r'[가-힣]|sampler2D|ABCDEFGHIJKLMNOPQRSTUVWXYZ', text):
        return False
    kana = len(KANA.findall(text))
    kanji = len(KANJI.findall(text))
    if kana + kanji < 2:
        return False
    if encoding == 'utf-16le':
        # ASCII paths read two bytes at a time often look like unrelated CJK characters.
        if all(32 <= b <= 126 or b in (0, 9, 10, 13) for b in raw):
            return False
        if re.search(r'[^\x20-\x7e\r\n\t\u2000-\u26ff\u3000-\u30ff一-龯\uff01-\uffef]', text):
            return False
        if not kana:
            try:
                text.encode('cp932')
            except UnicodeEncodeError:
                return False
    if not kana and not re.fullmatch(r'[一-龯々]{2,12}', text):
        return False
    return True


def strings(data, encoding):
    # one regex character per code unit keeps byte offsets correct even after surrogate pairs.
    width = 2 if encoding == 'utf-16le' else 1
    if width == 2:
        units = ''.join(map(chr, memoryview(data)[:len(data) // 2 * 2].cast('H')))
    else:
        units = data.decode('latin1')
    for match in re.finditer(r'[^\0]+\0', units):
        start = match.start() * width
        raw = data[start:match.end() * width - width]
        try:
            text = raw.decode(encoding)
        except UnicodeDecodeError:
            continue
        if candidate(text, encoding, raw):
            yield start, raw


def inventory(path, known):
    data = path.read_bytes()
    found = defaultdict(list)
    with pefile.PE(data=data, fast_load=True) as image:
        sections = [section for section in image.sections
                    if section.Name.rstrip(b'\0') in (b'.rdata', b'.data')
                    and not section.IMAGE_SCN_MEM_EXECUTE]
        if not sections:
            raise ValueError(f'{path}: no .rdata or .data sections')
        for section in sections:
            start = section.PointerToRawData
            end = start + section.SizeOfRawData
            if end > len(data) or start % 2:
                raise ValueError(f'{path}: truncated or misaligned data section')
            for encoding in ('cp932', 'utf-16le'):
                for offset, raw in strings(data[start:end], encoding):
                    key = encoding, raw
                    if key not in known:
                        found[key].append(start + offset)

    # check known labels independently of language heuristics, including one-character labels.
    for encoding, raw in known:
        offsets = list(string_offsets(data, encoding, raw))
        if offsets:
            found[encoding, raw] = offsets
    print(f'{path}: SHA-256 {hashlib.sha256(data).hexdigest()}')
    return found


def report_rows(found, known, baseline=None):
    keys = set(found) | set(known)
    if baseline is not None:
        keys.update(baseline)
    for key in sorted(keys):
        encoding, raw = key
        offsets = found.get(key, [])
        status = 'translated' if key in known else 'candidate'
        if not offsets:
            status = 'missing' if key in known else 'removed'
        elif len(offsets) > 1 and key in known:
            status = 'ambiguous'
        elif baseline is not None and key not in baseline and key not in known:
            status = 'new'
        text = raw.decode(encoding)
        if text.lstrip().startswith(('=', '+', '-', '@')):
            text = "'" + text
        yield (status, encoding, len(raw), len(offsets),
               '; '.join(hex(offset) for offset in offsets), text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('dll', type=Path, help='original soundvoltex.dll or its original backup')
    parser.add_argument('--baseline', type=Path, help='previous original DLL for change detection')
    args = parser.parse_args()
    known = {(encoding, source) for _, encoding, source, _ in validate_strings()}
    try:
        found = inventory(args.dll, known)
        baseline = inventory(args.baseline, known) if args.baseline else None
        rows = list(report_rows(found, known, baseline))
        REPORT.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=REPORT.parent) as tmp:
            staged = Path(tmp) / REPORT.name
            with staged.open('w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                writer.writerow(['status', 'encoding', 'bytes', 'occurrences', 'file_offsets', 'japanese'])
                writer.writerows(rows)
            staged.replace(REPORT)
    except (pefile.PEFormatError, OSError, ValueError) as error:
        parser.error(str(error))
    print(', '.join(f'{n} {status}' for status, n in sorted(Counter(r[0] for r in rows).items())))
    print(REPORT)


if __name__ == '__main__':
    main()
