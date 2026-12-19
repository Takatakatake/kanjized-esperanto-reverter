"""Restore both editions while keeping similarly spelled roots distinct."""
import csv
import hashlib
import io
import json

import pytest

import esperanto_converter as app
from test_logi_eight import before_logi_eight
from test_biont_four import CURRENT, LEGACY, ENDINGS
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json

MANIFEST = json.loads((app.ROOT / "data/anti_bio_20261217.json").read_bytes())
CHANGES = MANIFEST["changes"]
assert len(CHANGES) == 7
ANTI_BIO_CASES = tuple((key, entry["old"], entry["current"], None)
                    for key, entry in CHANGES.items())


def before_anti_bio(rows):
    """Reconstitute the previous snapshot for older release tests."""
    restored = []
    for row in rows:
        root = row["source_root"]
        if root in CHANGES and row["kanji"] != "抗ᴬ旋ᶜ":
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
    assert len(rows) == 11237
    prior = before_anti_bio(before_logi_eight(rows))
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(prior)
    assert hashlib.sha256(buf.getvalue().encode()).hexdigest() == "8faa54948f8d0bd839312dafd3aed3f3c5d86f6900759e40b94fddd48b45107f"


@pytest.mark.parametrize("edition", [CURRENT, LEGACY])
def test_lookup_and_every_download(edition):
    source = app.load_dictionary_source(edition)
    indexes = [app.build_mapping_index_cached(app.effective_mapping_records(edition, source))]
    effective = app.current_effective_download_data if edition == CURRENT else app.legacy_effective_download_data
    for raw in (*app.edition_download_data(edition), effective(edition)):
        indexes.append(app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))))
    expected = {"抗ᴬ旋ᶜ": "anticiklon", "虫ᴾᴿ": "piral", "木ᴿᶠ": "rafi", "菊ᵀᴺ": "topinambur",
                "抗ᴬ情": "antipati", "头甲": "cefalaspid", "头甲o形ᴹ": "cefalaspidomorf"}
    if edition == CURRENT:
        for root, entry in CHANGES.items():
            expected[entry["old"]] = expected[entry["current"]] = root
        expected.update({body: root for root, body in MANIFEST["retained"].items()})
        expected["头ᶜ甲o形ᴹ"] = "cefalaspidomorf"
    else:
        expected.update({"反ᴬ气旋": "antaergir", "抗ᴬ气旋": "antiaergir", "反ᴬ情": "antpati",
                         "头甲形ᴹ": "cefalaspidmorf", "头ᶜ甲": "cefalkiras", "头ᶜ甲形ᴹ": "cefalkirasmorf",
                         "蛾ᴾ": "蛾ᴾ", "棕ᴿᶠ": "棕ᴿᶠ", "菊芋": "krizantem芋"})
    for index in indexes:
        for body, root in expected.items():
            for suffix in ENDINGS:
                assert app.convert_kanji_esperanto_to_alphabet(body + suffix, index) == root + suffix


@pytest.mark.parametrize("root,earlier,current,unused", ANTI_BIO_CASES)
def test_no_implicit_changes_for_custom_sources(root, earlier, current, unused):
    def build(*pairs):
        return rows_from_all_json({"items": [{"sourceRoot": key, "body": body} for key, body in pairs]})
    assert [row["kanji"] for row in build((root, "custom"))] == ["custom"]
    expected = {earlier, current}
    if root == "anticiklon":
        expected.add("抗ᴬ旋ᶜ")
    assert {row["kanji"] for row in build((root, current))} == expected
    with pytest.raises(ValueError, match="conflicts"):
        build((root, current), ("another", earlier))
