import tempfile
import unittest
from pathlib import Path

from check_deck import check_deck


class DeckChecks(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "wiki").mkdir()
        (self.root / "wiki" / "facts.md").write_text("開始於 2020 年，日期 2020-01-03。", encoding="utf-8")
        self.deck = self.root / "deck.html"

    def check(self, slides: list[str], suffix: str = "") -> list[str]:
        self.deck.write_text("<html><body>" + "".join(slides) + suffix + "</body></html>", encoding="utf-8")
        return check_deck(self.deck, self.root)

    def slide(self, content: str = "開始於 2020 年 [Wiki: wiki/facts.md]") -> str:
        return f'<section class="slide">{content}</section>'

    def test_slide_count_boundaries_and_supported_numbers(self) -> None:
        for count in (8, 15):
            self.assertEqual(self.check([self.slide()] * count), [])
        for count in (7, 16):
            self.assertTrue(any("8–15" in error for error in self.check([self.slide()] * count)))

    def test_missing_invalid_and_wrong_page_numbers(self) -> None:
        cases = [
            ("沒有引用", "missing [Wiki"),
            ("[Wiki: wiki/missing.md]", "invalid Wiki citation"),
            ("[Wiki: wiki/../wiki/facts.md]", "invalid Wiki citation"),
            ("年份 2021 [Wiki: wiki/facts.md]", "number '2021'"),
            ("日期 2020-01-04 [Wiki: wiki/facts.md]", "number '2020-01-04'"),
            ('<span hidden>2021</span> [Wiki: wiki/facts.md]', "number '2021'"),
            ('<span title="2021">內容</span> [Wiki: wiki/facts.md]', "number '2021'"),
        ]
        for content, expected in cases:
            with self.subTest(content=content):
                errors = self.check([self.slide(content)] + [self.slide()] * 7)
                self.assertTrue(any(expected in error for error in errors), errors)

    def test_content_limit_hidden_text_and_tag_balance(self) -> None:
        hidden = '<span hidden>' + "字" * 301 + "</span>"
        self.assertEqual(self.check([self.slide("字" * 300 + hidden + "[Wiki: wiki/facts.md]")] * 8), [])
        self.assertTrue(any("exceeds 300" in error for error in self.check([self.slide("字" * 301 + "[Wiki: wiki/facts.md]")] * 8)))
        broken = '<section class="slide"><b>oops</section>' + self.slide() * 7
        self.assertTrue(any("Mismatched closing tag" in error for error in self.check([broken])))


if __name__ == "__main__":
    unittest.main()
