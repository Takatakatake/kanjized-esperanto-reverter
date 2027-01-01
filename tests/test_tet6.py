"""Test the reviewed changes against the full preceding snapshot."""
import csv
import hashlib
import io
import json
from test_flower8 import before_flower8
import esperanto_converter as app

PRIOR = {'草ᴷᴬᴸᴵ': {'esperanto': 'kalitrik', 'kanji': '草ᴷᴬᴸᴵ', 'priority': '0', 'source_root': 'kalitrik', 'source_line': '2474'}, '木ˢᴬᴺ': {'esperanto': 'santal', 'kanji': '木ˢᴬᴺ', 'priority': '0', 'source_root': 'santal', 'source_line': '623'}, '木ᴹᴬᴺ': {'esperanto': 'mangostan', 'kanji': '木ᴹᴬᴺ', 'priority': '0', 'source_root': 'mangostan', 'source_line': '602'}, '木ˢᵀ': {'esperanto': 'strob', 'kanji': '木ˢᵀ', 'priority': '0', 'source_root': 'strob', 'source_line': 'reverse-alias:20261125'}, '木ᴹˢ': {'esperanto': 'malus', 'kanji': '木ᴹˢ', 'priority': '0', 'source_root': 'malus', 'source_line': 'reverse-alias:20261128'}, '木ᶻᴺ': {'esperanto': 'zantoksil', 'kanji': '木ᶻᴺ', 'priority': '0', 'source_root': 'zantoksil', 'source_line': '397'}, '草ᴷᴷ': {'esperanto': 'krokiz', 'kanji': '草ᴷᴷ', 'priority': '0', 'source_root': 'krokiz', 'source_line': '2201'}, '草ᴷᶻ': {'esperanto': 'kolokazi', 'kanji': '草ᴷᶻ', 'priority': '0', 'source_root': 'kolokazi', 'source_line': 'reverse-alias:20261121'}, '草ᵀᴳ': {'esperanto': 'tetragoni', 'kanji': '草ᵀᴳ', 'priority': '0', 'source_root': 'tetragoni', 'source_line': '2536'}}
NEW_KEYS = set(['四ᵀᴬ角ᴳ', '黄木ᴷ'])

def before_tet6(rows):
    old = [PRIOR.get(row["kanji"], row) for row in before_flower8(rows) if row["kanji"] not in NEW_KEYS]
    return sorted(old, key=lambda x: (-len(x["kanji"]), int(x["priority"]), x["kanji"], x["esperanto"]))

def test_reassignments_and_previous_snapshot():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    before = before_tet6(rows)
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before)
    assert hashlib.sha256(out.getvalue().encode()).hexdigest() == "c3f35eaf2e2bab0ce5dd9ba74e84195086e922982561c81c8b1bdd77039a0b02"
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    raw = (app.ROOT / source["tet6_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == source["tet6_manifest_sha256"]
    reviewed = json.loads(raw)
    assert len(reviewed["changes"]) == 6
    owners = {x["current"]:r.replace("u^", "ŭ") for r,x in reviewed["changes"].items()}
    assert owners == {'四ᵀᴬ角ᴳ': 'tetragoni', '黄木ᴷ': 'zantoksil', '木ᴹˢ': 'mangostan', '木ˢᵀ': 'santal', '草ᴷᴷ': 'kalitrik', '草ᴷᶻ': 'krokiz'}
    expected = {r["kanji"]:r["esperanto"] for r in before} | owners | reviewed["linked_reverse_forms"]
    rows = before_flower8(rows)
    assert len(rows) == len(expected) == 11528
    assert {r["kanji"]:r["esperanto"] for r in rows} == expected


def test_both_editions_and_exported_readings():
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    approved = json.loads((app.ROOT / source["tet6_manifest"]).read_bytes())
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
            wanted.update({'迷':'zelot','迷信':'superstiĉ','芋':'kolokazi','松ˢ':'strob','苹ᴹ':'malus','草ᶜᴳ':'cinoglos','草ᴷᴺ':'kenopodi','信':'kred', '迷宫':'labirint', '乐迷':'meloman', '迷幻':'psikedel', '红':'ruĝ', '尾':'vost', '者':'ul', '红尾者':'ruĝvostul', '红尾':'fenikur', '鸟ᶠᴺ':'fenikur', '马ᴴ尾':'hipurid', '穿ᴾᴿ':'perfor', '草ᶜᴺ':'centaŭri','草ᴹᴾ':'melampir'})
        else:
            wanted = {'木ᴹˢ':'malus','木ˢᵀ':'strob','草ᴷᴷ':'krokiz','草ᴷᶻ':'kolokazi','草ᵀᴳ':'tetragoni','木ᶻᴺ':'zantoksil','迷':'superstiĉ','迷ᶻ':'zelot','迷信':'superstiĉkred','信':'kred','迷宫':'labirint','乐迷':'meloman','迷幻':'psikedel','红':'ruĝ', '尾':'vost', '者':'ul', '红尾者':'ruĝvostul', '红尾':'ruĝvost', '鸟ᶠᴺ':'fenikur','穿ᴾᴿ':'permeabl', '草ᶜᴺ':'cinar','草ᴹᴾ':'menisperm'}
        for ix in [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(data)))
                               for data in (*app.edition_download_data(sid), effective(sid))]:
            for body, root in wanted.items():
                for suffix in ("", "o", "oj", "on", "ojn", "a", "aj", "e", "i", "is", "igi"):
                    assert app.convert_kanji_esperanto_to_alphabet(body + suffix, ix) == root + suffix, (body, suffix, root, sid)
