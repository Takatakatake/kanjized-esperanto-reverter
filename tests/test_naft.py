"""Protect reviewed assignments and preserve all previous inverse keys."""
import csv
import hashlib
import io
import json
from test_nine_roots import before_nine

from tools.build_reverter_dictionary_from_all_json import to_unicode_esperanto_root

import esperanto_converter as app


NAFT_CASES = (
    ("naftil", "原油基", "原油基ᴵ"),
)
CURRENT = app.CURRENT_INVERSE_SOURCE_ID
LEGACY = app.LEGACY_INVERSE_SOURCE_ID


def before_naft(rows):
    forms = {root: (old, new) for root, old, new in NAFT_CASES}
    before = []
    for row in before_nine(rows):
        root = row["source_root"]
        if root in forms:
            prior, new = forms[root]
            if row["kanji"] == prior:
                assert row["source_line"] == "reverse-alias:20261224"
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
    writer.writerows(before_naft(rows))
    assert hashlib.sha256(old.getvalue().encode()).hexdigest() == "b251e3624264ed25494fe8598f57758eff05ef046925c56d5d71304b9d43357e"
    meta = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    assert meta["revision"] == "inherit9-20261228"
    raw = (app.ROOT / meta["naft_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == meta["naft_manifest_sha256"]
    manifest = json.loads(raw)
    assert manifest["safe_reverse_aliases"] == {old: root for root, old, _ in NAFT_CASES}
    assert manifest["changes"] == {
        root: {"old": prior, "current": new} for root, prior, new in NAFT_CASES}
    assert manifest["linked_reverse_forms"] == {}
    for root, old_form, new_form in NAFT_CASES:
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
                for root, old, new in NAFT_CASES:
                    reading = to_unicode_esperanto_root(root) + ending
                    assert convert(old + ending, mapping) == reading
                    # The fixed edition recognizes the two components separately.
                    assert convert(new + ending, mapping) == reading
            controls = "原油o 原油olo 原油具o 原油o产o 原油o管o 原油o管ᴰo 基ᴵo 碳基ᴵo"
            assert convert(controls, mapping) == "nafto naftolo naftilo naftoprodukto naftotubo naftodukto ilo karbonilo"
            assert convert("原油基ᴵ原油基原油", mapping) == "naftilnaftilnaft"
            assert convert("原油基ᴵᴬo", mapping) == "naft基ᴵᴬo"


def test_leave_custom_owners_untouched():
    custom = app.build_mapping_index_cached((("alia", "原油基ᴵ", "0"), ("propra", "原油基", "0")))
    assert app.convert_kanji_esperanto_to_alphabet("原油基ᴵo 原油基o", custom) == "aliao proprao"
