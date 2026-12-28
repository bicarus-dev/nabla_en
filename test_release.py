import csv
import hashlib
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from build import read_translations, sync_textures
from installer import install_dll, prepare_dll
from validate_strings import validate_strings


class UpdateTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dll = Path(tmp.name).resolve() / 'soundvoltex.dll'
        self.backup = self.dll.with_suffix('.dll.bak')
        self.original = b'head\0source\0xx\0\0A\0B\0\0\0tail'
        self.previous = self.original.replace(b'source', b'old\0\0\0')
        self.entries = [('test.csv:2', 'utf-16le', b'A\0B\0', b'X\0'),
                        ('test.csv:3', 'cp932', b'source', b'newer')]
        self.dll.write_bytes(self.previous)
        self.backup.write_bytes(self.original)
        patches = patch.multiple('installer', ORIGINAL_SHA256=hashlib.sha256(self.original).hexdigest(),
                                 STRING_START=0, STRING_END=len(self.original))
        patches.start()
        self.addCleanup(patches.stop)

    def test_update_uses_original_and_preserves_backup(self):
        prepared = prepare_dll(self.dll, self.entries)
        install_dll(self.dll, prepared, 2, lambda _: False)
        self.assertEqual(self.dll.read_bytes(), self.previous)
        install_dll(self.dll, prepared, 2, lambda _: True)
        self.assertEqual(self.dll.read_bytes(), b'head\0newer\0\0xx\0\0X\0\0\0\0\0tail')
        self.assertEqual(self.backup.read_bytes(), self.original)
        self.assertIsNone(prepare_dll(self.dll, self.entries))

    def test_rejects_changes_outside_string_slots(self):
        for index in (0, 11, 13, 20, -1):
            with self.subTest(index=index):
                changed = bytearray(self.previous)
                changed[index] ^= 1
                self.dll.write_bytes(changed)
                with self.assertRaisesRegex(ValueError, 'Unsupported'):
                    prepare_dll(self.dll, self.entries)

    def test_rejects_changed_active_file(self):
        prepared = prepare_dll(self.dll, self.entries)
        self.dll.write_bytes(b'unrecognized')
        with self.assertRaisesRegex(OSError, 'active DLL changed'):
            install_dll(self.dll, prepared, 1, lambda _: True)
        with self.assertRaisesRegex(ValueError, 'Unsupported'):
            prepare_dll(self.dll, self.entries)
        self.assertEqual(self.dll.read_bytes(), b'unrecognized')

    def test_requires_verified_backup(self):
        self.backup.unlink()
        with self.assertRaisesRegex(ValueError, 'backup'):
            prepare_dll(self.dll, self.entries)
        self.backup.write_bytes(b'invalid')
        with self.assertRaisesRegex(ValueError, 'backup'):
            prepare_dll(self.dll, self.entries)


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
