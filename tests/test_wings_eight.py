"""Restore both editions while keeping similarly spelled roots distinct."""
import csv
import hashlib
import io
import json

import pytest

from test_free114 import reviewed
import esperanto_converter as app
from test_aviation_six import before_aviation_six
from test_biont_four import CURRENT, LEGACY, ENDINGS
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json, to_unicode_esperanto_root

MANIFEST = json.loads((app.ROOT / "data/wings_eight_20261218.json").read_bytes())
CHANGES = MANIFEST["changes"]
assert len(CHANGES) == 8
WINGS_EIGHT_CASES = tuple((key, entry["old"], entry["current"], None)
                    for key, entry in CHANGES.items())


def before_wings_eight(rows):
    """Reconstitute the previous snapshot for older release tests."""
    restored = []
    for row in before_aviation_six(rows):
        root = row["source_root"]
        if root in CHANGES:
            entry = CHANGES[root]
            if row["kanji"] == entry["old"]:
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
    assert len(rows) == 11525
    prior = before_wings_eight(rows)
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(prior)
    assert hashlib.sha256(buf.getvalue().encode()).hexdigest() == "baca4d4c668a37993f201185fd24a32bfc550f3085394ec518321fec844a0b86"


@pytest.mark.parametrize("edition", [CURRENT, LEGACY])
def test_lookup_and_every_download(edition):
    source = app.load_dictionary_source(edition)
    indexes = [app.build_mapping_index_cached(app.effective_mapping_records(edition, source))]
    effective = app.current_effective_download_data if edition == CURRENT else app.legacy_effective_download_data
    for raw in (*app.edition_download_data(edition), effective(edition)):
        indexes.append(app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))))
    expected = {item["old"]: to_unicode_esperanto_root(root) for root, item in CHANGES.items()}
    expected.update({"松鸡": "tetraon" if edition == CURRENT else "pinkok",
                     "松雀": "pinikol" if edition == CURRENT else "pinalaŭd",
                     "单翼": "monoplan" if edition == CURRENT else "monoplane",
                     "二ᴮ翼": "biplan" if edition == CURRENT else "biplane",
                     "三角洲似": "deltsimil" if edition == CURRENT else "deltoid",
                     "三角似ᴼ": "deltoid" if edition == CURRENT else "trigonometrioid",
                     "松": "pin", "鸡": "kok", "航ᴺᴬ": "naŭt",
                     "远复ᴷˢ": "telekompleks", "远复ᴷᴹ": "telekomplik"})
    if edition == CURRENT:
        expected.update({entry["current"]: to_unicode_esperanto_root(root) for root, entry in CHANGES.items()})
        expected.update({body: to_unicode_esperanto_root(root) for root, body in MANIFEST["retained"].items()})
    for index in indexes:
        for body, root in expected.items():
            for suffix in ENDINGS:
                assert app.convert_kanji_esperanto_to_alphabet(body + suffix, index) == reviewed(edition, body, root) + suffix


@pytest.mark.parametrize("root,earlier,current,unused", WINGS_EIGHT_CASES)
def test_no_implicit_changes_for_custom_sources(root, earlier, current, unused):
    def build(*pairs):
        return rows_from_all_json({"items": [{"sourceRoot": key, "body": body} for key, body in pairs]})
    assert [row["kanji"] for row in build((root, "custom"))] == ["custom"]
    expected = {earlier, current}
    assert {row["kanji"] for row in build((root, current))} == expected
    with pytest.raises(ValueError, match="conflicts"):
        build((root, current), ("another", earlier))
