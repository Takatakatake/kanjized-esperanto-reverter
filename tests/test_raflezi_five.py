"""Protect reviewed assignments and preserve all previous inverse keys."""
import csv
import hashlib
import io
import json
from test_naft import before_naft

from tools.build_reverter_dictionary_from_all_json import to_unicode_esperanto_root

from test_free114 import reviewed
import esperanto_converter as app


RAFLEZI_FIVE_CASES = (
    ("birg", "虾ᴮ", "蟹ᴮ"),
    ("raflezi", "草ᴿᶠ", "花ᴿ"),
    ("kamemor", "草ᴷᴬᴹ", "果ᴷᴹ"),
    ("simfalang", "猴ˢᴹ", "猿ˢᶠ"),
    ("gibon", "猴ᴳ", "猿ᴳ"),
)
CURRENT = app.CURRENT_INVERSE_SOURCE_ID
LEGACY = app.LEGACY_INVERSE_SOURCE_ID


def before_raflezi_five(rows):
    forms = {root: (old, new) for root, old, new in RAFLEZI_FIVE_CASES}
    before = []
    for row in before_naft(rows):
        root = row["source_root"]
        if root in forms:
            prior, new = forms[root]
            if row["kanji"] == prior:
                assert row["source_line"] == "reverse-alias:20261224"
                continue
            assert row["kanji"] == new
            row = dict(row, kanji=prior)
        before.append(row)
    return sorted(before, key=lambda r: (-len(r["kanji"]), int(r["priority"]), r["kanji"], r["esperanto"]))


def test_assignment_change_and_original_snapshot():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    assert len(rows) == 11530
    old = io.StringIO()
    writer = csv.DictWriter(old, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before_raflezi_five(rows))
    assert hashlib.sha256(old.getvalue().encode()).hexdigest() == "a27a42089e988724e85135f5155831aea552ebf10b0842511c893282d1e6f9bb"
    meta = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    assert meta["revision"] == "flower8-20270101"
    raw = (app.ROOT / meta["raflezi_five_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == meta["raflezi_five_manifest_sha256"]
    manifest = json.loads(raw)
    assert manifest["safe_reverse_aliases"] == {old: root for root, old, _ in RAFLEZI_FIVE_CASES}
    assert manifest["changes"] == {
        root: {"old": prior, "current": new} for root, prior, new in RAFLEZI_FIVE_CASES}
    assert manifest["linked_reverse_forms"] == {}
    for root, old_form, new_form in RAFLEZI_FIVE_CASES:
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
                for root, old, new in RAFLEZI_FIVE_CASES:
                    reading = to_unicode_esperanto_root(root) + ending
                    assert convert(old + ending, mapping) == reviewed(sid, old + ending, reading)
                    if sid == CURRENT:
                        assert convert(new + ending, mapping) == reviewed(sid, new + ending, reading)
            controls = "蟹o 花o 果o 猿o 虾o 猴o 草o 果ᴷo 草ᴷᴬo 草ᴷᴬᴹᴾo 猴ˢo"
            if sid == CURRENT:
                assert convert(controls, mapping) == "krabo floro frukto simio kankro cebo herbo konsekvenco kalao kampanulo sajmirio"
                assert convert("花ᴿ果ᴷᴹ猿ˢᶠ猿ᴳ蟹ᴮ", mapping) == "raflezikamemorsimfalanggibonbirg"
                # Do not consume an unrecognized longer identifier as a valid prefix.
                unknown = "猿ˢᶠᴬo 果ᴷᴹᴬo 花ᴿᴬo 猿ᴳᴬo 蟹ᴮᴬo"
                assert convert(unknown, mapping) == unknown
            else:
                for _, _, new in RAFLEZI_FIVE_CASES:
                    assert convert(new + "o", mapping) == new + "o"


def test_leave_custom_owners_untouched():
    custom = app.build_mapping_index_cached((("alia", "猿ˢᶠ", "0"), ("propra", "果ᴷᴹ", "0")))
    assert app.convert_kanji_esperanto_to_alphabet("猿ˢᶠo 果ᴷᴹo", custom) == "aliao proprao"
