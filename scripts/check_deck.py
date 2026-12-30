"""Statically check an offline slide deck against the local Wiki."""

import argparse
import re
import sys
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
MAX_VISIBLE_CHARS = 300
VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}
HIDDEN_TAGS = {"script", "style", "template", "head"}
CITATION = re.compile(r"\[Wiki:\s*([^\]]*)\]")
NUMBER = re.compile(r"(?<![\d.])(?:\d{4}-\d{1,2}-\d{1,2}|\d+(?:[.,]\d+)*)(?![\d.])")


@dataclass
class Slide:
    visible_parts: list[str] = field(default_factory=list)
    content_parts: list[str] = field(default_factory=list)


class DeckParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[tuple[str, bool, bool]] = []
        self.slides: list[Slide] = []
        self.errors: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        classes = (attributes.get("class") or "").split()
        is_slide = tag == "section" and "slide" in classes
        if is_slide:
            if any(item[2] for item in self.stack):
                self.errors.append("Nested slides are not allowed")
            self.slides.append(Slide())
        style = (attributes.get("style") or "").lower()
        hidden = (
            tag in HIDDEN_TAGS
            or "hidden" in attributes
            or (attributes.get("aria-hidden") or "").lower() == "true"
            or re.search(r"(?:display\s*:\s*none|visibility\s*:\s*hidden)", style) is not None
            or (tag == "input" and (attributes.get("type") or "").lower() == "hidden")
        )
        if tag not in VOID_TAGS:
            self.stack.append((tag, hidden, is_slide))
        if (is_slide or any(item[2] for item in self.stack)) and tag not in HIDDEN_TAGS:
            for name in ("title", "alt"):
                if attributes.get(name):
                    self.record_data(attributes[name] or "", hidden)
            if tag == "input" and (attributes.get("type") or "").lower() in {"button", "submit", "reset"}:
                self.record_data(attributes.get("value") or "", hidden)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        if tag not in VOID_TAGS:
            self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        if tag in VOID_TAGS:
            self.errors.append(f"Void tag </{tag}> must not have a closing tag")
        elif not self.stack:
            self.errors.append(f"Unexpected closing tag </{tag}>")
        elif self.stack[-1][0] != tag:
            self.errors.append(f"Mismatched closing tag </{tag}>; expected </{self.stack[-1][0]}>")
        else:
            self.stack.pop()

    def handle_data(self, data: str) -> None:
        self.record_data(data)

    def record_data(self, data: str, force_hidden: bool = False) -> None:
        if not self.slides or not any(item[2] for item in self.stack):
            return
        if not any(item[0] in HIDDEN_TAGS for item in self.stack):
            self.slides[-1].content_parts.append(data)
            if not force_hidden and not any(item[1] for item in self.stack):
                self.slides[-1].visible_parts.append(data)


def check_deck(deck: Path, root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    try:
        html = deck.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        return [f"Cannot read deck as UTF-8: {exc}"]

    parser = DeckParser()
    parser.feed(html)
    parser.close()
    errors.extend(parser.errors)
    if parser.stack:
        errors.append("Unclosed tags: " + ", ".join(tag for tag, _, _ in parser.stack))
    if parser.rawdata.strip():
        errors.append("Incomplete HTML markup at end of file")
    if not 8 <= len(parser.slides) <= 15:
        errors.append(f"Expected 8–15 slides; found {len(parser.slides)}")

    wiki_root = (root / "wiki").resolve()
    for number, slide in enumerate(parser.slides, 1):
        text = " ".join(slide.visible_parts)
        citations = CITATION.findall(text)
        if not citations:
            errors.append(f"Slide {number}: missing [Wiki: ...] citation")
        source_texts = []
        for citation in citations:
            paths = [part.strip() for part in re.split(r"[,，;；]", citation)]
            for name in paths:
                relative = Path(name)
                target = (root / relative).resolve()
                if (
                    not name.startswith("wiki/")
                    or relative.is_absolute()
                    or ".." in relative.parts
                    or not target.is_relative_to(wiki_root)
                    or target.suffix.lower() != ".md"
                    or not target.is_file()
                ):
                    errors.append(f"Slide {number}: invalid Wiki citation: {name!r}")
                    continue
                try:
                    source = target.read_text(encoding="utf-8")
                except (OSError, UnicodeError) as exc:
                    errors.append(f"Slide {number}: cannot read {name}: {exc}")
                    continue
                source = re.sub(r"\[raw/[^\]]+\]\([^)]+\)", "", source)
                source = re.sub(r"\]\([^)]+\)", "]", source)
                source_texts.append(source)

        visible = CITATION.sub("", text)
        visible_count = len(re.sub(r"\s+", "", visible))
        if not visible_count:
            errors.append(f"Slide {number}: no visible content")
        if visible_count > MAX_VISIBLE_CHARS:
            errors.append(f"Slide {number}: {visible_count} visible characters exceeds {MAX_VISIBLE_CHARS}")
        source_numbers = {match.group() for source in source_texts for match in NUMBER.finditer(source)}
        all_content = CITATION.sub("", " ".join(slide.content_parts))
        for value in sorted({match.group() for match in NUMBER.finditer(all_content)} - source_numbers):
            errors.append(f"Slide {number}: number {value!r} absent from cited Wiki pages")
    return errors


def main() -> int:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("deck", nargs="?", type=Path, default=ROOT / "topic-chiikawa" / "deck.html")
    args = cli.parse_args()
    errors = check_deck(args.deck)
    if errors:
        for error in errors:
            print(f"FAIL {error}")
        return 1
    print("PASS slide count, Wiki citations, numeric matches, visible text limit, and HTML tag balance")
    return 0


if __name__ == "__main__":
    sys.exit(main())
