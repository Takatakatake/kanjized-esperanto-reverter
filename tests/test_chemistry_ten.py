"""Pin the new readings, the preceding release and the archived edition."""
import csv
import hashlib
import io
import json

import pytest
from test_ortografi_seven import before_ortografi_seven
import esperanto_converter as app

CURRENT, LEGACY = app.CURRENT_INVERSE_SOURCE_ID, app.LEGACY_INVERSE_SOURCE_ID
CHEMISTRY_TEN_CASES = (
    ("angiom", "血管瘤", "脉ᴬᴺ瘤", None),
    ("granulom", "粒瘤", "粒ᴳᴺ瘤", None),
    ("ikneu^mon", "虫ᴵᴷ", "蜂ᴵ", None),
)
COMPONENTS = {"乙ᴱᵀ": "et", "丙ᴾᴿ": "prop", "己ᴴ": "heks",
              "甲ᴹᴱ基": "metil", "乙ᴱᵀ基": "etil", "丙ᴾᴿ基": "propil"}
WORDS = {
    "1,2-乙ᴱᵀan二olo": "1,2-etandiolo", "2-丙ᴾᴿen基o": "2-propenilo",
    "1,2-丙ᴾᴿan二olo": "1,2-propandiolo", "二甲ᴹᴱ氧fenolo": "dimetoksifenolo",
    "二乙ᴱᵀ基morfino": "dietilmorfino",
    **{"侧柏"+s+e: "tuj"+s+e for s in ("an", "ol", "on") for e in ("o", "oj", "on", "ojn")},
}


def before_chemistry_ten(rows):
    changes = {k: (old, new) for k, old, new, _ in CHEMISTRY_TEN_CASES}
    before = []
    for row in before_ortografi_seven(rows):
        k = row["source_root"]
        if k in changes:
            old, new = changes[k]
            if row["kanji"] == old:
                assert row["source_line"] == "reverse-alias:20261219"
                continue
            assert row["kanji"] == new
            row = dict(row, kanji=old)
        before.append(row)
    return sorted(before, key=lambda r: (-len(r["kanji"]), int(r["priority"]), r["kanji"], r["esperanto"]))


def test_release_delta():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    assert len(rows) == 11530
    old = io.StringIO()
    writer = csv.DictWriter(old, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before_chemistry_ten(rows))
    assert hashlib.sha256(old.getvalue().encode()).hexdigest() == "fd182290b3d1fe81f9f40f42c1358f2b5c0e7143451aa964c0c18991f315f9d9"
    assert hashlib.sha256(app.legacy_effective_download_data(LEGACY)).hexdigest() == (
        "7401d52cb1a1373d0a4fbc932f1d48dd3c0057eb811057c442e88c281c8f27a6")
    meta = json.loads((app.ROOT/"data/current_dictionary_source.json").read_bytes())
    assert meta["revision"] == "flower8-20270101"
    raw = (app.ROOT / meta["chemistry_ten_20261219_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == meta["chemistry_ten_20261219_manifest_sha256"]
    m = json.loads(raw)
    assert m["chemistry"] | m["thuja"] == COMPONENTS | WORDS


def index(source):
    frame = app.load_dictionary_source(source)
    return app.build_mapping_index_cached(app.effective_mapping_records(source, frame))


def test_replacements_and_legacy_spellings():
    new, old = index(CURRENT), index(LEGACY)
    restored = app.convert_kanji_esperanto_to_alphabet
    for mapping in [new] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(blob)))
                            for blob in (*app.edition_download_data(CURRENT),
                                         app.current_effective_download_data(CURRENT))]:
        for root, earlier, current, _ in CHEMISTRY_TEN_CASES:
            for e in ("", "o", "on", "oj", "ojn", "a", "aj", "e", "i"):
                assert restored(earlier+e, mapping) == ("iksod" if earlier == "虫ᴵᴷ" else root.replace("u^", "ŭ")) + e
                assert restored(current+e, mapping) == root.replace("u^", "ŭ")+e
        assert restored("甲 乙 丙 己 蜂 瘤 脉ᴬᴺ 粒ᴳᴺ", mapping) == "kiras etil propil si abel veruk angi granul"
    assert restored("侧柏ono", old) == "tujanono"
    assert restored("血管瘤o 粒瘤o 虫ᴵᴷo", old) == "angiomo granulomo ikneŭmono"


def test_learner_aliases_and_exact_boundaries():
    # Disabling whole-word readings must not also disable chemical
    # components, which are expected to work inside larger words.
    rec = app.effective_mapping_records(CURRENT, app.load_dictionary_source(CURRENT))
    base = app.build_mapping_index_cached(tuple(r for r in rec if r[1] not in WORDS))
    new = index(CURRENT)
    raw = app.current_effective_download_data(CURRENT)
    loaded = app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw)))
    assert new == loaded
    rev = app.convert_kanji_esperanto_to_alphabet
    assert len(WORDS) == 17
    assert rev("侧柏 侧柏o 侧柏on 侧柏ᵀᴼo 即o", new) == "tujan tujano tujanon tujono tujo"
    assert rev("侧柏ono，侧柏olo。侧柏ano！", new) == "tujono，tujolo。tujano！"
    assert rev("脉ᴬᴺ瘤o hem脉ᴬᴺ瘤o", new) == "angiomo hemangiomo"
    for key, owner in WORDS.items():
        assert rev("（"+key+"）", new) == "（"+owner+"）"
        assert rev(key.upper(), new) == owner
        for c in ("a","ĉ","0","水","_","-","’","'","@","%","\u0302","ᴷ"):
            for x in (key+c,c+key):
                assert rev(x, new) == rev(x, base)
    for body, owner in {"甲ᴹᴱ":"met","乙ᴱᵀ":"et","丙ᴾᴿ":"prop","己ᴴ":"heks"}.items():
        for ending in ("ano","anoj","anon","anojn","anolo"):
            assert rev(body+ending, new) == owner+ending
    for k,v in COMPONENTS.items():
        assert rev(k+"o",new) == v+"o"
    assert rev("甲ᴹᴱ基醇o 乙ᴱᵀ基o 丙ᴾᴿ基o",new) == "metilalkoholo etilo propilo"
    assert rev("侧柏ᵀᴼᴿ 甲ᴹᴱᴿ 乙ᴱᵀᴿ", new) == rev("侧柏ᵀᴼᴿ 甲ᴹᴱᴿ 乙ᴱᵀᴿ", base)
