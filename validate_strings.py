"""Check string byte limits without game files: python validate_strings.py"""

import csv
import re
from pathlib import Path

STRINGS = Path(__file__).resolve().parent / 'strings'
FIELDS = re.compile(r'\[[^\]]*\]|</?color[^>]*>|\{\w+\}|%%|%[0-9.]*[dsf]|%|\r|\n')


def string_offsets(data, encoding, source):
    """Yield aligned whole-string matches, including adjacent repeated labels."""
    nul = '\0'.encode(encoding)
    key = nul + source + nul
    index = data.find(key)
    while index >= 0:
        if index % len(nul) == 0:
            yield index + len(nul)
        index = data.find(key, index + 1)


def validate_strings():
    paths = sorted(STRINGS.rglob('*.csv'))
    if not paths:
        raise SystemExit(f'No string CSVs found in {STRINGS}')

    errors = []
    entries = []
    seen = {}
    for path in paths:
        with path.open(encoding='utf-8-sig', newline='') as f:
            reader = csv.reader(f, strict=True)
            if next(reader, None) != ['japanese', 'english', 'encoding']:
                errors.append(f'{path}: expected japanese,english,encoding')
                continue

            # quoted strings can span multiple physical lines.
            line = reader.line_num + 1
            for row in reader:
                location = f'{path}:{line}'
                line = reader.line_num + 1
                if len(row) != 3:
                    errors.append(f'{location}: expected three columns')
                    continue
                original, english, encoding = row
                if '\r' in original or '\r' in english:
                    errors.append(f'{location}: use LF, not CRLF, within DLL strings')
                    continue
                if encoding not in ('cp932', 'utf-16le'):
                    errors.append(f'{location}: unsupported encoding {encoding!r}')
                    continue
                if not original.strip() or not english.strip():
                    errors.append(f'{location}: missing source or translation')
                    continue

                # compare the full encoded strings, including tags and line breaks.
                try:
                    source = original.encode(encoding)
                    translated = english.encode(encoding)
                except UnicodeEncodeError as error:
                    errors.append(f'{location}: {error}')
                    continue
                key = encoding, source
                if key in seen:
                    errors.append(f'{location}: duplicate of {seen[key]}')
                seen[key] = location
                if ('\0' in original or '\0' in english
                        or FIELDS.findall(original) != FIELDS.findall(english)):
                    errors.append(f'{location}: embedded NUL or changed formatting fields')
                excess = len(translated) - len(source)
                if excess > 0:
                    errors.append(f'{location}: {encoding} translation uses {len(translated)} bytes, '
                                  f'limit {len(source)} ({excess} over)')
                entries.append((location, encoding, source, translated))

    if errors:
        raise SystemExit('String validation failed:\n' + '\n'.join(errors))
    if not entries:
        raise SystemExit('No string translations found')
    print(f'Verified byte limits and formatting for {len(entries)} strings')
    return entries


if __name__ == '__main__':
    validate_strings()
