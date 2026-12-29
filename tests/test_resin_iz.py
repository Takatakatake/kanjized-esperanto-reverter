"""Copaiba resin and spam, with legacy and user-defined readings protected."""
import csv
import hashlib
import io
import json
from test_pod_optics import before_pod_optics

from tools.build_reverter_dictionary_from_all_json import to_unicode_esperanto_root

from test_free114 import reviewed
import esperanto_converter as app


RESIN_IZ_CASES = (
    ("kopaiv", "木ᴷᴾ", "脂ᴷⱽ"),
    ("spam", "垃圾", "废ˢ"),
)
CURRENT = app.CURRENT_INVERSE_SOURCE_ID
LEGACY = app.LEGACY_INVERSE_SOURCE_ID


def before_resin_iz(rows):
    forms = {root: (old, new) for root, old, new in RESIN_IZ_CASES}
    before = []
    for row in before_pod_optics(rows):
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
    assert len(rows) == 11415
    old = io.StringIO()
    writer = csv.DictWriter(old, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before_resin_iz(rows))
    assert hashlib.sha256(old.getvalue().encode()).hexdigest() == "360428f88e7d8e904e98c03be3c919c017b3a07b0b5e5261327f08e23d242060"
    meta = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    assert meta["revision"] == "free114-20261229"
    raw = (app.ROOT / meta["resin_iz_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == meta["resin_iz_manifest_sha256"]
    manifest = json.loads(raw)
    assert manifest["safe_reverse_aliases"] == {old: root for root, old, _ in RESIN_IZ_CASES}
    assert manifest["changes"] == {
        root: {"old": prior, "current": new} for root, prior, new in RESIN_IZ_CASES}
    assert manifest["linked_reverse_forms"] == {}


def test_editions_and_all_exported_dictionary_formats():
    convert = app.convert_kanji_esperanto_to_alphabet
    for sid, download in [(CURRENT, app.current_effective_download_data), (LEGACY, app.legacy_effective_download_data)]:
        base = app.load_dictionary_source(sid)
        active = app.build_mapping_index_cached(app.effective_mapping_records(sid, base))
        for mapping in [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw)))
                                    for raw in (*app.edition_download_data(sid), download(sid))]:
            for ending in ("", "o", "oj", "on", "ojn", "a", "aj", "an", "ajn", "e", "i", "as", "is", "os", "us", "u", "ita"):
                for root, old, new in RESIN_IZ_CASES:
                    reading = to_unicode_esperanto_root(root) + ending
                    assert convert(old + ending, mapping) == reviewed(sid, old + ending, reading)
                    if sid == CURRENT:
                        assert convert(new + ending, mapping) == reviewed(sid, new + ending, reading)

            for ending in ("o", "on", "oj", "ojn"):
                for old, new, root in (
                    ("木ᴷᴾ树", "脂ᴷⱽ树", "kopaivarb"),
                    ("木ᴷᴾ器", "脂ᴷⱽ器", "kopaivuj"),
                    ("垃圾家", "废ˢ家", "spamist"),
                ):
                    assert convert(old + ending, mapping) == (root.replace("kopaiv", "katalp") if sid == CURRENT else root) + ending
                    if sid == CURRENT:
                        assert convert(new + ending, mapping) == root + ending
            if sid == CURRENT:
                assert convert("脂ᴷⱽo 废ˢoJ 木ᴷᴾO 垃圾ojn", mapping) == "kopaivo spamoj katalpo spamojn"
                assert convert("木ᴷᴼᴾo 脂o 脂ᴿo 脂ᴷo 废o", mapping) == "kopaifero graso rezino kopalo rubo"
                assert convert("脂ᴷⱽᴶo 废ˢᵀo", mapping) == "脂ᴷⱽᴶo 废ˢᵀo"
            else:
                assert convert("脂ᴷⱽo 废ˢo", mapping) == "脂ᴷⱽo 废ˢo"


def test_leave_custom_owners_untouched():
    custom = app.build_mapping_index_cached((("alia", "脂ᴷⱽ", "0"), ("propra", "废ˢ", "0")))
    assert app.convert_kanji_esperanto_to_alphabet("脂ᴷⱽo 废ˢo", custom) == "aliao proprao"
