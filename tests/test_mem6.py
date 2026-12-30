"""Test the reviewed changes against the full preceding snapshot."""
import csv
import hashlib
import io
import json
from test_fen1 import before_fen1
import esperanto_converter as app

PRIOR = {'草ᶜᵁ̆': {'esperanto': 'centaŭri', 'kanji': '草ᶜᵁ̆', 'priority': '0', 'source_root': 'centau^ri', 'source_line': '2458'}, '穿ᴾᴿ': {'esperanto': 'permeabl', 'kanji': '穿ᴾᴿ', 'priority': '0', 'source_root': 'permeabl', 'source_line': '56'}, '穿ᴾᶠ': {'esperanto': 'perfor', 'kanji': '穿ᴾᶠ', 'priority': '0', 'source_root': 'perfor', 'source_line': '57'}, '草ᴸᴿ': {'esperanto': 'litosperm', 'kanji': '草ᴸᴿ', 'priority': '0', 'source_root': 'litosperm', 'source_line': '2521'}, '草ᴹᴹ': {'esperanto': 'melampir', 'kanji': '草ᴹᴹ', 'priority': '0', 'source_root': 'melampir', 'source_line': '2256'}, '草ᴹᴾ': {'esperanto': 'menisperm', 'kanji': '草ᴹᴾ', 'priority': '0', 'source_root': 'menisperm', 'source_line': '2522'}, '草ᶜᴺ': {'esperanto': 'cinar', 'kanji': '草ᶜᴺ', 'priority': '0', 'source_root': 'cinar', 'source_line': 'reverse-alias:20261230'}}
NEW_KEYS = set(['月种ˢᴿ', '石ᴸᵀ种ˢᴿ', '透ᴾ'])

def before_mem6(rows):
    old = [PRIOR.get(row["kanji"], row) for row in before_fen1(rows) if row["kanji"] not in NEW_KEYS]
    return sorted(old, key=lambda x: (-len(x["kanji"]), int(x["priority"]), x["kanji"], x["esperanto"]))

def test_reassignments_and_previous_snapshot():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    before = before_mem6(rows)
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before)
    assert hashlib.sha256(out.getvalue().encode()).hexdigest() == "54e13ccffa867c73143dbbc8164dcb7b8bc83cde720ca1a1b630bfa989068272"
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    raw = (app.ROOT / source["mem6_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == source["mem6_manifest_sha256"]
    reviewed = json.loads(raw)
    assert len(reviewed["changes"]) == 6
    owners = {x["current"]:r.replace("u^", "ŭ") for r,x in reviewed["changes"].items()}
    assert owners == {'透ᴾ': 'permeabl', '穿ᴾᴿ': 'perfor', '草ᶜᴺ': 'centaŭri', '石ᴸᵀ种ˢᴿ': 'litosperm', '月种ˢᴿ': 'menisperm', '草ᴹᴾ': 'melampir'}
    expected = {r["kanji"]:r["esperanto"] for r in before} | owners | reviewed["linked_reverse_forms"]
    rows = before_fen1(rows)
    assert len(rows) == len(expected) == 11523
    assert {r["kanji"]:r["esperanto"] for r in rows} == expected


def test_both_editions_and_exported_readings():
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    approved = json.loads((app.ROOT / source["mem6_manifest"]).read_bytes())
    assert len(approved['safe_reverse_aliases']) == 4
    for sid, effective in ((app.CURRENT_INVERSE_SOURCE_ID, app.current_effective_download_data),
                           (app.LEGACY_INVERSE_SOURCE_ID, app.legacy_effective_download_data)):
        active = app.build_mapping_index_cached(app.effective_mapping_records(sid, app.load_dictionary_source(sid)))
        current = sid == app.CURRENT_INVERSE_SOURCE_ID
        if current:
            wanted = {body: root.replace("u^", "ŭ") for body, root in approved["safe_reverse_aliases"].items()}
            wanted.update({v["current"]: r.replace("u^", "ŭ") for r, v in approved["changes"].items()})
            wanted.update(approved["linked_reverse_forms"])
            wanted.update({v: r.replace("u^", "ŭ") for v, r in approved["previous_aliases"].items()})
            wanted.update({'皂草':'saponari', '穿':'tra', '穿ᴾ':'penetr', '透':'diafan', '菊ᶜᴵ':'cinar', '月种':'lunsem', '迷':'superstiĉ', '鸟ᶠᴺ':'fenikur'})
        else:
            wanted = {'穿ᴾᴿ':'permeabl', '穿ᴾᶠ':'perfor', '草ᶜᴺ':'cinar', '草ᶜᵁ̆':'centaŭri', '草ᴹᴾ':'menisperm', '草ᴸᴿ':'litosperm', '草ᴹᴹ':'melampir', '月种':'lunsem'}
        for ix in [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(data)))
                               for data in (*app.edition_download_data(sid), effective(sid))]:
            for body, root in wanted.items():
                for suffix in ("", "o", "oj", "on", "ojn", "a", "aj", "e", "i", "is", "igi"):
                    assert app.convert_kanji_esperanto_to_alphabet(body + suffix, ix) == root + suffix, (body, suffix, root, sid)
