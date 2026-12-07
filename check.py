"""Exercise the documented CLI with a real fixture and targeted edge cases."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def invoke(path):
    return subprocess.run([sys.executable, "-X", "utf8", "app.py", str(path), "--json"], cwd=ROOT,
                          text=True, capture_output=True, encoding="utf-8", timeout=15)


def rejects(payload):
    with TemporaryDirectory() as temporary:
        path = Path(temporary) / "bad.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        result = invoke(path)
        assert result.returncode == 2 and "error:" in result.stderr.lower(), result


sample = invoke("sample.json")
assert sample.returncode == 0, sample.stderr
report = json.loads(sample.stdout)
rejects([])

from core import analyze

assert report["by_surface_m"] == {"boardwalk": 175, "dirt": 300, "gravel": 425}
assert [report["classified_m"], report["conflicted_m"], report["gap_m"]] == [900, 25, 75]
assert [r["length_m"] for r in report["gaps"]] == [25, 50]
assert [r["length_m"] for r in report["overlaps"]] == [25.25, 25]
assert report["overlaps"][0]["surfaces"] == ["gravel"]
assert analyze({"length_m": 10, "segments": []})["gap_m"] == 10
row = {"id": "a", "from_m": 0, "to_m": 10, "surface": "grass"}
rejects({"length_m": 10, "segments": [row, row]})
rejects({"length_m": 10, "segments": [dict(row, to_m=9.0001)]})
rejects({"length_m": 10, "segments": [dict(row, to_m=11)]})

print("Synthetic sample and edge cases passed.")
