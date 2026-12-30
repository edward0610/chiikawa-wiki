"""Validate local source metadata, wiki connectivity, and privacy indicators."""

import re
import sys
from collections import Counter, defaultdict, deque
from datetime import date
from pathlib import Path
from urllib.parse import unquote, urlsplit

import wiki_lint


ROOT = Path(__file__).resolve().parent.parent
MARKDOWN_LINK = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
WIKI_LINK = re.compile(r"\[\[([^\]]+)\]\]")
RAW_LINK = re.compile(r"\[raw/([^\]]+\.md)\]\(([^)]+)\)")
EMAIL = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)
PERSONAL = re.compile(
    r"(?:身分證(?:字號)?|身份证(?:号码)?|護照(?:號碼)?|护照(?:号码)?|"
    r"電話|电话|手機|手机|phone|passport|national\s*id)"
    r"\s*[:：]\s*[A-Z0-9+() -]{6,}",
    re.I,
)
TAIWAN_ID = re.compile(r"(?<![A-Z0-9])[A-Z][12]\d{8}(?![A-Z0-9])", re.I)
PHONE = re.compile(r"(?<!\d)(?:\+886[\s-]*9\d{2}[\s-]*\d{3}[\s-]*\d{3}|09\d{2}[\s-]*\d{3}[\s-]*\d{3})(?!\d)")


def read_utf8(path: Path, errors: list[str], root: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        errors.append(f"{path.relative_to(root)}: cannot read UTF-8 ({exc})")
        return ""


def valid_date(value: str) -> bool:
    try:
        return date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def headings(text: str) -> set[str]:
    result: set[str] = set()
    counts: Counter[str] = Counter()
    for heading in re.findall(r"(?m)^#{1,6}\s+(.+?)\s*#*\s*$", text):
        heading = re.sub(r"[^\w\u3400-\u9fff\s-]", "", heading.lower())
        slug = re.sub(r"\s+", "-", heading.strip())
        count = counts[slug]
        counts[slug] += 1
        result.add(f"{slug}-{count}" if count else slug)
    return result


def check(root: Path) -> dict[str, list[str]]:
    root = root.resolve()
    raw_dir, wiki_dir = root / "raw", root / "wiki"
    results: dict[str, list[str]] = {
        "AGENTS length": [],
        "raw metadata and count": [],
        "raw/source one-to-one mapping": [],
        "index and internal links": [],
        "wiki links": [],
        "wiki reachability": [],
        "raw privacy indicators": [],
    }

    agents = read_utf8(root / "AGENTS.md", results["AGENTS length"], root)
    if len(agents) > 12000:
        results["AGENTS length"].append(f"AGENTS.md: {len(agents)} characters exceeds 12000")

    raw_files = sorted(raw_dir.glob("*.md"))
    if len(raw_files) < 5:
        results["raw metadata and count"].append(f"raw: expected at least 5 sources, found {len(raw_files)}")
    for path in raw_files:
        text = read_utf8(path, results["raw metadata and count"], root)
        url_match = re.search(r"(?m)^-\s*完整 URL：\s*(\S+)\s*$", text)
        date_match = re.search(r"(?m)^-\s*實際抓取日期：\s*(\d{4}-\d{2}-\d{2})\s*$", text)
        if not url_match or urlsplit(url_match.group(1)).scheme not in {"https", "http"} or not urlsplit(url_match.group(1)).netloc:
            results["raw metadata and count"].append(f"{path.name}: missing or invalid URL")
        if not date_match or not valid_date(date_match.group(1)):
            results["raw metadata and count"].append(f"{path.name}: missing or invalid fetch date")
    for path in sorted(p for p in raw_dir.rglob("*") if p.is_file()):
        text = read_utf8(path, results["raw privacy indicators"], root)
        if EMAIL.search(text):
            results["raw privacy indicators"].append(f"{path.name}: possible email")
        if PERSONAL.search(text) or TAIWAN_ID.search(text) or PHONE.search(text):
            results["raw privacy indicators"].append(f"{path.name}: possible labeled personal identifier")

    notes = sorted((wiki_dir / "sources").glob("*.md"))
    raw_set = {path.resolve() for path in raw_files}
    mapping: Counter[Path] = Counter()
    for note in notes:
        text = read_utf8(note, results["raw/source one-to-one mapping"], root)
        targets = set()
        for label, destination in RAW_LINK.findall(text):
            target = (note.parent / unquote(destination.split("#", 1)[0])).resolve()
            if target not in raw_set or target.name != label:
                results["raw/source one-to-one mapping"].append(f"{note.name}: invalid raw link {label}")
            else:
                targets.add(target)
        if len(targets) != 1:
            results["raw/source one-to-one mapping"].append(f"{note.name}: expected exactly one raw source, found {len(targets)}")
        mapping.update(targets)
    for raw in raw_files:
        if mapping[raw.resolve()] != 1:
            results["raw/source one-to-one mapping"].append(
                f"{raw.name}: referenced by {mapping[raw.resolve()]} source notes"
            )

    pages = sorted(wiki_dir.rglob("*.md"))
    page_set = {p.resolve() for p in pages}
    contents = {p.resolve(): read_utf8(p, results["index and internal links"], root) for p in pages}
    index = (wiki_dir / "index.md").resolve()
    if index not in page_set:
        results["index and internal links"].append("wiki/index.md is missing")
    edges: dict[Path, set[Path]] = defaultdict(set)

    for page, text in contents.items():
        for destination in MARKDOWN_LINK.findall(text):
            parts = urlsplit(destination.strip())
            if parts.scheme or destination.startswith("//"):
                continue
            target = (page.parent / unquote(parts.path)).resolve() if parts.path else page
            if not target.is_file():
                results["index and internal links"].append(f"{page.relative_to(root)}: broken link {destination}")
            elif target in page_set:
                edges[page].add(target)
                if parts.fragment and unquote(parts.fragment) not in headings(contents[target]):
                    results["index and internal links"].append(f"{page.relative_to(root)}: missing section in {destination}")
        for destination in WIKI_LINK.findall(text):
            target_text = destination.split("|", 1)[0]
            name, separator, fragment = target_text.partition("#")
            name = name.strip()
            if not name and not separator:
                results["wiki links"].append(f"{page.relative_to(root)}: empty wiki link")
                continue
            filename = name if name.endswith(".md") else name + ".md"
            candidates = ({page} if not name else
                          {(page.parent / filename).resolve(), (wiki_dir / filename).resolve()} & page_set)
            if not candidates and "/" not in name and "\\" not in name:
                candidates = {p for p in page_set if p.stem == name}
            if len(candidates) != 1:
                results["wiki links"].append(f"{page.relative_to(root)}: broken or ambiguous wiki link [[{destination}]]")
            else:
                edges[page].update(candidates)
                target = next(iter(candidates))
                if separator and (not fragment or unquote(fragment) not in headings(contents[target])):
                    results["wiki links"].append(f"{page.relative_to(root)}: missing section in [[{destination}]]")

    reached: set[Path] = set()
    queue = deque([index] if index in page_set else [])
    while queue:
        current = queue.popleft()
        if current not in reached:
            reached.add(current)
            queue.extend(edges[current] - reached)
    for page in sorted(page_set - reached):
        results["wiki reachability"].append(f"{page.relative_to(root)}: unreachable from wiki/index.md")
    return results


def main() -> int:
    results = check(ROOT)
    results["existing Wiki lint"] = wiki_lint.lint()
    for name, errors in results.items():
        print(f"{'FAIL' if errors else 'PASS'} {name}")
        for error in errors:
            print(f"  {error}")
    return int(any(results.values()))


if __name__ == "__main__":
    sys.exit(main())
