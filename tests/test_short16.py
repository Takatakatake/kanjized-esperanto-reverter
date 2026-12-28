"""Protect reviewed assignments and preserve all previous inverse keys."""
import csv
import hashlib
import io
import json

from tools.build_reverter_dictionary_from_all_json import to_unicode_esperanto_root

import esperanto_converter as app


SHORT16_CASES = (
    ("anastigmat", "无散光", "无ᴬ散光"),
    ("mikoriz", "菌根", "菌ᴹ根ᴿᶻ"),
    ("psikiatr", "心医", "心ᴾˢ医"),
    ("psikiatri", "心医ᴾᴵ", "心ᴾˢ医i"),
    ("teozof", "神智", "神ᵀ智"),
    ("dakriocist", "泪囊", "泪囊ᶜ"),
    ("dakriocistit", "泪囊炎ᵀ", "泪囊ᶜ炎ᵀ"),
    ("telefoni", "远声", "远声ᶠᴼi"),
    ("dodekafoni", "十二声", "十二声ᶠᴼi"),
    ("bibliofili", "经爱", "经爱ᶠi"),
    ("organizaci", "器化", "器ᴼ化"),
    ("dikro", "二色", "二ᴰᴵ色"),
    ("polikro", "多色ᴾᴼ", "多ᴾ色"),
    ("iktiosau^r", "鱼龙", "鱼ᴵᴷ龙"),
    ("ih^tiosau^r", "鱼龙ᴵᴴ̂", "鱼ᴵᴴ̂龙"),
    ("dekalog", "十ᴰᴬ戒ᴸ", "十ᴰᴬ戒"),
)
CURRENT = app.CURRENT_INVERSE_SOURCE_ID
LEGACY = app.LEGACY_INVERSE_SOURCE_ID


def before_short16(rows):
    forms = {root: (old, new) for root, old, new in SHORT16_CASES}
    before = []
    for row in rows:
        root = row["source_root"]
        if root in forms and (root, row["kanji"]) != ("mikoriz", "菌ᴹᶻ"):
            prior, new = forms[root]
            if row["kanji"] == prior:
                assert row["source_line"] == "reverse-alias:20261228"
                continue
            assert row["kanji"] == new
            row = dict(row, kanji=prior)
        before.append(row)
    return sorted(before, key=lambda r: (-len(r["kanji"]), int(r["priority"]), r["kanji"], r["esperanto"]))


def test_assignment_change_and_original_snapshot():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    assert len(rows) == 11362
    old = io.StringIO()
    writer = csv.DictWriter(old, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before_short16(rows))
    assert hashlib.sha256(old.getvalue().encode()).hexdigest() == "0a32f54b81112ef549fe91ab1aae471b2e92eb2a46909d66736e5e560a56c2fb"
    meta = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    assert meta["revision"] == "short16-20261228"
    raw = (app.ROOT / meta["short16_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == meta["short16_manifest_sha256"]
    manifest = json.loads(raw)
    assert manifest["safe_reverse_aliases"] == {old: root for root, old, _ in SHORT16_CASES}
    assert manifest["changes"] == {
        root: {"old": prior, "current": new} for root, prior, new in SHORT16_CASES}
    assert manifest["linked_reverse_forms"] == {}
    for root, old_form, new_form in SHORT16_CASES:
        assert meta["reverse_only_aliases"][old_form] == root
        assert new_form not in meta["reverse_only_aliases"]


def test_editions_and_all_exported_dictionary_formats():
    convert = app.convert_kanji_esperanto_to_alphabet
    for sid, download in [(CURRENT, app.current_effective_download_data), (LEGACY, app.legacy_effective_download_data)]:
        base = app.load_dictionary_source(sid)
        active = app.build_mapping_index_cached(app.effective_mapping_records(sid, base))
        exports = (*app.edition_download_data(sid), download(sid))
        tables = [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))) for raw in exports]
        for export_no, mapping in enumerate(tables):
            for ending in ("", "o", "oj", "on", "ojn", "a", "aj", "an", "ajn", "e", "i", "as", "is", "os", "us", "u", "ita"):
                for root, old, new in SHORT16_CASES:
                    reading = to_unicode_esperanto_root(root) + ending
                    if sid == CURRENT:
                        assert convert(old + ending, mapping) == reading
                        assert convert(new + ending, mapping) == reading
                    else:
                        fixed = {"远声": "telefon", "十二声": "dodekafon", "经爱": "bibliofil", "菌根": "fungradik"}
                        # The archived full and minimal CSVs precede the fixed app's 炎ᵀ compatibility reading.
                        if root == "dakriocistit" and export_no in (1, 2):
                            assert convert(old + ending, mapping) == "dakriocist炎ᵀ" + ending
                            continue
                        assert convert(old + ending, mapping) == fixed.get(old, to_unicode_esperanto_root(root)) + ending
            if sid == CURRENT:
                for value, wanted in (
                    ("心ᴾˢ医ia 医院o", "psikiatria hospitalo"),
                    ("神ᵀ智io 二ᴰᴵ色性o 二ᴰᴵ色主义o", "teozofio dikroeco dikroismo"),
                    ("十二声ᶠᴼo 远声ᶠᴼo 经爱ᶠo 心ᴾˢ医o", "dodekafono telefono bibliofilo psikiatro"),
                    ("多色a 菌ᴹᶻo 鱼ᴵᴷ龙者oj", "pleokroa mikorizo iktiosaŭruloj"),
                ):
                    assert convert(value, mapping) == wanted
            assert convert("硫化o", mapping) == ("vulkanizo" if sid == CURRENT else "sulfido")
