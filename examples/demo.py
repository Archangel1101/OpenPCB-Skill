"""Run the real checker for all eight inputs used by the offline HTML demo."""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent / "skills" / "openpcb"
HTML = HERE / "demo.html"
DATA = re.compile(r'(?<=<script id="cases" type="application/json">).*?(?=</script>)', re.S)


def run_cases():
    spec = json.loads((SKILL / "assets/i2c-led.json").read_text(encoding="utf-8"))
    spec["brief"] = "3.3 V I2C and LED demo. Values and addresses are hypothetical."
    spec["assumptions"] = ["Use the selected matched external pull-ups, 100 pF per line, 3 mA at 0.4 V."]
    results = {}
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "input.json"
        for addr, speed, existing in product(("0x3C", "0x44"), (100, 400), (0, 4700)):
            spec["ports"][1]["address"] = addr
            spec["bus_khz"] = speed
            spec["external_pullups_ohm"] = [existing] if existing else []
            path.write_text(json.dumps(spec), encoding="utf-8")
            proc = subprocess.run([sys.executable, str(SKILL / "scripts/i2c.py"), str(path)],
                                  capture_output=True, timeout=10)
            if proc.returncode not in (0, 2):
                raise RuntimeError(proc.stderr.decode(errors="replace"))
            result = json.loads(proc.stdout)
            key = f"{addr}-{speed}-{existing}"
            if addr == "0x3C":
                if proc.returncode != 2 or not any("地址冲突" in s for s in result["issues"]):
                    raise RuntimeError(f"{key} should flag duplicate addresses")
            elif proc.returncode != 0 or result["status"] != "DRAFT":
                raise RuntimeError(f"{key} should yield a draft")
            results[key] = {k: result[k] for k in ("status", "issues", "i2c") if k in result}
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="Update the embedded results in demo.html")
    args = parser.parse_args()
    cases = run_cases()
    for key, result in cases.items():
        print(key, result["status"], result.get("i2c", {}))
    page = HTML.read_text(encoding="utf-8")
    if len(DATA.findall(page)) != 1:
        raise SystemExit("Expected one data block")
    payload = json.dumps(cases, indent=2, ensure_ascii=False).replace("<", r"\u003c")
    if args.refresh:
        HTML.write_text(DATA.sub(lambda _: "\n" + payload + "\n", page), encoding="utf-8")
    elif cases != json.loads(DATA.search(page)[0]):
        raise SystemExit("Saved results are stale. Inspect the change before using --refresh.")
    else:
        print("All 8 embedded results match i2c.py.")


if __name__ == "__main__":
    main()
