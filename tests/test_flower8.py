"""Test the reviewed changes against the full preceding snapshot."""
import csv
import hashlib
import io
import json
from test_inter3 import before_inter3
import esperanto_converter as app

PRIOR = {'草ᴴᴱᴹᴱ': {'esperanto': 'hemerokalid', 'kanji': '草ᴴᴱᴹᴱ', 'priority': '0', 'source_root': 'hemerokalid', 'source_line': '2268'}, '草ᴴᴱᴹ': {'esperanto': 'hemerokal', 'kanji': '草ᴴᴱᴹ', 'priority': '0', 'source_root': 'hemerokal', 'source_line': '2262'}, '木ᴱᴬ': {'esperanto': 'eleagn', 'kanji': '木ᴱᴬ', 'priority': '0', 'source_root': 'eleagn', 'source_line': '384'}, '木ᴱᴸ': {'esperanto': 'ele', 'kanji': '木ᴱᴸ', 'priority': '0', 'source_root': 'ele', 'source_line': 'reverse-alias:20261202'}, '果ᴳᴸ': {'esperanto': 'graviol', 'kanji': '果ᴳᴸ', 'priority': '0', 'source_root': 'graviol', 'source_line': '1211'}, '果ᴳᴿ': {'esperanto': 'grapfrukt', 'kanji': '果ᴳᴿ', 'priority': '0', 'source_root': 'grapfrukt', 'source_line': 'reverse-alias:20261216'}, '菌ᴷᴰ': {'esperanto': 'kladoni', 'kanji': '菌ᴷᴰ', 'priority': '0', 'source_root': 'kladoni', 'source_line': '5492'}, '菌ᴷᴸ': {'esperanto': 'klitocib', 'kanji': '菌ᴷᴸ', 'priority': '0', 'source_root': 'klitocib', 'source_line': 'reverse-alias:20261201'}, '菌ᴾᴸ': {'esperanto': 'plute', 'kanji': '菌ᴾᴸ', 'priority': '0', 'source_root': 'plute', 'source_line': 'reverse-alias:20261201'}, '菌ᴾᴹ': {'esperanto': 'plasmopar', 'kanji': '菌ᴾᴹ', 'priority': '0', 'source_root': 'plasmopar', 'source_line': '5562'}, '虫ᴵᴰ': {'esperanto': 'iksod', 'kanji': '虫ᴵᴰ', 'priority': '0', 'source_root': 'iksod', 'source_line': '2595'}, '虫ᴵᴷ': {'esperanto': 'ikneŭmon', 'kanji': '虫ᴵᴷ', 'priority': '0', 'source_root': 'ikneu^mon', 'source_line': 'reverse-alias:20261219'}, '虫ᶠᴮ': {'esperanto': 'flebotom', 'kanji': '虫ᶠᴮ', 'priority': '0', 'source_root': 'flebotom', 'source_line': '2667'}, '虫ᶠᴸ': {'esperanto': 'falen', 'kanji': '虫ᶠᴸ', 'priority': '0', 'source_root': 'falen', 'source_line': 'reverse-alias:20261213'}}
NEW_KEYS = set(['花ᴴ', '花ᴴᴰ'])

def before_flower8(rows):
    old = [PRIOR.get(row["kanji"], row) for row in before_inter3(rows) if row["kanji"] not in NEW_KEYS]
    return sorted(old, key=lambda x: (-len(x["kanji"]), int(x["priority"]), x["kanji"], x["esperanto"]))

def test_reassignments_and_previous_snapshot():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    before = before_flower8(rows)
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before)
    assert hashlib.sha256(out.getvalue().encode()).hexdigest() == "38379df1ba59a14a7250298fb4dfab06454e99ea52593b26c4738609d56f1b13"
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    raw = (app.ROOT / source["flower8_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == source["flower8_manifest_sha256"]
    reviewed = json.loads(raw)
    assert len(reviewed["changes"]) == 8
    owners = {x["current"]:r.replace("u^", "ŭ") for r,x in reviewed["changes"].items()}
    assert owners == {'果ᴳᴿ': 'graviol', '菌ᴷᴸ': 'kladoni', '菌ᴾᴸ': 'plasmopar', '虫ᴵᴷ': 'iksod', '虫ᶠᴸ': 'flebotom', '木ᴱᴸ': 'eleagn', '花ᴴ': 'hemerokal', '花ᴴᴰ': 'hemerokalid'}
    expected = {r["kanji"]:r["esperanto"] for r in before} | owners | reviewed["linked_reverse_forms"]
    rows = before_inter3(rows)
    assert len(rows) == len(expected) == 11530
    assert {r["kanji"]:r["esperanto"] for r in rows} == expected


def test_both_editions_and_exported_readings():
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    approved = json.loads((app.ROOT / source["flower8_manifest"]).read_bytes())
    assert len(approved['safe_reverse_aliases']) == 8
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
            wanted = {'果ᴳᴿ':'grapfrukt','菌ᴷᴸ':'klitocib','菌ᴾᴸ':'plute','木ᴱᴸ':'ele','虫ᴵᴷ':'ikneŭmon','虫ᶠᴸ':'falen','花ᴴ':'花ᴴ','花ᴴᴰ':'花ᴴᴰ','木ᴹˢ':'malus','木ˢᵀ':'strob','草ᴷᴷ':'krokiz','草ᴷᶻ':'kolokazi','草ᵀᴳ':'tetragoni','木ᶻᴺ':'zantoksil','迷':'superstiĉ','迷ᶻ':'zelot','迷信':'superstiĉkred','信':'kred','迷宫':'labirint','乐迷':'meloman','迷幻':'psikedel','红':'ruĝ', '尾':'vost', '者':'ul', '红尾者':'ruĝvostul', '红尾':'ruĝvost', '鸟ᶠᴺ':'fenikur','穿ᴾᴿ':'permeabl', '草ᶜᴺ':'cinar','草ᴹᴾ':'menisperm'}
        for ix in [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(data)))
                               for data in (*app.edition_download_data(sid), effective(sid))]:
            for body, root in wanted.items():
                for suffix in ("", "o", "oj", "on", "ojn", "a", "aj", "e", "i", "is", "igi"):
                    assert app.convert_kanji_esperanto_to_alphabet(body + suffix, ix) == root + suffix, (body, suffix, root, sid)
