"""Test the reviewed changes against the full preceding snapshot."""
import csv
import hashlib
import io
import json
from test_prof4 import before_prof4
import esperanto_converter as app

PRIOR = {'博爱者': {'esperanto': 'filantrop', 'kanji': '博爱者', 'priority': '0', 'source_root': 'filantrop', 'source_line': '9138'}, '插ᴵᵀ': {'esperanto': 'interpol', 'kanji': '插ᴵᵀ', 'priority': '0', 'source_root': 'interpol', 'source_line': '7055'}, '博爱': {'esperanto': 'filantropi', 'kanji': '博爱', 'priority': '0', 'source_root': 'filantropi', 'source_line': '9139'}}
NEW_KEYS = set(['爱ᶠ人ᴬ', '爱ᶠ人ᴬi', '间插ᴾ'])

def before_inter3(rows):
    old = [PRIOR.get(row["kanji"], row) for row in before_prof4(rows) if row["kanji"] not in NEW_KEYS]
    return sorted(old, key=lambda x: (-len(x["kanji"]), int(x["priority"]), x["kanji"], x["esperanto"]))

def test_reassignments_and_previous_snapshot():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    before = before_inter3(rows)
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before)
    assert hashlib.sha256(out.getvalue().encode()).hexdigest() == "66cea48edf28e8c70c0655f112e891f762c78991324b3ecffee06f7ae13ec5fd"
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    raw = (app.ROOT / source["inter3_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == source["inter3_manifest_sha256"]
    reviewed = json.loads(raw)
    assert len(reviewed["changes"]) == 3
    owners = {x["current"]:r.replace("u^", "ŭ") for r,x in reviewed["changes"].items()}
    assert owners == {'间插ᴾ': 'interpol', '爱ᶠ人ᴬ': 'filantrop', '爱ᶠ人ᴬi': 'filantropi'}
    expected = {r["kanji"]:r["esperanto"] for r in before} | owners | reviewed["linked_reverse_forms"]
    rows = before_prof4(rows)
    assert len(rows) == len(expected) == 11533
    assert {r["kanji"]:r["esperanto"] for r in rows} == expected


def test_both_editions_and_exported_readings():
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    approved = json.loads((app.ROOT / source["inter3_manifest"]).read_bytes())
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
            wanted.update({'花':'flor','木':'lign','虫':'insekt','菌':'fung','果':'frukt','柑ᴳ':'grapfrukt','茸ᴷᴸ':'klitocib','茸ᴾᴸ':'plute','蛾ᶠ':'falen','蜂ᴵ':'ikneŭmon','油棕':'ele','切ᴵ能ᴵ':'inciziv','胞子脉ᴬᴺ':'sporangi','迷':'zelot','迷信':'superstiĉ','芋':'kolokazi','松ˢ':'strob','苹ᴹ':'malus','草ᶜᴳ':'cinoglos','草ᴷᴺ':'kenopodi','信':'kred', '迷宫':'labirint', '乐迷':'meloman', '迷幻':'psikedel', '红':'ruĝ', '尾':'vost', '者':'ul', '红尾者':'ruĝvostul', '红尾':'fenikur', '鸟ᶠᴺ':'fenikur', '马ᴴ尾':'hipurid', '穿ᴾᴿ':'perfor', '草ᶜᴺ':'centaŭri','草ᴹᴾ':'melampir'})
        else:
            wanted = {'插ᴵᵀ':'interpol','博爱者':'filantrop','博爱':'filantropi','果ᴳᴿ':'grapfrukt','菌ᴷᴸ':'klitocib','菌ᴾᴸ':'plute','木ᴱᴸ':'ele','虫ᴵᴷ':'ikneŭmon','虫ᶠᴸ':'falen','花ᴴ':'花ᴴ','花ᴴᴰ':'花ᴴᴰ','木ᴹˢ':'malus','木ˢᵀ':'strob','草ᴷᴷ':'krokiz','草ᴷᶻ':'kolokazi','草ᵀᴳ':'tetragoni','木ᶻᴺ':'zantoksil','迷':'superstiĉ','迷ᶻ':'zelot','迷信':'superstiĉkred','信':'kred','迷宫':'labirint','乐迷':'meloman','迷幻':'psikedel','红':'ruĝ', '尾':'vost', '者':'ul', '红尾者':'ruĝvostul', '红尾':'ruĝvost', '鸟ᶠᴺ':'fenikur','穿ᴾᴿ':'permeabl', '草ᶜᴺ':'cinar','草ᴹᴾ':'menisperm'}
        for ix in [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(data)))
                               for data in (*app.edition_download_data(sid), effective(sid))]:
            for body, root in wanted.items():
                for suffix in ("", "o", "oj", "on", "ojn", "a", "aj", "e", "i", "is", "igi"):
                    assert app.convert_kanji_esperanto_to_alphabet(body + suffix, ix) == root + suffix, (body, suffix, root, sid)
