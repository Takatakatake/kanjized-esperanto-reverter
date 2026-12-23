"""Current six roots, historical spellings and the reviewed rhino reading."""
import csv
import hashlib
import io
import json
from test_kokolit_four import before_kokolit_four

import esperanto_converter as app


RHINO_SIX_CASES = (
    ("nucifrag", "鸟ᴺᶜ", "鸦ᴺ"),
    ("perisore", "鸟ᴾˢ", "鸦ᴾ"),
    ("pirokorak", "鸟ᴾᴵ", "鸦ᴾᴷ"),
    ("krakt", "鸟ᴷᴿᴬ", "鸦ᴷᴷ"),
    ("kameciparis", "木ᴷᴬᴹᴱ", "柏ᴷᴹ"),
    ("gastronomi", "烹ᴳ", "胃ᴳ学ᴺ"),
)
CURRENT = app.CURRENT_INVERSE_SOURCE_ID
LEGACY = app.LEGACY_INVERSE_SOURCE_ID


def before_rhino_six(rows):
    forms = {root: (old, new) for root, old, new in RHINO_SIX_CASES}
    before = []
    for row in before_kokolit_four(rows):
        root = row["source_root"]
        if row["kanji"] == "鼻ᴿo角":
            assert row["source_line"] == "learner-form:20261220"
            assert root == row["esperanto"] == "rinocer"
            continue
        if root in forms:
            prior, new = forms[root]
            if row["kanji"] == prior:
                assert row["source_line"] == "reverse-alias:20261220"
                continue
            assert row["kanji"] == new
            row = dict(row, kanji=prior)
        before.append(row)
    return sorted(before, key=lambda r: (-len(r["kanji"]), int(r["priority"]), r["kanji"], r["esperanto"]))


def test_six_changes_and_old_learner_form():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    assert len(rows) == 11313
    old = io.StringIO()
    writer = csv.DictWriter(old, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before_rhino_six(rows))
    assert hashlib.sha256(old.getvalue().encode()).hexdigest() == "cfad69c73f906fe221e38e0bbc990babca27b5159aa979be6d58bf69a4b41e9f"
    meta = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    assert meta["revision"] == "raflezi-five-20261224"
    raw = (app.ROOT / meta["rhino_six_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == meta["rhino_six_manifest_sha256"]
    manifest = json.loads(raw)
    assert manifest["safe_reverse_aliases"] == {old: root for root, old, _ in RHINO_SIX_CASES}
    assert manifest["changes"] == {
        root: {"old": prior, "current": new} for root, prior, new in RHINO_SIX_CASES}
    assert manifest["linked_reverse_forms"] == {"鼻ᴿo角": "rinocer"}


def test_editions_and_all_exported_dictionary_formats():
    convert = app.convert_kanji_esperanto_to_alphabet
    for sid, download in [(CURRENT, app.current_effective_download_data), (LEGACY, app.legacy_effective_download_data)]:
        base = app.load_dictionary_source(sid)
        active = app.build_mapping_index_cached(app.effective_mapping_records(sid, base))
        for mapping in [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw)))
                                    for raw in (*app.edition_download_data(sid), download(sid))]:
            for ending in ("", "o", "oj", "on", "ojn", "a", "aj", "an", "ajn", "e", "i", "as", "is", "os", "us", "u", "ita"):
                for root, old, new in RHINO_SIX_CASES:
                    assert convert(old + ending, mapping) == root + ending
                    if sid == CURRENT:
                        assert convert(new + ending, mapping) == root + ending
            for ending in ("", "o", "oj", "on", "ojn", "a", "aj", "an", "ajn", "e", "en", "科ᴱoj", "科ᴱojn"):
                tail = ending.replace("科ᴱ", "ed")
                assert convert("犀" + ending, mapping) == "rinocer" + tail
                prior = "rinocer" if sid == CURRENT else "rinoangul"
                assert convert("鼻ᴿO角" + ending, mapping) == prior + tail
            if sid == CURRENT:
                assert convert("角 角ᴷ 鼻ᴿ 犀 犀ᵀ 名", mapping) == "angul korn rin rinocer tapir nom"
                assert convert("胃ᴳo学ᴺo 胃ᴳo学ᴺᴼo 胃ᴳ学ᴺᴼo", mapping) == "gastronomio gastronomo gastronomo"
                assert convert("  鼻ᴿo角o, 鼻ᴿo角科ᴱoj!\n", mapping) == "  rinocero, rinoceredoj!\n"
                for text in ("x鼻ᴿo角o", "x鼻ᴿo角", "鼻ᴿo角b", "鼻ᴿo角ab", "鼻ᴿo角ᴷo", "鼻ᴿo角o-x", "鼻ᴿo角oĉ", "鼻ᴿo角科ᴱojnz"):
                    assert "rinocer" not in convert(text, mapping)
