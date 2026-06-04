#!/usr/bin/env python3
from html.parser import HTMLParser
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]

REQUIRED_PAGES = [
    "index.html",
    "index.htm",
    "hakkimizda.htm",
    "urun01.htm",
    "referans.htm",
    "iletisim.htm",
]

REQUIRED_CSS_VARIABLES = [
    "--color-bg",
    "--color-surface",
    "--color-text",
    "--color-muted",
    "--color-primary",
    "--color-primary-dark",
    "--color-accent",
    "--shadow-soft",
    "--shadow-card",
    "--radius-lg",
    "--radius-xl",
    "--container",
]

SPAM_PATTERNS = [
    "fngz",
    "rxpillsonlineuk",
    "wixsite.com/fngz",
    "nieuwwestinthepicture",
    "123fotopaneel",
    "zachtewaren",
    "viagra",
    "cialis",
    "levitra",
    "kamagra",
    "丰胸",
]


class SiteParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
        self.attrs = []
        self.links = []
        self.images = []
        self.title = ""
        self.meta_description = ""
        self.h1_count = 0
        self.current_title = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append(tag)
        self.attrs.append((tag, attrs))
        if tag == "a" and attrs.get("href"):
            self.links.append(attrs["href"])
        if tag == "img":
            self.images.append(attrs)
        if tag == "meta" and attrs.get("name", "").lower() == "description":
            self.meta_description = attrs.get("content", "").strip()
        if tag == "h1":
            self.h1_count += 1
        if tag == "title":
            self.current_title = True

    def handle_endtag(self, tag):
        if tag == "title":
            self.current_title = False

    def handle_data(self, data):
        if self.current_title:
            self.title += data


def read(path):
    return path.read_text(encoding="utf-8")


def parse_html(path):
    parser = SiteParser()
    parser.feed(read(path))
    return parser


def assert_true(condition, message):
    if not condition:
        raise AssertionError(message)


def test_required_files():
    for page in REQUIRED_PAGES:
        assert_true((ROOT / page).exists(), f"Missing required page: {page}")
    assert_true((ROOT / ".nojekyll").exists(), "Missing .nojekyll file for GitHub Pages")
    assert_true((ROOT / "assets/css/style.css").exists(), "Missing central CSS file")
    assert_true((ROOT / "assets/js/main.js").exists(), "Missing central JS file")


def test_html_metadata_and_accessibility():
    for path in sorted(ROOT.glob("*.htm")):
        text = read(path).lower()
        parser = parse_html(path)
        assert_true('<html lang="tr"' in text, f"{path.name} must use html lang=tr")
        assert_true('<meta charset="utf-8">' in text, f"{path.name} must declare UTF-8")
        assert_true("<table" not in text, f"{path.name} must not use layout tables")
        assert_true("<object" not in text and "<embed" not in text and ".swf" not in text, f"{path.name} must not include Flash")
        assert_true(parser.title.strip() and "...." not in parser.title, f"{path.name} needs a meaningful title")
        assert_true(len(parser.meta_description) >= 60, f"{path.name} needs a useful meta description")
        assert_true(parser.h1_count == 1, f"{path.name} must have exactly one h1")
        for image in parser.images:
            assert_true(image.get("alt", "").strip(), f"{path.name} has image without alt")
            src = image.get("src", "")
            is_hero = "hero-product" in image.get("class", "")
            if "logo" not in src.lower() and not is_hero:
                assert_true(image.get("loading") == "lazy", f"{path.name} image {src} should be lazy-loaded")


def test_no_spam_or_suspicious_content():
    for path in sorted(ROOT.glob("*.htm")) + sorted((ROOT / "assets").rglob("*.*")):
        if path.suffix.lower() not in {".htm", ".html", ".css", ".js", ".json"}:
            continue
        text = read(path).lower()
        for pattern in SPAM_PATTERNS:
            assert_true(pattern not in text, f"{path.name} still contains spam pattern: {pattern}")
        assert_true(not re.search(r"[\u4e00-\u9fff]", text), f"{path.name} contains Chinese spam characters")


def test_products_and_old_links():
    product_pages = sorted(path.name for path in ROOT.glob("urun*.htm") if path.name != "urun01.htm")
    assert_true(len(product_pages) >= 35, "Expected recovered product detail pages")
    product_list = read(ROOT / "urun01.htm")
    for page in product_pages:
        detail = read(ROOT / page)
        assert_true(page in product_list, f"Product listing must link {page}")
        assert_true("Teklif Al" in detail, f"{page} must include quote CTA")
        assert_true("product-detail" in detail, f"{page} must use product detail layout")


def test_links_resolve():
    existing = {path.name for path in ROOT.glob("*.htm")}
    for path in sorted(ROOT.glob("*.htm")):
        parser = parse_html(path)
        for href in parser.links:
            if href.startswith(("http://", "https://", "mailto:", "tel:", "#")):
                continue
            target = href.split("#", 1)[0].split("?", 1)[0]
            if target.endswith(".htm"):
                assert_true(target in existing, f"{path.name} links missing page {target}")


def test_css_and_js_contract():
    assert_true((ROOT / "assets/css/style.css").exists(), "Missing central CSS file")
    assert_true((ROOT / "assets/js/main.js").exists(), "Missing central JS file")
    css = read(ROOT / "assets/css/style.css")
    js = read(ROOT / "assets/js/main.js")
    for var_name in REQUIRED_CSS_VARIABLES:
        assert_true(var_name in css, f"Missing CSS variable {var_name}")
    assert_true("@media (prefers-reduced-motion: reduce)" in css, "Missing reduced motion rule")
    assert_true("IntersectionObserver" in js, "Missing scroll reveal IntersectionObserver")
    assert_true("aria-expanded" in js, "Mobile menu must update aria-expanded")
    assert_true("is-scrolled" in js, "Header scroll state class missing")


TESTS = [
    test_required_files,
    test_html_metadata_and_accessibility,
    test_no_spam_or_suspicious_content,
    test_products_and_old_links,
    test_links_resolve,
    test_css_and_js_contract,
]


def main():
    failures = []
    for test in TESTS:
        try:
            test()
        except AssertionError as exc:
            failures.append(f"{test.__name__}: {exc}")
    if failures:
        print("Validation failed:")
        for failure in failures:
            print(f"- {failure}")
        return 1
    print(f"Validation passed: {len(TESTS)} checks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
