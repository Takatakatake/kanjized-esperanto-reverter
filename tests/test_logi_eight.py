"""Restore both editions while keeping similarly spelled roots distinct."""
import csv
import hashlib
import io
import json

import pytest

from test_free114 import reviewed
import esperanto_converter as app
from test_gazelle_seven import before_gazelle_seven
from test_biont_four import CURRENT, LEGACY, ENDINGS
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json

MANIFEST = json.loads((app.ROOT / "data/logi_eight_20261217.json").read_bytes())
CHANGES = MANIFEST["changes"]
assert len(CHANGES) == 8
LOGI_EIGHT_CASES = tuple((key, entry["old"], entry["current"], None)
                    for key, entry in CHANGES.items())


def before_logi_eight(rows):
    """Reconstitute the previous snapshot for older release tests."""
    restored = []
    for row in before_gazelle_seven(rows):
        root = row["source_root"]
        if root in CHANGES:
            entry = CHANGES[root]
            if row["kanji"] == entry["old"]:
                assert row["source_line"] == "reverse-alias:20261217"
                assert row["esperanto"] == root.replace("h^", "ĥ")
                continue
            assert row["kanji"] == entry["current"]
            row = dict(row, kanji=entry["old"])
        restored.append(row)
    restored.sort(key=lambda r: (-len(r["kanji"]), int(r["priority"]), r["kanji"], r["esperanto"]))
    return restored


def test_complete_dictionary_delta():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf8"))))
    assert len(rows) == 11525
    prior = before_logi_eight(rows)
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(prior)
    assert hashlib.sha256(buf.getvalue().encode()).hexdigest() == "6380e01eca360dce30d6af8ff1ff932a700ac2f429bdf35b8eb14cee98c7d5ab"


@pytest.mark.parametrize("edition", [CURRENT, LEGACY])
def test_lookup_and_every_download(edition):
    source = app.load_dictionary_source(edition)
    indexes = [app.build_mapping_index_cached(app.effective_mapping_records(edition, source))]
    effective = app.current_effective_download_data if edition == CURRENT else app.legacy_effective_download_data
    for raw in (*app.edition_download_data(edition), effective(edition)):
        indexes.append(app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))))
    expected = {item["old"]: root for root, item in CHANGES.items()}
    expected.update({"甲": "kiras", "甲ᴸ": "lagri", "生ᴮᴵ": "bi", "生ᴮᴼ": "bio",
                     "话ᴰ": "dialog", "心ᴾˢ": "psik", "声ᶠᴼ": "fon", "底ᶠᴼ": "fon",
                     "心ᴾˢo学ᴸᴳ": "psikologi", "兽ᶻo学ᴸᴳ": "zoologi",
                     "生ᴮᴵo学ᴸᴳ": "biologi", "袋鼠": "makrop", "袋鼠ᴷ": "kanguru"})
    if edition == CURRENT:
        expected.update({entry["current"]: root for root, entry in CHANGES.items()})
        expected.update({body: root.lower() for root, body in MANIFEST["retained"].items()})
    else:
        expected.update({"反ᴬ声ᶠᴼ": "antfon", "袋鼠ᴰ": "sakdidelf", "甲ᴸᴾ": "甲ᴸᴾ",
                         "生ᴮᴼ学ᴸᴳ": "biologi", "地ᴳ志ᴳ": "geografi",
                         "心ᴾˢ学ᴸᴳ": "psiklogi", "兽ᶻ学ᴸᴳ": "zologi", "境ᴱ学ᴸᴳ": "ekologi"})
    for index in indexes:
        for body, root in expected.items():
            for suffix in ENDINGS:
                assert app.convert_kanji_esperanto_to_alphabet(body + suffix, index) == reviewed(edition, body, root) + suffix


@pytest.mark.parametrize("root,earlier,current,unused", LOGI_EIGHT_CASES)
def test_no_implicit_changes_for_custom_sources(root, earlier, current, unused):
    def build(*pairs):
        return rows_from_all_json({"items": [{"sourceRoot": key, "body": body} for key, body in pairs]})
    assert [row["kanji"] for row in build((root, "custom"))] == ["custom"]
    expected = {earlier, current}
    assert {row["kanji"] for row in build((root, current))} == expected
    with pytest.raises(ValueError, match="conflicts"):
        build((root, current), ("another", earlier))
