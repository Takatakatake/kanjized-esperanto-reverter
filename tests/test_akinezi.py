"""An explicit learner i and the compact root must agree for akinezio."""
import io
import esperanto_converter as app

ROOT = "无ᴬ动ᴷᶻ"
NOUNS = {ROOT + "i" + e: "akinezi" + e for e in ("o", "oj", "on", "ojn")}
convert = app.convert_kanji_esperanto_to_alphabet


def effective(source):
    return app.effective_mapping_records(source, app.load_dictionary_source(source))


def test_akinezi_standalone_nouns_and_reloaded_export():
    source = app.CURRENT_INVERSE_SOURCE_ID
    assert len(app.CURRENT_INVERSE_ALIAS_PAIRS) == 40 + len(NOUNS) + 44 + 1
    assert app.CURRENT_INVERSE_ALIAS_PAIRS["直ognat"] == "ortognat"
    assert {k: app.CURRENT_INVERSE_ALIAS_PAIRS[k] for k in NOUNS} == NOUNS
    rows = effective(source)
    exported = app.read_assignment_csv(io.BytesIO(app.current_effective_download_data(source)))
    reloaded = app.effective_mapping_records("custom", exported)
    assert reloaded == rows
    assert {key: value for value, key, _ in rows if key in NOUNS} == NOUNS
    before = app.build_mapping_index_cached(tuple(row for row in rows if row[1] not in NOUNS))
    after = app.build_mapping_index_cached(reloaded)
    for key, owner in NOUNS.items():
        compact = ROOT + key[len(ROOT) + 1:]
        assert convert(compact, before) == convert(compact, after) == owner
        assert convert(key, before) == "akinezi" + key[len(ROOT):]
        assert convert(key, after) == owner
        assert convert("(" + key + "), " + key.upper() + "!", after) == f"({owner}), {owner}!"
        for neighbor in ("互", "ŭ", "1", "ᴬ", "\u0302", "_", "-", "@", "%", "’", "\u200d"):
            for attached in (neighbor + key, key + neighbor):
                assert convert(attached, after) == convert(attached, before)
    for suffix in ("", "i", "a", "ia", "ie", "ioano", "is", "iĝis", "ita", "inta", "ilo"):
        assert convert(ROOT + suffix, after) == convert(ROOT + suffix, before)
    assert convert("动ᴷᶻio", after) == "kinezio"


def test_akinezi_fixed_edition_and_custom_owners():
    legacy = app.build_mapping_index_cached(effective(app.LEGACY_INVERSE_SOURCE_ID))
    for key in NOUNS:
        assert convert(key, legacy) == "ankinez" + key[len(ROOT):]
    key = ROOT + "io"
    custom = app.build_mapping_index_cached((("akinezi", ROOT, "0"), ("propra", key, "0")))
    assert convert(key + "test", custom) == "propratest"
    other = app.build_mapping_index_cached((("alia", ROOT, "0"), ("akinezio", key, "0")))
    assert convert(key + "test", other) == "akineziotest"
