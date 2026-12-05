"""Unit tests for the learning-log (Lärlogg) helpers in school_data. No HA needed."""

import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "custom_components" / "infomentor"))

import school_data  # noqa: E402


def test_parse_swedish_datetime():
	assert school_data.parse_swedish_datetime("den 4 december 2026 klockan 13:18") == datetime(2026, 12, 4, 13, 18)
	assert school_data.parse_swedish_datetime("30 November 2026 klockan 15:36") == datetime(2026, 11, 30, 15, 36)
	assert school_data.parse_swedish_datetime("den 1 maj 2026") == datetime(2026, 5, 1)
	assert school_data.parse_swedish_datetime("2026-12-04T13:18:00Z") == datetime(2026, 12, 4, 13, 18)
	assert school_data.parse_swedish_datetime("igår") is None
	assert school_data.parse_swedish_datetime(None) is None


def test_html_to_text_keeps_paragraphs():
	html = "<p>Hej alla föräldrar i 2A!</p><p>Läs&nbsp;kapitel 11</p><p><strong>Viktiga datum:</strong></p><ul><li>8/12 Skansen</li></ul>"
	text = school_data.html_to_text(html)
	assert text.splitlines()[0] == "Hej alla föräldrar i 2A!"
	assert "Läs kapitel 11" in text
	assert "• 8/12 Skansen" in text
	assert "\n\n\n" not in text
	assert school_data.html_to_text("<p>" + "a" * 50 + "</p>", 10) == "a" * 9 + "…"


def test_normalize_learnlogs_dedupes_and_sorts():
	raw = [
		{"id": 2, "title": "Månadsbrev November", "groupName": "Fritids", "lastModifiedOn": "den 30 november 2026 klockan 15:36", "text": "<p>Hej</p>"},
		{"id": 1, "title": "Veckobrev v.49", "groupName": "2A", "lastModifiedOn": "den 4 december 2026 klockan 13:18", "text": "<p>Hej 2A</p>", "attachments": [{}]},
		{"id": 1, "title": "Veckobrev v.49", "groupName": "2A", "lastModifiedOn": "den 4 december 2026 klockan 13:18", "text": "<p>Hej 2A</p>", "attachments": [{}]},
		{"title": "no id"},
	]
	posts = school_data.normalize_learnlogs(raw)
	assert [p["id"] for p in posts] == ["1", "2"]
	assert posts[0]["group"] == "2A"
	assert posts[0]["published"] == "2026-12-04T13:18:00"
	assert posts[0]["text"] == "Hej 2A"
	assert posts[0]["attachments"] == 1


def test_new_learnlog_posts():
	posts = [{"id": "3"}, {"id": "2"}]
	assert school_data.new_learnlog_posts(posts, None) == []
	assert school_data.new_learnlog_posts(posts, ["2"]) == [{"id": "3"}]
