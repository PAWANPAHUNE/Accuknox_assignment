import json
import sqlite3
import sys
from pathlib import Path

import pytest
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import task1_books_api_to_sqlite as t1  # noqa: E402
import task2_scores_chart as t2  # noqa: E402
import task3_csv_to_sqlite as t3  # noqa: E402


class FakeResponse:
    def __init__(self, payload, fail=False):
        self._payload, self._fail = payload, fail

    def raise_for_status(self):
        if self._fail:
            raise requests.HTTPError("boom")

    def json(self):
        return self._payload


# ---------- Task 1 ----------
API_PAYLOAD = {"docs": [
    {"title": "Learning Python", "author_name": ["Mark Lutz", "David Ascher"], "first_publish_year": 1999},
    {"title": "No Author Book"},
    {"author_name": ["Nobody"]},  # no title -> dropped
]}


def test_parse_books_handles_missing_fields_and_drops_untitled():
    books = t1.parse_books(API_PAYLOAD)
    assert books == [
        ("Learning Python", "Mark Lutz, David Ascher", 1999),
        ("No Author Book", "Unknown", None),
    ]


def test_save_books_is_idempotent(tmp_path):
    db = str(tmp_path / "b.db")
    books = t1.parse_books(API_PAYLOAD)
    assert t1.save_books(books, db) == 2
    assert t1.save_books(books, db) == 0  # re-run adds nothing
    assert len(t1.list_books(db)) == 2


def test_list_books_orders_by_year_with_missing_year_last(tmp_path):
    db = str(tmp_path / "b.db")
    t1.save_books(t1.parse_books(API_PAYLOAD), db)
    assert [b[0] for b in t1.list_books(db)] == ["Learning Python", "No Author Book"]


def test_fetch_books_calls_api(monkeypatch):
    seen = {}

    def fake_get(url, params, timeout):
        seen.update(url=url, params=params, timeout=timeout)
        return FakeResponse(API_PAYLOAD)

    monkeypatch.setattr(t1.requests, "get", fake_get)
    assert len(t1.fetch_books("python", 5)) == 2
    assert seen["url"] == t1.API_URL and seen["params"]["limit"] == 5


def test_main_returns_error_code_when_api_down(monkeypatch, capsys):
    def fake_get(*args, **kwargs):
        raise requests.ConnectionError("offline")

    monkeypatch.setattr(t1.requests, "get", fake_get)
    assert t1.main() == 1
    assert "Could not fetch" in capsys.readouterr().err


def test_main_happy_path(monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(t1.requests, "get", lambda *a, **k: FakeResponse(API_PAYLOAD))
    assert t1.main() == 0
    assert "Learning Python" in capsys.readouterr().out


def test_format_table_shows_dash_for_missing_year():
    assert "-" in t1.format_table([("X", "Y", None)]).splitlines()[2]


# ---------- Task 2 ----------
def test_average_score():
    assert t2.average_score([{"name": "a", "score": 80}, {"name": "b", "score": 90}]) == 85


@pytest.mark.parametrize("bad", [[], "nope", [{"name": "a"}], [{"name": "a", "score": "90"}],
                                 [{"name": "a", "score": True}], [5]])
def test_validate_scores_rejects_bad_input(bad):
    with pytest.raises(ValueError):
        t2.validate_scores(bad)


def test_load_scores_from_sample_file():
    records = t2.load_scores()
    assert len(records) == 8 and round(t2.average_score(records), 2) == 78.38


def test_load_scores_from_url(monkeypatch):
    monkeypatch.setattr(t2.requests, "get", lambda *a, **k: FakeResponse([{"name": "a", "score": 1}]))
    assert t2.load_scores("http://x") == [{"name": "a", "score": 1}]


def test_draw_chart_writes_png(tmp_path):
    out = t2.draw_chart(t2.load_scores(), str(tmp_path / "c.png"))
    assert Path(out).stat().st_size > 1000


def test_scores_main_ok_and_error(monkeypatch, tmp_path, capsys):
    monkeypatch.chdir(tmp_path)
    assert t2.main(["prog"]) == 0
    assert "Average score: 78.38" in capsys.readouterr().out
    monkeypatch.setattr(t2.requests, "get", lambda *a, **k: FakeResponse([], fail=False))
    assert t2.main(["prog", "http://x"]) == 1


# ---------- Task 3 ----------
CSV_TEXT = ("name,email\nAsha Rao,asha@example.com\nBad Row,not-an-email\n"
            "Asha Again,ASHA@example.com\n,blank@example.com\nRohan,rohan@example.com\n")


def test_clean_row_normalises_and_rejects():
    assert t3.clean_row({"name": " A ", "email": " X@Y.COM "}) == ("A", "x@y.com")
    assert t3.clean_row({"name": "A", "email": "bad"}) is None
    assert t3.clean_row({"name": "", "email": "a@b.co"}) is None
    assert t3.clean_row({}) is None


def test_import_users_counts_and_dedupes(tmp_path):
    csv_file, db = tmp_path / "u.csv", str(tmp_path / "u.db")
    csv_file.write_text(CSV_TEXT)
    result = t3.import_users(str(csv_file), db)
    assert result == t3.ImportResult(inserted=2, skipped=3)
    assert [u[2] for u in t3.list_users(db)] == ["asha@example.com", "rohan@example.com"]
    assert t3.import_users(str(csv_file), db).inserted == 0  # idempotent


def test_users_main_missing_file(tmp_path, capsys, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert t3.main(["prog", "nope.csv"]) == 1
    assert "Could not read" in capsys.readouterr().err


def test_users_main_ok(tmp_path, capsys, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "u.csv").write_text(CSV_TEXT)
    assert t3.main(["prog", "u.csv"]) == 0
    assert "Inserted 2, skipped 3" in capsys.readouterr().out
