"""Test the reviewed changes against the full preceding snapshot."""
import csv
import hashlib
import io
import json
from test_om8 import before_om8
import esperanto_converter as app

PRIOR = {'神经ᴺᵁ̆瘤': {'esperanto': 'neŭrom', 'kanji': '神经ᴺᵁ̆瘤', 'priority': '0', 'source_root': 'neu^rom', 'source_line': '9713'}, '软骨ᴷᴺ瘤': {'esperanto': 'kondrom', 'kanji': '软骨ᴷᴺ瘤', 'priority': '0', 'source_root': 'kondrom', 'source_line': '9494'}, '粒ᴳᴺ瘤': {'esperanto': 'granulom', 'kanji': '粒ᴳᴺ瘤', 'priority': '0', 'source_root': 'granulom', 'source_line': '8152'}, '脂ᴸᴵ瘤': {'esperanto': 'lipom', 'kanji': '脂ᴸᴵ瘤', 'priority': '0', 'source_root': 'lipom', 'source_line': '9564'}, '脉ᴬᴺ瘤': {'esperanto': 'angiom', 'kanji': '脉ᴬᴺ瘤', 'priority': '0', 'source_root': 'angiom', 'source_line': '8506'}, '上皮瘤': {'esperanto': 'epiteliom', 'kanji': '上皮瘤', 'priority': '0', 'source_root': 'epiteliom', 'source_line': '9102'}, '乳头瘤': {'esperanto': 'papilom', 'kanji': '乳头瘤', 'priority': '0', 'source_root': 'papilom', 'source_line': '7726'}, '唾生ᴳ': {'esperanto': 'sialogen', 'kanji': '唾生ᴳ', 'priority': '0', 'source_root': 'sialogen', 'source_line': '10005'}, '柑盐ᴬ': {'esperanto': 'citrat', 'kanji': '柑盐ᴬ', 'priority': '0', 'source_root': 'citrat', 'source_line': '8960'}, '省主义': {'esperanto': 'provincialism', 'kanji': '省主义', 'priority': '0', 'source_root': 'provincialism', 'source_line': '9922'}, '腺ᴬ瘤': {'esperanto': 'adenom', 'kanji': '腺ᴬ瘤', 'priority': '0', 'source_root': 'adenom', 'source_line': '8709'}, '血管瘤': {'esperanto': 'angiom', 'kanji': '血管瘤', 'priority': '0', 'source_root': 'angiom', 'source_line': 'reverse-alias:20261219'}, '鸟ᴼ嘴': {'esperanto': 'ornitorink', 'kanji': '鸟ᴼ嘴', 'priority': '0', 'source_root': 'ornitorink', 'source_line': '9761'}, '黑ᴹ瘤': {'esperanto': 'melanom', 'kanji': '黑ᴹ瘤', 'priority': '0', 'source_root': 'melanom', 'source_line': '9611'}, '内渗': {'esperanto': 'endosmoz', 'kanji': '内渗', 'priority': '0', 'source_root': 'endosmoz', 'source_line': '9081'}, '欧议': {'esperanto': 'eŭroparlament', 'kanji': '欧议', 'priority': '0', 'source_root': 'eu^roparlament', 'source_line': '7677'}, '畸瘤': {'esperanto': 'teratom', 'kanji': '畸瘤', 'priority': '0', 'source_root': 'teratom', 'source_line': '10104'}, '粒瘤': {'esperanto': 'granulom', 'kanji': '粒瘤', 'priority': '0', 'source_root': 'granulom', 'source_line': 'reverse-alias:20261219'}, '纤瘤': {'esperanto': 'fibrom', 'kanji': '纤瘤', 'priority': '0', 'source_root': 'fibrom', 'source_line': '9136'}, '肌瘤': {'esperanto': 'miom', 'kanji': '肌瘤', 'priority': '0', 'source_root': 'miom', 'source_line': '8044'}, '骨瘤': {'esperanto': 'ostom', 'kanji': '骨瘤', 'priority': '0', 'source_root': 'ostom', 'source_line': '9780'}}
NEW_KEYS = set(['papil瘤', '上皮瘤ᴼᴹ', '乳头瘤ᴼᴹ', '内ᴱᴰ渗', '唾ore', '唾o生ᴳ', '唾ˢᴵ', '唾ˢᴵ生ᴳ', '嘴o头ᶜ', '嘴ᴿ', '柑al', '柑ᶜᴵ', '柑ᶜᴵ盐ᴬ', '欧议会', '畸瘤ᴼᴹ', '瘤ᴼᴹ', '省ᴾ主义', '神经ᴺᵁ̆瘤ᴼᴹ', '粒ᴳᴺ瘤ᴼᴹ', '纤瘤ᴼᴹ', '肌瘤ᴼᴹ', '脂ᴸᴵ瘤ᴼᴹ', '脉ᴬᴺ瘤ᴼᴹ', '腺ᴬ瘤ᴼᴹ', '软骨ᴷᴺ瘤ᴼᴹ', '骨瘤ᴼᴹ', '鸟ᴼo嘴', '鸟ᴼ嘴ᴿ', '黑ᴹ瘤ᴼᴹ'])

def before_om19(rows):
    old = [PRIOR.get(row["kanji"], row) for row in before_om8(rows) if row["kanji"] not in NEW_KEYS]
    return sorted(old, key=lambda x: (-len(x["kanji"]), int(x["priority"]), x["kanji"], x["esperanto"]))

def test_reassignments_and_previous_snapshot():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    before = before_om19(rows)
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before)
    assert hashlib.sha256(out.getvalue().encode()).hexdigest() == "718cfc4b0ee9bf1fc44599e3db86f83c6823cf1581f1bfe415ce06a046a2a78b"
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    raw = (app.ROOT / source["om19_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == source["om19_manifest_sha256"]
    reviewed = json.loads(raw)
    assert len(reviewed["changes"]) == 19
    owners = {x["current"]:r.replace("u^", "ŭ") for r,x in reviewed["changes"].items()}
    assert owners == {'鸟ᴼ嘴ᴿ': 'ornitorink', '唾ˢᴵ生ᴳ': 'sialogen', '内ᴱᴰ渗': 'endosmoz', '柑ᶜᴵ盐ᴬ': 'citrat', '欧议会': 'eŭroparlament', '腺ᴬ瘤ᴼᴹ': 'adenom', '脉ᴬᴺ瘤ᴼᴹ': 'angiom', '上皮瘤ᴼᴹ': 'epiteliom', '纤瘤ᴼᴹ': 'fibrom', '粒ᴳᴺ瘤ᴼᴹ': 'granulom', '软骨ᴷᴺ瘤ᴼᴹ': 'kondrom', '脂ᴸᴵ瘤ᴼᴹ': 'lipom', '黑ᴹ瘤ᴼᴹ': 'melanom', '肌瘤ᴼᴹ': 'miom', '神经ᴺᵁ̆瘤ᴼᴹ': 'neŭrom', '骨瘤ᴼᴹ': 'ostom', '乳头瘤ᴼᴹ': 'papilom', '畸瘤ᴼᴹ': 'teratom', '省ᴾ主义': 'provincialism'}
    expected = {r["kanji"]:r["esperanto"] for r in before} | owners | reviewed["linked_reverse_forms"]
    rows = before_om8(rows)
    assert len(rows) == len(expected) == 11514
    assert {r["kanji"]:r["esperanto"] for r in rows} == expected


def test_both_editions_and_exported_readings():
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    approved = json.loads((app.ROOT / source["om19_manifest"]).read_bytes())
    assert len(approved['safe_reverse_aliases']) == 19
    for sid, effective in ((app.CURRENT_INVERSE_SOURCE_ID, app.current_effective_download_data),
                           (app.LEGACY_INVERSE_SOURCE_ID, app.legacy_effective_download_data)):
        active = app.build_mapping_index_cached(app.effective_mapping_records(sid, app.load_dictionary_source(sid)))
        current = sid == app.CURRENT_INVERSE_SOURCE_ID
        if current:
            wanted = {body: root.replace("u^", "ŭ") for body, root in approved["safe_reverse_aliases"].items()}
            wanted.update({v["current"]: r.replace("u^", "ŭ") for r, v in approved["changes"].items()})
            wanted.update(approved["linked_reverse_forms"])
            wanted.update({v: r.replace("u^", "ŭ") for v, r in approved["previous_aliases"].items()})
            wanted.update({'嘴': 'bek', '唾': 'saliv', '柑': 'citrus', '瘤': 'veruk', '瘤ᴼ': 'onk', '瘤ᵀ': 'tumor', '硅铝': 'sial', '琴ᶜ': 'citr', '议会': 'parlament', '员': 'an', '省ᴾ': 'provinc', '省ᴾᴸ': 'provincial', '内': 'en', '内ᴱᴰ': 'endo', '渗': 'osmoz', '鸟ᴼo嘴ᴿ': 'ornitorink', '唾ˢᴵo生ᴳ': 'sialogen', '嘴ᴿo头ᶜ': 'rinkocefal', '唾ˢᴵore': 'sialore', '柑ᶜᴵal': 'citral', 'papil瘤ᴼᴹ': 'papilom', '欧议会员': 'eŭroparlamentan', '欧议员': 'eŭroparlamentan'})
        else:
            wanted = {"省ᴾ主义":"provincism","欧议会":"eŭroparlamentkongres","语学ᴵ":"lingvik","间语学ᴵ":"interlingvik","木ᴱᴷ": "eritroksil", "木ᴴᵀ": "hematoksil", "木ᴾᴰ": "podokarp"}
        for ix in [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(data)))
                               for data in (*app.edition_download_data(sid), effective(sid))]:
            for body, root in wanted.items():
                for suffix in ("", "o", "oj", "on", "ojn", "a", "aj", "e", "i", "is", "igi"):
                    assert app.convert_kanji_esperanto_to_alphabet(body + suffix, ix) == root + suffix, (body, suffix, root, sid)
