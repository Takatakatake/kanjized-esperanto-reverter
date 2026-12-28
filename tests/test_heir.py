"""Protect reviewed assignments and preserve all previous inverse keys."""
import csv
import hashlib
import io
import json
from test_inherit9 import before_inherit9

from tools.build_reverter_dictionary_from_all_json import to_unicode_esperanto_root

import esperanto_converter as app


HEIR_CASES = (
    ("metodik", "法ᴹᴷ", "法ᴹ学ᴵ"),
    ("metoksi", "甲氧", "甲ᴹᴱ氧"),
    ("etoksi", "乙氧", "乙ᴱᵀ氧"),
    ("eritropoezin", "红生素", "红ᴱ生ᴾ素"),
    ("hermafrodit", "两ᴴ性ᴬᶠ", "两性"),
    ("vulkaniz", "硫ⱽ化", "硫化"),
)
CURRENT = app.CURRENT_INVERSE_SOURCE_ID
LEGACY = app.LEGACY_INVERSE_SOURCE_ID


def before_heir(rows):
    forms = {root: (old, new) for root, old, new in HEIR_CASES}
    before = []
    for row in before_inherit9(rows):
        root = row["source_root"]
        if root in forms:
            prior, new = forms[root]
            if row["kanji"] == prior:
                assert row["source_line"] == "reverse-alias:20261227"
                continue
            assert row["kanji"] == new
            row = dict(row, kanji=prior)
        before.append(row)
    return sorted(before, key=lambda r: (-len(r["kanji"]), int(r["priority"]), r["kanji"], r["esperanto"]))


def test_assignment_change_and_original_snapshot():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    assert len(rows) == 11346
    old = io.StringIO()
    writer = csv.DictWriter(old, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before_heir(rows))
    assert hashlib.sha256(old.getvalue().encode()).hexdigest() == "9aa2e9f5554b5430be265ab4bd4e9e1a4bba4eadc2d506ef06461cc75e9daf91"
    meta = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    assert meta["revision"] == "inherit9-20261228"
    raw = (app.ROOT / meta["heir_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == meta["heir_manifest_sha256"]
    manifest = json.loads(raw)
    assert manifest["safe_reverse_aliases"] == {old: root for root, old, _ in HEIR_CASES}
    assert manifest["changes"] == {
        root: {"old": prior, "current": new} for root, prior, new in HEIR_CASES}
    assert manifest["linked_reverse_forms"] == {}
    for root, old_form, new_form in HEIR_CASES:
        assert meta["reverse_only_aliases"][old_form] == root
        assert new_form not in meta["reverse_only_aliases"]


def test_editions_and_all_exported_dictionary_formats():
    convert = app.convert_kanji_esperanto_to_alphabet
    for sid, download in [(CURRENT, app.current_effective_download_data), (LEGACY, app.legacy_effective_download_data)]:
        base = app.load_dictionary_source(sid)
        active = app.build_mapping_index_cached(app.effective_mapping_records(sid, base))
        exports = (*app.edition_download_data(sid), download(sid))
        tables = [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))) for raw in exports]
        for mapping in tables:
            for ending in ("", "o", "oj", "on", "ojn", "a", "aj", "an", "ajn", "e", "i", "as", "is", "os", "us", "u", "ita"):
                for root, old, new in HEIR_CASES:
                    reading = to_unicode_esperanto_root(root) + ending
                    # The frozen base files predate the supplemental 两ᴴ → herm.
                    effective = mapping is active or mapping is tables[-1]
                    if sid == LEGACY and not effective and root == "hermafrodit":
                        assert convert(old + ending, mapping) == "两ᴴafrodit" + ending
                    else:
                        assert convert(old + ending, mapping) == reading
                    if sid == CURRENT:
                        assert convert(new + ending, mapping) == reading
            for surface, reading in (
                ("两性o 两性ˢa 两性ˢ倾a", "hermafrodito ambaŭseksa ambaŭseksema"),
                ("两性性o 两性花a 伪ᴾ两性性o", "hermafroditeco hermafroditflora pseŭdohermafroditeco"),
                ("硫化ᴵᴰo 二ᴰᴵ硫化ᴵᴰo", "sulfido disulfido"),
                ("硫ⱽ化o 硫ⱽ化具o", "vulkanizo vulkanizilo"),
                ("法ᴹ学ᴵ家o", "metodikisto"),
                ("红ᴱo生ᴾino", "eritropoezino"),
            ):
                assert convert(surface, mapping) == reading
            assert convert("硫化o", mapping) == ("vulkanizo" if sid == CURRENT else "sulfido")
            if sid == CURRENT:
                assert convert("硫化具o 法ᴹ学ᴸᴳo 甲ᴹᴱ氧lo", mapping) == "vulkanizilo metodologio metoksilo"


def test_leave_custom_owners_untouched():
    custom = app.build_mapping_index_cached((("alia", "硫化", "0"), ("propra", "两性", "0")))
    assert app.convert_kanji_esperanto_to_alphabet("硫化o 两性o", custom) == "aliao proprao"
