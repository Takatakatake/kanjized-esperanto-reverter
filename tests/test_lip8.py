"""Test the reviewed changes against the full preceding snapshot."""
import csv
import hashlib
import io
import json
from test_om19 import before_om19
import esperanto_converter as app

PRIOR = {'间学ᴸᴺ': {'esperanto': 'interlingvistik', 'kanji': '间学ᴸᴺ', 'priority': '0', 'source_root': 'interlingvistik', 'source_line': '9402'}, '学ᴸᴺ': {'esperanto': 'lingvistik', 'kanji': '学ᴸᴺ', 'priority': '0', 'source_root': 'lingvistik', 'source_line': '853'}, '木ᴾᴷ': {'esperanto': 'pirakant', 'kanji': '木ᴾᴷ', 'priority': '0', 'source_root': 'pirakant', 'source_line': '584'}, '脂蛋白': {'esperanto': 'lipoprotein', 'kanji': '脂蛋白', 'priority': '0', 'source_root': 'lipoprotein', 'source_line': '9565'}, '脂解ᴸ': {'esperanto': 'lipoliz', 'kanji': '脂解ᴸ', 'priority': '0', 'source_root': 'lipoliz', 'source_line': '9563'}, '草ᴴᴾ': {'esperanto': 'hipurid', 'kanji': '草ᴴᴾ', 'priority': '0', 'source_root': 'hipurid', 'source_line': '2424'}, '心记': {'esperanto': 'kardiografi', 'kanji': '心记', 'priority': '0', 'source_root': 'kardiografi', 'source_line': '10284'}, '脂瘤': {'esperanto': 'lipom', 'kanji': '脂瘤', 'priority': '0', 'source_root': 'lipom', 'source_line': '9564'}}
NEW_KEYS = set(['心ᴷᴰ记ᴳi', '火ᴾ刺ᴬ', '脂az', '脂o蛋白', '脂o解ᴸ', '脂ᴸᴵ', '脂ᴸᴵ瘤', '脂ᴸᴵ蛋白', '脂ᴸᴵ解ᴸ', '语学ᴵ', '间语学ᴵ', '马ᴴ尾'])

def before_lip8(rows):
    old = [PRIOR.get(row["kanji"], row) for row in before_om19(rows) if row["kanji"] not in NEW_KEYS]
    return sorted(old, key=lambda x: (-len(x["kanji"]), int(x["priority"]), x["kanji"], x["esperanto"]))

def test_reassignments_and_previous_snapshot():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    before = before_lip8(rows)
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before)
    assert hashlib.sha256(out.getvalue().encode()).hexdigest() == "476207e82bdfbf91805b4a2112f9f7615f3f5306ed3f7b8063a15099235c1e55"
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    raw = (app.ROOT / source["lip8_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == source["lip8_manifest_sha256"]
    reviewed = json.loads(raw)
    assert len(reviewed["changes"]) == 8
    owners = {x["current"]:r.replace("u^", "ŭ") for r,x in reviewed["changes"].items()}
    assert owners == {'马ᴴ尾': 'hipurid', '火ᴾ刺ᴬ': 'pirakant', '脂ᴸᴵ解ᴸ': 'lipoliz', '脂ᴸᴵ蛋白': 'lipoprotein', '脂ᴸᴵ瘤': 'lipom', '心ᴷᴰ记ᴳi': 'kardiografi', '语学ᴵ': 'lingvistik', '间语学ᴵ': 'interlingvistik'}
    expected = {r["kanji"]:r["esperanto"] for r in before} | owners | reviewed["linked_reverse_forms"]
    rows = before_om19(rows)
    assert len(rows) == len(expected) == 11485
    assert {r["kanji"]:r["esperanto"] for r in rows} == expected


def test_both_editions_and_exported_readings():
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    approved = json.loads((app.ROOT / source["lip8_manifest"]).read_bytes())
    assert len(approved['safe_reverse_aliases']) == 8
    for sid, effective in ((app.CURRENT_INVERSE_SOURCE_ID, app.current_effective_download_data),
                           (app.LEGACY_INVERSE_SOURCE_ID, app.legacy_effective_download_data)):
        active = app.build_mapping_index_cached(app.effective_mapping_records(sid, app.load_dictionary_source(sid)))
        current = sid == app.CURRENT_INVERSE_SOURCE_ID
        if current:
            wanted = {body: root.replace("u^", "ŭ") for body, root in approved["safe_reverse_aliases"].items()}
            wanted.update({v["current"]: r.replace("u^", "ŭ") for r, v in approved["changes"].items()})
            assert wanted["草ᴴᴾ"] == "hipurid"
            wanted["草ᴴᴾ"] = "hesperid"
            wanted.update(approved["linked_reverse_forms"])
            wanted.update({v: r.replace("u^", "ŭ") for v, r in approved["previous_aliases"].items()})
            wanted.update({'脂ᴸᴵo解ᴸ':'lipoliz','脂ᴸᴵo蛋白':'lipoprotein','脂ᴸᴵaz':'lipaz','磷ᶠᴼ脂ᴸᴵaz':'fosfolipaz','心ᴷᴰo记ᴳi':'kardiografi','脂':'gras','脂ᴸ':'lard','脂ᴸᴾ':'lipid','唇':'lip','心ᴷᴰ记ᴳ':'kardiograf'})
            wanted.update({"血ᴴᵀ木ᴷin": "hematoksilin", "木ᴷ": "ksil", "果": "frukt", "矛尾鱼": "celakant",
                           "血ᴴᵀ": "hemat", "红ᴱ": "eritr", "足ᴾᴼ": "pod", "面包": "pan"})
        else:
            wanted = {"语学ᴵ":"lingvik","间语学ᴵ":"interlingvik","木ᴱᴷ": "eritroksil", "木ᴴᵀ": "hematoksil", "木ᴾᴰ": "podokarp"}
        for ix in [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(data)))
                               for data in (*app.edition_download_data(sid), effective(sid))]:
            for body, root in wanted.items():
                for suffix in ("", "o", "oj", "on", "ojn", "a", "aj", "e", "i", "is", "igi"):
                    assert app.convert_kanji_esperanto_to_alphabet(body + suffix, ix) == root + suffix, (body, suffix, root, sid)
