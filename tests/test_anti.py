"""Preserve earlier spellings and distinguish ant from anti in joined words."""
import csv
import hashlib
import io
import json

import pytest

import esperanto_converter as app
from test_logi_eight import before_logi_eight
from test_anti_bio import before_anti_bio
from test_pouch import before_pouch
from test_biont_four import CURRENT, LEGACY, ENDINGS
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json

MANIFEST = json.loads((app.ROOT / "data/antheli_antistrof_20261216.json").read_bytes())
CHANGES = MANIFEST["changes"]
assert len(CHANGES) == 2
ANTI_CASES = tuple((key, entry["old"], entry["current"], None)
                    for key, entry in CHANGES.items())


def before_anti(rows):
    """Reconstitute the previous snapshot for older release tests."""
    restored = []
    for row in rows:
        root = row["source_root"]
        if row["kanji"] in MANIFEST["linked_reverse_forms"]:
            assert row["source_line"] == "reverse-alias:20261216"
            assert row["esperanto"] == root == "ant"
            row = dict(row, priority="2", source_line="77")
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
    assert len(rows) == 11137
    prior = before_anti(before_pouch(before_anti_bio(before_logi_eight(rows))))
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(prior)
    assert hashlib.sha256(buf.getvalue().encode()).hexdigest() == "ccdf1cce20acfc54411dcff58800069d218488cb8a8a386f23b525c9e55a35eb"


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
        expected.update({"像ᴵ艺": "ikonart", "像ᴵ物": "ikonaĵ"})
    else:
        expected.update({"反ᴬ节ˢᵀ": "antstrof", "像ᴵ艺": "像ᴵart", "像ᴵ物": "像ᴵaĵ"})
    expected.update({"抗ᴬᴺ日ᴴᴱ": "antheli", "反ᴬ日ᴴᴱ": "antheli", "抗ᴬ节ˢᵀ": "antistrof",
                     "反ᴬ": "ant", "抗ᴬᴺ": "ant", "抗ᴬ": "anti", "抗ᴬ日ᴴᴱ": "antiheli",
                     "抗ᴬᴺ节ˢᵀ": "antstrof", "在节ˢᵀ": "antstrof", "在": "ant",
                     "圣像艺": "ikonart", "圣像物": "ikonaĵ", "学ᴵon艺": "ikonart", "学ᴵon物": "ikonaĵ"})
    for index in indexes:
        for body, root in expected.items():
            for suffix in ENDINGS:
                assert app.convert_kanji_esperanto_to_alphabet(body + suffix, index) == root + suffix


@pytest.mark.parametrize("root,earlier,current,unused", ANTI_CASES)
def test_no_implicit_changes_for_custom_sources(root, earlier, current, unused):
    def build(*pairs):
        return rows_from_all_json({"items": [{"sourceRoot": key, "body": body} for key, body in pairs]})
    assert [row["kanji"] for row in build((root, "custom"))] == ["custom"]
    assert {row["kanji"] for row in build((root, current))} == {earlier, current}
    with pytest.raises(ValueError, match="conflicts"):
        build((root, current), ("another", earlier))
