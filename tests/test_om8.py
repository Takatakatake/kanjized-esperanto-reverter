"""Test the reviewed changes against the full preceding snapshot."""
import csv
import hashlib
import io
import json
from test_sap4 import before_sap4
import esperanto_converter as app

PRIOR = {'草ᴴᴼᴿ': {'esperanto': 'hormin', 'kanji': '草ᴴᴼᴿ', 'priority': '0', 'source_root': 'hormin', 'source_line': '2231'}, '草ˢᴼ': {'esperanto': 'saponari', 'kanji': '草ˢᴼ', 'priority': '0', 'source_root': 'saponari', 'source_line': '2495'}, '草ᴴᴰ': {'esperanto': 'hesperid', 'kanji': '草ᴴᴰ', 'priority': '0', 'source_root': 'hesperid', 'source_line': '2469'}, '草ᴴᴵ': {'esperanto': 'hidrastid', 'kanji': '草ᴴᴵ', 'priority': '0', 'source_root': 'hidrastid', 'source_line': '2518'}, '草ᴴᴼ': {'esperanto': 'hidrokarit', 'kanji': '草ᴴᴼ', 'priority': '0', 'source_root': 'hidrokarit', 'source_line': '2542'}, '草ᴴᴾ': {'esperanto': 'hipurid', 'kanji': '草ᴴᴾ', 'priority': '0', 'source_root': 'hipurid', 'source_line': 'reverse-alias:20261230'}, '草ᶜᴺ': {'esperanto': 'cinar', 'kanji': '草ᶜᴺ', 'priority': '0', 'source_root': 'cinar', 'source_line': '2307'}, '肉瘤': {'esperanto': 'sarkom', 'kanji': '肉瘤', 'priority': '0', 'source_root': 'sarkom', 'source_line': '7330'}, '黄瘤': {'esperanto': 'ksantom', 'kanji': '黄瘤', 'priority': '0', 'source_root': 'ksantom', 'source_line': '7987'}}
NEW_KEYS = set(['皂草', '肉瘤ᴼᴹ', '菊ᶜᴵ', '黄瘤ᴼᴹ'])

def before_om8(rows):
    old = [PRIOR.get(row["kanji"], row) for row in before_sap4(rows) if row["kanji"] not in NEW_KEYS]
    return sorted(old, key=lambda x: (-len(x["kanji"]), int(x["priority"]), x["kanji"], x["esperanto"]))

def test_reassignments_and_previous_snapshot():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    before = before_om8(rows)
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before)
    assert hashlib.sha256(out.getvalue().encode()).hexdigest() == "2964b9e4c2402b8a1aa9a726196b28f90b66f50f03ab5b2c9b17d714a4268e65"
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    raw = (app.ROOT / source["om8_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == source["om8_manifest_sha256"]
    reviewed = json.loads(raw)
    assert len(reviewed["changes"]) == 8
    owners = {x["current"]:r.replace("u^", "ŭ") for r,x in reviewed["changes"].items()}
    assert owners == {'肉瘤ᴼᴹ': 'sarkom', '黄瘤ᴼᴹ': 'ksantom', '草ᴴᴾ': 'hesperid', '草ᴴᴰ': 'hidrastid', '草ᴴᴵ': 'hidrokarit', '草ᴴᴼ': 'hormin', '菊ᶜᴵ': 'cinar', '皂草': 'saponari'}
    expected = {r["kanji"]:r["esperanto"] for r in before} | owners | reviewed["linked_reverse_forms"]
    rows = before_sap4(rows)
    assert len(rows) == len(expected) == 11518
    assert {r["kanji"]:r["esperanto"] for r in rows} == expected


def test_both_editions_and_exported_readings():
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    approved = json.loads((app.ROOT / source["om8_manifest"]).read_bytes())
    assert len(approved['safe_reverse_aliases']) == 5
    for sid, effective in ((app.CURRENT_INVERSE_SOURCE_ID, app.current_effective_download_data),
                           (app.LEGACY_INVERSE_SOURCE_ID, app.legacy_effective_download_data)):
        active = app.build_mapping_index_cached(app.effective_mapping_records(sid, app.load_dictionary_source(sid)))
        current = sid == app.CURRENT_INVERSE_SOURCE_ID
        if current:
            wanted = {body: root.replace("u^", "ŭ") for body, root in approved["safe_reverse_aliases"].items()}
            wanted.update({v["current"]: r.replace("u^", "ŭ") for r, v in approved["changes"].items()})
            wanted.update(approved["linked_reverse_forms"])
            wanted.update({v: r.replace("u^", "ŭ") for v, r in approved["previous_aliases"].items()})
            wanted.update({'瘤': 'veruk', '瘤ᴼ': 'onk', '瘤ᵀ': 'tumor', '瘤ᴼᴹ': 'om', '马ᴴ尾': 'hipurid', '禾ᴴᴿ': 'hordelim', '草ˢᴼ': 'saponari', '草ˢᵀᴿ': 'stratiot', '草ˢᵀᴿᴱ': 'strelici', '菊': 'krizantem', '菊ᶜ': 'centaŭre', '菊ᶜᴺ': 'cinerari', '菊ᶜᴿ': 'cirsi'})
            assert wanted['草ˢᴼ'] == 'saponari' and wanted['草ˢᵀᴿ'] == 'stratiot'
            wanted.update({'草ˢᴼ': 'stratiot', '草ˢᵀᴿ': 'strelici'})
            assert wanted['草ᶜᴺ'] == 'cinar'
            wanted.update({'草ᶜᴺ':'centaŭri'})
        else:
            wanted = {'皂草':'sapherb','草ˢᴼ':'saponari','草ᴴᴾ': 'hipurid', '草ᴴᴰ': 'hesperid', '草ᴴᴵ': 'hidrastid', '草ᴴᴼ': 'hordelim', '草ᴴᴼᴿ':'hormin', '肉瘤':'sarkom','黄瘤':'ksantom','草ᶜᴺ':'cinar'}
        for ix in [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(data)))
                               for data in (*app.edition_download_data(sid), effective(sid))]:
            for body, root in wanted.items():
                for suffix in ("", "o", "oj", "on", "ojn", "a", "aj", "e", "i", "is", "igi"):
                    assert app.convert_kanji_esperanto_to_alphabet(body + suffix, ix) == root + suffix, (body, suffix, root, sid)
