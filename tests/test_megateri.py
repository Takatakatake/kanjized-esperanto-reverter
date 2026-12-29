"""Check both spellings, fixed readings, and dictionaries downloaded by readers."""
import io

import pytest

from test_free114 import reviewed
import esperanto_converter as app
from test_biont_four import CURRENT, LEGACY, ENDINGS
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json


MEGATERI_CASES = (
    ('megateri', '兽ᴹᴳ', '巨ᴹᴱ兽ᵀ', 'megateri'),
    ('karab', '虫ᴷᴮ', '甲ᴷᴮ', '甲ᴷᴮ'),
    ('elafr', '虫ᴱᶠ', '甲ᴱ', '甲ᴱ'),
    ('veŝt', '坎', '衣ⱽˢ̂', '衣ⱽˢ̂'),
    ('telegraf', '报ᵀ', '远记ᴳ', 'telegraf'),
    ('anobi', '虫ᴬᴺ', '甲ᴬ', '甲ᴬ'),
    ('antinomi', '抗ᴬ律ᴺ', '反ᴬ律ᴺ', 'antnomi'),
    ('lamn', '鱼ᴸᴹ', '鲨ᴸ', '鲨ᴸ'),
)


@pytest.mark.parametrize('edition', [CURRENT, LEGACY])
def test_current_and_archived_spellings_in_every_download(edition):
    source = app.load_dictionary_source(edition)
    indexes = [app.build_mapping_index_cached(app.effective_mapping_records(edition, source))]
    effective = app.current_effective_download_data if edition == CURRENT else app.legacy_effective_download_data
    for raw in (*app.edition_download_data(edition), effective(edition)):
        indexes.append(app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))))
    expected = {
        '衣': 'vest',
        '甲': 'kiras',
        '甲ᴷᴸ': 'koleopter',
        '甲ᴷᴹ': 'kalosom',
        '兽ᵀ': 'teri',
        '兽': 'best',
        '鲨': 'ŝark',
        '鲨ˢ': 'skval',
        '虫': 'insekt',
        '远': 'tele',
        '记ᴳ': 'graf',
        '巨ᴹᴱ声ᶠᴼ': 'megafon',
        '巨ᴹᴱ石ᴸᵀ': 'megalit',
        '巨ᴹᴱ': 'mega',
    }
    expected['甲ᴷᴹ'] = 'kalosom' if edition == CURRENT else '甲ᴷᴹ'
    expected['虫ᴷᴮ科ᴱ'] = 'karabed' if edition == CURRENT else 'karabed'
    expected['甲ᴷᴮ科ᴱ'] = 'karabed' if edition == CURRENT else '甲ᴷᴮed'
    expected['虫ᴬᴺ科ᴱ'] = 'anobied' if edition == CURRENT else 'anobied'
    expected['甲ᴬ科ᴱ'] = 'anobied' if edition == CURRENT else '甲ᴬed'
    expected['抗律'] = 'protestleĝ' if edition == CURRENT else 'antinomi'
    for root, earlier, current, legacy in MEGATERI_CASES:
        expected[earlier] = root
        expected[current] = root if edition == CURRENT else legacy
    for index in indexes:
        for spelling, reading in expected.items():
            for ending in ENDINGS:
                assert app.convert_kanji_esperanto_to_alphabet(spelling + ending, index) == reviewed(edition, spelling, reading) + ending


@pytest.mark.parametrize('root,earlier,current,legacy', MEGATERI_CASES)
def test_old_aliases_are_scoped_to_the_current_root(root, earlier, current, legacy):
    def build(*pairs):
        return rows_from_all_json({'items': [{'sourceRoot': r, 'body': body} for r, body in pairs]})
    assert {row['kanji'] for row in build((root, current))} == {earlier, current}
    assert [row['kanji'] for row in build((root, 'custom'))] == ['custom']
    with pytest.raises(ValueError, match='conflicts'):
        build((root, current), ('another', earlier))
