"""Test the reviewed changes against the full preceding snapshot."""
import csv
import hashlib
import io
import json
from test_mem6 import before_mem6
import esperanto_converter as app

PRIOR = {'草ˢᵀᴿᴱ': {'esperanto': 'strelici', 'kanji': '草ˢᵀᴿᴱ', 'priority': '0', 'source_root': 'strelici', 'source_line': '2503'}, '草ˢᵀᴿ': {'esperanto': 'stratiot', 'kanji': '草ˢᵀᴿ', 'priority': '0', 'source_root': 'stratiot', 'source_line': '2502'}, '木ˢᴰ': {'esperanto': 'sapind', 'kanji': '木ˢᴰ', 'priority': '0', 'source_root': 'sapind', 'source_line': '529'}, '草ˢᴼ': {'esperanto': 'saponari', 'kanji': '草ˢᴼ', 'priority': '0', 'source_root': 'saponari', 'source_line': 'reverse-alias:20261230'}, '鱼ᴷˢ': {'esperanto': 'ksifi', 'kanji': '鱼ᴷˢ', 'priority': '0', 'source_root': 'ksifi', 'source_line': '1581'}}
NEW_KEYS = set(['剑鱼', '皂树'])

def before_sap4(rows):
    old = [PRIOR.get(row["kanji"], row) for row in before_mem6(rows) if row["kanji"] not in NEW_KEYS]
    return sorted(old, key=lambda x: (-len(x["kanji"]), int(x["priority"]), x["kanji"], x["esperanto"]))

def test_reassignments_and_previous_snapshot():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    before = before_sap4(rows)
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before)
    assert hashlib.sha256(out.getvalue().encode()).hexdigest() == "fc39bca154c4152ec08adaa65288cca39ba73547fa70d3824a01f420fbe819ce"
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    raw = (app.ROOT / source["sap4_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == source["sap4_manifest_sha256"]
    reviewed = json.loads(raw)
    assert len(reviewed["changes"]) == 4
    owners = {x["current"]:r.replace("u^", "ŭ") for r,x in reviewed["changes"].items()}
    assert owners == {'皂树': 'sapind', '剑鱼': 'ksifi', '草ˢᴼ': 'stratiot', '草ˢᵀᴿ': 'strelici'}
    expected = {r["kanji"]:r["esperanto"] for r in before} | owners | reviewed["linked_reverse_forms"]
    rows = before_mem6(rows)
    assert len(rows) == len(expected) == 11520
    assert {r["kanji"]:r["esperanto"] for r in rows} == expected


def test_both_editions_and_exported_readings():
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    approved = json.loads((app.ROOT / source["sap4_manifest"]).read_bytes())
    assert len(approved['safe_reverse_aliases']) == 3
    for sid, effective in ((app.CURRENT_INVERSE_SOURCE_ID, app.current_effective_download_data),
                           (app.LEGACY_INVERSE_SOURCE_ID, app.legacy_effective_download_data)):
        active = app.build_mapping_index_cached(app.effective_mapping_records(sid, app.load_dictionary_source(sid)))
        current = sid == app.CURRENT_INVERSE_SOURCE_ID
        if current:
            wanted = {body: root.replace("u^", "ŭ") for body, root in approved["safe_reverse_aliases"].items()}
            wanted.update({v["current"]: r.replace("u^", "ŭ") for r, v in approved["changes"].items()})
            wanted.update(approved["linked_reverse_forms"])
            wanted.update({v: r.replace("u^", "ŭ") for v, r in approved["previous_aliases"].items()})
            wanted.update({'皂草':'saponari', '皂':'sap', '树':'arb', '草':'herb', '剑':'glav', '鱼':'fiŝ', '剑ˢ':'spad'})
        else:
            wanted = {'皂树':'saparb','剑鱼':'glavfiŝ','皂草':'sapherb','草ˢᴼ':'saponari','草ˢᵀᴿ':'stratiot','草ˢᵀᴿᴱ':'strelici','木ˢᴰ':'sapind','鱼ᴷˢ':'ksifi'}
        for ix in [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(data)))
                               for data in (*app.edition_download_data(sid), effective(sid))]:
            for body, root in wanted.items():
                for suffix in ("", "o", "oj", "on", "ojn", "a", "aj", "e", "i", "is", "igi"):
                    assert app.convert_kanji_esperanto_to_alphabet(body + suffix, ix) == root + suffix, (body, suffix, root, sid)
