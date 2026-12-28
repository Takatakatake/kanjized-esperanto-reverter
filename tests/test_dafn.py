"""Protect reviewed assignments and preserve all previous inverse keys."""
import csv
import hashlib
import io
import json
from test_logi_seven import before_logi_seven

from tools.build_reverter_dictionary_from_all_json import to_unicode_esperanto_root

from test_free114 import reviewed
import esperanto_converter as app


DAFN_CASES = (
    ("dafn", "瑞香", "木ᴰᶠ"),
)
CURRENT = app.CURRENT_INVERSE_SOURCE_ID
LEGACY = app.LEGACY_INVERSE_SOURCE_ID


def before_dafn(rows):
    forms = {root: (old, new) for root, old, new in DAFN_CASES}
    before = []
    for row in before_logi_seven(rows):
        root = row["source_root"]
        if root in forms:
            prior, new = forms[root]
            if row["kanji"] == prior:
                assert row["source_line"] == "reverse-alias:20261227"
                continue
            assert row["kanji"] == new
            row = dict(row, kanji=prior)
        before.append(row)
    return sorted(before, key=lambda r: (-len(r["kanji"]), int(r["priority"]), r["kanji"], r["esperanto"]))


def test_assignment_change_and_original_snapshot():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    assert len(rows) == 11415
    old = io.StringIO()
    writer = csv.DictWriter(old, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before_dafn(rows))
    assert hashlib.sha256(old.getvalue().encode()).hexdigest() == "6c176ffbfc33e069ab5db001c3573d4f7ffb27815d4cce4414337a7c488aa1c9"
    meta = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    assert meta["revision"] == "free114-20261229"
    raw = (app.ROOT / meta["dafn_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == meta["dafn_manifest_sha256"]
    manifest = json.loads(raw)
    assert manifest["safe_reverse_aliases"] == {old: root for root, old, _ in DAFN_CASES}
    assert manifest["changes"] == {
        root: {"old": prior, "current": new} for root, prior, new in DAFN_CASES}
    assert manifest["linked_reverse_forms"] == {}
    for root, old_form, new_form in DAFN_CASES:
        if reviewed(CURRENT, old_form, root) != root:
            assert old_form not in meta["reverse_only_aliases"]
            assert meta["reassigned_historical_readings"][old_form]["previous"] == root
        else:
            assert meta["reverse_only_aliases"][old_form] == root
        assert new_form not in meta["reverse_only_aliases"]


def test_editions_and_all_exported_dictionary_formats():
    convert = app.convert_kanji_esperanto_to_alphabet
    for sid, download in [(CURRENT, app.current_effective_download_data), (LEGACY, app.legacy_effective_download_data)]:
        base = app.load_dictionary_source(sid)
        active = app.build_mapping_index_cached(app.effective_mapping_records(sid, base))
        exports = (*app.edition_download_data(sid), download(sid))
        for mapping in [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))) for raw in exports]:
            for ending in ("", "o", "oj", "on", "ojn", "a", "aj", "an", "ajn", "e", "i", "as", "is", "os", "us", "u", "ita"):
                for root, old, new in DAFN_CASES:
                    reading = to_unicode_esperanto_root(root) + ending
                    assert convert(old + ending, mapping) == reviewed(sid, old + ending, reading)
                    assert convert("木ᴰ" + ending, mapping) == ("duri" if sid == CURRENT else "der") + ending
                    if sid == CURRENT:
                        assert convert(new + ending, mapping) == reviewed(sid, new + ending, reading)
                        assert convert("豆ᴰᴿ" + ending, mapping) == "der" + ending
            if sid == CURRENT:
                assert convert("木ᴰᶠo 木ᴰo 瑞香o 豆ᴰᴿo 木ᴳᴵo 木ᴹᶻo", mapping) == "dafno durio dafno dero gnidio mezereo"


def test_leave_custom_owners_untouched():
    custom = app.build_mapping_index_cached((("alia", "木ᴰᶠ", "0"), ("propra", "瑞香", "0")))
    assert app.convert_kanji_esperanto_to_alphabet("木ᴰᶠo 瑞香o", custom) == "aliao proprao"
