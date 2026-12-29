"""Test the reviewed changes against the full preceding snapshot."""
import csv
import hashlib
import io
import json
from test_fag29 import before_fag29
import esperanto_converter as app

PRIOR = {'新鸟ᴼ': {'esperanto': 'neornit', 'kanji': '新鸟ᴼ', 'priority': '0', 'source_root': 'neornit', 'source_line': '10448'}, '照ᴵ': {'esperanto': 'ilumin', 'kanji': '照ᴵ', 'priority': '0', 'source_root': 'ilumin', 'source_line': '3755'}, '照': {'esperanto': 'fotograf', 'kanji': '照', 'priority': '0', 'source_root': 'fotograf', 'source_line': '3754'}}
NEW_KEYS = set(['拍记ᴳ', '新ᴺᴱ鸟ᴼ'])

def before_photo3(rows):
    old = [PRIOR.get(row["kanji"], row) for row in before_fag29(rows) if row["kanji"] not in NEW_KEYS]
    return sorted(old, key=lambda x: (-len(x["kanji"]), int(x["priority"]), x["kanji"], x["esperanto"]))

def test_reassignments_and_previous_snapshot():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    before = before_photo3(rows)
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before)
    assert hashlib.sha256(out.getvalue().encode()).hexdigest() == "c32adcd218679f83f963688a3097941e33ed339ba64d059d54d63d62eeac7d0d"
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    raw = (app.ROOT / source["photo3_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == source["photo3_manifest_sha256"]
    reviewed = json.loads(raw)
    assert len(reviewed["changes"]) == 3
    owners = {x["current"]:r.replace("s^", "ŝ") for r,x in reviewed["changes"].items()}
    assert owners == {"照":"ilumin", "拍记ᴳ":"fotograf", "新ᴺᴱ鸟ᴼ":"neornit"}
    expected = {r["kanji"]:r["esperanto"] for r in before} | owners | reviewed["linked_reverse_forms"]
    rows = before_fag29(rows)
    assert len(rows) == len(expected) == 11433
    assert {r["kanji"]:r["esperanto"] for r in rows} == expected


def test_both_editions_and_exported_readings():
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    approved = json.loads((app.ROOT / source["photo3_manifest"]).read_bytes())
    assert len(approved['safe_reverse_aliases']) == 2
    for sid, effective in ((app.CURRENT_INVERSE_SOURCE_ID, app.current_effective_download_data),
                           (app.LEGACY_INVERSE_SOURCE_ID, app.legacy_effective_download_data)):
        active = app.build_mapping_index_cached(app.effective_mapping_records(sid, app.load_dictionary_source(sid)))
        current = sid == app.CURRENT_INVERSE_SOURCE_ID
        if current:
            wanted = {body: root.replace("s^", "ŝ") for body, root in approved["safe_reverse_aliases"].items()}
            wanted.update({v["current"]: r.replace("s^", "ŝ") for r, v in approved["changes"].items()})
            wanted.update(approved["linked_reverse_forms"])

            wanted.update({"拍o记ᴳ": "fotograf", "拍志ᴳ": "fotografi", "照ᴵᶜ": "iluminaci",
                           "不": "ne", "鸟ᴼ": "ornit", "新": "nov", "新ᴺᴱ": "neo"})
        else:
            wanted = {"照": "fotograf", "照ᴵ": "ilumin", "拍o记ᴳ": "fotograf", "不": "ne", "新": "nov"}
        for ix in [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(data)))
                               for data in (*app.edition_download_data(sid), effective(sid))]:
            for body, root in wanted.items():
                for suffix in ("", "o", "oj", "on", "ojn", "a", "aj", "e", "i", "is", "igi"):
                    assert app.convert_kanji_esperanto_to_alphabet(body + suffix, ix) == root + suffix
