import json
from copy import deepcopy
from pathlib import Path

import pytest

import importer_multi

ROOT = Path(__file__).resolve().parent.parent


def _record():
    empty = {"years": "", "semesters": "", "details": ""}
    return {"scholarship": {
        "basic_info": {
            "title": "Example Scholarship",
            "duration": {
                "undergraduate": {"years": "4", "semesters": "", "details": ""},
                "masters": {"years": "2", "semesters": "", "details": ""},
                "phd": dict(empty),
                "general_info": "varies by level",
            },
            "scholarships_available": {"per_program": {
                "undergraduate": "10", "masters": "5", "phd": ""}},
        },
        "benefits": {"financial_coverage": {"monthly_allowance": {
            "undergraduate": "800", "masters": "1000", "phd": "",
            "payment_schedule": "monthly", "conditions": []}}},
        "eligibility": {
            "academic": {"minimum_gpa": {"undergraduate": "3.0", "masters": "3.2",
                                         "phd": "", "scale": "4.0"}},
            "age": {"minimum": {"undergraduate": "17", "masters": "20", "phd": ""},
                    "maximum": {"undergraduate": "25", "masters": "35", "phd": ""}},
        },
        "application": {"required_documents": {"program_specific": {
            "undergraduate": ["high school certificate"],
            "masters": ["bachelor's degree"], "phd": []}}},
    }}


def test_program_view_keeps_only_that_program():
    original = _record()
    snapshot = deepcopy(original)

    masters = importer_multi.create_program_specific_json(original, "masters")["scholarship"]

    assert masters["basic_info"]["duration"] == {
        "masters": {"years": "2", "semesters": "", "details": ""},
        "general_info": "varies by level"}
    assert masters["benefits"]["financial_coverage"]["monthly_allowance"]["masters"] == "1000"
    assert "undergraduate" not in masters["eligibility"]["academic"]["minimum_gpa"]
    assert masters["application"]["required_documents"]["program_specific"] == {
        "masters": ["bachelor's degree"]}
    assert original == snapshot  # the input record isn't modified


def test_multi_program_file_is_split_per_program(tmp_path):
    source = tmp_path / "raw"
    source.mkdir()
    (source / "example.json").write_text(json.dumps(_record()), encoding="utf-8")

    importer_multi.process_scholarship_files(source)

    out = tmp_path / "processed_scholarships"
    assert (out / "undergraduate" / "example_undergraduate.json").exists()
    assert (out / "masters" / "example_masters.json").exists()
    assert not any((out / "phd").iterdir())  # PhD isn't offered


def test_committed_records_are_valid_json():
    files = [f for f in ROOT.glob("scholarships/*/*.json") if "structure" not in f.name]
    assert len(files) > 400
    for f in files:
        data = json.loads(f.read_text(encoding="utf-8"))
        assert "scholarship" in data, f.name


def test_clean_html_keeps_article_and_drops_scripts():
    pytest.importorskip("bs4")
    from main import ScholarshipScraper

    scraper = ScholarshipScraper.__new__(ScholarshipScraper)  # no API key needed
    html = ("<html><nav>menu</nav><script>track()</script>"
            "<article><h1>Grant</h1><p>Deadline: May</p></article><footer>f</footer></html>")

    cleaned = scraper.clean_html(html)

    assert "Deadline: May" in cleaned
    assert "track()" not in cleaned and "menu" not in cleaned
