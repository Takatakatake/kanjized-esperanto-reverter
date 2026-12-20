"""Restore both editions while keeping similarly spelled roots distinct."""
import csv
import hashlib
import io
import json

import pytest

import esperanto_converter as app
from test_eleven_roots import before_eleven_roots
from test_biont_four import CURRENT, LEGACY, ENDINGS
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json, to_unicode_esperanto_root

MANIFEST = json.loads((app.ROOT / "data/indication_nautics_20261217.json").read_bytes())
CHANGES = MANIFEST["changes"]
assert len(CHANGES) == 2
INDICATION_NAUTICS_CASES = tuple((key, entry["old"], entry["current"], None)
                    for key, entry in CHANGES.items())


def before_indication_nautics(rows):
    """Reconstitute the previous snapshot for older release tests."""
    restored = []
    for row in before_eleven_roots(rows):
        root = row["source_root"]
        if root in CHANGES:
            entry = CHANGES[root]
            if row["kanji"] == entry["old"]:
                assert row["source_line"] == "reverse-alias:20261217"
                assert row["esperanto"] == root.replace("u^", "ŭ")
                continue
            assert row["kanji"] == entry["current"]
            row = dict(row, kanji=entry["old"])
        restored.append(row)
    restored.sort(key=lambda r: (-len(r["kanji"]), int(r["priority"]), r["kanji"], r["esperanto"]))
    return restored


def test_complete_dictionary_delta():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf8"))))
    assert len(rows) == 11281
    prior = before_indication_nautics(rows)
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(prior)
    assert hashlib.sha256(buf.getvalue().encode()).hexdigest() == "a20e2c0af7b779641f4014e786fc8708b5a62a614cf51bdf761a46ef6c0e55e7"


@pytest.mark.parametrize("edition", [CURRENT, LEGACY])
def test_lookup_and_every_download(edition):
    source = app.load_dictionary_source(edition)
    indexes = [app.build_mapping_index_cached(app.effective_mapping_records(edition, source))]
    effective = app.current_effective_download_data if edition == CURRENT else app.legacy_effective_download_data
    for raw in (*app.edition_download_data(edition), effective(edition)):
        indexes.append(app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))))
    expected = {item["old"]: to_unicode_esperanto_root(root) for root, item in CHANGES.items()}
    expected.update({"指ᴵ具ᴬ": "indikator", "航ᴺᴬ学ᴵ": "naŭtik", "航ᴺᴬ": "naŭt",
                     "指ᴵ具": "indikil", "航": "aviad", "指ᴵ": "indik", "具ᴬ": "ator", "学ᴵ": "ik"})
    if edition == CURRENT:
        expected.update({entry["current"]: to_unicode_esperanto_root(root) for root, entry in CHANGES.items()})
        expected.update({body: to_unicode_esperanto_root(root) for root, body in MANIFEST["retained"].items()})
    for index in indexes:
        for body, root in expected.items():
            for suffix in ENDINGS:
                assert app.convert_kanji_esperanto_to_alphabet(body + suffix, index) == root + suffix


@pytest.mark.parametrize("root,earlier,current,unused", INDICATION_NAUTICS_CASES)
def test_no_implicit_changes_for_custom_sources(root, earlier, current, unused):
    def build(*pairs):
        return rows_from_all_json({"items": [{"sourceRoot": key, "body": body} for key, body in pairs]})
    assert [row["kanji"] for row in build((root, "custom"))] == ["custom"]
    expected = {earlier, current}
    assert {row["kanji"] for row in build((root, current))} == expected
    with pytest.raises(ValueError, match="conflicts"):
        build((root, current), ("another", earlier))
