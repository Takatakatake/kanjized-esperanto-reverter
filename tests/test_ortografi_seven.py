"""Pin the seven changes and the deliberately reassigned unmarked 拼."""
import csv
import hashlib
import io
import json
from test_antlion_four import before_antlion_four

import esperanto_converter as app


ORTOGRAFI_SEVEN_CASES = (
    ("ceratoni", "木ᶜᴱ", "角豆ᶜ"),
    ("mangifer", "木ᴹᶠ", "芒果ᴹᶠ"),
    ("kreks", "鸟ᴷˢ", "秧鸡ᴷ"),
    ("porfiri", "鸟ᴾᴼ", "秧鸡ᴾ"),
    ("focen", "兽ᶠ", "海豚ᶠ"),
    ("ortografi", "拼", "直ᴼ志ᴳ"),
    ("parget", "拼ᴾ", "拼"),
)
CURRENT = app.CURRENT_INVERSE_SOURCE_ID
LEGACY = app.LEGACY_INVERSE_SOURCE_ID


def before_ortografi_seven(rows):
    forms = {root: (prior, new) for root, prior, new in ORTOGRAFI_SEVEN_CASES}
    before = []
    for row in before_antlion_four(rows):
        root = row["source_root"]
        if root in forms:
            prior, new = forms[root]
            if row["kanji"] == prior:
                assert prior != "拼" and row["source_line"] == "reverse-alias:20261220"
                continue
            assert row["kanji"] == new
            row = dict(row, kanji=prior)
        before.append(row)
    return sorted(before, key=lambda r: (-len(r["kanji"]), int(r["priority"]), r["kanji"], r["esperanto"]))


def test_seven_canonical_changes_and_six_safe_older_forms():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    assert len(rows) == 11313
    old = io.StringIO()
    writer = csv.DictWriter(old, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before_ortografi_seven(rows))
    assert hashlib.sha256(old.getvalue().encode()).hexdigest() == "a95d2941f7700e8c7e420a9d8f04c0a28e5136bf12d6d0b66cf70a4162dcbe18"
    meta = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    assert meta["revision"] == "raflezi-five-20261224"
    raw = (app.ROOT / meta["ortografi_seven_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == meta["ortografi_seven_manifest_sha256"]
    manifest = json.loads(raw)
    assert manifest["safe_reverse_aliases"] == {
        prior: root for root, prior, _ in ORTOGRAFI_SEVEN_CASES if prior != "拼"}
    assert manifest["changes"] == {
        root: {"old": prior, "current": new} for root, prior, new in ORTOGRAFI_SEVEN_CASES}
    assert "拼" not in meta["reverse_only_aliases"]


def test_edition_owners_and_downloaded_dictionaries():
    convert = app.convert_kanji_esperanto_to_alphabet
    for sid, download in [(CURRENT, app.current_effective_download_data), (LEGACY, app.legacy_effective_download_data)]:
        base = app.load_dictionary_source(sid)
        active = app.build_mapping_index_cached(app.effective_mapping_records(sid, base))
        for mapping in [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw)))
                                    for raw in (*app.edition_download_data(sid), download(sid))]:
            shared = "parget" if sid == CURRENT else "ortografi"
            for ending in ("", "o", "oj", "on", "ojn", "a", "aj", "an", "ajn", "e", "i", "as", "is", "os", "us", "u", "ita"):
                assert convert("拼" + ending, mapping) == shared + ending
                for root, prior, new in ORTOGRAFI_SEVEN_CASES:
                    if prior != "拼":
                        assert convert(prior + ending, mapping) == root + ending
                    if sid == CURRENT:
                        assert convert(new + ending, mapping) == root + ending
            if sid == CURRENT:
                assert convert("角 豆ᶜ 角豆 角豆ᶜ 海豚 海豚ᶠ 芒果 芒果ᴹᶠ", mapping) == (
                    "angul citiz karob ceratoni delfen focen mang mangifer")
                assert convert("秧鸡 秧鸡ᴷ 秧鸡ᴾ 斑岩 鸭ᴷᴷ", mapping) == "ral kreks porfiri porfir krek"
                assert convert("直ᴼ 志ᴳ 直ᴼ志ᴳo 拼粒o 拼ᴾ粒o", mapping) == (
                    "orto grafi ortografio pargetero pargetero")
