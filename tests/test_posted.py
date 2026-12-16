"""Yesterday's posts per venture, for the daily briefing (owner, 2026-12-16)."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "lib"))
import posted  # noqa: E402

CONFIG = {"timezone": "Europe/Ljubljana", "ledger": "*-a/l.csv",
          "ventures": [{"name": "Acme", "x": ["acme"], "rss": ["u"]}, {"name": "Quiet", "x": ["quiet"]}]}


def _post(at, t="T", channel="X"):
    return {"channel": channel, "title": t, "url": f"https://e.example/{t}", "at": at}


def _sources(x, rss=lambda n: []):
    return {"x": ("X", x), "rss": ("Blog", rss)}


def test_a_post_counts_on_the_owners_local_day():
    x = lambda n: [_post("2026-12-15T23:30:00.000Z", "late"), _post("2026-12-14T23:30:00.000Z", "early")] if n == "acme" else []
    v = posted.collect(CONFIG, "2026-12-15", _sources(x))[0]
    assert [p["title"] for p in v["posts"]] == ["early"]           # 00:30 on the 15th in Ljubljana
    assert v["last"] is None                                       # the late one is the 16th: neither listed nor "last"


def test_a_day_without_posts_names_the_newest_one_before_it():
    v = posted.collect(CONFIG, "2026-12-15", _sources(lambda n: [_post("2026-12-03T10:00:00Z", "a"), _post("2026-12-08T10:00:00Z", "b")]))[1]
    assert v["posts"] == [] and v["last"]["title"] == "b" and v["last"]["day"] == "2026-12-08"


def test_a_source_that_fails_is_named_and_hides_nothing_else():
    def down(n):
        raise OSError("no key")
    v = posted.collect(CONFIG, "2026-12-15", _sources(down, lambda n: [_post("2026-12-15T00:00:00+00:00", "blog", "Blog")]))[0]
    assert [p["title"] for p in v["posts"]] == ["blog"] and v["read"] == ["Blog"]
    assert v["unread"] == [{"channel": "X", "source": "acme", "reason": "OSError: no key"}]


def test_a_title_is_the_first_words_without_links():
    assert posted.title("https://t.co/x\n\nA &amp; B https://t.co/y\nmore") == "A & B"
    assert posted.title("word " * 40).endswith("word…") and len(posted.title("word " * 40)) <= 101


def test_the_blog_feed_is_read(monkeypatch):
    feed = b"<rss><channel><title>B</title><item><title>One</title><link>https://e.example/1/</link><pubDate>Sun, 13 Dec 2026 00:00:00 GMT</pubDate></item></channel></rss>"
    monkeypatch.setattr(posted, "_get", lambda u: feed)
    assert posted.from_rss("u") == [{"channel": "Blog", "title": "One", "url": "https://e.example/1/", "at": "2026-12-13T00:00:00+00:00"}]


def test_the_record_is_named_for_the_morning_and_covers_the_day_before(tmp_path, monkeypatch):
    (tmp_path / posted.FOLDER).mkdir(parents=True)
    (tmp_path / posted.FOLDER / "sources.json").write_text(json.dumps(CONFIG))
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(posted, "collect", lambda c, d: [{"name": "Acme"}])
    assert posted.main(["--day", "2026-12-15"]) == 0
    got = json.loads((tmp_path / posted.FOLDER / "2026-12-16.json").read_text())
    assert got == {"day": "2026-12-15", "ledger": "*-a/l.csv", "ventures": [{"name": "Acme"}]}


def test_the_scheduler_can_start_it():
    assert os.access(Path(posted.__file__), os.X_OK)
