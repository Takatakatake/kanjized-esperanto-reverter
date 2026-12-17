"""The measurement spellings share 计 while preserving the unit and earlier readings."""
import csv
import hashlib
import io
import json

import pytest

import esperanto_converter as app
from test_logi_eight import before_logi_eight
from test_anti_bio import before_anti_bio
from test_pouch import before_pouch
from test_anti import before_anti
from test_ephedra import before_ephedra
from test_biont_four import CURRENT, LEGACY, ENDINGS
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json

MANIFEST = json.loads((app.ROOT / "data/meter_20261216.json").read_bytes())
CHANGES = MANIFEST["changes"]
assert len(CHANGES) == 46
METER_CASES = tuple((key, entry["old"], entry["current"], None)
                    for key, entry in CHANGES.items())


def before_meter(rows):
    """Check the exact 46 changes and reconstitute the previous snapshot for older tests."""
    restored = []
    for row in rows:
        root = row["source_root"]
        if root in CHANGES:
            entry = CHANGES[root]
            if row["kanji"] == entry["old"]:
                assert row["source_line"] == "reverse-alias:20261216"
                assert row["esperanto"] == root
                continue
            assert row["kanji"] == entry["current"]
            row = dict(row, kanji=entry["old"])
        elif root == "metr" and row["kanji"] == "计ᴹ":
            assert (row["priority"], row["source_line"]) == ("1", "109")
            row = dict(row, priority="2", source_line="114")
        elif root == "metr" and row["kanji"] == "测ᴹᴱ":
            assert (row["priority"], row["source_line"]) == ("1", "reverse-alias:20261216")
            row = dict(row, source_line="109")
        restored.append(row)
    restored.sort(key=lambda r: (-len(r["kanji"]), int(r["priority"]), r["kanji"], r["esperanto"]))
    return restored


def test_complete_dictionary_delta():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf8"))))
    assert len(rows) == 11135
    prior = before_meter(before_ephedra(before_anti(before_pouch(before_anti_bio(before_logi_eight(rows))))))
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(prior)
    assert hashlib.sha256(buf.getvalue().encode()).hexdigest() == "0679c4e1e25a6500689c3a3d055511ac62e7b9a52b53e40ff556bc6440a5ae15"


@pytest.mark.parametrize("edition", [CURRENT, LEGACY])
def test_lookup_and_every_download(edition):
    source = app.load_dictionary_source(edition)
    indexes = [app.build_mapping_index_cached(app.effective_mapping_records(edition, source))]
    effective = app.current_effective_download_data if edition == CURRENT else app.legacy_effective_download_data
    for raw in (*app.edition_download_data(edition), effective(edition)):
        indexes.append(app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))))
    expected = {"米": "metr", "计ᴹ": "metr", "测ᴹᴱ": "metr", "计": "statistik", "测": "mezur", "测ᴹᵀ": "metri"}
    if edition == CURRENT:
        expected.update({entry[variant]: root for root, entry in CHANGES.items() for variant in ("old", "current")})
        expected.update({body: root for root, body in MANIFEST["retained"].items()})
        expected.update({"热ᵀo计ᴹᵀ": "termometri", "三角ᵀᴿo计ᴹᵀ": "trigonometri",
                         "计ᴹo学ᴸᴳ": "metrologi", "压ᵀ计ᴹᵀᴼ": "tensiometr", "三角": "triangul"})
    else:
        expected.update({"三角": "trigonometri", "热测": "termometri", "米学": "metrologi",
                         "计ᵀ": "termometr", "三角ᵀᴿo测ᴹᵀ": "trigonometri"})
    for index in indexes:
        for body, root in expected.items():
            for suffix in ENDINGS:
                assert app.convert_kanji_esperanto_to_alphabet(body + suffix, index) == root + suffix


@pytest.mark.parametrize("root,earlier,current,unused", METER_CASES + (("metr", "测ᴹᴱ", "计ᴹ", None),))
def test_no_implicit_changes_for_custom_sources(root, earlier, current, unused):
    def build(*pairs):
        return rows_from_all_json({"items": [{"sourceRoot": key, "body": body} for key, body in pairs]})
    assert [row["kanji"] for row in build((root, "custom"))] == ["custom"]
    assert {row["kanji"] for row in build((root, current))} == {earlier, current}
    with pytest.raises(ValueError, match="conflicts"):
        build((root, current), ("another", earlier))
