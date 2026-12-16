"""A post that repeats an earlier one is refused before it goes out.

The daily posts converged (owner, 2026-12-16): the same joke twice in sixteen
days, and nine posts in two weeks opening "A useful memory ...". The poster
refused only an exact repeat. The examples are real posts.
"""
import os
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "lib"))
from guardrails import similar_post  # noqa: E402


def _posts(*texts):
    return [{"id": str(i), "text": t} for i, t in enumerate(texts)]


TAKEAWAY = "An AI that remembers your takeaway order could save twenty minutes of pretending to read the rest of the menu."
PACKING = "AI could pack for a holiday using only things you wore last time.\n\nA carry-on bag. A personal attack."


@pytest.mark.parametrize("old,new", [
    (TAKEAWAY, "An AI that remembers your takeaway order could save you twenty minutes of pretending to want something else."),
    ("Human: “Suggest a book for the holiday.”\nAI: “The one you’ve packed for the last three.”",
     "AI could remember what you packed for your last holiday.\n\nThe six unworn outfits would prefer a fresh start."),
    ("A useful memory records not just what you believe, but when to reconsider it. Otherwise, yesterday’s best guess becomes today’s policy.",
     "A useful memory records not just what you believe, but why you believed it. Otherwise, yesterday's guess becomes policy."),
])
def test_the_same_idea_in_other_words_is_found(old, new):
    found = similar_post(new, _posts("Something else entirely about parsers.", old))
    assert found and found["text"] == old


@pytest.mark.parametrize("new", [
    "Human: “Have we seen this film?”\nAI: “The first twenty minutes. Three times.”",
    "PLUR for Python is on PyPI.\n\npip install plur-memory\n\nYour Python agent now shares one memory with Claude Code and Cursor.",
    "Teaching AI to remember birthdays is easy.\n\nTeaching it that “no presents” is not an instruction may take longer.",
])
def test_a_new_idea_passes(new):
    assert similar_post(new, _posts(TAKEAWAY, PACKING)) is None


def test_the_third_post_with_the_same_opening_is_found():
    recent = _posts("AI could remember why you set an alarm.", "AI could remember who borrowed your umbrella.", TAKEAWAY)
    new = "AI could remember everyone's name at a party."
    assert similar_post(new, recent)
    assert similar_post(new, recent[1:]) is None


def test_an_old_opening_does_not_count():
    recent = _posts(*[f"Parser number {i} broke on {w}." for i, w in enumerate(
        "commas quotes tabs emoji dates floats nulls slashes hyphens accents".split())])
    recent = [{"id": "x" + p["id"], "text": f"{w} " + p["text"]} for p, w in zip(recent, "ab cd ef gh ij kl mn op qr st".split())]
    old = _posts("AI could remember your alarm.", "AI could remember your umbrella.")
    assert similar_post("AI could remember everyone's name at a party.", recent + old) is None


def test_the_subject_every_post_shares_does_not_count_in_any_form():
    assert similar_post("Your agent's records broke a parser.", _posts("An agent's record has a witness, says PLUR's memory.")) is None


def test_replies_and_reposts_are_not_compared():
    assert similar_post(TAKEAWAY, _posts("@someone " + TAKEAWAY, "RT @plur_ai: " + TAKEAWAY)) is None


def test_links_and_handles_do_not_make_posts_similar():
    assert similar_post("Parsers fail quietly. https://plur.ai/blog/parsers @plur_ai",
                        _posts("Receipts need a witness. https://plur.ai/blog/parsers @plur_ai")) is None


# ── the poster ───────────────────────────────────────────────────────────────

ENV = {f"PLUR_X_{k}": "v" for k in ("API_KEY", "API_SECRET", "ACCESS_TOKEN", "ACCESS_TOKEN_SECRET")}


def _run(tmp_path, text, flag):
    import x_poster
    f = tmp_path / "post.txt"
    f.write_text(text)

    def get(self, url, **kw):
        if "/tweets" in url:
            return {"data": [{"id": "77", "text": TAKEAWAY}]}
        return {"data": {"username": "plur_ai", "id": "9"}}

    with patch.dict(os.environ, ENV), patch.object(x_poster.XPoster, "_oauth_get", get), \
         patch.object(x_poster.XPoster, "post", return_value={"data": {"id": "123"}}) as post:
        code = x_poster.main(["--account", "plur", flag, str(f), "--state-dir", str(tmp_path)])
    return code, post


SIMILAR = "An AI that remembers your takeaway order saves twenty minutes of pretending to choose."


def test_the_poster_refuses_a_similar_post_and_names_the_old_one(tmp_path, capsys):
    code, post = _run(tmp_path, SIMILAR, "--post-file")
    assert code == 5
    post.assert_not_called()
    assert "status/77" in capsys.readouterr().err


def test_the_poster_posts_a_new_idea(tmp_path):
    code, post = _run(tmp_path, "Receipts need a witness.", "--post-file")
    assert code == 0
    post.assert_called_once()


def test_check_file_never_posts(tmp_path, capsys):
    assert _run(tmp_path, SIMILAR, "--check-file")[0] == 5
    code, post = _run(tmp_path, "Receipts need a witness.", "--check-file")
    assert code == 0
    post.assert_not_called()
    assert "nothing posted" in capsys.readouterr().out
