"""Test the reviewed changes against the full preceding snapshot."""
import csv
import hashlib
import io
import json
import esperanto_converter as app

PRIOR = {'鸟ᴬᴾ': {'esperanto': 'apterig', 'kanji': '鸟ᴬᴾ', 'priority': '0', 'source_root': 'apterig', 'source_line': '1104'}, '鲸ᴺ': {'esperanto': 'narval', 'kanji': '鲸ᴺ', 'priority': '0', 'source_root': 'narval', 'source_line': '4490'}}
NEW_KEYS = set(['一角鲸', '无ᴬ翅ᴾᴳ'])

def before_wing2(rows):
    old = [PRIOR.get(row["kanji"], row) for row in rows if row["kanji"] not in NEW_KEYS]
    return sorted(old, key=lambda x: (-len(x["kanji"]), int(x["priority"]), x["kanji"], x["esperanto"]))

def test_reassignments_and_previous_snapshot():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    before = before_wing2(rows)
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before)
    assert hashlib.sha256(out.getvalue().encode()).hexdigest() == "2d8a50ff848551adb5251cf5a5bde1b361b6d2ce5dd8126c7124a933efc461c3"
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    raw = (app.ROOT / source["wing2_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == source["wing2_manifest_sha256"]
    reviewed = json.loads(raw)
    assert len(reviewed["changes"]) == 2
    owners = {x["current"]:r.replace("u^", "ŭ") for r,x in reviewed["changes"].items()}
    assert owners == {'一角鲸': 'narval', '无ᴬ翅ᴾᴳ': 'apterig'}
    expected = {r["kanji"]:r["esperanto"] for r in before} | owners | reviewed["linked_reverse_forms"]
    assert len(rows) == len(expected) == 11538
    assert {r["kanji"]:r["esperanto"] for r in rows} == expected


def test_both_editions_and_exported_readings():
    source = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    approved = json.loads((app.ROOT / source["wing2_manifest"]).read_bytes())
    assert len(approved['safe_reverse_aliases']) == 2
    for sid, effective in ((app.CURRENT_INVERSE_SOURCE_ID, app.current_effective_download_data),
                           (app.LEGACY_INVERSE_SOURCE_ID, app.legacy_effective_download_data)):
        active = app.build_mapping_index_cached(app.effective_mapping_records(sid, app.load_dictionary_source(sid)))
        current = sid == app.CURRENT_INVERSE_SOURCE_ID
        if current:
            wanted = {body: root.replace("u^", "ŭ") for body, root in approved["safe_reverse_aliases"].items()}
            wanted.update({v["current"]: r.replace("u^", "ŭ") for r, v in approved["changes"].items()})
            wanted.update(approved["linked_reverse_forms"])
            wanted.update({v: r.replace("u^", "ŭ") for v, r in approved["previous_aliases"].items()})
            wanted.update({'一':'unu','角':'angul','鲸':'balen','鸟':'bird','无':'sen','无ᴬ':'an','翅':'pter','翅ᴾᴳ':'pterig','无ᴬ液':'aneroid','无ᴬ足ᴾᴼ':'apod','无ᴬ瓣ᴾ':'apetal','虎鲸':'ork','鸟ᴷ':'kivi','防ᴾᶠ':'profilakt','防ᴾᶠ学ᴵ':'profilaktik','生ᴳᴿ具ᴬ':'generator','民ᶜ化':'civiliz','民ᶜ化态ᴬ':'civilizaci','防ᴾ':'prevent','发电':'dinam','防':'defend','鸟ᴬᴾ':'apterig','鲸ᴺ':'narval','防ᴾᴿ学ᴵ':'profilaktik','花':'flor','木':'lign','虫':'insekt','菌':'fung','果':'frukt','柑ᴳ':'grapfrukt','茸ᴷᴸ':'klitocib','茸ᴾᴸ':'plute','蛾ᶠ':'falen','蜂ᴵ':'ikneŭmon','油棕':'ele','切ᴵ能ᴵ':'inciziv','胞子脉ᴬᴺ':'sporangi','迷':'zelot','迷信':'superstiĉ','芋':'kolokazi','松ˢ':'strob','苹ᴹ':'malus','草ᶜᴳ':'cinoglos','草ᴷᴺ':'kenopodi','信':'kred', '迷宫':'labirint', '乐迷':'meloman', '迷幻':'psikedel', '红':'ruĝ', '尾':'vost', '者':'ul', '红尾者':'ruĝvostul', '红尾':'fenikur', '鸟ᶠᴺ':'fenikur', '马ᴴ尾':'hipurid', '穿ᴾᴿ':'perfor', '草ᶜᴺ':'centaŭri','草ᴹᴾ':'melampir'})
        else:
            wanted = {'鲸ᴺ':'narval','鸟ᴬᴾ':'apterig','防ᴾᶠ':'profilaktik','教ᶜ':'civiliz','发电ᴳ':'generator','防ᴾᴿ':'profilakt','插ᴵᵀ':'interpol','博爱者':'filantrop','博爱':'filantropi','果ᴳᴿ':'grapfrukt','菌ᴷᴸ':'klitocib','菌ᴾᴸ':'plute','木ᴱᴸ':'ele','虫ᴵᴷ':'ikneŭmon','虫ᶠᴸ':'falen','花ᴴ':'花ᴴ','花ᴴᴰ':'花ᴴᴰ','木ᴹˢ':'malus','木ˢᵀ':'strob','草ᴷᴷ':'krokiz','草ᴷᶻ':'kolokazi','草ᵀᴳ':'tetragoni','木ᶻᴺ':'zantoksil','迷':'superstiĉ','迷ᶻ':'zelot','迷信':'superstiĉkred','信':'kred','迷宫':'labirint','乐迷':'meloman','迷幻':'psikedel','红':'ruĝ', '尾':'vost', '者':'ul', '红尾者':'ruĝvostul', '红尾':'ruĝvost', '鸟ᶠᴺ':'fenikur','穿ᴾᴿ':'permeabl', '草ᶜᴺ':'cinar','草ᴹᴾ':'menisperm'}
        for ix in [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(data)))
                               for data in (*app.edition_download_data(sid), effective(sid))]:
            for body, root in wanted.items():
                for suffix in ("", "o", "oj", "on", "ojn", "a", "aj", "e", "i", "is", "igi"):
                    # Existing correlatives such as nenio take priority over sen + o.
                    expected = "neni" if body == "无" and suffix.startswith(("o", "a", "e")) else root
                    assert app.convert_kanji_esperanto_to_alphabet(body + suffix, ix) == expected + suffix, (body, suffix, expected, sid)
            if current:
                assert app.convert_kanji_esperanto_to_alphabet("无ᴬ翅ᴾᴳo形aj", ix) == "apterigoformaj"
