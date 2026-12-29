"""Test the reviewed changes against the full preceding snapshot."""
import csv
import hashlib
import io
import json
from test_hipo9 import before_hipo9
import esperanto_converter as app

PRIOR = {'日光信': {'esperanto': 'heliografi', 'kanji': '日光信', 'priority': '0', 'source_root': 'heliografi', 'source_line': '9280'}, '日光镜': {'esperanto': 'heliograf', 'kanji': '日光镜', 'priority': '0', 'source_root': 'heliograf', 'source_line': '9279'}, '黄昏鸟': {'esperanto': 'hesperornit', 'kanji': '黄昏鸟', 'priority': '0', 'source_root': 'hesperornit', 'source_line': '7863'}, '菌ᴬᴷ': {'esperanto': 'arke', 'kanji': '菌ᴬᴷ', 'priority': '1', 'source_root': 'arke', 'source_line': '175'}, '厌人': {'esperanto': 'mizantrop', 'kanji': '厌人', 'priority': '0', 'source_root': 'mizantrop', 'source_line': '8083'}, '异形': {'esperanto': 'alotrop', 'kanji': '异形', 'priority': '0', 'source_root': 'alotrop', 'source_line': '7402'}, '恐鸟': {'esperanto': 'dinornit', 'kanji': '恐鸟', 'priority': '0', 'source_root': 'dinornit', 'source_line': '8391'}, '菌ᴬ': {'esperanto': 'astre', 'kanji': '菌ᴬ', 'priority': '0', 'source_root': 'astre', 'source_line': 'reverse-alias:20261201'}, '隆鸟': {'esperanto': 'epiornit', 'kanji': '隆鸟', 'priority': '0', 'source_root': 'epiornit', 'source_line': '7988'}}
NEW_KEYS = set(['厌人ᴬ', '异ᴬᴸ形', '恐鸟ᴼ', '日ᴴ志ᴳ', '日ᴴ记ᴳ', '隆鸟ᴼ', '黄昏鸟ᴼ'])

def before_arke8(rows):
    old = [PRIOR.get(row["kanji"], row) for row in before_hipo9(rows) if row["kanji"] not in NEW_KEYS]
    return sorted(old, key=lambda x: (-len(x["kanji"]), int(x["priority"]), x["kanji"], x["esperanto"]))

def test_reassignments_and_previous_snapshot():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    before = before_arke8(rows)
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before)
    assert hashlib.sha256(out.getvalue().encode()).hexdigest() == "e64f181035a7d82e43cb1618f86636d71a0f6a38d31599732441b403d52e6835"
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    raw = (app.ROOT / source["arke8_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == source["arke8_manifest_sha256"]
    reviewed = json.loads(raw)
    assert len(reviewed["changes"]) == 7
    owners = {x["current"]:r.replace("u^", "ŭ") for r,x in reviewed["changes"].items()}
    owners["菌ᴬ"] = "arke"
    expected = {r["kanji"]:r["esperanto"] for r in before} | owners
    rows = before_hipo9(rows)
    assert len(rows) == len(expected) == 11422
    assert {r["kanji"]:r["esperanto"] for r in rows} == expected


def test_both_editions_and_exported_readings():
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    approved = json.loads((app.ROOT / source["arke8_manifest"]).read_bytes())
    assert len(approved['safe_reverse_aliases']) == 8
    assert "菌ᴬ" not in source['reverse_only_aliases']
    assert source['reassigned_historical_readings']['菌ᴬ'] == {
        "previous": "astre", "legacy": "astre", "current": "arke"}
    for sid, effective in ((app.CURRENT_INVERSE_SOURCE_ID, app.current_effective_download_data),
                           (app.LEGACY_INVERSE_SOURCE_ID, app.legacy_effective_download_data)):
        active = app.build_mapping_index_cached(app.effective_mapping_records(sid, app.load_dictionary_source(sid)))
        wanted = dict(approved["safe_reverse_aliases"])
        wanted.update({"方舟":"arke", "原ᴬ":"arke", "菌":"fung", "菌ᴬ":"astre"})
        if sid == app.CURRENT_INVERSE_SOURCE_ID:
            wanted.update({value["current"]: root for root, value in approved["changes"].items()})
            wanted.update({"菌ᴬ":"arke", "茸ᴬ":"astre"})
        for ix in [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(data)))
                               for data in (*app.edition_download_data(sid), effective(sid))]:
            for body, root in wanted.items():
                for suffix in ("", "o", "oj", "on", "ojn", "a", "aj", "e", "i", "is", "igi"):
                    assert app.convert_kanji_esperanto_to_alphabet(body + suffix, ix) == root + suffix
