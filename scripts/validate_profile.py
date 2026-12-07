#!/usr/bin/env python3
"""Validate GitHub README asset references, generated SVGs, and data consistency."""

import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from generate_stats import render_languages, render_stats


ROOT = Path(__file__).resolve().parents[1]
NS = {"svg": "http://www.w3.org/2000/svg"}


def validate():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    # GitHub sanitizes README heading IDs with this prefix. Plain hashes do not
    # reliably scroll on the profile page, even when the Markdown looks correct.
    heading_ids = {
        "user-content-" + re.sub(r"[^\w -]", "", heading.lower()).replace(" ", "-")
        for heading in re.findall(r"^#{1,6} (.+)$", readme, re.M)
    }
    for target in re.findall(r'href="#([^"]+)"', readme):
        assert target in heading_ids, f"Broken GitHub profile navigation: #{target}"
    paths = re.findall(r'(?:src|srcset)="(\./[^"]+)"', readme)
    paths += re.findall(r"\]\((\./[^)]+)\)", readme)
    for path in paths:
        assert (ROOT / path).is_file(), f"Missing README asset: {path}"
    for path in sorted((ROOT / "assets").glob("*.svg")):
        data = path.read_text(encoding="utf-8")
        root = ET.fromstring(data)
        assert root.tag == f"{{{NS['svg']}}}svg", f"Not an SVG: {path}"
        assert "viewBox" in root.attrib, f"No responsive viewBox: {path}"
        assert not re.search(r"awaiting|placeholder|ready to be generated|Something went wrong", data, re.I), path
        assert root.find(".//svg:script", NS) is None, f"Unsafe SVG script: {path}"
        assert root.find(".//svg:foreignObject", NS) is None, f"Unsupported embedded HTML: {path}"
    for name in ("snake-dark.svg", "snake-light.svg"):
        data = (ROOT / "assets" / name).read_text()
        assert len(data) > 2000 and "@keyframes" in data, f"Snake is not animated: {name}"
    header = ET.parse(ROOT / "assets/header.svg")
    assert header.find(".//svg:animate", NS) is not None, "Header animation missing"
    metrics = json.loads((ROOT / "assets/metrics.json").read_text())
    assert (ROOT / "assets/stats.svg").read_text() == render_stats(metrics), "Stats snapshot mismatch"
    assert (ROOT / "assets/top-langs.svg").read_text() == render_languages(metrics), "Language snapshot mismatch"
    assert metrics["repositories"] > 0, "No public repositories fetched"
    assert sum(metrics["language_bytes"].values()) > 0, "No real language data fetched"
    assert not re.search(r"robotics|uavs?|mavros|aksantara", readme, re.I), "Excluded profile content"
    print(f"Validated {len(paths)} local image references, all SVGs, animations, and API snapshot.")


if __name__ == "__main__":
    validate()
