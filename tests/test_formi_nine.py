"""Protect reviewed assignments and preserve all previous inverse keys."""
import csv
import hashlib
import io
import json
from test_condor import before_condor

from tools.build_reverter_dictionary_from_all_json import to_unicode_esperanto_root

from test_free114 import reviewed
import esperanto_converter as app


FORMI_NINE_CASES = (
    ("formiat", "形盐ᴬ", "蚁盐ᴬ"),
    ("formiil", "形基ᴵ", "蚁基ᴵ"),
    ("tonk", "木ᵀᴺ", "豆ᵀᴺ"),
    ("elektrodinamism", "电力主义", "电力ᴰᴵ主义"),
    ("neologismem", "新话主义倾", "新ᴺᴱ话ᴸ主义倾"),
    ("au^stralopitek", "猴ᴬᵁ̆", "南猿"),
    ("neologism", "新ᴺᴸ", "新ᴺᴱ话ᴸ主义"),
    ("heve", "木ᴴ", "胶ᴴ"),
    ("sfinglipid", "天蛾脂ᴸᴾ", "蛾ˢ脂ᴸᴾ"),
)
CURRENT = app.CURRENT_INVERSE_SOURCE_ID
LEGACY = app.LEGACY_INVERSE_SOURCE_ID


def before_formi_nine(rows):
    forms = {root: (old, new) for root, old, new in FORMI_NINE_CASES}
    before = []
    for row in before_condor(rows):
        if row["source_line"] == "learner-form:20261221-formi":
            assert row["esperanto"] == {"蚁i盐ᴬ": "formiat", "蚁i基ᴵ": "formiil", "形i盐ᴬ": "formiat"}[row["kanji"]]
            continue
        root = row["source_root"]
        if root in forms:
            prior, new = forms[root]
            if row["kanji"] == prior:
                assert row["source_line"] == "reverse-alias:20261221"
                continue
            assert row["kanji"] == new
            row = dict(row, kanji=prior)
        before.append(row)
    return sorted(before, key=lambda r: (-len(r["kanji"]), int(r["priority"]), r["kanji"], r["esperanto"]))


def test_assignment_change_and_original_snapshot():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    assert len(rows) == 11530
    old = io.StringIO()
    writer = csv.DictWriter(old, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before_formi_nine(rows))
    assert hashlib.sha256(old.getvalue().encode()).hexdigest() == "e6ea70de39130b3f1a5469015b2cc24b17c6bec8304f276d3189b265dea5cbad"
    meta = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    assert meta["revision"] == "flower8-20270101"
    raw = (app.ROOT / meta["formi_nine_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == meta["formi_nine_manifest_sha256"]
    manifest = json.loads(raw)
    assert manifest["safe_reverse_aliases"] == {old: root for root, old, _ in FORMI_NINE_CASES}
    assert manifest["changes"] == {
        root: {"old": prior, "current": new} for root, prior, new in FORMI_NINE_CASES}
    assert manifest["linked_reverse_forms"] == {"蚁i盐ᴬ": "formiat", "蚁i基ᴵ": "formiil", "形i盐ᴬ": "formiat"}
    for root, old_form, new_form in FORMI_NINE_CASES:
        if reviewed(CURRENT, old_form, root) != root:
            assert old_form not in meta["reverse_only_aliases"]
            assert meta["reassigned_historical_readings"][old_form]["previous"] == root
        else:
            assert meta["reverse_only_aliases"][old_form] == root
        assert new_form not in meta["reverse_only_aliases"]


def test_editions_and_all_exported_dictionary_formats():
    convert = app.convert_kanji_esperanto_to_alphabet
    for sid, download in [(CURRENT, app.current_effective_download_data), (LEGACY, app.legacy_effective_download_data)]:
        base = app.load_dictionary_source(sid)
        active = app.build_mapping_index_cached(app.effective_mapping_records(sid, base))
        for position, mapping in enumerate([active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw)))
                                    for raw in (*app.edition_download_data(sid), download(sid))]):
            for ending in ("", "o", "oj", "on", "ojn", "a", "aj", "an", "ajn", "e", "i", "as", "is", "os", "us", "u", "ita"):
                for root, old, new in FORMI_NINE_CASES:
                    reading = to_unicode_esperanto_root(root) + ending
                    if sid == CURRENT:
                        assert convert(old + ending, mapping) == reviewed(sid, old + ending, reading)
                        assert convert(new + ending, mapping) == reviewed(sid, new + ending, reading)
                    else:
                        # The fixed release predates the marked chemical suffixes.
                        prior = {"formiat": "form盐ᴬ" if position in (1, 2) else "format", "formiil": "formil"}
                        assert convert(old + ending, mapping) == prior.get(root, to_unicode_esperanto_root(root)) + ending
                if sid == CURRENT:
                    assert convert("蚁i盐ᴬ" + ending, mapping) == "formiat" + ending
                    assert convert("蚁i基ᴵ" + ending, mapping) == "formiil" + ending
            # Only the fixed edition's plain CSV exports predate both the
            # 盐ᴬ supplement and the complete former learner spelling.
            bare_fixed = sid == LEGACY and position in (1, 2)
            salt = "formi盐ᴬo" if bare_fixed else "formiato"
            assert convert("形i盐ᴬo 形i基ᴵo 电o力ᴰᴵ主义o", mapping) == salt + " formiilo elektrodinamismo"
            assert convert("蚁o 南o 猿o 新o", mapping) == "formiko sudo simio novo"
            if sid == CURRENT:
                assert convert("蛾ˢo脂ᴸᴾo 新ᴺᴱ话ᴸ主义倾者o", mapping) == "sfingolipido neologismemulo"
                assert convert("胶ᴴᴳo 豆ᵀᴺᴬo", mapping) == "胶ᴴᴳo 豆ᵀᴺᴬo"
            else:
                assert convert("蚁盐ᴬo 蚁基ᴵo 电力ᴰᴵ主义o 南猿o", mapping) == (
                    ("formik盐ᴬo" if bare_fixed else "formikato") + " formikilo elektrdinamismo sudsimio")


def test_leave_custom_owners_untouched():
    custom = app.build_mapping_index_cached((("alia", "南猿", "0"), ("propra", "蚁i基ᴵ", "0")))
    assert app.convert_kanji_esperanto_to_alphabet("南猿o 蚁i基ᴵo", custom) == "aliao proprao"
