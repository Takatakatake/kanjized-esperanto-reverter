"""Preserve earlier reverse forms and keep the chemical in local to efedrin."""
import csv
import hashlib
import io
import json

import pytest

from test_free114 import reviewed
import esperanto_converter as app
from test_logi_eight import before_logi_eight
from test_anti_bio import before_anti_bio
from test_pouch import before_pouch
from test_anti import before_anti
from test_biont_four import CURRENT, LEGACY, ENDINGS
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json

MANIFEST = json.loads((app.ROOT / "data/ephedra_20261216.json").read_bytes())
CHANGES = MANIFEST["changes"]
assert len(CHANGES) == 13
EPHEDRA_CASES = tuple((key, entry["old"], entry["current"], None)
                    for key, entry in CHANGES.items())


def before_ephedra(rows):
    """Check the thirteen spellings and two learner forms and reconstitute the previous snapshot for older tests."""
    restored = []
    for row in rows:
        root = row["source_root"]
        if row["kanji"] in MANIFEST["linked_reverse_forms"]:
            assert row["source_line"] == "learner-form:20261216"
            assert row["esperanto"] == MANIFEST["linked_reverse_forms"][row["kanji"]]
            continue
        if root in CHANGES:
            entry = CHANGES[root]
            if row["kanji"] == entry["old"]:
                assert row["source_line"] == "reverse-alias:20261216"
                assert row["esperanto"] == root
                continue
            assert row["kanji"] == entry["current"]
            row = dict(row, kanji=entry["old"])
        restored.append(row)
    restored.sort(key=lambda r: (-len(r["kanji"]), int(r["priority"]), r["kanji"], r["esperanto"]))
    return restored


def test_complete_dictionary_delta():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf8"))))
    assert len(rows) == 11433
    prior = before_ephedra(before_anti(before_pouch(before_anti_bio(before_logi_eight(rows)))))
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(prior)
    assert hashlib.sha256(buf.getvalue().encode()).hexdigest() == "17e563f8ee4be8ee8b7f9254bf409b12f5382419a7f34455db32af32bfbf9276"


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
        expected.update(MANIFEST["linked_reverse_forms"])
        expected.update({"麻黄in": "efedrin", "麻黄女": "efedrin", "伪ᴾ麻黄碱": "pseŭdoefedrin"})
    else:
        expected.update({"翼甲形": "pteraspidmorf", "麻黄": "kanabflav", "翅甲": "pterkiras"})
    expected.update({"麻黄碱": "efedrin", "木ᴱᶠ": "efedr", "木ᴱᶠin": "efedrin", "木ᴱᶠ女": "efedrin",
                     "翼甲": "pteraspid", "翼甲形ᴹ": "pteraspidmorf", "女": "in", "碱ᴵ": "碱ᴵ",
                     "碱": "lesiv", "麻": "kanab", "黄": "flav", "甲": "kiras", "翅": "pter"})
    for index in indexes:
        for body, root in expected.items():
            for suffix in ENDINGS:
                assert app.convert_kanji_esperanto_to_alphabet(body + suffix, index) == reviewed(edition, body, root) + suffix


@pytest.mark.parametrize("root,earlier,current,unused", EPHEDRA_CASES)
def test_no_implicit_changes_for_custom_sources(root, earlier, current, unused):
    def build(*pairs):
        return rows_from_all_json({"items": [{"sourceRoot": key, "body": body} for key, body in pairs]})
    assert [row["kanji"] for row in build((root, "custom"))] == ["custom"]
    assert {row["kanji"] for row in build((root, current))} == {earlier, current}
    with pytest.raises(ValueError, match="conflicts"):
        build((root, current), ("another", earlier))
