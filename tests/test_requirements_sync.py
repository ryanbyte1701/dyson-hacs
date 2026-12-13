"""requirements.txt must mirror manifest.json so Dependabot watches the real pin."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_requirements_txt_matches_manifest():
    manifest = json.loads(
        (ROOT / "custom_components" / "dyson_local" / "manifest.json").read_text()
    )
    lines = [
        line.strip()
        for line in (ROOT / "requirements.txt").read_text().splitlines()
        if line.strip() and not line.startswith("#")
    ]
    assert sorted(lines) == sorted(manifest["requirements"])
