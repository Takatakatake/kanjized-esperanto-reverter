"""Protect reviewed assignments and preserve all previous inverse keys."""
import csv
import hashlib
import io
import json
from test_dafn import before_dafn

from tools.build_reverter_dictionary_from_all_json import to_unicode_esperanto_root

from test_free114 import reviewed
import esperanto_converter as app


NINE_CASES = (
    ("guf", "鸟ᴳᶠ", "枭ᴳ"),
    ("flog", "木ᶠ", "棕ᶠᴸ"),
    ("biceps", "二头肌", "二ᴮ头肌"),
    ("diod", "二极管", "二ᴰᴵ极管"),
    ("mikoz", "菌症", "菌ᴹ症ᴼ"),
    ("konioz", "尘症", "尘症ᴼ"),
    ("pneu^monokonioz", "肺ᴾᴺ尘症", "肺ᴾᴺ尘症ᴼ"),
    ("plural", "复数", "复ᴾᴸ"),
    ("gnidi", "草ᴳᴺ", "木ᴳᴵ"),
)
CURRENT = app.CURRENT_INVERSE_SOURCE_ID
LEGACY = app.LEGACY_INVERSE_SOURCE_ID


def before_nine(rows):
    forms = {root: (old, new) for root, old, new in NINE_CASES}
    before = []
    for row in before_dafn(rows):
        root = row["source_root"]
        if root in forms:
            prior, new = forms[root]
            if row["kanji"] == prior:
                assert row["source_line"] == "reverse-alias:20261226"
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
    writer.writerows(before_nine(rows))
    assert hashlib.sha256(old.getvalue().encode()).hexdigest() == "1e3846d49bcfaed7e37b7c681ae74637b18152940d4fb17e026c29b145ba9686"
    meta = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    assert meta["revision"] == "flower8-20270101"
    raw = (app.ROOT / meta["nine_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == meta["nine_manifest_sha256"]
    manifest = json.loads(raw)
    assert manifest["safe_reverse_aliases"] == {old: root for root, old, _ in NINE_CASES}
    assert manifest["changes"] == {
        root: {"old": prior, "current": new} for root, prior, new in NINE_CASES}
    assert manifest["linked_reverse_forms"] == {}
    for root, old_form, new_form in NINE_CASES:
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
                for root, old, new in NINE_CASES:
                    reading = to_unicode_esperanto_root(root) + ending
                    if sid == CURRENT:
                        assert convert(old + ending, mapping) == reviewed(sid, old + ending, reading)
                        assert convert(new + ending, mapping) == reviewed(sid, new + ending, reading)
                    elif root == "pneu^monokonioz":
                        assert convert(old + ending, mapping) == "pneŭmonkonioz" + ending
                    else:
                        assert convert(old + ending, mapping) == reviewed(sid, old + ending, reading)
            assert convert("肺ᴾᴺo尘症o 复数主义o 复ᴾo 瑞香o 单ˢo 双ᴰo", mapping) == "pneŭmonokoniozo pluralismo paŭso dafno singularo dualo"
            if sid == CURRENT:
                assert convert("棕ᶠo 棕ᶠᴸo 复ᴾᴸ主义o 肺ᴾᴺo尘症ᴼo", mapping) == "feniko flogo pluralismo pneŭmonokoniozo"
                assert convert("光出使在a 二ᴰᴵ极管o 臂a 二ᴮ头肌o 股ᶠa 二ᴮ头肌o 射ᴬo菌ᴹ症ᴼo", mapping) == "lumeliganta diodo braka bicepso femura bicepso aktinomikozo"


def test_leave_custom_owners_untouched():
    custom = app.build_mapping_index_cached((("alia", "复ᴾᴸ", "0"), ("propra", "复数", "0")))
    assert app.convert_kanji_esperanto_to_alphabet("复ᴾᴸo 复数o", custom) == "aliao proprao"
