"""Test the reviewed changes against the full preceding snapshot."""
import csv
import hashlib
import io
import json
from test_naut30 import before_naut30
import esperanto_converter as app

PRIOR = {'神经ᴺᵁ̆外科': {'esperanto': 'neŭrokirurgi', 'kanji': '神经ᴺᵁ̆外科', 'priority': '0', 'source_root': 'neu^rokirurgi', 'source_line': '9711'}, '微分同胚ᴰᴵ': {'esperanto': 'difeomorfi', 'kanji': '微分同胚ᴰᴵ', 'priority': '0', 'source_root': 'difeomorfi', 'source_line': '8051'}, '位似ᴴᴵ': {'esperanto': 'homoteti', 'kanji': '位似ᴴᴵ', 'priority': '0', 'source_root': 'homoteti', 'source_line': '7865'}, '同伦ᴴᴵ': {'esperanto': 'homotopi', 'kanji': '同伦ᴴᴵ', 'priority': '0', 'source_root': 'homotopi', 'source_line': '8099'}, '吞胞ᶜᴵ': {'esperanto': 'fagocit', 'kanji': '吞胞ᶜᴵ', 'priority': '0', 'source_root': 'fagocit', 'source_line': '10255'}, '外科ᴷᴵ': {'esperanto': 'kirurgi', 'kanji': '外科ᴷᴵ', 'priority': '0', 'source_root': 'kirurgi', 'source_line': '5712'}, '拍型ᶠᴵ': {'esperanto': 'fototipi', 'kanji': '拍型ᶠᴵ', 'priority': '0', 'source_root': 'fototipi', 'source_line': '9179'}, '煽动ᴰᴵ': {'esperanto': 'demagogi', 'kanji': '煽动ᴰᴵ', 'priority': '0', 'source_root': 'demagogi', 'source_line': '7689'}, '电型ᴱᴵ': {'esperanto': 'elektrotipi', 'kanji': '电型ᴱᴵ', 'priority': '0', 'source_root': 'elektrotipi', 'source_line': '9054'}, '白蛋白尿': {'esperanto': 'albuminuri', 'kanji': '白蛋白尿', 'priority': '0', 'source_root': 'albuminuri', 'source_line': '8754'}, '磷盐ᴬ尿': {'esperanto': 'fosfaturi', 'kanji': '磷盐ᴬ尿', 'priority': '0', 'source_root': 'fosfaturi', 'source_line': '9162'}, '糖ᴳᴸ尿': {'esperanto': 'glukuri', 'kanji': '糖ᴳᴸ尿', 'priority': '0', 'source_root': 'glukuri', 'source_line': '6616'}, '鱼ᴬᴿᴷ': {'esperanto': 'arkiteŭt', 'kanji': '鱼ᴬᴿᴷ', 'priority': '0', 'source_root': 'arkiteu^t', 'source_line': '4865'}, '人ᴬ吞': {'esperanto': 'antropofag', 'kanji': '人ᴬ吞', 'priority': '0', 'source_root': 'antropofag', 'source_line': '10228'}, '剖ᴬᴵ': {'esperanto': 'anatomi', 'kanji': '剖ᴬᴵ', 'priority': '0', 'source_root': 'anatomi', 'source_line': '6919'}, '哲ᶠᴵ': {'esperanto': 'filozofi', 'kanji': '哲ᶠᴵ', 'priority': '0', 'source_root': 'filozofi', 'source_line': '4740'}, '宏ᴹ吞': {'esperanto': 'makrofag', 'kanji': '宏ᴹ吞', 'priority': '0', 'source_root': 'makrofag', 'source_line': '9582'}, '教ᴾᴵ': {'esperanto': 'pedagogi', 'kanji': '教ᴾᴵ', 'priority': '0', 'source_root': 'pedagogi', 'source_line': '1891'}, '无ᴬ尿': {'esperanto': 'anuri', 'kanji': '无ᴬ尿', 'priority': '0', 'source_root': 'anuri', 'source_line': '8815'}, '氮ᴬ尿': {'esperanto': 'azoturi', 'kanji': '氮ᴬ尿', 'priority': '0', 'source_root': 'azoturi', 'source_line': '8870'}, '百亩ᴴ': {'esperanto': 'hektar', 'kanji': '百亩ᴴ', 'priority': '0', 'source_root': 'hektar', 'source_line': 'reverse-alias:20261123'}, '糖ᴳ尿': {'esperanto': 'glukozuri', 'kanji': '糖ᴳ尿', 'priority': '0', 'source_root': 'glukozuri', 'source_line': '6617'}, '茸ˢᵀ': {'esperanto': 'strofari', 'kanji': '茸ˢᵀ', 'priority': '0', 'source_root': 'strofari', 'source_line': '5556'}, '茸ᴱᴺ': {'esperanto': 'entolom', 'kanji': '茸ᴱᴺ', 'priority': '0', 'source_root': 'entolom', 'source_line': '5532'}, '茸ᴹᴺ': {'esperanto': 'micen', 'kanji': '茸ᴹᴺ', 'priority': '0', 'source_root': 'micen', 'source_line': '5500'}, '茸ᶠᴸ': {'esperanto': 'foliot', 'kanji': '茸ᶠᴸ', 'priority': '0', 'source_root': 'foliot', 'source_line': '5513'}, '茸ⱽᴸ': {'esperanto': 'volvariel', 'kanji': '茸ⱽᴸ', 'priority': '0', 'source_root': 'volvariel', 'source_line': '5564'}, '菌ˢᵀ': {'esperanto': 'strofari', 'kanji': '菌ˢᵀ', 'priority': '0', 'source_root': 'strofari', 'source_line': 'reverse-alias:20261201'}, '菌ᴮ吞': {'esperanto': 'bakteriofag', 'kanji': '菌ᴮ吞', 'priority': '0', 'source_root': 'bakteriofag', 'source_line': '8873'}, '菌ᴱᴺ': {'esperanto': 'entolom', 'kanji': '菌ᴱᴺ', 'priority': '0', 'source_root': 'entolom', 'source_line': 'reverse-alias:20261201'}, '菌ᴹᴺ': {'esperanto': 'micen', 'kanji': '菌ᴹᴺ', 'priority': '0', 'source_root': 'micen', 'source_line': 'reverse-alias:20261201'}, '菌ᶠᴸ': {'esperanto': 'foliot', 'kanji': '菌ᶠᴸ', 'priority': '0', 'source_root': 'foliot', 'source_line': 'reverse-alias:20261201'}, '菌ⱽᴸ': {'esperanto': 'volvariel', 'kanji': '菌ⱽᴸ', 'priority': '0', 'source_root': 'volvariel', 'source_line': 'reverse-alias:20261201'}, '贝ᴬᴿ': {'esperanto': 'arkiteŭt', 'kanji': '贝ᴬᴿ', 'priority': '0', 'source_root': 'arkiteu^t', 'source_line': 'reverse-alias:20261219'}, '鱼ᴬᴷ': {'esperanto': 'akantias', 'kanji': '鱼ᴬᴷ', 'priority': '0', 'source_root': 'akantias', 'source_line': 'reverse-alias:20261213'}, '公顷': {'esperanto': 'hektar', 'kanji': '公顷', 'priority': '0', 'source_root': 'hektar', 'source_line': 'reverse-alias:20261123'}, '百亩': {'esperanto': 'hektar', 'kanji': '百亩', 'priority': '0', 'source_root': 'hektar', 'source_line': '5800'}, '蚁吞': {'esperanto': 'mirmekofag', 'kanji': '蚁吞', 'priority': '0', 'source_root': 'mirmekofag', 'source_line': '1444'}}
NEW_KEYS = set(['aceton尿', 'aceton尿ᵁᴿ', 'hemoglobin尿', 'hemoglobin尿ᵁᴿ', '人ᴬo吞', '人ᴬ吞ᶠᴳ', '位似i', '剖i', '同伦i', '吞o胞ᶜᴵ', '吞ᶠᴳ胞ᶜᴵ', '哲i', '外科i', '宏ᴹ吞ᶠᴳ', '微分同胚i', '拍型i', '教ᴾi', '无ᴬ尿ᵁᴿ', '氮ᴬ尿ᵁᴿ', '煽动i', '电型i', '白蛋白尿ᵁᴿ', '百ᴴ亩', '磷盐ᴬ尿ᵁᴿ', '神经ᴺᵁ̆外科i', '糖ᴳᴸ尿ᵁᴿ', '糖ᴳ尿ᵁᴿ', '茸ˢ', '茸ᴱ', '茸ᴹ', '茸ᶠ', '茸ⱽ', '菌ᴮo吞', '菌ᴮ吞ᶠᴳ', '蚁吞ᶠᴳ'])

def before_fag29(rows):
    old = [PRIOR.get(row["kanji"], row) for row in before_naut30(rows) if row["kanji"] not in NEW_KEYS]
    return sorted(old, key=lambda x: (-len(x["kanji"]), int(x["priority"]), x["kanji"], x["esperanto"]))

def test_reassignments_and_previous_snapshot():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    before = before_fag29(rows)
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before)
    assert hashlib.sha256(out.getvalue().encode()).hexdigest() == "a836ab4e0df7716ab934e8182eb772fc223ca2255de2d3095f01344ac0c8aafb"
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    raw = (app.ROOT / source["fag29_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == source["fag29_manifest_sha256"]
    reviewed = json.loads(raw)
    assert len(reviewed["changes"]) == 29
    owners = {x["current"]:r.replace("u^", "ŭ") for r,x in reviewed["changes"].items()}
    assert owners == {'鱼ᴬᴷ': 'arkiteŭt', '茸ᴹ': 'micen', '茸ᶠ': 'foliot', '茸ᴱ': 'entolom', '茸ˢ': 'strofari', '茸ⱽ': 'volvariel', '菌ᴮ吞ᶠᴳ': 'bakteriofag', '吞ᶠᴳ胞ᶜᴵ': 'fagocit', '人ᴬ吞ᶠᴳ': 'antropofag', '宏ᴹ吞ᶠᴳ': 'makrofag', '拍型i': 'fototipi', '电型i': 'elektrotipi', '百ᴴ亩': 'hektar', '无ᴬ尿ᵁᴿ': 'anuri', '白蛋白尿ᵁᴿ': 'albuminuri', '氮ᴬ尿ᵁᴿ': 'azoturi', '磷盐ᴬ尿ᵁᴿ': 'fosfaturi', '糖ᴳᴸ尿ᵁᴿ': 'glukuri', '糖ᴳ尿ᵁᴿ': 'glukozuri', '蚁吞ᶠᴳ': 'mirmekofag', '剖i': 'anatomi', '煽动i': 'demagogi', '微分同胚i': 'difeomorfi', '哲i': 'filozofi', '位似i': 'homoteti', '同伦i': 'homotopi', '外科i': 'kirurgi', '教ᴾi': 'pedagogi', '神经ᴺᵁ̆外科i': 'neŭrokirurgi'}
    expected = {r["kanji"]:r["esperanto"] for r in before} | owners | reviewed["linked_reverse_forms"]
    rows = before_naut30(rows)
    assert len(rows) == len(expected) == 11468
    assert {r["kanji"]:r["esperanto"] for r in rows} == expected


def test_both_editions_and_exported_readings():
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    approved = json.loads((app.ROOT / source["fag29_manifest"]).read_bytes())
    assert len(approved['safe_reverse_aliases']) == 29
    for sid, effective in ((app.CURRENT_INVERSE_SOURCE_ID, app.current_effective_download_data),
                           (app.LEGACY_INVERSE_SOURCE_ID, app.legacy_effective_download_data)):
        active = app.build_mapping_index_cached(app.effective_mapping_records(sid, app.load_dictionary_source(sid)))
        current = sid == app.CURRENT_INVERSE_SOURCE_ID
        if current:
            wanted = {body: root.replace("u^", "ŭ") for body, root in approved["safe_reverse_aliases"].items()}
            wanted.update({v["current"]: r.replace("u^", "ŭ") for r, v in approved["changes"].items()})
            wanted.update(approved["linked_reverse_forms"])


            wanted.update({v: r.replace("u^", "ŭ") for v, r in approved["previous_aliases"].items()})
            wanted.update({"鱼ᴬᴷ": "arkiteŭt", "鲨ᴬ": "akantias", "吞": "glut", "吞ᶠ": "faĝ",
                           "吞ᶠᴳ": "fag", "尿": "urin", "尿ᵁᴿ": "ur", "鸟ᵁᴿ": "uri", "兽ᴹ": "marmoz",
                           "菌ᴮo吞ᶠᴳ": "bakteriofag", "吞ᶠᴳo胞ᶜᴵ": "fagocit",
                           "神经ᴺᵁ̆o外科i": "neŭrokirurgi", "蚁吞ᶠᴳ科ᴱ": "mirmekofaged"})
        else:
            wanted = {"鱼ᴬᴷ": "akantias", "照": "fotograf", "尿": "urin", "吞": "glut"}
        for ix in [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(data)))
                               for data in (*app.edition_download_data(sid), effective(sid))]:
            for body, root in wanted.items():
                for suffix in ("", "o", "oj", "on", "ojn", "a", "aj", "e", "i", "is", "igi"):
                    # An initial i completes the current spelling before any suffix.
                    tail = suffix[1:] if body == "神经ᴺᵁ̆外科" and suffix.startswith("i") else suffix
                    assert app.convert_kanji_esperanto_to_alphabet(body + suffix, ix) == root + tail, (body, suffix, root, sid)
