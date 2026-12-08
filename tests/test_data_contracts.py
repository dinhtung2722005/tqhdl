"""Protect raw parsing, referential checks and ZIP extraction boundaries."""
from io import BytesIO
import zipfile

import pandas as pd
import pytest

from src.data.acquisition import MEMBERS, validate_members
from src.data.quality import audit_tables
from src.data.schema import load_raw


@pytest.fixture
def source_tables(tmp_path):
    directory = tmp_path / "ml-1m"
    directory.mkdir()
    (directory / "ratings.dat").write_text("1::10::4::978300760\n2::11::3::978302109\n", encoding="latin-1")
    (directory / "users.dat").write_text("1::F::1::10::00123\n2::M::25::0::90210\n", encoding="latin-1")
    (directory / "movies.dat").write_text("10::Film A (2000)::Comedy|Drama\n11::Film B (1999)::Drama\n", encoding="latin-1")
    return load_raw(tmp_path)


def expected(tables):
    return {name: len(frame) for name, frame in tables.items()}


def test_raw_loader_preserves_zip_age_codes_and_multigenre(source_tables):
    assert source_tables["users"].loc[0, "zip_code"] == "00123"
    assert source_tables["users"].loc[0, "age"] == 1
    assert source_tables["movies"].loc[0, "genres"] == "Comedy|Drama"
    assert len(source_tables["ratings"]) == 2


def test_clean_relations_preserve_rating_rows(source_tables):
    quality, columns = audit_tables(source_tables, expected(source_tables))
    assert quality["blocking_issue_count"] == 0
    assert quality["join_preserves_rating_rows"]
    assert columns["missing_count"].sum() == 0


def test_orphan_and_duplicate_pairs_are_reported(source_tables):
    source_tables["ratings"] = pd.concat([source_tables["ratings"], source_tables["ratings"].iloc[[0]]], ignore_index=True)
    source_tables["ratings"].loc[1, "movie_id"] = 999
    quality, _ = audit_tables(source_tables, expected(source_tables))
    counts = {row["check"]: row["count"] for row in quality["checks"]}
    assert counts["ratings.orphan_movie"] == 1
    assert counts["ratings.duplicate_user_movie_pair"] == 1
    assert quality["blocking_issue_count"] > 0


def test_bad_age_is_invalid_but_zip_pattern_is_only_warning(source_tables):
    source_tables["users"].loc[0, "age"] = 99
    source_tables["users"].loc[0, "zip_code"] = "ABC"
    quality, _ = audit_tables(source_tables, expected(source_tables))
    checks = {row["check"]: row for row in quality["checks"]}
    assert checks["users.invalid_age_code"]["count"] == 1
    assert checks["users.non_us_zip_pattern"]["severity"] == "warning"


def test_zip_rejects_unexpected_extraction_path():
    buffer = BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for member in MEMBERS:
            archive.writestr(member, "sample")
        archive.writestr("../outside.txt", "bad")
    buffer.seek(0)
    with zipfile.ZipFile(buffer) as archive, pytest.raises(ValueError, match="unexpected"):
        validate_members(archive)


def test_zip_accepts_exact_source_members():
    buffer = BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for member in MEMBERS:
            archive.writestr(member, "sample")
    buffer.seek(0)
    with zipfile.ZipFile(buffer) as archive:
        validate_members(archive)
