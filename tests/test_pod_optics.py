"""Protect original and fixed-edition readings for the 14 reviewed assignments."""
import csv
import hashlib
import io
import json
from test_but_simpati import before_but_simpati

from tools.build_reverter_dictionary_from_all_json import to_unicode_esperanto_root

from test_free114 import reviewed
import esperanto_converter as app


POD_OPTICS_CASES = (
    ("pterokarp", "木ᴾᴱ", "翅果"),
    ("dipterokarp", "木ᴰᵀ", "二ᴰᴵ翅果"),
    ("tragant", "草ᵀ", "胶ᵀ"),
    ("monokl", "镜ᴹ", "单镜"),
    ("binokl", "镜ᴮ", "二ᴮ镜"),
    ("kopaifer", "木ᴷᴼᴾ", "豆ᴷᴾ"),
    ("karagan", "木ᴷᴬᴿ", "豆ᴷᴳ"),
    ("himene", "木ᴴᴹ", "豆ᴴᴹ"),
    ("sparti", "木ˢᴬ", "豆ˢᴾ"),
    ("cercid", "木ᶜᴿ", "豆ᶜᴿ"),
    ("delonik", "木ᴰᴷ", "豆ᴰᴸ"),
    ("eritren", "木ᴱᴺ", "豆ᴱ"),
    ("kolute", "木ᴷᴼ", "豆ᴷᴼ"),
    ("sofor", "木ˢᶠ", "豆ˢᶠ"),
)
CURRENT = app.CURRENT_INVERSE_SOURCE_ID
LEGACY = app.LEGACY_INVERSE_SOURCE_ID


def before_pod_optics(rows):
    forms = {root: (old, new) for root, old, new in POD_OPTICS_CASES}
    before = []
    for row in before_but_simpati(rows):
        root = row["source_root"]
        if root in forms:
            prior, new = forms[root]
            if row["kanji"] == prior:
                assert row["source_line"] == "reverse-alias:20261220"
                continue
            assert row["kanji"] == new
            row = dict(row, kanji=prior)
        before.append(row)
    return sorted(before, key=lambda r: (-len(r["kanji"]), int(r["priority"]), r["kanji"], r["esperanto"]))


def test_fourteen_changes_and_original_snapshot():
    rows = list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding="utf-8"))))
    assert len(rows) == 11415
    old = io.StringIO()
    writer = csv.DictWriter(old, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(before_pod_optics(rows))
    assert hashlib.sha256(old.getvalue().encode()).hexdigest() == "015bdcb84d1ed548902eef22903263927d34cc6fb2b932cf6fb28fba359f01d3"
    meta = json.loads((app.ROOT / "data/current_dictionary_source.json").read_bytes())
    assert meta["revision"] == "free114-20261229"
    raw = (app.ROOT / meta["pod_optics_manifest"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == meta["pod_optics_manifest_sha256"]
    manifest = json.loads(raw)
    assert manifest["safe_reverse_aliases"] == {old: root for root, old, _ in POD_OPTICS_CASES}
    assert manifest["changes"] == {
        root: {"old": prior, "current": new} for root, prior, new in POD_OPTICS_CASES}
    assert manifest["linked_reverse_forms"] == {}


def test_editions_and_all_exported_dictionary_formats():
    convert = app.convert_kanji_esperanto_to_alphabet
    for sid, download in [(CURRENT, app.current_effective_download_data), (LEGACY, app.legacy_effective_download_data)]:
        base = app.load_dictionary_source(sid)
        active = app.build_mapping_index_cached(app.effective_mapping_records(sid, base))
        for mapping in [active] + [app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw)))
                                    for raw in (*app.edition_download_data(sid), download(sid))]:
            for ending in ("", "o", "oj", "on", "ojn", "a", "aj", "an", "ajn", "e", "i", "as", "is", "os", "us", "u", "ita"):
                for root, old, new in POD_OPTICS_CASES:
                    reading = to_unicode_esperanto_root(root) + ending
                    assert convert(old + ending, mapping) == reviewed(sid, old + ending, reading)
                    if sid == CURRENT:
                        assert convert(new + ending, mapping) == reviewed(sid, new + ending, reading)


            for ending in ("o", "on", "oj", "ojn"):
                assert convert("木ᴰᵀ科ᴬ" + ending, mapping) == "dipterokarpac" + ending
                assert convert("草ᵀa 胶ᴳᴹ" + ending, mapping) == ("tama gum" if sid == CURRENT else "traganta gum") + ending
                assert convert("木ᴷᴾ" + ending, mapping) == ("katalp" if sid == CURRENT else "kopaiv") + ending
                if sid == CURRENT:
                    assert convert("二ᴰᴵ翅果科ᴬ" + ending, mapping) == "dipterokarpac" + ending
                    assert convert("胶ᵀa 胶ᴳᴹ" + ending, mapping) == "traganta gum" + ending
                else:
                    for body, reading in (("单镜", "monospegul"), ("二ᴮ镜", "bispegul"),
                                          ("翅果", "pterfrukt"), ("二ᴰᴵ翅果", "dipterfrukt")):
                        assert convert(body + ending, mapping) == reading + ending
            if sid == CURRENT:
                assert convert("木ᴷᴾo 木ᴷᴼᴾo 豆ᴷᴾo 脂ᴷⱽo", mapping) == "katalpo kopaifero kopaifero kopaivo"
                assert convert("豆ᴷᴾᴶo 胶ᵀᵀo", mapping) == "豆ᴷᴾᴶo 胶ᵀᵀo"


def test_leave_custom_owners_untouched():
    custom = app.build_mapping_index_cached((("alia", "豆ᴷᴾ", "0"), ("propra", "胶ᵀ", "0")))
    assert app.convert_kanji_esperanto_to_alphabet("豆ᴷᴾo 胶ᵀo", custom) == "aliao proprao"
