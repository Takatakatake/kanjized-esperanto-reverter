"""Restore both editions while keeping similarly spelled roots distinct."""
import csv
import hashlib
import io
import json

import pytest

from test_free114 import reviewed
import esperanto_converter as app
from test_grass_nine import before_grass_nine
from test_biont_four import CURRENT, LEGACY, ENDINGS
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json, to_unicode_esperanto_root

MANIFEST = json.loads((app.ROOT / "data/aviation_six_20261218.json").read_bytes())
CHANGES = MANIFEST["changes"]
LINKED = MANIFEST["linked_reverse_forms"]
assert len(CHANGES) == 6
AVIATION_SIX_CASES = tuple((key, entry["old"], entry["current"], None)
                    for key, entry in CHANGES.items())


def before_aviation_six(rows):
    """Reconstitute the previous snapshot for older release tests."""
    restored = []
    for row in before_grass_nine(rows):
        root = row["source_root"]
        if root in CHANGES:
            entry = CHANGES[root]
            if row["kanji"] == entry["old"] or LINKED.get(row["kanji"]) == root:
                assert row["source_line"] == "reverse-alias:20261218"
                assert row["esperanto"] == root.replace("u^", "ŭ")
                continue
            assert row["kanji"] == entry["current"]
            row = dict(row, kanji=entry["old"])
        restored.append(row)
    restored.sort(key=lambda r: (-len(r["kanji"]), int(r["priority"]), r["kanji"], r["esperanto"]))
    return restored


def test_complete_dictionary_delta():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf8"))))
    assert len(rows) == 11538
    prior = before_aviation_six(rows)
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(prior)
    assert hashlib.sha256(buf.getvalue().encode()).hexdigest() == "ae4124da6ab69586cc7b99a33a7a31bd53918f4cf4b9167f975906bbdd1a905f"


@pytest.mark.parametrize("edition", [CURRENT, LEGACY])
def test_lookup_and_every_download(edition):
    source = app.load_dictionary_source(edition)
    indexes = [app.build_mapping_index_cached(app.effective_mapping_records(edition, source))]
    effective = app.current_effective_download_data if edition == CURRENT else app.legacy_effective_download_data
    for raw in (*app.edition_download_data(edition), effective(edition)):
        indexes.append(app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))))
    expected = {"气o划": "aeroplan", "水ᴴo划": "hidroplan", "水ᴴo气o划": "hidroaeroplan",
                "水o翼": "akvoplane", "划": "plan", "翼": "plane",
                "单翼": "monoplan" if edition == CURRENT else "monoplane",
                "二ᴮ翼": "biplan" if edition == CURRENT else "biplane"}
    if edition == CURRENT:
        expected.update(MANIFEST["safe_reverse_aliases"])
        expected.update(LINKED)
        expected.update({v["current"]: k for k, v in CHANGES.items()})
        expected.update({body: root for root, body in MANIFEST["retained"].items()})
        expected.update({"水划": "akvplan", "水气划": "akvaeroplan"})
    else:
        expected.update({"鸟ᴷᴰ": "karduel", "鸟ˢᴿ": "serin", "鸟ᴱ": "elani",
                         "气划": "aeroplan", "水划": "hidroplan", "水气划": "hidroaeroplan",
                         "气o翼": "aeroplane", "水ᴴo翼": "hidroplane", "水ᴴo气o翼": "hidroaeroplane",
                         "气翼": "aerplane", "水ᴴ翼": "hidrplane", "水ᴴ气翼": "hidraerplane"})
    for index in indexes:
        for body, root in expected.items():
            for suffix in ENDINGS:
                assert app.convert_kanji_esperanto_to_alphabet(body + suffix, index) == reviewed(edition, body, root) + suffix


@pytest.mark.parametrize("root,earlier,current,unused", AVIATION_SIX_CASES)
def test_no_implicit_changes_for_custom_sources(root, earlier, current, unused):
    def build(*pairs):
        return rows_from_all_json({"items": [{"sourceRoot": key, "body": body} for key, body in pairs]})
    assert [row["kanji"] for row in build((root, "custom"))] == ["custom"]
    expected = {earlier, current} | {body for body, owner in LINKED.items() if owner == root}
    assert {row["kanji"] for row in build((root, current))} == expected
    for body in expected - {current}:
        with pytest.raises(ValueError, match="conflicts"):
            build((root, current), ("another", body))
