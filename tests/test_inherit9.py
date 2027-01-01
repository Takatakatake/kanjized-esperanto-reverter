"""Protect reviewed assignments and preserve all previous inverse keys."""
import csv
import hashlib
import io
import json
from test_short16 import before_short16

from tools.build_reverter_dictionary_from_all_json import to_unicode_esperanto_root

import esperanto_converter as app


INHERIT9_CASES = (
    ("magneton", "磁子", "磁子ᴼ"),
    ("uratemi", "尿酸盐血", "尿酸盐血ᴱ"),
    ("fibrinogen", "纤蛋白生", "纤蛋白生ᴳ"),
    ("taoism", "道主义", "道ᵀ主义"),
    ("taoist", "道家", "道ᵀ家"),
    ("salikilat", "柳基盐ᴬ", "柳基ᴵ盐ᴬ"),
    ("butilhidroksi", "丁基水ᴴ氧", "丁基ᴵ水ᴴ氧"),
    ("dimetoksi", "二甲氧", "二ᴰᴵ甲ᴹᴱ氧"),
    ("dietil", "二乙基", "二ᴰᴵ乙ᴱᵀ基ᴵ"),
)
CURRENT = app.CURRENT_INVERSE_SOURCE_ID
LEGACY = app.LEGACY_INVERSE_SOURCE_ID


def before_inherit9(rows):
    forms = {root: (old, new) for root, old, new in INHERIT9_CASES}
    before = []
    for row in before_short16(rows):
        root = row["source_root"]
        if root in forms:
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
    assert len(rows) == 11530
    old = io.StringIO()
    writer = csv.DictWriter(old, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before_inherit9(rows))
    assert hashlib.sha256(old.getvalue().encode()).hexdigest() == "62921928e5718aeaa83547c7dacc49f62df71557db9ddb3c5b843bc2b2d21a3a"
    meta = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    assert meta["revision"] == "flower8-20270101"
    raw = (app.ROOT / meta["inherit9_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == meta["inherit9_manifest_sha256"]
    manifest = json.loads(raw)
    assert manifest["safe_reverse_aliases"] == {old: root for root, old, _ in INHERIT9_CASES}
    assert manifest["changes"] == {
        root: {"old": prior, "current": new} for root, prior, new in INHERIT9_CASES}
    assert manifest["linked_reverse_forms"] == {}
    for root, old_form, new_form in INHERIT9_CASES:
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
                for root, old, new in INHERIT9_CASES:
                    reading = to_unicode_esperanto_root(root) + ending
                    assert convert(old + ending, mapping) == reading
                    if sid == CURRENT:
                        assert convert(new + ending, mapping) == reading
            if sid == CURRENT:
                for value, wanted in (
                    ("纤ino生ᴳo 纤蛋白生ᴳo", "fibrinogeno fibrinogeno"),
                    ("tao主义o 道ᵀ主义o tao家o 道ᵀ家o", "taoismo taoismo taoisto taoisto"),
                    ("丁基ᴵ水ᴴ氧果ᴬolo 丁基ᴵ水ᴴ氧tolueno", "butilhidroksianizolo butilhidroksitolueno"),
                    ("二ᴰᴵ甲ᴹᴱ氧fenolo 二ᴰᴵ乙ᴱᵀ基ᴵmorfino", "dimetoksifenolo dietilmorfino"),
                    ("基o 具o 神o 二o 二ᴰᴵo 基ᴵo", "bazo ilo dio duo dio ilo"),
                ):
                    assert convert(value, mapping) == wanted
            assert convert("硫化o", mapping) == ("vulkanizo" if sid == CURRENT else "sulfido")


OLD_CHEMICAL_NOUNS = {
    stem + end: root + end
    for stem, root in (
        ("alk基", "alkil"),
        ("二ᴮfen基", "bifenil"),
        ("fen基", "fenil"),
        ("nitrozo基", "nitrozoil"),
        ("酸模基", "okzalil"),
        ("pirid基", "piridil"),
        ("sulfon基", "sulfonil"),
        ("硫ˢᴿ基", "sulfuril"),
        ("fen基alanin", "fenilalanin"),
        ("fen基benzen", "fenilbenzen"),
        ("多ᴾ氯二ᴮfen基", "poliklorbifenil"),
    )
    for end in ("o", "oj", "on", "ojn")
}


def test_historical_chemical_nouns_exact_only_and_current_only():
    convert = app.convert_kanji_esperanto_to_alphabet
    records = app.effective_mapping_records(CURRENT, app.load_dictionary_source(CURRENT))
    active = app.build_mapping_index_cached(records)
    without = app.build_mapping_index_cached(tuple(r for r in records if r[1] not in OLD_CHEMICAL_NOUNS))
    exported = app.current_effective_download_data(CURRENT)
    reloaded = app.build_mapping_index(app.read_assignment_csv(io.BytesIO(exported)))
    legacy = app.effective_mapping_records(LEGACY, app.load_dictionary_source(LEGACY))
    assert not set(OLD_CHEMICAL_NOUNS).intersection(key for _, key, _ in legacy)
    assert len(OLD_CHEMICAL_NOUNS) == 44
    assert {key: val for val, key, _ in records if key in OLD_CHEMICAL_NOUNS} == OLD_CHEMICAL_NOUNS
    for mapping in (active, reloaded):
        for body, word in OLD_CHEMICAL_NOUNS.items():
            assert convert(body, without) == word.replace("il", "baz", 1)
            assert convert(body, mapping) == convert(body.replace("基", "基ᴵ"), mapping) == word
            assert convert("(" + body.upper() + "),", mapping) == "(" + word + "),"
            for neighbor in ("b", "3", "共", "ᴬ", "-", "_", "%", "@", "’", "ĉ"):
                for value in (neighbor + body, body + neighbor):
                    assert convert(value, mapping) == convert(value, without)
        for value in ("基o", "基ᴵo", "fen基", "fen基a", "fen基i", "alk基e", "二ᴮfen基ᴵojn"):
            assert convert(value, mapping) == convert(value, without)
    custom = app.build_mapping_index_cached((("alia", "fen基o", "0"),))
    assert convert("xfen基o", custom) == "xalia"
