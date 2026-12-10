"""Local links to the calculator and its results must work without JavaScript or a connection."""
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Markup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = {}
        self.links = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            if attrs["id"] in self.targets:
                raise ValueError("duplicate ID")
            self.targets[attrs["id"]] = attrs
        if tag == "a":
            self.links.append(attrs.get("href", ""))


class ResultNavigationTests(unittest.TestCase):
    def test_visible_link_targets_focusable_results_section(self):
        html = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
        parsed = Markup()
        parsed.feed(html)
        self.assertIn("#allocation-summary", parsed.links)
        self.assertLess(html.index('href="#allocation-summary"'), html.index('id="deposit"'))
        self.assertEqual(parsed.targets["allocation-summary"]["tabindex"], "-1")
        self.assertNotIn("hidden", parsed.targets["allocation-summary"])
    def test_readme_offers_both_online_and_offline(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("https://matt-xyl.github.io/ph-digibank-yield-lab/", readme)
        self.assertIn("(docs/index.html)", readme)

