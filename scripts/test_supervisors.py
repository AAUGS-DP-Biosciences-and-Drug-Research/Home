"""Checks for the supervisor records. Run: python scripts/test_supervisors.py (no test framework needed)."""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_supervisors as g  # noqa: E402

GOOD = {"name": "Example Person", "slug": "example-person", "unit": "Cell Biology",
        "university": "Example University", "expertise": ["microscopy"], "group": None}


def problem(**changes: object) -> str:
    """The error for a record with these changes; empty when it is accepted."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "example.yaml"
        path.write_text(yaml.safe_dump([{**GOOD, **changes}]), encoding="utf-8")
        try:
            g.load_entries(path)
        except ValueError as error:
            return str(error)
    return ""


def test_a_correct_record_is_accepted() -> None:
    """Optional fields may be empty or absent."""
    assert problem() == ""


def test_a_misspelt_optional_field_is_refused() -> None:
    """The message names the field and the file."""
    assert "example.yaml: unknown field(s): expertize" in problem(expertize=["microscopy"])


def test_a_wrong_kind_of_value_is_refused() -> None:
    """Text in place of a list would be shown one letter per line."""
    assert "expertise must be a list" in problem(expertise="microscopy")
    assert "keywords must be text" in problem(keywords=["a", "b"])


def test_every_saved_record_is_accepted() -> None:
    """The real records follow the rules."""
    assert g.load()


if __name__ == "__main__":
    tests = [f for name, f in sorted(globals().items()) if name.startswith("test_")]
    for test in tests:
        test()
    print(f"{len(tests)} checks passed")
