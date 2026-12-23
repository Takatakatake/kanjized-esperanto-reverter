"""Protect current and earlier readings of simpati and but."""
import csv
import hashlib
import io
import json
from test_seed_twelve import before_seed_twelve

from tools.build_reverter_dictionary_from_all_json import to_unicode_esperanto_root

import esperanto_converter as app


BUT_SIMPATI_CASES = (
    ("simpati", "亲ˢ", "共ˢ情"),
)
CURRENT = app.CURRENT_INVERSE_SOURCE_ID
LEGACY = app.LEGACY_INVERSE_SOURCE_ID


def before_but_simpati(rows):
    forms = {root: (old, new) for root, old, new in BUT_SIMPATI_CASES}
    before = []
    for row in before_seed_twelve(rows):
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


def test_assignment_change_and_original_snapshot():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    assert len(rows) == 11313
    old = io.StringIO()
    writer = csv.DictWriter(old, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before_but_simpati(rows))
    assert hashlib.sha256(old.getvalue().encode()).hexdigest() == "6c6bc8110e0b8411e728f962faef3374e3a0511b8012972a599d29b99774504b"
    meta = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    assert meta["revision"] == "raflezi-five-20261224"
    raw = (app.ROOT / meta["but_simpati_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == meta["but_simpati_manifest_sha256"]
    manifest = json.loads(raw)
    assert manifest["safe_reverse_aliases"] == {old: root for root, old, _ in BUT_SIMPATI_CASES}
    assert manifest["changes"] == {
        root: {"old": prior, "current": new} for root, prior, new in BUT_SIMPATI_CASES}
    assert manifest["linked_reverse_forms"] == {}


def test_editions_and_all_exported_dictionary_formats():
    convert = app.convert_kanji_esperanto_to_alphabet
    for sid, download in [(CURRENT, app.current_effective_download_data), (LEGACY, app.legacy_effective_download_data)]:
        base = app.load_dictionary_source(sid)
        active = app.build_mapping_index_cached(app.effective_mapping_records(sid, base))
        for mapping in [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw)))
                                    for raw in (*app.edition_download_data(sid), download(sid))]:
            for ending in ("", "o", "oj", "on", "ojn", "a", "aj", "an", "ajn", "e", "i", "as", "is", "os", "us", "u", "ita"):
                for root, old, new in BUT_SIMPATI_CASES:
                    reading = to_unicode_esperanto_root(root) + ending
                    assert convert(old + ending, mapping) == reading
                    if sid == CURRENT:
                        assert convert(new + ending, mapping) == reading


            assert convert("培on 扣 扣o 培具aj", mapping) == "buton buton butono butilaj"
            assert convert("Butan员o Butan员oj Butan员on Butan员ojn", mapping) == "butanano butananoj butananon butananojn"
            assert convert("丁基水ᴴ氧tolueno 丁基水ᴴ氧果ᴬolo", mapping) == "butilhidroksitolueno butilhidroksianizolo"
            if sid == CURRENT:
                assert convert("反共ˢ情a 反亲ˢa 反ᴬᴺ情o", mapping) == "malsimpatia malsimpatia antipatio"
            else:
                assert convert("共ˢ情o 丁基aj", mapping) == "sinpatio butbazaj"


def test_butyl_adjectives_in_current_effective_edition_only():
    convert = app.convert_kanji_esperanto_to_alphabet
    records = app.effective_mapping_records(CURRENT, app.load_dictionary_source(CURRENT))
    base = app.build_mapping_index_cached(tuple(r for r in records if r[1] not in app._BUTYL_ADJECTIVES))
    active = app.build_mapping_index_cached(records)
    exported = app.build_mapping_index(app.read_assignment_csv(io.BytesIO(app.current_effective_download_data(CURRENT))))
    for mapping in (active, exported):
        for ending in ("a", "aj", "an", "ajn"):
            key = "丁基" + ending
            assert convert("（" + key + "）", mapping) == "（butil" + ending + "）"
            assert convert(key.upper(), mapping) == "butil" + ending
            for extra in ("x", "ĉ", "0", "水", "_", "-", "’", "'", "@", "%", "\u0302", "ᴷ"):
                for word in (extra + key, key + extra):
                    assert convert(word, mapping) == convert(word, base)
        for form in ("丁基", "丁基o", "丁基水ᴴ氧", "丁基水ᴴ氧果ᴬolo", "丁基水ᴴ氧tolueno"):
            assert convert(form, mapping) == convert(form, base)


def test_leave_custom_owners_untouched():
    custom = app.build_mapping_index_cached((("alia", "共ˢ情", "0"), ("propra", "丁基a", "0")))
    assert app.convert_kanji_esperanto_to_alphabet("共ˢ情o 丁基a", custom) == "aliao propra"
