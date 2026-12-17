"""Both complete stems and learner spellings, matched only at word boundaries."""
import io

import pytest

import esperanto_converter as app


@pytest.mark.parametrize("edition", [app.CURRENT_INVERSE_SOURCE_ID, app.LEGACY_INVERSE_SOURCE_ID])
def test_paired_stems(edition):
    frame = app.load_dictionary_source(edition)
    current = edition == app.CURRENT_INVERSE_SOURCE_ID
    export = app.current_effective_download_data if current else app.legacy_effective_download_data
    raw = app.read_assignment_csv(io.BytesIO(export(edition)))
    direct = app.build_mapping_index(frame)
    idx = app.build_mapping_index_cached(app.effective_mapping_records(edition, frame))
    uploaded = app.build_mapping_index(raw)
    convert = app.convert_kanji_esperanto_to_alphabet
    for key, owner, previous in [("无ᴬ缩ˢ", "asistoli", "ansistol"), ("良ᴱ声ᶠᴼ", "eŭfoni", "eŭfon")]:
        for visible in ("", "i"):
            for ending in ("", "o", "on", "oj", "ojn", "a", "aj", "an", "ajn", "e", "en"):
                word = key + visible + ending
                result = (owner if current else previous + visible) + ending
                for index in (idx, uploaded):
                    assert convert(word, index) == result
                    assert convert("「" + key + (visible + ending).upper() + "」", index) == "「" + result + "」"
        for token in (key + "ᴬ", key + "̂o", key + "ioᴷ", "k" + key + "o",
                      "前" + key + "a", key + "o记ᴳo", key + "isto", key + "ano",
                      key + "声ᶠᴼ", key + "aĵo", key + "ii", key + "a\u0302"):
            assert convert(token, idx) == convert(token, direct)
    assert convert("无ᴬ 缩ˢ 良ᴱ 声ᶠᴼ", idx) == "an sistol eŭ fon"


def test_manual_owners_win():
    mapping = app.read_assignment_csv(io.BytesIO(
        "esperanto,kanji,priority\nrevo,无ᴬ缩ˢ,0\nalia,良ᴱ声ᶠᴼ,0\n".encode()
    ))
    index = app.build_mapping_index(mapping)
    assert app.convert_kanji_esperanto_to_alphabet("无ᴬ缩ˢio 良ᴱ声ᶠᴼio", index) == "revoio aliaio"
