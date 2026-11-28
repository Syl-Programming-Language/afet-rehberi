#!/usr/bin/env python3
"""Validate the standalone guide, its translations, and its PWA files."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
LANGUAGES = ("tr", "en", "ar", "es", "pt", "ru", "zh", "de", "fr", "ja")
CANONICAL = "https://syl-programming-language.github.io/afet-rehberi/"


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.scripts: list[tuple[dict[str, str | None], str]] = []
        self._script_attrs: dict[str, str | None] | None = None
        self._script_data: list[str] = []
        self.external_assets: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        if "id" in attributes:
            self.ids.append(str(attributes["id"]))
        if tag == "script":
            self._script_attrs = attributes
            self._script_data = []
            if attributes.get("src"):
                self.external_assets.append(str(attributes["src"]))
        if tag in {"img", "iframe", "audio", "video", "source"} and attributes.get("src"):
            self.external_assets.append(str(attributes["src"]))
        if tag == "link" and attributes.get("rel") == "stylesheet":
            self.external_assets.append(str(attributes.get("href")))

    def handle_data(self, data: str) -> None:
        if self._script_attrs is not None:
            self._script_data.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "script" and self._script_attrs is not None:
            self.scripts.append((self._script_attrs, "".join(self._script_data)))
            self._script_attrs = None


class GuideValidation(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html = INDEX.read_text(encoding="utf-8")
        cls.parser = PageParser()
        cls.parser.feed(cls.html)
        cls.parser.close()

    def test_html_structure_and_inline_assets(self) -> None:
        self.assertIn("<!doctype html>", self.html.lower())
        self.assertIn("<style>", self.html)
        self.assertEqual(len(self.parser.external_assets), 0, self.parser.external_assets)
        self.assertEqual(len(self.parser.ids), len(set(self.parser.ids)), "Duplicate HTML id")
        self.assertEqual(self.html.count('type="application/ld+json"'), 1)
        self.assertIn('name="author" content="Mustafa SOYLU"', self.html)
        self.assertIn(f'<link rel="canonical" href="{CANONICAL}">', self.html)
        self.assertIn(f'"url":"{CANONICAL}"', self.html)
        self.assertEqual(self.html.count('hreflang="'), 11)
        self.assertIn('createElementNS("http://www.w3.org/2000/svg", "svg")', self.html)

    def test_javascript_syntax(self) -> None:
        scripts = [body for attrs, body in self.parser.scripts if attrs.get("type") != "application/ld+json"]
        self.assertTrue(scripts, "No inline JavaScript found")
        node = shutil.which("node")
        if node is None:
            self.skipTest("Node.js is unavailable; inline JavaScript syntax check skipped")
        for body in scripts:
            with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8") as script:
                script.write(body)
                script.flush()
                result = subprocess.run(
                    [node, "--check", script.name],
                    check=False,
                    capture_output=True,
                    text=True,
                )
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_all_ten_language_dictionaries(self) -> None:
        blocks = re.split(r"(?m)^\s{6}([a-z]{2}): \{$", self.html.split("const locales = {", 1)[1].split(
            "\n    const flashLimits", 1
        )[0])
        found: dict[str, str] = {}
        for index in range(1, len(blocks), 2):
            found[blocks[index]] = blocks[index + 1]
        self.assertEqual(set(found), set(LANGUAGES))
        for language, block in found.items():
            with self.subTest(language=language):
                self.assertIn("cards:", block)
                self.assertIn("items:", block)
                self.assertEqual(len(re.findall(r"(?m)^\s{8,}\[\"", block)), 9, "Expected nine response cards")
                self.assertEqual(len(re.findall(r"\"[^\"]+\"", block.split("items:[", 1)[1].split("],", 1)[0])), 11)

    def test_pwa_files_and_offline_cache(self) -> None:
        manifest_path = ROOT / "manifest.json"
        worker_path = ROOT / "sw.js"
        self.assertTrue(manifest_path.is_file())
        self.assertTrue(worker_path.is_file())
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["start_url"], "./")
        self.assertEqual(manifest["scope"], "./")
        self.assertEqual(manifest["display"], "standalone")
        self.assertTrue(manifest["icons"])
        self.assertTrue(manifest["icons"][0]["src"].startswith("data:image/svg+xml,"))
        worker = worker_path.read_text(encoding="utf-8")
        for asset in ('"./"', '"./index.html"', '"./manifest.json"'):
            self.assertIn(asset, worker)
        self.assertIn('register("./sw.js")', self.html)
        self.assertTrue((ROOT / ".github/workflows/pages.yml").is_file())


if __name__ == "__main__":
    unittest.main(verbosity=2)
