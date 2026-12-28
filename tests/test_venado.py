"""Check both spellings, fixed readings, and dictionaries downloaded by readers."""
import io

import pytest

from test_free114 import reviewed
import esperanto_converter as app
from test_biont_four import CURRENT, LEGACY, ENDINGS
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json


VENADO_CASES = (
    ('fenik', '木ᶠᴺ', '棕ᶠ', '棕ᶠ'),
    ('metroksil', '木ᴹᴱ', '棕ᴹ', '棕ᴹ'),
    ('lori', '鸟ᴸᴿ', '鹦ᴸ', '鹦ᴸ'),
    ('merg^', '鸟ᴹᴿ', '鸭ᴹ', '鸭ᴹ'),
    ('ljam', '兽ᴸᴶ', '驼ᴸ', '驼ᴸ'),
    ('venad', '兽ⱽᴺ', '鹿ⱽ', '鹿ⱽ'),
    ('gvanak', '兽ᴳⱽ', '驼ᴳ', '驼ᴳ'),
    ('kladik', '支学', '支ᴷ学ᴵ', 'kladik'),
    ('akumulator', '蓄电', '累具ᴬ', 'akumulator'),
    ('geotermik', '地热学', '地ᴳ热ᵀ学ᴵ', 'geotermik'),
    ('sinonimik', '共名学', '共ˢ名ᴼ学ᴵ', 'sinonimik'),
    ('epigrafik', '表记学', '表ᴱ记ᴳ学ᴵ', 'epigrafik'),
)


@pytest.mark.parametrize('edition', [CURRENT, LEGACY])
def test_current_and_archived_spellings_in_every_download(edition):
    source = app.load_dictionary_source(edition)
    indexes = [app.build_mapping_index_cached(app.effective_mapping_records(edition, source))]
    effective = app.current_effective_download_data if edition == CURRENT else app.legacy_effective_download_data
    for raw in (*app.edition_download_data(edition), effective(edition)):
        indexes.append(app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))))
    expected = {
        '来': 'ven',
        '行': 'ad',
        '鸭': 'anas',
        '地ᴳ': 'geo',
        '沉': 'merg',
        '跛': 'lam',
        '驼': 'kamel',
        '驼ᴬ': 'alpak',
        '小羊驼': 'vikun',
        '鹿': 'cerv',
        '鹦': 'papag',
        '棕': 'palm',
        '凤': 'feniks',
        '累': 'akumul',
        '具ᴬ': 'ator',
        '具': 'il',
        '号具ᴬ': 'numerator',
        '音ᶠᴼ学ᴵ': 'fonetik',
        '地ᴳ热ᵀ': 'geoterm',
        '热ᵀ': 'term',
        '表ᴱ记ᴳ': 'epigraf',
        '共ˢ名ᴼ': 'sinonim',
        '支ᴷ': 'klad',
        '学ᴵ': 'ik',
        '来行': 'venad',
        '累具': 'akumulil',
    }
    expected['棕ᶠ科ᴬ'] = 'fenikac' if edition == CURRENT else '棕ᶠac'
    for root, earlier, current, legacy in VENADO_CASES:
        root = root.replace('g^', 'ĝ')
        expected[earlier] = root
        expected[current] = root if edition == CURRENT else legacy
    for index in indexes:
        for spelling, reading in expected.items():
            for ending in ENDINGS:
                assert app.convert_kanji_esperanto_to_alphabet(spelling + ending, index) == reviewed(edition, spelling, reading) + ending


@pytest.mark.parametrize('root,earlier,current,legacy', VENADO_CASES)
def test_old_aliases_are_scoped_to_the_current_root(root, earlier, current, legacy):
    def build(*pairs):
        return rows_from_all_json({'items': [{'sourceRoot': r, 'body': body} for r, body in pairs]})
    assert {row['kanji'] for row in build((root, current))} == {earlier, current}
    assert [row['kanji'] for row in build((root, 'custom'))] == ['custom']
    with pytest.raises(ValueError, match='conflicts'):
        build((root, current), ('another', earlier))
