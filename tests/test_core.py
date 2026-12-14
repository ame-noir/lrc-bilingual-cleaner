import unittest

from lrc_bilingual_cleaner import clean_line, clean_text


class CleanLineTest(unittest.TestCase):
    def test_chinese_translation_is_stripped(self):
        self.assertEqual(
            clean_line("[00:12.34]被你深深吸引\n"), ("被你深深吸引\n", True)
        )

    def test_japanese_with_kanji_and_kana_is_kept(self):
        line = "[00:12.34]心魅かれてく\n"
        self.assertEqual(clean_line(line), (line, False))

    def test_japanese_katakana_is_kept(self):
        line = "[00:20.00]カタカナの歌\n"
        self.assertEqual(clean_line(line), (line, False))

    def test_english_is_kept(self):
        line = "[00:05.00]Hello from the other side\n"
        self.assertEqual(clean_line(line), (line, False))

    def test_credit_lines_are_kept(self):
        for line in ("[00:01.00]作词：某人\n", "[00:02.00]作曲：某人\n",
                     "[00:03.00]编曲：某人\n"):
            self.assertEqual(clean_line(line), (line, False))

    def test_credit_lines_can_be_stripped_on_request(self):
        self.assertEqual(
            clean_line("[00:01.00]作词：某人\n", strip_credits=True),
            ("作词：某人\n", True),
        )

    def test_metadata_is_untouched(self):
        for line in ("[ti:歌名]\n", "[ar:歌手]\n", "[offset:500]\n"):
            self.assertEqual(clean_line(line), (line, False))

    def test_multiple_timestamps_are_all_removed(self):
        self.assertEqual(
            clean_line("[00:12.34][01:02.00]副歌中文\n"), ("副歌中文\n", True)
        )

    def test_crlf_is_preserved(self):
        self.assertEqual(
            clean_line("[00:12.34]中文行\r\n"), ("中文行\r\n", True)
        )

    def test_line_without_timestamp_is_untouched(self):
        self.assertEqual(clean_line("已经没有时间戳\n"), ("已经没有时间戳\n", False))

    def test_empty_timed_line_is_untouched(self):
        self.assertEqual(clean_line("[00:12.34]\n"), ("[00:12.34]\n", False))


class CleanTextTest(unittest.TestCase):
    def test_bilingual_document(self):
        source = (
            "[ti:示例]\n"
            "[00:01.00]作词：某人\n"
            "[00:12.34]心魅かれてく\n"
            "[00:12.34]被你深深吸引\n"
            "[00:15.00]君と出会ったとき\n"
            "[00:15.00]与你相遇的那一刻\n"
        )
        expected = (
            "[ti:示例]\n"
            "[00:01.00]作词：某人\n"
            "[00:12.34]心魅かれてく\n"
            "被你深深吸引\n"
            "[00:15.00]君と出会ったとき\n"
            "与你相遇的那一刻\n"
        )
        result = clean_text(source)
        self.assertEqual(result.text, expected)
        self.assertEqual(result.stripped_lines, 2)
        self.assertEqual(result.total_lines, 6)

    def test_idempotent(self):
        source = "[00:12.34]中文\n[00:12.34]日本語の行\n"
        once = clean_text(source).text
        self.assertEqual(clean_text(once).text, once)
        self.assertEqual(clean_text(once).stripped_lines, 0)


if __name__ == "__main__":
    unittest.main()
