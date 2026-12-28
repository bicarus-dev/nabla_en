import unittest

from scan_dll import report_rows, strings
from validate_strings import string_offsets


class ScannerTests(unittest.TestCase):
    def test_terminated_strings_and_offsets(self):
        for encoding, text in [('cp932', '選曲'), ('utf-16le', 'プレー開始')]:
            with self.subTest(encoding=encoding):
                prefix = ('\0' if encoding == 'cp932' else '\U0001f600\0').encode(encoding)
                raw = text.encode(encoding)
                data = prefix + raw + '\0'.encode(encoding) + raw
                self.assertEqual(list(strings(data, encoding)), [(len(prefix), raw)])

    def test_ascii_assets_are_not_wide_labels(self):
        self.assertEqual(list(strings(b'graphics/ver07/icon_test\0\0', 'utf-16le')), [])

    def test_aligned_adjacent_matches(self):
        raw = '確認'.encode('utf-16le')
        data = '\0確認\0確認\0'.encode('utf-16le')
        self.assertEqual(list(string_offsets(data, 'utf-16le', raw)), [2, 8])
        self.assertEqual(list(string_offsets(b'x' + data, 'utf-16le', raw)), [])

    def test_baseline_compares_text_not_offsets(self):
        def key(text):
            return 'cp932', text.encode('cp932')

        known = {key('決定'), key('戻る'), key('開始')}
        before = {key('選択'): [10], key('旧版'): [20]}
        after = {key('選択'): [100], key('新版'): [110], key('決定'): [120],
                 key('開始'): [130, 140]}
        rows = {row[-1]: row for row in report_rows(after, known, before)}
        self.assertEqual({text: row[0] for text, row in rows.items()}, {
            '決定': 'translated', '戻る': 'missing', '開始': 'ambiguous',
            '選択': 'candidate', '新版': 'new', '旧版': 'removed',
        })
        self.assertEqual(rows['開始'][3], 2)
