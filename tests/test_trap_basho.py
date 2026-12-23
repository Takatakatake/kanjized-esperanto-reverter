"""Water caltrops, Japanese fiber bananas and distinct historical spellings."""
import csv
import hashlib
import io
import json
from test_resin_iz import before_resin_iz

from tools.build_reverter_dictionary_from_all_json import to_unicode_esperanto_root

import esperanto_converter as app


TRAP_BASHO_CASES = (
    ("trap", "草ᵀᴾ", "菱ᵀ"),
    ("bas^o", "草ᴮˢ̂", "蕉ᴮˢ̂"),
)
CURRENT = app.CURRENT_INVERSE_SOURCE_ID
LEGACY = app.LEGACY_INVERSE_SOURCE_ID


def before_trap_basho(rows):
    forms = {root: (old, new) for root, old, new in TRAP_BASHO_CASES}
    before = []
    for row in before_resin_iz(rows):
        root = row["source_root"]
        if root in forms:
            prior, new = forms[root]
            if row["kanji"] == prior:
                assert row["source_line"] == "reverse-alias:20261220"
                continue
            assert row["kanji"] == new
            row = dict(row, kanji=prior)
        before.append(row)
    return sorted(before, key=lambda r: (-len(r["kanji"]), int(r["priority"]), r["kanji"], r["esperanto"]))


def test_two_changes_and_original_snapshot():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    assert len(rows) == 11313
    old = io.StringIO()
    writer = csv.DictWriter(old, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before_trap_basho(rows))
    assert hashlib.sha256(old.getvalue().encode()).hexdigest() == "4576acfe86a57d5a33d4c956cee1d53264ffbbfc99b5ff97dec61a809f9218a7"
    meta = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    assert meta["revision"] == "raflezi-five-20261224"
    raw = (app.ROOT / meta["trap_basho_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == meta["trap_basho_manifest_sha256"]
    manifest = json.loads(raw)
    assert manifest["safe_reverse_aliases"] == {old: root for root, old, _ in TRAP_BASHO_CASES}
    assert manifest["changes"] == {
        root: {"old": prior, "current": new} for root, prior, new in TRAP_BASHO_CASES}
    assert manifest["linked_reverse_forms"] == {}


def test_editions_and_all_exported_dictionary_formats():
    convert = app.convert_kanji_esperanto_to_alphabet
    for sid, download in [(CURRENT, app.current_effective_download_data), (LEGACY, app.legacy_effective_download_data)]:
        base = app.load_dictionary_source(sid)
        active = app.build_mapping_index_cached(app.effective_mapping_records(sid, base))
        for mapping in [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw)))
                                    for raw in (*app.edition_download_data(sid), download(sid))]:
            for ending in ("", "o", "oj", "on", "ojn", "a", "aj", "an", "ajn", "e", "i", "as", "is", "os", "us", "u", "ita"):
                for root, old, new in TRAP_BASHO_CASES:
                    reading = to_unicode_esperanto_root(root) + ending
                    assert convert(old + ending, mapping) == reading
                    if sid == CURRENT:
                        assert convert(new + ending, mapping) == reading
                assert convert("trap员" + ending, mapping) == "trapan" + ending
                assert convert("Trap员" + ending.upper(), mapping) == "trapan" + ending
                assert convert("菱" + ending, mapping) == "romb" + ending
                assert convert("菱ᴸ" + ending, mapping) == "lozanĝ" + ending
                assert convert("蕉" + ending, mapping) == "banan" + ending
                assert convert("蕉ᴾ" + ending, mapping) == "pizang" + ending
                assert convert("垃圾" + ending, mapping) == "spam" + ending
            if sid == CURRENT:
                assert convert("菱ᵀo 菱ᵀoJ 蕉ᴮˢ̂O 蕉ᴮˢ̂ojn", mapping) == "trapo trapoj baŝoo baŝoojn"
                assert convert("草ᵀᴾo 草ᴮˢ̂o TRAP员O baŝo", mapping) == "trapo baŝoo trapano baŝo"
                assert convert("菱ᵀᴷo 蕉ᴮˢo 蕉ᴮˢ̂ᴹo", mapping) == "菱ᵀᴷo 蕉ᴮˢo 蕉ᴮˢ̂ᴹo"
                assert convert("粒石ᴸᵀo 腰果ᴬᴺo 豆ᴮo 豆ᴰᴿo", mapping) == "kokolito anakardio baŭhinio dero"
                assert convert("a气候化i 调ᴷi", mapping) == "aklimatizi klimatizi"


def test_leave_custom_owners_untouched():
    custom = app.build_mapping_index_cached((("alia", "菱ᵀ", "0"), ("propra", "蕉ᴮˢ̂", "0")))
    assert app.convert_kanji_esperanto_to_alphabet("菱ᵀo 蕉ᴮˢ̂o", custom) == "aliao proprao"
