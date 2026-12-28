"""Protect reviewed assignments and preserve all previous inverse keys."""
import csv
import hashlib
import io
import json
from test_heir import before_heir

from tools.build_reverter_dictionary_from_all_json import to_unicode_esperanto_root

from test_free114 import reviewed
import esperanto_converter as app


LOGI_SEVEN_CASES = (
    ("metodologi", "方法学", "法ᴹ学ᴸᴳ"),
    ("ontologi", "存在学", "在ᴼ学ᴸᴳ"),
    ("leu^kemi", "白血病", "白ᴸᴱ血ᴱ病"),
    ("gau^r", "兽ᴳ", "牛ᴳ"),
    ("heteronomi", "他律", "他律ᴺ"),
    ("anemi", "贫血", "贫血ᴱ"),
    ("notakant", "刺背", "背刺ᴬ"),
)
CURRENT = app.CURRENT_INVERSE_SOURCE_ID
LEGACY = app.LEGACY_INVERSE_SOURCE_ID


def before_logi_seven(rows):
    forms = {root: (old, new) for root, old, new in LOGI_SEVEN_CASES}
    before = []
    for row in before_heir(rows):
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
    writer.writerows(before_logi_seven(rows))
    assert hashlib.sha256(old.getvalue().encode()).hexdigest() == "ef211336b6ca990a0822b6ef870236eed4a77b5cfef491860e38126736b8444a"
    meta = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    assert meta["revision"] == "free114-20261229"
    raw = (app.ROOT / meta["logi_seven_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == meta["logi_seven_manifest_sha256"]
    manifest = json.loads(raw)
    assert manifest["safe_reverse_aliases"] == {old: root for root, old, _ in LOGI_SEVEN_CASES}
    assert manifest["changes"] == {
        root: {"old": prior, "current": new} for root, prior, new in LOGI_SEVEN_CASES}
    assert manifest["linked_reverse_forms"] == {}
    for root, old_form, new_form in LOGI_SEVEN_CASES:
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
        tables = [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))) for raw in exports]
        for mapping in tables:
            for ending in ("", "o", "oj", "on", "ojn", "a", "aj", "an", "ajn", "e", "i", "as", "is", "os", "us", "u", "ita"):
                for root, old, new in LOGI_SEVEN_CASES:
                    reading = to_unicode_esperanto_root(root) + ending
                    assert convert(old + ending, mapping) == reviewed(sid, old + ending, reading)
                    if sid == CURRENT:
                        assert convert(new + ending, mapping) == reviewed(sid, new + ending, reading)
            for surface, reading in (
                ("法学o 在学o 异学o", "jurlerno antlerno fremdlerno"),
                ("法ᴹo学ᴸᴳo 在ᴼo学ᴸᴳo", "metodologio ontologio"),
                ("鸟ᴸᴳo 鸟ᴸᴰo", "lagopo lagopodo"),
                ("异ᴴ律ᴺo 无ᴬ血ᴱo", "heteronomio anemio"),
                ("T-胞a 白血病o", "t-ĉela leŭkemio"),
            ):
                assert convert(surface, mapping) == reading
            if mapping is active or mapping is tables[-1]:  # Includes the supplemental leŭk component.
                assert convert("白ᴸᴱ血ᴱo T-胞a 白ᴸᴱ血ᴱo", mapping) == "leŭkemio t-ĉela leŭkemio"
            if sid == CURRENT:
                assert convert("背刺ᴬo形aj 贫血ᴱ成i", mapping) == "notakantoformaj anemiiĝi"
                assert convert("T-胞a 白ᴸᴱ血ᴱ病o", mapping) == "t-ĉela leŭkemio"


def test_leave_custom_owners_untouched():
    custom = app.build_mapping_index_cached((("alia", "法ᴹ学ᴸᴳ", "0"), ("propra", "方法学", "0")))
    assert app.convert_kanji_esperanto_to_alphabet("法ᴹ学ᴸᴳo 方法学o", custom) == "aliao proprao"
