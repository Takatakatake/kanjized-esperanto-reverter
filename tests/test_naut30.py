"""Test the reviewed changes against the full preceding snapshot."""
import csv
import hashlib
import io
import json
from test_lip8 import before_lip8
import esperanto_converter as app

PRIOR = {'木ᴾᴬᴸ': {'esperanto': 'palisandr', 'kanji': '木ᴾᴬᴸ', 'priority': '0', 'source_root': 'palisandr', 'source_line': 'reverse-alias:20261229'}, '木ᴬᴾ': {'esperanto': 'artokarp', 'kanji': '木ᴬᴾ', 'priority': '0', 'source_root': 'artokarp', 'source_line': '562'}, '木ᴱᴷ': {'esperanto': 'eritroksil', 'kanji': '木ᴱᴷ', 'priority': '0', 'source_root': 'eritroksil', 'source_line': '610'}, '木ᴱᵀ': {'esperanto': 'eŭkalipt', 'kanji': '木ᴱᵀ', 'priority': '0', 'source_root': 'eŭkalipt', 'source_line': '628'}, '木ᴴᴼ': {'esperanto': 'hortensi', 'kanji': '木ᴴᴼ', 'priority': '0', 'source_root': 'hortensi', 'source_line': '396'}, '木ᴴᵀ': {'esperanto': 'hematoksil', 'kanji': '木ᴴᵀ', 'priority': '0', 'source_root': 'hematoksil', 'source_line': '611'}, '木ᴾᴬ': {'esperanto': 'palisandr', 'kanji': '木ᴾᴬ', 'priority': '0', 'source_root': 'palisandr', 'source_line': '630'}, '木ᴾᴰ': {'esperanto': 'podokarp', 'kanji': '木ᴾᴰ', 'priority': '0', 'source_root': 'podokarp', 'source_line': '585'}, '鱼ᴸᵀ': {'esperanto': 'latimeri', 'kanji': '鱼ᴸᵀ', 'priority': '0', 'source_root': 'latimeri', 'source_line': '1638'}}
NEW_KEYS = set(['矛尾鱼ᴸ', '红ᴱ木ᴷ', '血ᴴᵀ木ᴷ', '足ᴾᴼ果', '面包果'])

def before_naut30(rows):
    old = [PRIOR.get(row["kanji"], row) for row in before_lip8(rows) if row["kanji"] not in NEW_KEYS]
    return sorted(old, key=lambda x: (-len(x["kanji"]), int(x["priority"]), x["kanji"], x["esperanto"]))

def test_reassignments_and_previous_snapshot():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    before = before_naut30(rows)
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before)
    assert hashlib.sha256(out.getvalue().encode()).hexdigest() == "c2b8bc8671ace79c3ca597eca79cedc6514e64995235f04a6ab50533faa73372"
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    raw = (app.ROOT / source["naut30_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == source["naut30_manifest_sha256"]
    reviewed = json.loads(raw)
    assert len(reviewed["changes"]) == 8
    owners = {x["current"]:r.replace("u^", "ŭ") for r,x in reviewed["changes"].items()}
    assert owners == {'血ᴴᵀ木ᴷ': 'hematoksil', '红ᴱ木ᴷ': 'eritroksil', '足ᴾᴼ果': 'podokarp', '矛尾鱼ᴸ': 'latimeri', '面包果': 'artokarp', '木ᴴᵀ': 'hortensi', '木ᴱᴷ': 'eŭkalipt', '木ᴾᴰ': 'palisandr'}
    expected = {r["kanji"]:r["esperanto"] for r in before} | owners | reviewed["linked_reverse_forms"]
    rows = before_lip8(rows)
    assert len(rows) == len(expected) == 11473
    assert {r["kanji"]:r["esperanto"] for r in rows} == expected


def test_both_editions_and_exported_readings():
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    approved = json.loads((app.ROOT / source["naut30_manifest"]).read_bytes())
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
            wanted.update({"血ᴴᵀ木ᴷin": "hematoksilin", "木ᴷ": "ksil", "果": "frukt", "矛尾鱼": "celakant",
                           "血ᴴᵀ": "hemat", "红ᴱ": "eritr", "足ᴾᴼ": "pod", "面包": "pan"})
        else:
            wanted = {"木ᴱᴷ": "eritroksil", "木ᴴᵀ": "hematoksil", "木ᴾᴰ": "podokarp"}
        for ix in [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(data)))
                               for data in (*app.edition_download_data(sid), effective(sid))]:
            for body, root in wanted.items():
                for suffix in ("", "o", "oj", "on", "ojn", "a", "aj", "e", "i", "is", "igi"):
                    assert app.convert_kanji_esperanto_to_alphabet(body + suffix, ix) == root + suffix, (body, suffix, root, sid)
