import difflib

import pytest

import siddur_build.review

NAMES = [*siddur_build.review.BOOKS, siddur_build.review.OUTLINE]


@pytest.fixture(scope="module")
def current():
    return siddur_build.review.files()


@pytest.mark.parametrize("name", NAMES)
def test_every_change_of_the_text_is_reviewed(current, name):
    reviewed = (siddur_build.review.REVIEW / f"{name}.txt").read_text(encoding="utf-8")
    if reviewed != current[name]:
        changes = "\n".join(list(difflib.unified_diff(reviewed.splitlines(), current[name].splitlines(), "reviewed", "now", lineterm="", n=0))[:60])
        pytest.fail(f"the text of {name} changed. If this is intended, run: python3 -m siddur_build.review\n{changes}", pytrace=False)
