import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from build import read_translations, sync_textures
from validate_strings import validate_strings


class ReleaseTests(unittest.TestCase):
    def test_sync_preserves_unlisted_overrides(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            output = root / 'rendered'
            output.mkdir()
            (root / 'custom.png').write_bytes(b'custom')
            (root / 'old.png').write_bytes(b'old')
            sync_textures(output, root, {'old.png'})
            self.assertFalse((root / 'old.png').exists())
            self.assertEqual((root / 'custom.png').read_bytes(), b'custom')

    def test_windows_filename_collision(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'textures.csv'
            with path.open('w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['filename', 'japanese', 'english', 'source_sha256'])
                for name in ('label.png', 'Label.png'):
                    writer.writerow([name, 'original', 'translation', '0' * 64])
            with self.assertRaisesRegex(ValueError, 'duplicate'):
                read_translations(path)

    def test_only_embedded_crlf_is_rejected(self):
        with TemporaryDirectory() as tmp, patch('validate_strings.STRINGS', Path(tmp)):
            path = Path(tmp) / 'ui.csv'
            for newline in ('\n', '\r\n'):
                with path.open('w', newline='') as f:
                    writer = csv.writer(f)
                    writer.writerow(['japanese', 'english', 'encoding'])
                    writer.writerow([f'a{newline}b', f'c{newline}d', 'cp932'])
                if newline == '\n':
                    self.assertEqual(validate_strings()[0][2], b'a\nb')
                else:
                    with self.assertRaisesRegex(SystemExit, 'CRLF'):
                        validate_strings()
