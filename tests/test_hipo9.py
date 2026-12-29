"""Test the reviewed changes against the full preceding snapshot."""
import csv
import hashlib
import io
import json
from test_photo3 import before_photo3
import esperanto_converter as app

PRIOR = {'三角ᵀᴿ计ᴹᵀ': {'esperanto': 'trigonometri', 'kanji': '三角ᵀᴿ计ᴹᵀ', 'priority': '0', 'source_root': 'trigonometri', 'source_line': '7354'}, '三角ᵀᴿ': {'esperanto': 'trigon', 'kanji': '三角ᵀᴿ', 'priority': '0', 'source_root': 'trigon', 'source_line': '7355'}, '马河ᴾ': {'esperanto': 'hipopotam', 'kanji': '马河ᴾ', 'priority': '0', 'source_root': 'hipopotam', 'source_line': '9351'}, '马狮鹰': {'esperanto': 'hipogrif', 'kanji': '马狮鹰', 'priority': '0', 'source_root': 'hipogrif', 'source_line': '9347'}, '马道ᴰ': {'esperanto': 'hipodrom', 'kanji': '马道ᴰ', 'priority': '0', 'source_root': 'hipodrom', 'source_line': '9343'}, '二硫': {'esperanto': 'ditionat', 'kanji': '二硫', 'priority': '0', 'source_root': 'ditionat', 'source_line': '9022'}, '四硫': {'esperanto': 'tetrationat', 'kanji': '四硫', 'priority': '0', 'source_root': 'tetrationat', 'source_line': '10132'}, '无液': {'esperanto': 'aneroid', 'kanji': '无液', 'priority': '0', 'source_root': 'aneroid', 'source_line': '8179'}, '马栗': {'esperanto': 'hipokaŝtan', 'kanji': '马栗', 'priority': '0', 'source_root': 'hipokas^tan', 'source_line': '9348'}}
NEW_KEYS = set(['三角o计ᴹᵀ', '三角计ᴹᵀ', '二ᴰᴵ硫ᵀ', '四ᵀᴬ硫ᵀ', '无ᴬ液', '马ᴴ栗', '马ᴴ河ᴾ', '马ᴴ狮鹰', '马ᴴ道ᴰ'])

def before_hipo9(rows):
    old = [PRIOR.get(row["kanji"], row) for row in before_photo3(rows) if row["kanji"] not in NEW_KEYS]
    return sorted(old, key=lambda x: (-len(x["kanji"]), int(x["priority"]), x["kanji"], x["esperanto"]))

def test_reassignments_and_previous_snapshot():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    before = before_hipo9(rows)
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before)
    assert hashlib.sha256(out.getvalue().encode()).hexdigest() == "98858ad918ec40bc6c764d0f080df2153813702dc342fe155976a18ecac67879"
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    raw = (app.ROOT / source["hipo9_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == source["hipo9_manifest_sha256"]
    reviewed = json.loads(raw)
    assert len(reviewed["changes"]) == 9
    owners = {x["current"]:r.replace("s^", "ŝ") for r,x in reviewed["changes"].items()}
    assert owners.pop("三角") == "trigon"
    expected = {r["kanji"]:r["esperanto"] for r in before} | owners | reviewed["linked_reverse_forms"]
    rows = before_photo3(rows)
    assert len(rows) == len(expected) == 11431
    assert {r["kanji"]:r["esperanto"] for r in rows} == expected


def test_both_editions_and_exported_readings():
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    approved = json.loads((app.ROOT / source["hipo9_manifest"]).read_bytes())
    assert len(approved['safe_reverse_aliases']) == 9
    for sid, effective in ((app.CURRENT_INVERSE_SOURCE_ID, app.current_effective_download_data),
                           (app.LEGACY_INVERSE_SOURCE_ID, app.legacy_effective_download_data)):
        active = app.build_mapping_index_cached(app.effective_mapping_records(sid, app.load_dictionary_source(sid)))
        current = sid == app.CURRENT_INVERSE_SOURCE_ID
        if current:
            wanted = {body: root.replace("s^", "ŝ") for body, root in approved["safe_reverse_aliases"].items()}
            wanted.update({v["current"]: r.replace("s^", "ŝ") for r, v in approved["changes"].items()})
            wanted.update(approved["linked_reverse_forms"])
            wanted.update({"三角": "triangul", "三角ᵀᴿ测ᴹᵀ": "trigonometri"})
        else:
            wanted = {"三角": "trigonometri", "三角ᵀᴿ": "trigon", "无液": "aneroid",
                      "二硫": "ditionat", "四硫": "tetrationat", "马栗": "hipokaŝtan",
                      "马道": "hipodrom", "马狮鹰": "hipogrif", "马河": "hipopotam"}
        for ix in [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(data)))
                               for data in (*app.edition_download_data(sid), effective(sid))]:
            for body, root in wanted.items():
                for suffix in ("", "o", "oj", "on", "ojn", "a", "aj", "e", "i", "is", "igi"):
                    assert app.convert_kanji_esperanto_to_alphabet(body + suffix, ix) == root + suffix
