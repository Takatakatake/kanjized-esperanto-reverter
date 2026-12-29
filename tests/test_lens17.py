"""Protect reviewed assignments and preserve all previous inverse keys."""
import csv
import hashlib
import io
import json
from test_free114 import before_free114

from tools.build_reverter_dictionary_from_all_json import to_unicode_esperanto_root

import esperanto_converter as app


LENS17_CASES = (
    ("radiofoni", "射ᴿ声ᶠᴼᴿᴵ", "射ᴿ声ᶠᴼi"),
    ("stereofoni", "立体声ᶠᴼˢᴵ", "立体声ᶠᴼi"),
    ("endoskopi", "内ᴱᴰ镜ˢᴷᴱᴵ", "内ᴱᴰ镜ˢᴷi"),
    ("mikroskopi", "微镜ˢᴷᴹᴵ", "微镜ˢᴷi"),
    ("bronkoskopi", "支ᴮ镜ˢᴷᴮᴵ", "支ᴮ镜ˢᴷi"),
    ("ezofagoskopi", "食管镜ˢᴷᴱᴵ", "食管镜ˢᴷi"),
    ("faringoskopi", "咽镜ˢᴷᶠᴵ", "咽镜ˢᴷi"),
    ("gastroskopi", "胃ᴳ镜ˢᴷᴳᴵ", "胃ᴳ镜ˢᴷi"),
    ("oftalmoskopi", "目ᴼᶠ镜ˢᴷᴼᴵ", "目ᴼᶠ镜ˢᴷi"),
    ("otoskopi", "耳ᴼᵀ镜ˢᴷᴼᴵ", "耳ᴼᵀ镜ˢᴷi"),
    ("rektumoskopi", "直肠镜ˢᴷᴿᴵ", "直肠镜ˢᴷi"),
    ("spektroskopi", "谱镜ˢᴷˢᴵ", "谱镜ˢᴷi"),
    ("stereoskopi", "立体镜ˢᴷˢᴵ", "立体镜ˢᴷi"),
    ("stomatoskopi", "口ˢ镜ˢᴷˢᴵ", "口ˢ镜ˢᴷi"),
    ("stroboskopi", "闪ˢ镜ˢᴷˢᴵ", "闪ˢ镜ˢᴷi"),
    ("hiperestezi", "超感ᴱᴴᴵ", "超感ᴱi"),
    ("ekvizet", "问荆", "马ᴱ尾"),
)
CURRENT = app.CURRENT_INVERSE_SOURCE_ID
LEGACY = app.LEGACY_INVERSE_SOURCE_ID


def before_lens17(rows):
    forms = {root: (old, new) for root, old, new in LENS17_CASES}
    before = []
    for row in before_free114(rows):
        root = row["source_root"]
        if root in forms:
            prior, new = forms[root]
            if row["kanji"] == prior:
                assert row["source_line"] == "reverse-alias:20261228"
                continue
            assert row["kanji"] == new
            row = dict(row, kanji=prior)
        before.append(row)
    return sorted(before, key=lambda r: (-len(r["kanji"]), int(r["priority"]), r["kanji"], r["esperanto"]))


def test_assignment_change_and_original_snapshot():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    assert len(rows) == 11415
    old = io.StringIO()
    writer = csv.DictWriter(old, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before_lens17(rows))
    assert hashlib.sha256(old.getvalue().encode()).hexdigest() == "47769c0b38a718acda5720c813abff52b8a6b80b4195a01c50ae274f0a757739"
    meta = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    assert meta["revision"] == "free114-20261229"
    raw = (app.ROOT / meta["lens17_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == meta["lens17_manifest_sha256"]
    manifest = json.loads(raw)
    assert manifest["safe_reverse_aliases"] == {old: root for root, old, _ in LENS17_CASES}
    assert manifest["changes"] == {
        root: {"old": prior, "current": new} for root, prior, new in LENS17_CASES}
    assert manifest["linked_reverse_forms"] == {}
    for root, old_form, new_form in LENS17_CASES:
        assert meta["reverse_only_aliases"][old_form] == root
        assert new_form not in meta["reverse_only_aliases"]


def test_editions_and_all_exported_dictionary_formats():
    convert = app.convert_kanji_esperanto_to_alphabet
    for sid, download in [(CURRENT, app.current_effective_download_data), (LEGACY, app.legacy_effective_download_data)]:
        base = app.load_dictionary_source(sid)
        active = app.build_mapping_index_cached(app.effective_mapping_records(sid, base))
        exports = (*app.edition_download_data(sid), download(sid))
        tables = [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))) for raw in exports]
        for export_no, mapping in enumerate(tables):
            for ending in ("", "o", "oj", "on", "ojn", "a", "aj", "an", "ajn", "e", "i", "as", "is", "os", "us", "u", "ita"):
                for root, old, new in LENS17_CASES:
                    reading = to_unicode_esperanto_root(root) + ending
                    if sid == CURRENT:
                        assert convert(old + ending, mapping) == reading
                        assert convert(new + ending, mapping) == reading
                        if root.endswith("i"):
                            assert new.endswith("i")
                            assert convert(new[:-1] + ending, mapping) == root[:-1] + ending
                    elif root in FIXED:
                        assert convert(FIXED[root] + ending, mapping) == reading
                if sid == CURRENT:
                    for glyph, root in NORMAL.items():
                        assert convert(glyph + ending, mapping) == root + ending
            assert convert("马尾o", mapping) == "ĉevalvosto"
            assert convert("问荆o", mapping) == "ekvizeto"
            if sid == CURRENT:
                assert convert("马ᴱ尾o 马ᴱ尾opsidoj", mapping) == "ekvizeto ekvizetopsidoj"
                assert convert("器ᴼ化态ᴬo 器ᴼ化i", mapping) == "organizacio organizi"


FIXED = {
    "radiofoni": "射声ᴿᴵ",
    "stereofoni": "立体声ˢᴵ",
    "bronkoskopi": "支镜ᴮᴵ",
    "ezofagoskopi": "食管镜ᴱᴵ",
    "faringoskopi": "咽镜ᶠᴵ",
    "gastroskopi": "胃镜ᴳᴵ",
    "oftalmoskopi": "目镜ᴼᴵ",
    "otoskopi": "耳镜ᴼᴵ",
    "rektumoskopi": "直肠镜ᴿᴵ",
    "spektroskopi": "谱镜ˢᴵ",
    "stereoskopi": "立体镜ˢᴵ",
    "stomatoskopi": "口镜ˢᴵ",
    "stroboskopi": "闪镜ˢᴵ",
    "hiperestezi": "超感ᴴᴵ",
    "ekvizet": "问荆",
}
NORMAL = {
    "立体底ᶠᴼi": "stereofoni",
    "待o镜ˢᴷi": "otoskopi",
    "射ᴿo声ᶠᴵ": "radiofoni",
    "射ᴿo声ᶠᴼi": "radiofoni",
    "立体声ᶠᴼi": "stereofoni",
    "内ᴱᴰ镜ˢᴷi": "endoskopi",
    "微镜ˢᴷi": "mikroskopi",
    "支ᴮo镜ˢᴷi": "bronkoskopi",
    "食管o镜ˢᴷi": "ezofagoskopi",
    "咽o镜ˢᴷi": "faringoskopi",
    "胃ᴳo镜ˢᴷi": "gastroskopi",
    "目ᴼᶠo镜ˢᴷi": "oftalmoskopi",
    "耳ᴼᵀo镜ˢᴷi": "otoskopi",
    "直肠o镜ˢᴷi": "rektumoskopi",
    "谱o镜ˢᴷi": "spektroskopi",
    "立体镜ˢᴷi": "stereoskopi",
    "口ˢo镜ˢᴷi": "stomatoskopi",
    "闪ˢ镜ˢᴷi": "stroboskopi",
    "超感ᴱi": "hiperestezi",
}
