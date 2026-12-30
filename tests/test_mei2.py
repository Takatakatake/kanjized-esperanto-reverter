"""Test the reviewed changes against the full preceding snapshot."""
import csv
import hashlib
import io
import json
from test_tet6 import before_tet6
import esperanto_converter as app

PRIOR = {'迷ᶻ': {'esperanto': 'zelot', 'kanji': '迷ᶻ', 'priority': '0', 'source_root': 'zelot', 'source_line': '5226'}, '迷': {'esperanto': 'superstiĉ', 'kanji': '迷', 'priority': '0', 'source_root': 'superstiĉ', 'source_line': '5225'}}
NEW_KEYS = set(['迷信'])

def before_mei2(rows):
    old = [PRIOR.get(row["kanji"], row) for row in before_tet6(rows) if row["kanji"] not in NEW_KEYS]
    return sorted(old, key=lambda x: (-len(x["kanji"]), int(x["priority"]), x["kanji"], x["esperanto"]))

def test_reassignments_and_previous_snapshot():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    before = before_mei2(rows)
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before)
    assert hashlib.sha256(out.getvalue().encode()).hexdigest() == "b5a318adb6aedb6e7d8bb7a86afe256c5a2f1fcdfa63a507679e86b664e9efc2"
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    raw = (app.ROOT / source["mei2_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == source["mei2_manifest_sha256"]
    reviewed = json.loads(raw)
    assert len(reviewed["changes"]) == 2
    owners = {x["current"]:r.replace("u^", "ŭ") for r,x in reviewed["changes"].items()}
    assert owners == {'迷信': 'superstiĉ', '迷': 'zelot'}
    expected = {r["kanji"]:r["esperanto"] for r in before} | owners | reviewed["linked_reverse_forms"]
    rows = before_tet6(rows)
    assert len(rows) == len(expected) == 11526
    assert {r["kanji"]:r["esperanto"] for r in rows} == expected


def test_both_editions_and_exported_readings():
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    approved = json.loads((app.ROOT / source["mei2_manifest"]).read_bytes())
    assert len(approved['safe_reverse_aliases']) == 1
    for sid, effective in ((app.CURRENT_INVERSE_SOURCE_ID, app.current_effective_download_data),
                           (app.LEGACY_INVERSE_SOURCE_ID, app.legacy_effective_download_data)):
        active = app.build_mapping_index_cached(app.effective_mapping_records(sid, app.load_dictionary_source(sid)))
        current = sid == app.CURRENT_INVERSE_SOURCE_ID
        if current:
            wanted = {body: root.replace("u^", "ŭ") for body, root in approved["safe_reverse_aliases"].items()}
            wanted.update({v["current"]: r.replace("u^", "ŭ") for r, v in approved["changes"].items()})
            wanted.update(approved["linked_reverse_forms"])
            wanted.update({v: r.replace("u^", "ŭ") for v, r in approved["previous_aliases"].items()})
            wanted.update({'信':'kred', '迷宫':'labirint', '乐迷':'meloman', '迷幻':'psikedel', '红':'ruĝ', '尾':'vost', '者':'ul', '红尾者':'ruĝvostul', '红尾':'fenikur', '鸟ᶠᴺ':'fenikur', '马ᴴ尾':'hipurid', '穿ᴾᴿ':'perfor', '草ᶜᴺ':'centaŭri','草ᴹᴾ':'melampir'})
        else:
            wanted = {'迷':'superstiĉ','迷ᶻ':'zelot','迷信':'superstiĉkred','信':'kred','迷宫':'labirint','乐迷':'meloman','迷幻':'psikedel','红':'ruĝ', '尾':'vost', '者':'ul', '红尾者':'ruĝvostul', '红尾':'ruĝvost', '鸟ᶠᴺ':'fenikur','穿ᴾᴿ':'permeabl', '草ᶜᴺ':'cinar','草ᴹᴾ':'menisperm'}
        for ix in [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(data)))
                               for data in (*app.edition_download_data(sid), effective(sid))]:
            for body, root in wanted.items():
                for suffix in ("", "o", "oj", "on", "ojn", "a", "aj", "e", "i", "is", "igi"):
                    assert app.convert_kanji_esperanto_to_alphabet(body + suffix, ix) == root + suffix, (body, suffix, root, sid)
