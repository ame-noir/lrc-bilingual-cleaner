import tempfile
import unittest
from pathlib import Path

from lrc_bilingual_cleaner.cli import decode, main

SAMPLE = "[00:12.34]心魅かれてく\n[00:12.34]被你深深吸引\n"
EXPECTED = "[00:12.34]心魅かれてく\n被你深深吸引\n"


class DecodeTest(unittest.TestCase):
    def test_utf8_bom(self):
        self.assertEqual(decode("中文".encode("utf-8-sig")), "中文")

    def test_gbk(self):
        self.assertEqual(decode("中文歌词".encode("gbk")), "中文歌词")

    def test_utf16(self):
        self.assertEqual(decode("中文歌词".encode("utf-16")), "中文歌词")


class CliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.song = self.dir / "song.lrc"
        self.song.write_text(SAMPLE, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_default_writes_cleaned_copy(self):
        self.assertEqual(main([str(self.song), "-q"]), 0)
        cleaned = self.dir / "song.cleaned.lrc"
        self.assertEqual(cleaned.read_text(encoding="utf-8"), EXPECTED)
        self.assertEqual(self.song.read_text(encoding="utf-8"), SAMPLE)

    def test_in_place(self):
        self.assertEqual(main([str(self.song), "-i", "-q"]), 0)
        self.assertEqual(self.song.read_text(encoding="utf-8"), EXPECTED)

    def test_check_exit_codes(self):
        self.assertEqual(main([str(self.song), "--check", "-q"]), 1)
        main([str(self.song), "-i", "-q"])
        self.assertEqual(main([str(self.song), "--check", "-q"]), 0)

    def test_output_dir(self):
        out = self.dir / "out"
        self.assertEqual(main([str(self.song), "-o", str(out), "-q"]), 0)
        self.assertEqual((out / "song.lrc").read_text(encoding="utf-8"), EXPECTED)


if __name__ == "__main__":
    unittest.main()
