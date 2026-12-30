"""Restore both editions while keeping similarly spelled roots distinct."""
import csv
import hashlib
import io
import json

import pytest

from test_free114 import reviewed
import esperanto_converter as app
from test_anti_series import before_anti_series
from test_biont_four import CURRENT, LEGACY, ENDINGS
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json, to_unicode_esperanto_root

MANIFEST = json.loads((app.ROOT / "data/grass_nine_20261219.json").read_bytes())
CHANGES = MANIFEST["changes"]
LINKED = MANIFEST["linked_reverse_forms"]
assert len(CHANGES) == 9
GRASS_NINE_CASES = tuple((key, entry["old"], entry["current"], None)
                    for key, entry in CHANGES.items())


def before_grass_nine(rows):
    """Reconstitute the previous snapshot for older release tests."""
    restored = []
    for row in before_anti_series(rows):
        root = row["source_root"]
        if root in CHANGES:
            entry = CHANGES[root]
            if row["kanji"] == entry["old"] or LINKED.get(row["kanji"]) == root:
                assert row["source_line"] == "reverse-alias:20261219"
                assert row["esperanto"] == to_unicode_esperanto_root(root)
                continue
            assert row["kanji"] == entry["current"]
            row = dict(row, kanji=entry["old"])
        restored.append(row)
    restored.sort(key=lambda r: (-len(r["kanji"]), int(r["priority"]), r["kanji"], r["esperanto"]))
    return restored


def test_complete_dictionary_delta():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf8"))))
    assert len(rows) == 11514
    prior = before_grass_nine(rows)
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(prior)
    assert hashlib.sha256(buf.getvalue().encode()).hexdigest() == "8036abedbbe43363c5b9b2811ae9c8cdb59e09633cf3f2babeef388520a589ff"


@pytest.mark.parametrize("edition", [CURRENT, LEGACY])
def test_lookup_and_every_download(edition):
    source = app.load_dictionary_source(edition)
    indexes = [app.build_mapping_index_cached(app.effective_mapping_records(edition, source))]
    effective = app.current_effective_download_data if edition == CURRENT else app.legacy_effective_download_data
    for raw in (*app.edition_download_data(edition), effective(edition)):
        indexes.append(app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))))
    expected = {v["old"]: k for k, v in CHANGES.items()}
    if edition == CURRENT:
        expected.update({v["current"]: k for k, v in CHANGES.items()})
        expected.update({body: root for root, body in MANIFEST["retained"].items()})
    for index in indexes:
        for body, root in expected.items():
            for suffix in ENDINGS:
                assert app.convert_kanji_esperanto_to_alphabet(body + suffix, index) == reviewed(edition, body, to_unicode_esperanto_root(root)) + suffix


@pytest.mark.parametrize("root,earlier,current,unused", GRASS_NINE_CASES)
def test_no_implicit_changes_for_custom_sources(root, earlier, current, unused):
    def build(*pairs):
        return rows_from_all_json({"items": [{"sourceRoot": key, "body": body} for key, body in pairs]})
    assert [row["kanji"] for row in build((root, "custom"))] == ["custom"]
    expected = {earlier, current} | {body for body, owner in LINKED.items() if owner == root}
    assert {row["kanji"] for row in build((root, current))} == expected
    for body in expected - {current}:
        with pytest.raises(ValueError, match="conflicts"):
            build((root, current), ("another", body))
