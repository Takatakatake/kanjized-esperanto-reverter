"""Keep both spellings readable and distinguish 蚁狮 by dictionary edition."""
import csv
import hashlib
import io
import json
from test_rhino_six import before_rhino_six

import esperanto_converter as app


ANTLION_FOUR_CASES = (
    ("goliat", "虫ᴳᴸ", "甲ᴳᴸ"),
    ("partenocis", "草ᴾᴬᴿᵀ", "葡ᴾ"),
    ("mirmeleon", "虫ᴹᴿ", "蚁狮"),
    ("litops", "草ᴸˢ", "生石花"),
)
CURRENT = app.CURRENT_INVERSE_SOURCE_ID
LEGACY = app.LEGACY_INVERSE_SOURCE_ID


def before_antlion_four(rows):
    forms = {root: (prior, new) for root, prior, new in ANTLION_FOUR_CASES}
    before = []
    for row in before_rhino_six(rows):
        root = row["source_root"]
        if root in forms:
            prior, new = forms[root]
            if row["kanji"] == prior:
                assert row["source_line"] == "reverse-alias:20261220"
                continue
            assert row["kanji"] == new
            row = dict(row, kanji=prior)
        before.append(row)
    return sorted(before, key=lambda r: (-len(r["kanji"]), int(r["priority"]), r["kanji"], r["esperanto"]))


def test_four_changes_and_four_earlier_forms():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    assert len(rows) == 11262
    old = io.StringIO()
    writer = csv.DictWriter(old, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before_antlion_four(rows))
    assert hashlib.sha256(old.getvalue().encode()).hexdigest() == "03ceac6a60a8840bae9862bd5c19436c31a18090a88fe522d6f3fadce4c56acc"
    meta = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    assert meta["revision"] == "kokolit-four-20261220"
    raw = (app.ROOT / meta["antlion_four_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == meta["antlion_four_manifest_sha256"]
    manifest = json.loads(raw)
    assert manifest["safe_reverse_aliases"] == {
        prior: root for root, prior, _ in ANTLION_FOUR_CASES}
    assert manifest["changes"] == {
        root: {"old": prior, "current": new} for root, prior, new in ANTLION_FOUR_CASES}
    assert meta["reassigned_historical_readings"]["蚁狮"] == {
        "current": "mirmeleon", "legacy": "formikleon"}
    assert "蚁狮" not in meta["reverse_only_aliases"]


def test_antlion_reading_and_saved_dictionaries():
    convert = app.convert_kanji_esperanto_to_alphabet
    for sid, download in [(CURRENT, app.current_effective_download_data), (LEGACY, app.legacy_effective_download_data)]:
        base = app.load_dictionary_source(sid)
        active = app.build_mapping_index_cached(app.effective_mapping_records(sid, base))
        for mapping in [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw)))
                                    for raw in (*app.edition_download_data(sid), download(sid))]:
            shared = "mirmeleon" if sid == CURRENT else "formikleon"
            for ending in ("", "o", "oj", "on", "ojn", "a", "aj", "an", "ajn", "e", "i", "as", "is", "os", "us", "u", "ita"):
                assert convert("蚁狮" + ending, mapping) == shared + ending
                for root, prior, new in ANTLION_FOUR_CASES:
                    assert convert(prior + ending, mapping) == root + ending
                    if sid == CURRENT:
                        assert convert(new + ending, mapping) == root + ending
            assert convert("鸟ᴮᶜ 鸟ᴮᴷ 花ᴬᴳ 蚁 狮 葡", mapping) == "bucer bukorak agapant formik leon vit"
            if sid == CURRENT:
                assert convert("甲 甲ᴳ 甲ᴳᴸ 生 石 花 生石花", mapping) == (
                    "kiras geotrup goliat nask ŝton flor litops")
