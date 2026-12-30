"""Check structural and provenance requirements for the local Wiki."""

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parent.parent
WIKI = ROOT / "wiki"
RAW = ROOT / "raw"
LINK = re.compile(r"!?\[([^\]]+)\]\(([^)]+)\)")
RAW_REF = re.compile(r"\[raw/([^\]]+\.md)\]\(([^)]+)\)")
URL = re.compile(r"https?://[^\s）】；]+")
PLACEHOLDER = re.compile(r"\b(?:TODO|TBD|placeholder)\b|待補|佔位", re.I)
NETWORK_MARKER = re.compile(r"<!--\s*(?:web[- ]research|external[- ]source)\b", re.I)
CJK = re.compile(r"[\u3400-\u9fff]")


def lint() -> list[str]:
    errors = []
    pages = sorted(WIKI.rglob("*.md"))
    content = [p for p in pages if p.parent.name in {"sources", "concepts", "entities", "syntheses"}]
    if len(content) < 3:
        errors.append(f"相關 Wiki 頁面少於 3 頁（目前 {len(content)} 頁）")

    for page in pages:
        name = page.relative_to(ROOT).as_posix()
        try:
            text = page.read_text(encoding="utf-8")
        except (UnicodeError, OSError) as exc:
            errors.append(f"{name}: 無法讀取 UTF-8：{exc}")
            continue
        if not CJK.search(text) or "\ufffd" in text:
            errors.append(f"{name}: 中文內容或編碼異常")
        if PLACEHOLDER.search(text):
            errors.append(f"{name}: 包含待補文字")
        if NETWORK_MARKER.search(text):
            errors.append(f"{name}: 包含禁止的外部研究標記")

        refs = list(RAW_REF.finditer(text))
        if not refs:
            errors.append(f"{name}: 缺少原始資料來源錨點")
        allowed_urls = set()
        for ref in refs:
            target = (page.parent / unquote(ref.group(2).split("#", 1)[0])).resolve()
            if target.parent != RAW.resolve() or target.name != ref.group(1) or not target.is_file():
                errors.append(f"{name}: 無效的原始資料錨點 {ref.group(0)}")
                continue
            try:
                allowed_urls.update(URL.findall(target.read_text(encoding="utf-8")))
            except (UnicodeError, OSError) as exc:
                errors.append(f"{name}: 無法讀取來源 {target.name}：{exc}")

        for url in URL.findall(text):
            if url.rstrip("。.,") not in allowed_urls:
                errors.append(f"{name}: 網址不在引用的原始資料中：{url}")
        for match in LINK.finditer(text):
            destination = match.group(2)
            parsed = urlsplit(destination)
            if parsed.scheme or destination.startswith("//"):
                continue
            if parsed.path and not (page.parent / unquote(parsed.path)).is_file():
                errors.append(f"{name}: 連結不存在：{destination}")
        for number, line in enumerate(text.splitlines(), 1):
            without_links = LINK.sub("", line)
            without_urls = URL.sub("", without_links)
            without_hashes = re.sub(r"`[0-9a-f]{7,40}`", "", without_urls)
            if re.search(r"\d", without_hashes) and not RAW_REF.search(line):
                errors.append(f"{name}:{number}: 數字缺少同列原始資料錨點")
    return errors


if __name__ == "__main__":
    failures = lint()
    if failures:
        for failure in failures:
            print(f"FAIL {failure}")
        sys.exit(1)
    print("PASS Wiki 結構、來源錨點、數字、連結與離線標記檢查")
