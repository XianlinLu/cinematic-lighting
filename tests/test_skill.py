"""Offline release checks. Run from the repository root with Python 3."""
import copy
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "cinematic-lighting"
SCRIPT = SKILL / "scripts" / "assemble.py"
EXAMPLE = SKILL / "assets" / "ferry.json"


class PackageTests(unittest.TestCase):
    def test_links(self):
        for doc in [ROOT / "README.md", *SKILL.rglob("*.md")]:
            for link in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
                if link.startswith("https://"):
                    continue
                target = (doc.parent / link.split("#")[0]).resolve()
                scope = ROOT if doc.parent == ROOT else SKILL
                self.assertIn(scope, target.parents, link)
                self.assertTrue(target.is_file(), f"{doc.name} -> {link}")

    def test_catalog(self):
        styles = (SKILL / "references/styles.md").read_text(encoding="utf-8")
        techniques = (SKILL / "references/techniques.md").read_text(encoding="utf-8")
        nums = re.findall(r"^\| (\d\d) ", styles, flags=re.M)
        codes = re.findall(r"^\| (L\d\d) ", techniques, flags=re.M)
        self.assertEqual(nums, [f"{i:02}" for i in range(1, 25)])
        self.assertEqual(codes, [f"L{i:02}" for i in range(1, 53)])
        self.assertFalse(set(re.findall(r"L\d\d", styles)) - set(codes))


class AssemblerTests(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads(EXAMPLE.read_text(encoding="utf-8"))

    def run_case(self, ok=True, raw=None):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "输入.json"
            data = raw if raw is not None else json.dumps(self.plan, ensure_ascii=False)
            source.write_text(data, encoding="utf-8")
            done = subprocess.run([sys.executable, str(SCRIPT), str(source)],
                                  cwd=temp, capture_output=True, encoding="utf-8")
            self.assertEqual(source.read_text(encoding="utf-8"), data)
        if ok:
            self.assertEqual(done.returncode, 0, done.stderr)
            return json.loads(done.stdout)["shots"]
        self.assertEqual(done.returncode, 2)
        self.assertFalse(done.stdout)
        self.assertTrue(done.stderr)
        self.assertNotIn("Traceback", done.stderr)

    def test_full_prompts_and_passthrough(self):
        self.plan["shots"][1]["audio"] = {"track": "sync-02"}
        result = self.run_case()
        self.assertEqual(len(result), 3)
        self.assertIn("2.5 秒", result[-1]["prompt"])
        room = self.plan["scenes"]["booth"]
        for src, shot in zip(self.plan["shots"], result):
            for k, v in src.items():
                self.assertEqual(shot[k], v)
            for text in [room["base"], self.plan["grade"], self.plan["texture"],
                         room["states"][src["in"]], src["shot_add"], src["action"]]:
                self.assertIn(text, shot["prompt"])
        self.assertIn(self.plan["shots"][1]["change"], result[1]["prompt"])
        self.assertEqual(result[1]["lighting"]["end_state"], result[2]["lighting"]["start_state"])
        self.assertNotIn(room["states"]["on"], result[2]["prompt"])

    def test_ref_override(self):
        self.plan["scenes"]["booth"]["ref_image"] = "window.png"
        self.plan["shots"][1]["ref_image"] = "reverse.png"
        self.plan["shots"][2]["ref_image"] = None
        a, b, c = self.run_case()
        self.assertIn("window.png", a["prompt"])
        self.assertIn("reverse.png", b["prompt"])
        self.assertNotIn("window.png", b["prompt"])
        self.assertIsNone(c["lighting"]["ref_image"])

    def test_time_and_state_errors(self):
        original = self.plan
        for i, update in [(1, {"start_ms": 2999}), (1, {"start_ms": 3001}),
                          (1, {"end_ms": 3000}), (2, {"in": "on"}),
                          (0, {"out": "unknown"}), (1, {"change": None}),
                          (1, {"id": "A01"}), (1, {"codes": [53]}),
                          (2, {"scene": "missing"}), (0, {"codes": [True]})]:
            with self.subTest(update=update):
                self.plan = copy.deepcopy(original)
                self.plan["shots"][i].update(update)
                self.run_case(False)

    def test_state_on_return_from_another_scene(self):
        self.plan["scenes"]["deck"] = {"base": "船尾", "states": {"day": "日光"}}
        self.plan["shots"][1].update(scene="deck", **{"in": "day", "out": "day"})
        self.run_case(False)
        self.plan["shots"][2].update({"in": "on", "out": "on"})
        self.run_case()

    def test_invalid_json(self):
        for raw in ["{", '{"id":"x","id":"y"}', '{"value":NaN}', '[]']:
            self.run_case(False, raw)


if __name__ == "__main__":
    unittest.main()
