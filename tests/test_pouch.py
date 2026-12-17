"""Restore both editions while keeping similarly spelled roots distinct."""
import csv
import hashlib
import io
import json

import pytest

import esperanto_converter as app
from test_logi_eight import before_logi_eight
from test_anti_bio import before_anti_bio
from test_biont_four import CURRENT, LEGACY, ENDINGS
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json

MANIFEST = json.loads((app.ROOT / "data/pouch_20261216.json").read_bytes())
CHANGES = MANIFEST["changes"]
assert len(CHANGES) == 7
POUCH_CASES = tuple((key, entry["old"], entry["current"], None)
                    for key, entry in CHANGES.items())


def before_pouch(rows):
    """Reconstitute the previous snapshot for older release tests."""
    restored = []
    for row in rows:
        root = row["source_root"]
        if root in CHANGES:
            entry = CHANGES[root]
            if row["kanji"] == entry["old"]:
                assert row["source_line"] == "reverse-alias:20261216"
                assert row["esperanto"] == root.replace("h^", "ĥ")
                continue
            assert row["kanji"] == entry["current"]
            row = dict(row, kanji=entry["old"])
        restored.append(row)
    restored.sort(key=lambda r: (-len(r["kanji"]), int(r["priority"]), r["kanji"], r["esperanto"]))
    return restored


def test_complete_dictionary_delta():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf8"))))
    assert len(rows) == 11128
    prior = before_pouch(before_anti_bio(before_logi_eight(rows)))
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(prior)
    assert hashlib.sha256(buf.getvalue().encode()).hexdigest() == "e54b8a1b6e45d839b68a9d140c1ee638807b04261e2b877617300f16edbcbc2c"


@pytest.mark.parametrize("edition", [CURRENT, LEGACY])
def test_lookup_and_every_download(edition):
    source = app.load_dictionary_source(edition)
    indexes = [app.build_mapping_index_cached(app.effective_mapping_records(edition, source))]
    effective = app.current_effective_download_data if edition == CURRENT else app.legacy_effective_download_data
    for raw in (*app.edition_download_data(edition), effective(edition)):
        indexes.append(app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))))
    expected = {"牛": "bov", "痘": "akn", "古ᴾ": "paleo", "生": "nask",
                "袋": "sak", "袋ᴹ": "marsupi", "鼠ᴰ": "didelf", "鼠ᴼᴾ": "oposum"}
    expected.update({entry["old"]: root.replace("h^", "ĥ") for root, entry in CHANGES.items()})
    if edition == CURRENT:
        expected.update({entry["current"]: root.replace("h^", "ĥ") for root, entry in CHANGES.items()})
        expected.update({body: root for root, body in MANIFEST["retained"].items()})
    else:
        expected.update({"牛痘": "bovakn", "古ᴾ生": "paleonask"})
        for body in ("袋ᴹᴸ", "袋ᴷᴸ", "袋ᶠ", "袋ᴷ", "袋ᴴ̂"):
            expected[body] = body
    for index in indexes:
        for body, root in expected.items():
            for suffix in ENDINGS:
                assert app.convert_kanji_esperanto_to_alphabet(body + suffix, index) == root + suffix


@pytest.mark.parametrize("root,earlier,current,unused", POUCH_CASES)
def test_no_implicit_changes_for_custom_sources(root, earlier, current, unused):
    def build(*pairs):
        return rows_from_all_json({"items": [{"sourceRoot": key, "body": body} for key, body in pairs]})
    assert [row["kanji"] for row in build((root, "custom"))] == ["custom"]
    assert {row["kanji"] for row in build((root, current))} == {earlier, current}
    with pytest.raises(ValueError, match="conflicts"):
        build((root, current), ("another", earlier))
