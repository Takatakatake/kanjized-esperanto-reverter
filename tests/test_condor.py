"""Protect reviewed assignments and preserve all previous inverse keys."""
import csv
import hashlib
import io
import json
from test_raflezi_five import before_raflezi_five

from tools.build_reverter_dictionary_from_all_json import to_unicode_esperanto_root

import esperanto_converter as app


CONDOR_CASES = (
    ("kondor", "鸟ᴷᴼ", "秃鹰ᴷᴺ"),
    ("katart", "鸟ᴷᴬ", "秃鹰ᴷ"),
)
CURRENT = app.CURRENT_INVERSE_SOURCE_ID
LEGACY = app.LEGACY_INVERSE_SOURCE_ID


def before_condor(rows):
    forms = {root: (old, new) for root, old, new in CONDOR_CASES}
    before = []
    for row in before_raflezi_five(rows):
        root = row["source_root"]
        if root in forms:
            prior, new = forms[root]
            if row["kanji"] == prior:
                assert row["source_line"] == "reverse-alias:20261221"
                continue
            assert row["kanji"] == new
            row = dict(row, kanji=prior)
        before.append(row)
    return sorted(before, key=lambda r: (-len(r["kanji"]), int(r["priority"]), r["kanji"], r["esperanto"]))


def test_assignment_change_and_original_snapshot():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    assert len(rows) == 11313
    old = io.StringIO()
    writer = csv.DictWriter(old, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before_condor(rows))
    assert hashlib.sha256(old.getvalue().encode()).hexdigest() == "77ba46ee5b691b01b704d8164e1315edf1e842285a210f289c7e93fbdc5a30c3"
    meta = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    assert meta["revision"] == "raflezi-five-20261224"
    raw = (app.ROOT / meta["condor_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == meta["condor_manifest_sha256"]
    manifest = json.loads(raw)
    assert manifest["safe_reverse_aliases"] == {old: root for root, old, _ in CONDOR_CASES}
    assert manifest["changes"] == {
        root: {"old": prior, "current": new} for root, prior, new in CONDOR_CASES}
    assert manifest["linked_reverse_forms"] == {}
    for root, old_form, new_form in CONDOR_CASES:
        assert meta["reverse_only_aliases"][old_form] == root
        assert new_form not in meta["reverse_only_aliases"]


def test_editions_and_all_exported_dictionary_formats():
    convert = app.convert_kanji_esperanto_to_alphabet
    for sid, download in [(CURRENT, app.current_effective_download_data), (LEGACY, app.legacy_effective_download_data)]:
        base = app.load_dictionary_source(sid)
        active = app.build_mapping_index_cached(app.effective_mapping_records(sid, base))
        exports = (*app.edition_download_data(sid), download(sid))
        for mapping in [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))) for raw in exports]:
            for ending in ("", "o", "oj", "on", "ojn", "a", "aj", "an", "ajn", "e", "i", "as", "is", "os", "us", "u", "ita"):
                for root, old, new in CONDOR_CASES:
                    reading = to_unicode_esperanto_root(root) + ending
                    assert convert(old + ending, mapping) == reading
                    if sid == CURRENT:
                        assert convert(new + ending, mapping) == reading
                assert convert("秃鹰" + ending, mapping) == "vultur" + ending
            assert convert("鸟ᴷᴬ科ᴱoj 鸟ᴷᴬ科ᴱojn", mapping) == "katartedoj katartedojn"
            assert convert("鸟ᴷo 鸟ᴷᴺo 鸟ᴷᴼᵀo 木ᴸˢo", mapping) == "kivio kairino koturno lentisko"
            # Do not consume a partial identifier. The unmatched suffix follows
            # the existing decomposition of 秃 + 鹰 with its own identifier.
            assert convert("秃鹰ᴷᴺᴬo 秃鹰ᴷᴬo 秃鹰ᴺo", mapping) == "kalv鹰ᴷᴺᴬo kalv鹰ᴷᴬo kalvnizo"
            sample = "秃鹰o 秃鹰ᴷo 秃鹰ᴷᴺo 秃鹰ᴷ科ᴱoj 秃鹰ᴷ科ᴱojn"
            if sid == CURRENT:
                assert convert(sample, mapping) == "vulturo katarto kondoro katartedoj katartedojn"
                assert convert("秃鹰ᴷᴺ秃鹰ᴷ秃鹰 鹰ᴺᶠo", mapping) == "kondorkatartvultur neofrono"
            else:
                assert convert(sample, mapping) == "vulturo kalv鹰ᴷo kalv鹰ᴷᴺo kalv鹰ᴷedoj kalv鹰ᴷedojn"


def test_leave_custom_owners_untouched():
    custom = app.build_mapping_index_cached((("alia", "秃鹰ᴷ", "0"), ("propra", "秃鹰ᴷᴺ", "0")))
    assert app.convert_kanji_esperanto_to_alphabet("秃鹰ᴷo 秃鹰ᴷᴺo", custom) == "aliao proprao"
