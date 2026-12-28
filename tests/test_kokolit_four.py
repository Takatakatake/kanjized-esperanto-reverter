"""Four scientific roots, historical aliases and acclimatization."""
import csv
import hashlib
import io
import json
from test_trap_basho import before_trap_basho

from tools.build_reverter_dictionary_from_all_json import to_unicode_esperanto_root

from test_free114 import reviewed
import esperanto_converter as app


KOKOLIT_FOUR_CASES = (
    ("kokolit", "颗石", "粒石ᴸᵀ"),
    ("anakardi", "木ᴬᴺᴬᴷ", "腰果ᴬᴺ"),
    ("bau^hini", "木ᴮᵁ̆", "豆ᴮ"),
    ("der", "木ᴰ", "豆ᴰᴿ"),
)
CURRENT = app.CURRENT_INVERSE_SOURCE_ID
LEGACY = app.LEGACY_INVERSE_SOURCE_ID


def before_kokolit_four(rows):
    forms = {root: (old, new) for root, old, new in KOKOLIT_FOUR_CASES}
    before = []
    for row in before_trap_basho(rows):
        root = row["source_root"]
        if row["kanji"] == "a气候化":
            assert row["source_line"] == "learner-form:20261220"
            assert root == row["esperanto"] == "aklimatiz"
            continue
        if root in forms:
            prior, new = forms[root]
            if row["kanji"] == prior:
                assert row["source_line"] == "reverse-alias:20261220"
                continue
            assert row["kanji"] == new
            row = dict(row, kanji=prior)
        before.append(row)
    return sorted(before, key=lambda r: (-len(r["kanji"]), int(r["priority"]), r["kanji"], r["esperanto"]))


def test_four_changes_and_old_learner_form():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    assert len(rows) == 11415
    old = io.StringIO()
    writer = csv.DictWriter(old, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before_kokolit_four(rows))
    assert hashlib.sha256(old.getvalue().encode()).hexdigest() == "4bae174941d8e28e87536f61c4272d5317eebbef60451e7b5e8bdf427dc87d4f"
    meta = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    assert meta["revision"] == "free114-20261229"
    raw = (app.ROOT / meta["kokolit_four_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == meta["kokolit_four_manifest_sha256"]
    manifest = json.loads(raw)
    assert manifest["safe_reverse_aliases"] == {old: root for root, old, _ in KOKOLIT_FOUR_CASES}
    assert manifest["changes"] == {
        root: {"old": prior, "current": new} for root, prior, new in KOKOLIT_FOUR_CASES}
    assert manifest["linked_reverse_forms"] == {"a气候化": "aklimatiz"}


def test_editions_and_all_exported_dictionary_formats():
    convert = app.convert_kanji_esperanto_to_alphabet
    for sid, download in [(CURRENT, app.current_effective_download_data), (LEGACY, app.legacy_effective_download_data)]:
        base = app.load_dictionary_source(sid)
        active = app.build_mapping_index_cached(app.effective_mapping_records(sid, base))
        for mapping in [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw)))
                                    for raw in (*app.edition_download_data(sid), download(sid))]:
            for ending in ("", "o", "oj", "on", "ojn", "a", "aj", "an", "ajn", "e", "i", "as", "is", "os", "us", "u", "ita"):
                for root, old, new in KOKOLIT_FOUR_CASES:
                    reading = to_unicode_esperanto_root(root) + ending
                    assert convert(old + ending, mapping) == reviewed(sid, old + ending, reading)
                    if sid == CURRENT:
                        assert convert(new + ending, mapping) == reviewed(sid, new + ending, reading)
                assert convert("气候化" + ending, mapping) == "aklimatiz" + ending
                assert convert("调ᴷ" + ending, mapping) == "klimatiz" + ending
                owner = "aklimatiz" if sid == CURRENT else "aaklimatiz"
                assert convert("a气候化" + ending, mapping) == owner + ending
            if sid == CURRENT:
                assert convert("粒石ᴸᵀ者oj 颗石者oj", mapping) == "kokolituloj kokolituloj"
                assert convert("腰果ᴬᴺ科ᴬoj 木ᴬᴺᴬᴷ科ᴬoj", mapping) == "anakardiacoj anakardiacoj"
                assert convert("豆 豆ᴰ 腰果 垃圾 草ᵀᴾ 草ᴮˢ̂", mapping) == "fab desmodi akaĵu spam trap baŝo"
                assert convert("A气候化I a气候化成i a气候化行o a气候化受a", mapping) == (
                    "aklimatizi aklimatiziĝi aklimatizado aklimatizita")
                assert convert("调ᴷ具o 调ᴷ受a", mapping) == "klimatizilo klimatizita"
                for prefix in ("x", "ĉ", "a", "-", "_", "'"):
                    assert convert(prefix + "a气候化i", mapping) == prefix + "aaklimatizi"


def test_leave_independent_custom_owners_untouched():
    custom = app.build_mapping_index_cached((("alia", "a气候化", "0"), ("aklimatiz", "气候化", "0")))
    assert app.convert_kanji_esperanto_to_alphabet("a气候化i xa气候化i", custom) == "aliai xaliai"
