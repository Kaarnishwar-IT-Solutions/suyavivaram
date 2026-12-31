"""Standalone HTML rendering through the CLI and library."""
import json
from pathlib import Path

import pytest
from lxml import html

from suyavivaram.cli import main

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


@pytest.mark.parametrize("source,output", [("resume.xml", "cv.html"), ("resume.json", "cv.HTM")])
def test_render_html_examples(tmp_path, source, output):
    out = tmp_path / output
    assert main(["render", str(EXAMPLES / source), "-o", str(out)]) == 0
    content = out.read_text(encoding="utf-8")
    doc = html.fromstring(content)
    assert doc.findtext("body/header/h1") == "Alex Morgan"
    assert doc.xpath("//h2/text()") == [
        "Professional Summary", "Core Competencies", "Key Projects",
        "Professional Experience", "Education", "Languages", "Additional Details",
    ]
    assert "Kubernetes & Docker" in doc.text_content()
    assert "Work preference" in doc.text_content()
    assert "@media print" in doc.findtext("head/style")
    assert not doc.xpath("//script | //link | //@src")


def test_render_html_escapes_text(tmp_path):
    from suyavivaram.render_html import render_html

    data = {
        "name": "A & B </title>",
        "contact": {"profiles": [{"network": "<b>Network</b>"}]},
        "projects": [{"title": "R&D", "description": "A < B",
                      "notes": ["<script>example</script>"]}],
    }
    out = tmp_path / "cv.html"
    assert render_html(data, out) == out
    doc = html.fromstring(out.read_text(encoding="utf-8"))
    assert doc.findtext("body/header/h1") == data["name"]
    assert doc.findtext("body/header/p") == "<b>Network</b>"
    assert doc.findtext(".//article/p") == "A < B"
    assert doc.findtext(".//li") == "<script>example</script>"
    assert not doc.xpath("//b | //script")


def test_render_html_minimal_resume(tmp_path):
    source = tmp_path / "minimal.json"
    source.write_text(json.dumps({"version": "2.0", "name": "பூ"}), encoding="utf-8")
    out = tmp_path / "cv.html"
    assert main(["render", str(source), "-o", str(out)]) == 0
    doc = html.fromstring(out.read_text(encoding="utf-8"))
    assert doc.findtext("body/header/h1") == "பூ"
    assert not doc.xpath("//h2 | //p | //table")
