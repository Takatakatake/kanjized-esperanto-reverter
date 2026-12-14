"""Check both spellings, fixed readings, and dictionaries downloaded by readers."""
import io

import pytest

import esperanto_converter as app
from test_biont_four import CURRENT, LEGACY, ENDINGS
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json


GROUSE_CASES = (
    ('bonazi', '鸟ᴮᶻ', '野鸡', 'tetra'),
    ('tetra', '野鸡', '野鸡ᵀ', 'sovaĝ鸡ᵀ'),
    ('poliplektr', '鸟ᴾᴼᴸ', '野鸡ᴾ', 'sovaĝ鸡ᴾ'),
    ('trigonometri', '三角', '三角ᵀᴿ测ᴹᵀ', 'trigonmetri'),
    ('petrol', '油ᴾ', '岩ᴾ油', 'petrole'),
    ('ideologi', '观ᴵ', '意学ᴸᴳ', 'idelogi'),
    ('fortunel', '木ᶠᴿ', '柑ᶠ', '柑ᶠ'),
    ('manihot', '草ᴹᴴ', '薯ᴹᴴ', '薯ᴹᴴ'),
    ('paleolitik', '古ᴾ石ᴸᵀ学ᴵ', '古ᴾ石ᴸᵀ纪', 'paleolitepok'),
    ('mezolitik', '中石ᴸᵀ学ᴵ', '中石ᴸᵀ纪', 'mezlitepok'),
    ('neolitik', '新ᴺᴱ石ᴸᵀ学ᴵ', '新ᴺᴱ石ᴸᵀ纪', 'neolitepok'),
    ('epipaleolitik', '后ᴱ古ᴾ石ᴸᵀ学ᴵ', '后ᴱ古ᴾ石ᴸᵀ纪', 'epipaleolitepok'),
)


@pytest.mark.parametrize('edition', [CURRENT, LEGACY])
def test_current_and_archived_spellings_in_every_download(edition):
    source = app.load_dictionary_source(edition)
    indexes = [app.build_mapping_index_cached(app.effective_mapping_records(edition, source))]
    effective = app.current_effective_download_data if edition == CURRENT else app.legacy_effective_download_data
    for raw in (*app.edition_download_data(edition), effective(edition)):
        indexes.append(app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))))
    expected = {
        '三角ᵀᴿ': 'trigon',
        '野鸡ᶠ': 'fazan',
        '野鸡ᵁ': 'urogal',
        '风ᵀ': 'tajfun',
        '风ᵀᶠ': 'tifon',
        '再引': 'recit',
        '锐名ᴼ': 'akronim',
        '意学家': 'ideolog',
        '学ᴸᴳ': 'logi',
        '纪': 'epok',
        '岩ᴾ': 'petr',
        '比': 'ol',
        '油': 'ole',
        '薯': 'maniok',
        '柑': 'citrus',
        '琴鸡': 'tetr',
        '鸟ᵀᵀ': 'tetraon',
        '鸡ᴮ': 'bantam',
        '四ᵀᴬ': 'tetra',
    }
    for root, earlier, current, legacy in GROUSE_CASES:
        expected[earlier] = root
        expected[current] = root if edition == CURRENT else legacy
    expected['野鸡'] = 'bonazi' if edition == CURRENT else 'tetra'
    expected['三角'] = 'triangul' if edition == CURRENT else 'trigonometri'
    expected['中o石ᴸᵀ纪'] = 'mezolitik' if edition == CURRENT else 'mezolitepok'
    expected['中o石ᴸᵀ学ᴵ'] = 'mezolitik'
    if edition == LEGACY:
        expected['中石ᴸᵀ学ᴵ'] = 'mezlitik'
        expected['鸡ᴮ'] = '鸡ᴮ'
    for index in indexes:
        for spelling, reading in expected.items():
            for ending in ENDINGS:
                assert app.convert_kanji_esperanto_to_alphabet(spelling + ending, index) == reading + ending


@pytest.mark.parametrize('root,earlier,current,legacy', GROUSE_CASES)
def test_old_aliases_are_scoped_to_the_current_root(root, earlier, current, legacy):
    def build(*pairs):
        return rows_from_all_json({'items': [{'sourceRoot': r, 'body': body} for r, body in pairs]})
    assert [row['kanji'] for row in build((root, 'custom'))] == ['custom']
    if root in {'tetra', 'trigonometri'}:
        assert [row['kanji'] for row in build((root, current))] == [current]
        return
    aliases = {earlier}
    if root == 'mezolitik':
        aliases.add('中o石ᴸᵀ纪')
    assert {row['kanji'] for row in build((root, current))} == aliases | {current}
    for key in aliases:
        with pytest.raises(ValueError, match='conflicts'):
            build((root, current), ('another', key))
