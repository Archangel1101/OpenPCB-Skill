"""Offline smoke tests. No model, network, third-party libraries or CAD needed."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "openpcb"
sys.path.insert(0, str(SKILL / "scripts"))
from i2c import plan
from start import start


def read(file):
    return json.loads(file.read_text(encoding="utf-8"))


class BoardChecks(unittest.TestCase):
    def setUp(self):
        self.spec = read(SKILL / "assets/i2c-led.json")

    def test_nominal(self):
        design = plan(self.spec)
        self.assertEqual(design["status"], "DRAFT")
        self.assertEqual(design["i2c"]["added_ohm"], 4700)
        self.assertAlmostEqual(design["i2c"]["rise_ns"], 398.23, places=2)
        parts = {p["ref"]: p for p in design["parts"]}
        self.assertEqual(len(parts), 9)
        self.assertEqual(parts["R1"]["value"], "4.7k")
        self.assertEqual(parts["J1"]["symbol"], "Connector_Generic:Conn_01x06")
        self.assertEqual(parts["D1"]["pins"], ["K1", "3V3"])
        self.assertEqual(parts["R3"]["pins"], ["IO1", "K1"])

    def test_speed_changes_selection(self):
        result = plan(dict(self.spec, bus_khz=400))
        self.assertEqual(result["i2c"]["added_ohm"], 3300)
        self.assertLessEqual(result["i2c"]["worst_rise_ns"], 300)

    def test_external_resistors(self):
        result = plan(dict(self.spec, external_pullups_ohm=[4700, 4700]))
        self.assertEqual(result["i2c"]["effective_ohm"], 2350)
        self.assertIsNone(result["i2c"]["added_ohm"])
        self.assertFalse({"R1", "R2"}.intersection(p["ref"] for p in result["parts"]))

    def test_impossible_or_unknown(self):
        for changes in [dict(external_pullups_ohm=[680]), dict(line_pf=400, bus_khz=400),
                        dict(line_pf=0), dict(line_pf=None), dict(external_pullups_ohm=None),
                        dict(rail_v=12), dict(led_channels=True), dict(ports=[]),
                        dict(typo=1), dict(other_requirements=["USB"]), dict(open_questions=["VIN?"])]:
            with self.subTest(changes=changes):
                output = plan(dict(self.spec, **changes))
                self.assertEqual(output["status"], "BLOCKED")
                self.assertFalse(output["parts"])

    def test_reserved_and_shifted_addresses(self):
        for addr in ("0x00", "0x78", "0xD0", "68", None, 68):
            with self.subTest(addr=addr):
                self.spec["ports"][0]["address"] = addr
                self.assertEqual(plan(self.spec)["status"], "BLOCKED")

    def test_single_device(self):
        design = plan(dict(self.spec, ports=self.spec["ports"][:1], led_channels=1))
        self.assertEqual(design["parts"][0]["pins"], ["GND", "3V3", "SCL", "SDA", "IO1"])
        self.assertEqual(len(design["parts"]), 6)

    def test_cli_conflict(self):
        r = subprocess.run([sys.executable, str(SKILL / "scripts/i2c.py"),
                            str(ROOT / "examples/conflict.json")], capture_output=True)
        self.assertEqual(r.returncode, 2)
        self.assertIn("地址冲突", json.loads(r.stdout)["issues"][0])

    def test_bad_file(self):
        r = subprocess.run([sys.executable, str(SKILL / "scripts/i2c.py"),
                            str(ROOT / "README.md")], capture_output=True)
        self.assertEqual(r.returncode, 1)
        self.assertFalse(r.stdout)


class PackageTests(unittest.TestCase):
    def test_create_and_preserve(self):
        with tempfile.TemporaryDirectory() as folder:
            path = start(Path(folder) / "新项目", "Demo", "温湿度板")
            original = path.read_text(encoding="utf-8")
            self.assertIn("温湿度板", original)
            self.assertNotIn("{{", original)
            self.assertEqual(len(re.findall("^## 0[1-8]", original, re.M)), 8)
            with self.assertRaises(FileExistsError):
                start(path.parent, "Demo", "overwrite")
            self.assertEqual(original, path.read_text(encoding="utf-8"))

    def test_relative_links(self):
        for file in ROOT.rglob("*.md"):
            if "work" in file.relative_to(ROOT).parts:
                continue
            for link in re.findall(r"\]\(([^)]+)\)", file.read_text(encoding="utf-8")):
                if "://" not in link:
                    self.assertTrue((file.parent / link.split("#")[0]).exists(), (file, link))

    def test_skill_manifest(self):
        body = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(body.startswith("---\nname: openpcb\ndescription: "))
        self.assertIn("\n---\n", body)
        self.assertIn("$openpcb", (SKILL / "agents/openai.yaml").read_text(encoding="utf-8"))
        cards = read(SKILL / "references/cards.json")
        self.assertEqual(len(cards), len({c["id"] for c in cards}))
        self.assertTrue(all(c["url"].startswith("https://") and c["check"] for c in cards))


if __name__ == "__main__":
    unittest.main()
