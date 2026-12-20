"""Restore both editions while keeping similarly spelled roots distinct."""
import csv
import hashlib
import io
import json

import pytest

import esperanto_converter as app
from test_chemistry_ten import before_chemistry_ten
from test_biont_four import CURRENT, LEGACY, ENDINGS
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json, to_unicode_esperanto_root

MANIFEST = json.loads((app.ROOT / "data/bonvol_five_20261219.json").read_bytes())
CHANGES = MANIFEST["changes"]
LINKED = MANIFEST["linked_reverse_forms"]
assert len(CHANGES) == 5
BONVOL_FIVE_CASES = tuple((key, entry["old"], entry["current"], None)
                    for key, entry in CHANGES.items())


def before_bonvol_five(rows):
    """Reconstitute the previous snapshot for older release tests."""
    restored = []
    for row in before_chemistry_ten(rows):
        root = row["source_root"]
        if row["kanji"] in LINKED:
            assert row["source_line"] == "learner-form:20261219"
            assert row["esperanto"] == to_unicode_esperanto_root(LINKED[row["kanji"]])
            continue
        if row["kanji"] in MANIFEST["previous_aliases"]:
            assert root == MANIFEST["previous_aliases"][row["kanji"]]
        elif root in CHANGES:
            entry = CHANGES[root]
            if row["kanji"] == entry["old"]:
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
    assert len(rows) == 11280
    prior = before_bonvol_five(rows)
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(prior)
    assert hashlib.sha256(buf.getvalue().encode()).hexdigest() == "22e776a245841d6e2c58f970f704b19e9373d1bb626f1b21e15c24907bccc773"


@pytest.mark.parametrize("edition", [CURRENT, LEGACY])
def test_lookup_and_every_download(edition):
    source = app.load_dictionary_source(edition)
    indexes = [app.build_mapping_index_cached(app.effective_mapping_records(edition, source))]
    effective = app.current_effective_download_data if edition == CURRENT else app.legacy_effective_download_data
    for raw in (*app.edition_download_data(edition), effective(edition)):
        indexes.append(app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))))
    expected = dict(MANIFEST["safe_reverse_aliases"])
    expected.update({"鼓肠": "meteorism" if edition == CURRENT else "tamburkolbas",
                     "刮勺": "kuret" if edition == CURRENT else "skrapkuler",
                     "无ᴬn气o生ᴮᴵ": "anaerobi" if edition == CURRENT else "annaerobi",
                     "气o生ᴮᴵ": "aerobi", "无ᴬ": "an",
                     "手o计ᴹ": "manometr", "脉ˢo手o计ᴹ": "sfigmomanometr"})
    if edition == CURRENT:
        expected.update(MANIFEST["previous_aliases"])
        expected.update(MANIFEST["protected_ant"])
        expected.update({"无ᴬ气生ᴮᴵ": "anaerobi", "草ᶜᶻ": "cinozur"})
        expected.update({"脉ˢo压ᴹᴺo计ᴹ": "sfigmomanometr", "脉ˢo压ᴹᴺ计ᴹ": "sfigmomanometr",
                         "鱼ᴬᴷ": "akantias", "反气o生ᴮᴵ": "malaerobi"})
        expected.update({v["current"]: k for k, v in CHANGES.items()})
        expected.update({body: root for root, body in MANIFEST["retained"].items() if root != "eu^foni"})
    for number, index in enumerate(indexes):
        if edition == CURRENT:
            # Whole-root eŭfoni is an effective-dictionary alias only.
            assert app.convert_kanji_esperanto_to_alphabet("良ᴱ声ᶠᴼio", index) == "eŭfonio"
            assert app.convert_kanji_esperanto_to_alphabet("良ᴱ声ᶠᴼo", index) == (
                "eŭfonio" if number in (0, 3) else "eŭfono"
            )
        for body, root in expected.items():
            for suffix in ENDINGS:
                assert app.convert_kanji_esperanto_to_alphabet(body + suffix, index) == to_unicode_esperanto_root(root) + suffix


@pytest.mark.parametrize("root,earlier,current,unused", BONVOL_FIVE_CASES)
def test_no_implicit_changes_for_custom_sources(root, earlier, current, unused):
    def build(*pairs):
        return rows_from_all_json({"items": [{"sourceRoot": key, "body": body} for key, body in pairs]})
    assert [row["kanji"] for row in build((root, "custom"))] == ["custom"]
    expected = {earlier, current} | {body for body, owner in MANIFEST["previous_aliases"].items() if owner == root}
    assert {row["kanji"] for row in build((root, current))} == expected
    for body in expected - {current}:
        with pytest.raises(ValueError, match="conflicts"):
            build((root, current), ("another", body))
