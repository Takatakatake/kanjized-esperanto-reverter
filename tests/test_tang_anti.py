"""Check both spellings, fixed readings, and dictionaries downloaded by readers."""
import io

import pytest

import esperanto_converter as app
from test_biont_four import CURRENT, LEGACY, ENDINGS
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json


TANG_CASES = (
    ('tenebri', '虫ᵀᴺ', '甲ᵀ', '甲ᵀ'),
    ('cerambik', '虫ᶜᴹ', '甲ᶜᴿ', '甲ᶜᴿ'),
    ('drozofil', '虫ᴰᶻ', '蝇ᴰ', '蝇ᴰ'),
    ('tang', '颠', '摇ᵀ', '摇ᵀ'),
    ('beladon', '颠ᴮ', '茄ᴮ', '茄ᴮ'),
    ('atrop', '颠ᴬ', '茄ᴬᵀ', '茄ᴬᵀ'),
    ('antipartikl', '抗ᴬ粒ᴾ', '反ᴬ粒ᴾ', 'antpartikl'),
    ('antikorpuskl', '抗ᴬ粒ᴷ', '反ᴬ粒ᴷ', 'antkorpuskl'),
    ('antineu^trin', '抗ᴬ中微子', '反ᴬ中微子', 'antneŭtrin'),
    ('antitez', '抗ᴬ题ᵀᶻ', '反ᴬ题ᵀᶻ', 'anttez'),
    ('antipod', '抗ᴬ足ᴾᴼ', '反ᴬ足ᴾᴼ', 'antpod'),
    ('antiproton', '抗ᴬ质子子ᴼ', '反ᴬ质子子ᴼ', 'antproton'),
)


@pytest.mark.parametrize('edition', [CURRENT, LEGACY])
def test_current_and_archived_spellings_in_every_download(edition):
    source = app.load_dictionary_source(edition)
    indexes = [app.build_mapping_index_cached(app.effective_mapping_records(edition, source))]
    effective = app.current_effective_download_data if edition == CURRENT else app.legacy_effective_download_data
    for raw in (*app.edition_download_data(edition), effective(edition)):
        indexes.append(app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))))
    expected = {
        '反ᴬ': 'ant',
        '舞ᵀ': 'tang',
        '茄': 'tomat',
        '摇': 'sku',
        '茄ᴬ': 'alkekeng',
        '抗ᴬ': 'anti',
        '甲': 'kiras',
        '甲ᶜ': 'cetoni',
        '蝇': 'muŝ',
        '舞': 'danc',
    }
    if edition == LEGACY:
        expected["甲ᶜ"] = "甲ᶜ"
    for tail, root in (("中ᴺᴱ子ᴼ", "neŭtron"), ("中子ᴺ", "neŭtron"), ("质ᴹ", "materi")):
        expected["抗ᴬ" + tail] = "anti" + root
        expected["反ᴬ" + tail] = ("anti" if edition == CURRENT else "ant") + root
    for root, earlier, current, legacy in TANG_CASES:
        root = root.replace("u^", "ŭ")
        expected[earlier] = root
        expected[current] = root if edition == CURRENT else legacy
    for index in indexes:
        assert app.convert_kanji_esperanto_to_alphabet("舞ᵀojn 颠ojn 舞ᵀo", index) == "tangojn tangojn tango"
        if edition == CURRENT:
            assert app.convert_kanji_esperanto_to_alphabet("摇ᵀ行o 颠行o", index) == "tangado tangado"
        for spelling, reading in expected.items():
            for ending in ENDINGS:
                assert app.convert_kanji_esperanto_to_alphabet(spelling + ending, index) == reading + ending


@pytest.mark.parametrize('root,earlier,current,legacy', TANG_CASES)
def test_old_aliases_are_scoped_to_the_current_root(root, earlier, current, legacy):
    def build(*pairs):
        return rows_from_all_json({'items': [{'sourceRoot': r, 'body': body} for r, body in pairs]})
    assert {row['kanji'] for row in build((root, current))} == {earlier, current}
    assert [row['kanji'] for row in build((root, 'custom'))] == ['custom']
    with pytest.raises(ValueError, match='conflicts'):
        build((root, current), ('another', earlier))
