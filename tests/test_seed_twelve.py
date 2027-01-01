"""Protect reviewed assignments and preserve all previous inverse keys."""
import csv
import hashlib
import io
import json
from test_formi_nine import before_formi_nine

from tools.build_reverter_dictionary_from_all_json import to_unicode_esperanto_root

from test_free114 import reviewed
import esperanto_converter as app


SEED_TWELVE_CASES = (
    ("koturn", "鸟ᴷᴼᵀ", "野鸡ᴷ"),
    ("pronom", "代ᴾ", "代名"),
    ("unison", "同ᵁ", "同声"),
    ("cinamom", "木ᶜᴺ", "桂ᶜ"),
    ("agrikultur", "农ᴬᴷ", "农耕"),
    ("anagir", "木ᴬᴺ", "豆ᴬᴳ"),
    ("sarak", "木ˢᴿ", "豆ˢᴿ"),
    ("robini", "木ᴿᴵ", "豆ᴿ"),
    ("sparti", "豆ˢᴾ", "木ˢᴬ"),
    ("kolute", "豆ᴷᴼ", "木ᴷᴼ"),
    ("cercid", "豆ᶜᴿ", "木ᶜᴿ"),
    ("strig", "猫头鹰", "枭"),
    ("otus", "猫头鹰ᴼ", "枭ᴼ"),
    ("noktu", "猫头鹰ᴺ", "枭ᴺ"),
    ("nikte", "鸟ᴺᴷ", "枭ᴺᴷ"),
)
RESTORED_TREES = {"sparti", "kolute", "cercid"}
CURRENT = app.CURRENT_INVERSE_SOURCE_ID
LEGACY = app.LEGACY_INVERSE_SOURCE_ID


def before_seed_twelve(rows):
    forms = {root: (old, new) for root, old, new in SEED_TWELVE_CASES}
    before = []
    for row in before_formi_nine(rows):
        if row["kanji"] == "耳猫头鹰":
            assert row["source_line"] == "learner-form:20261221"
            assert row["esperanto"] == "orelstrig"
            continue
        root = row["source_root"]
        if root in forms:
            prior, new = forms[root]
            if row["kanji"] == prior:
                assert row["source_line"] == "reverse-alias:20261221"
                if root in RESTORED_TREES:
                    # Previously the 木 form was a secondary reading.
                    before.append(dict(row, kanji=new, source_line="reverse-alias:20261220"))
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
    writer.writerows(before_seed_twelve(rows))
    assert hashlib.sha256(old.getvalue().encode()).hexdigest() == "ec838f7e5df291c8cc84144f7b08edab89f37f452d7ce6182aff2dbc8fcba1b1"
    meta = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    assert meta["revision"] == "flower8-20270101"
    raw = (app.ROOT / meta["seed_twelve_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == meta["seed_twelve_manifest_sha256"]
    manifest = json.loads(raw)
    assert manifest["safe_reverse_aliases"] == {old: root for root, old, _ in SEED_TWELVE_CASES}
    assert manifest["changes"] == {
        root: {"old": prior, "current": new} for root, prior, new in SEED_TWELVE_CASES}
    assert manifest["linked_reverse_forms"] == {"耳猫头鹰": "orelstrig"}
    assert set(manifest["restored"]) == RESTORED_TREES
    for root, old_form, new_form in SEED_TWELVE_CASES:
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
        for mapping in [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw)))
                                    for raw in (*app.edition_download_data(sid), download(sid))]:
            for ending in ("", "o", "oj", "on", "ojn", "a", "aj", "an", "ajn", "e", "i", "as", "is", "os", "us", "u", "ita"):
                for root, old, new in SEED_TWELVE_CASES:
                    reading = to_unicode_esperanto_root(root) + ending
                    # The fixed edition predates the intermediate three 豆 spellings.
                    if sid == CURRENT or root not in RESTORED_TREES:
                        assert convert(old + ending, mapping) == reviewed(sid, old + ending, reading)
                    else:
                        assert convert(old + ending, mapping) == old + ending
                    if sid == CURRENT or root in RESTORED_TREES:
                        assert convert(new + ending, mapping) == reviewed(sid, new + ending, reading)
                    elif root in {"strig", "otus", "noktu", "nikte"}:
                        assert convert(new + ending, mapping) == new + ending
                if sid == CURRENT:
                    for stem in ("耳猫头鹰", "耳枭"):
                        assert convert(stem + ending, mapping) == "orelstrig" + ending
                    assert convert("耳猫" + ending, mapping) == "karakal" + ending
            assert convert("雪o猫头鹰o 农o耕o", mapping) == "neĝostrigo agrokulturo"
            assert convert("桂o 桂ᴸo 樟o", mapping) == "cinamo laŭro kamforo"
            forms = "代名o 同声o 农耕o 雪o枭o"
            if sid == CURRENT:
                assert convert(forms, mapping) == "pronomo unisono agrikulturo neĝostrigo"
                assert convert("同ᴴ声ᶠᴼo", mapping) == "homofono"
                assert convert("枭ᴺᴷᴺo 桂ᶜᴺo", mapping) == "枭ᴺᴷᴺo 桂ᶜᴺo"
            else:
                assert convert(forms, mapping) == "anstataŭnomo homofono agrkulturo neĝo枭o"


def test_leave_custom_owners_untouched():
    custom = app.build_mapping_index_cached((("alia", "代名", "0"), ("propra", "豆ˢᴾ", "0")))
    assert app.convert_kanji_esperanto_to_alphabet("代名o 豆ˢᴾo", custom) == "aliao proprao"
