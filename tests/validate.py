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
        self.assertIn("Yetişkin: kıskaçlar göğüs altı karın boşluğu", self.html)
        self.assertIn("circle cx=\"137\" cy=\"75\"", self.html)
        for element_id in ("voice-search", "age-filters", "category-filters", "age-note"):
            self.assertIn(f'id="{element_id}"', self.html)
        self.assertIn("const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition", self.html)
        self.assertIn("const crisisCards = {", self.html)
        self.assertIn("const uiLabels = {", self.html)
        self.assertIn("İnsanlık yararına", self.html)
        self.assertIn("voicePrivacy", self.html)
        self.assertIn("localStorage", self.html)
        self.assertIn('byId("voice-search").addEventListener("click"', self.html)
        self.assertIn("words.every(word => content.includes(word))", self.html)
        self.assertIn('value="continuous"', self.html)
        self.assertIn('value="voice"', self.html)
        self.assertIn("İmdat! Buradayım! Kurtarın!", self.html)
        self.assertIn("speechSynthesis.speak(utterance)", self.html)
        self.assertIn('id="audio-volume"', self.html)
        self.assertIn('max="200"', self.html)
        self.assertIn("masterGain.gain.setTargetAtTime(audioVolume / 100", self.html)
        self.assertIn('id="install-app"', self.html)
        self.assertIn('id="personal-notes"', self.html)
        self.assertIn('id="alarm-time"', self.html)
        self.assertIn('id="alarm-mode"', self.html)
        self.assertIn('value="three"', self.html)
        self.assertIn('value="continuous"', self.html)
        self.assertIn('value="60"', self.html)
        self.assertIn("alarm-mode-v1", self.html)
        self.assertIn("beforeinstallprompt", self.html)
        self.assertIn("Notification.requestPermission", self.html)
        self.assertIn('id="test-alarm"', self.html)
        self.assertIn("playAlarmSound", self.html)
        self.assertIn("alarmSoundTimer", self.html)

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

    def test_search_filters_and_voice_result_interactions(self) -> None:
        node = shutil.which("node")
        if node is None:
            self.skipTest("Node.js is unavailable; interaction test skipped")
        app_script = next(
            body for attrs, body in self.parser.scripts
            if attrs.get("type") != "application/ld+json"
        )
        harness = r"""
const assert = require("node:assert/strict");
class Element {
  constructor(id = "") {
    this.id = id; this.children = []; this.attributes = {}; this.listeners = {};
    this.dataset = {}; this.style = {}; this.options = [{}, {}, {}]; this.value = "";
    this.classList = {add(){}, remove(){}, toggle(){}};
  }
  append(...nodes) { this.children.push(...nodes); }
  replaceChildren(...nodes) { this.children = nodes; }
  setAttribute(name, value) { this.attributes[name] = value; }
  addEventListener(name, callback) { this.listeners[name] = callback; }
  remove() {}
  querySelectorAll() { return []; }
}
const elements = new Map();
global.document = {
  documentElement: new Element("html"),
  body: new Element("body"),
  getElementById(id) {
    if (!elements.has(id)) elements.set(id, new Element(id));
    return elements.get(id);
  },
  createElement() { return new Element(); },
  createElementNS() { return new Element(); },
  querySelectorAll() { return []; }
};
Object.defineProperty(globalThis, "navigator", {
  value:{language:"tr-TR"}, configurable:true
});
global.location = {protocol:"file:"};
global.localStorage = {getItem(){return null;}, setItem(){}, removeItem(){}};
global.window = {
  addEventListener(){},
  SpeechRecognition: class {
    constructor() { global.testRecognition = this; }
    start() { if (this.onstart) this.onstart(); }
    stop() { if (this.onend) this.onend(); }
  }
};
"""
        checks = r"""
const byId = id => document.getElementById(id);
assert.ok(byId("cards").children.length >= 25, "all response modules render");
byId("search").value = "mağara";
byId("search").listeners.input({target:byId("search")});
const caveText = byId("cards").children[0].children.at(-1).textContent;
assert.match(caveText, /Son bilinen giriş\/rota/);
assert.match(caveText, /kaya hareketini/);
byId("search").value = "";
byId("search").listeners.input({target:byId("search")});
byId("audio-volume").value = "200";
byId("audio-volume").listeners.input({target:byId("audio-volume")});
assert.equal(byId("audio-volume-value").textContent, "200%",
  "audio slider updates the displayed level");
byId("search").value = "çocuk boğulma";
byId("search").listeners.input({target:byId("search")});
assert.equal(byId("cards").children.length, 1,
  "multiword choking search finds one relevant card; got " +
  JSON.stringify(byId("cards").children.map(card => card.children[1].textContent)));
assert.match(byId("cards").children[0].children[1].textContent, /Heimlich/);
byId("search").value = "";
byId("search").listeners.input({target:byId("search")});
byId("age-filters").children[1].listeners.click();
byId("category-filters").children[4].listeners.click();
byId("search").value = "CPR";
byId("search").listeners.input({target:byId("search")});
assert.ok(byId("cards").children.length > 0, "medical category retains CPR guidance");
assert.ok(byId("cards").children.every(card =>
  card.children.some(child => child.className === "age-guidance")
), "infant-specific cautions accompany age-sensitive cards");
byId("search").value = "";
byId("category-filters").children[0].listeners.click();
byId("voice-search").listeners.click();
testRecognition.onresult({results:[[{transcript:"bomba"}]]});
assert.equal(byId("search").value, "bomba");
assert.equal(byId("cards").children.length, 1, "voice transcript filters relevant card");
assert.match(byId("cards").children[0].children[1].textContent, /Bomba/);
"""
        with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8") as script:
            script.write(harness)
            script.write(app_script)
            script.write(checks)
            script.flush()
            result = subprocess.run(
                [node, script.name],
                check=False,
                capture_output=True,
                text=True,
            )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_all_ten_language_dictionaries(self) -> None:
        blocks = re.split(r"(?m)^\s{6}([a-z]{2}): \{$", self.html.split("const locales = {", 1)[1].split(
            "\n    const uiLabels", 1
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

    def test_crisis_modules_and_filter_labels_cover_all_languages(self) -> None:
        ui_block = self.html.split("const uiLabels = {", 1)[1].split(
            "\n    const crisisCards", 1
        )[0]
        crisis_block = self.html.split("const crisisCards = {", 1)[1].split(
            "\n    const flashLimits", 1
        )[0]
        self.assertEqual(len(re.findall(r"ages:\[", ui_block)), len(LANGUAGES))
        self.assertEqual(len(re.findall(r"categories:\[", ui_block)), len(LANGUAGES))
        self.assertEqual(len(re.findall(r"ageNotes:\[", ui_block)), len(LANGUAGES))
        self.assertIn("Bomba, hava saldırısı ve patlama", crisis_block)
        self.assertIn("Heimlich — çocuk ve yetişkinde boğulma", self.html)
        self.assertIn("digital blackmail", crisis_block.lower())
        self.assertIn("Mağara veya kapalı alanda mahsur kalma", self.html)
        self.assertIn("Ormanda kaybolma", self.html)
        self.assertIn("Açık denizde veya sucul ortamda kaybolma", self.html)
        self.assertIn("Depresyon, panik veya ağır stres", self.html)
        followups = self.html.split("const survivalFollowups = {", 1)[1].split(
            "\n    const caveFollowups", 1
        )[0]
        cave_followups = self.html.split("const caveFollowups = {", 1)[1].split(
            "\n    const riskLabelKeys", 1
        )[0]
        for language in LANGUAGES:
            with self.subTest(survival_language=language):
                self.assertRegex(followups, rf"(?m)^\s+{language}:")
                self.assertRegex(cave_followups, rf"(?m)^\s+{language}:")
        self.assertIn("survivalFollowups[lang]", self.html)
        self.assertIn("caveFollowups[lang]", self.html)
        forest_guidance = (
            "GPS/harita konumunu", "stay on the line", "لا تحرق العشب الرطب",
            "No quemes hierba mojada", "Não queime grama molhada",
            "Не сжигайте мокрую траву", "不要烧湿草", "Kein nasses Gras",
            "Ne brûlez pas d’herbe mouillée", "濡れた草"
        )
        for phrase in forest_guidance:
            with self.subTest(forest_guidance=phrase):
                self.assertIn(phrase, self.html)
        self.assertIn("risk-red", self.html)
        for language in LANGUAGES:
            with self.subTest(language=language):
                self.assertRegex(ui_block, rf"(?m)^\s+{language}:\{{")
                match = re.search(
                    rf"(?ms)^\s+{language}:\[(.*?)\](?:,\n|$)", crisis_block
                )
                self.assertIsNotNone(match, "Missing translated crisis modules")
                self.assertEqual(
                    len(re.findall(r'\["(?:hazards|conflict|safety|medical)"', match.group(1))),
                    9,
                    "Expected nine translated crisis/medical modules",
                )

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
