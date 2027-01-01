"""Check both spellings, fixed readings, and dictionaries downloaded by readers."""
import io

import pytest

import esperanto_converter as app
from test_biont_four import CURRENT, LEGACY, ENDINGS
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json


REGUL_CASES = (
    ('tadorn', '鸟ᵀᴰ', '鸭ᵀ', '鸭ᵀ'),
    ('somateri', '鸟ˢᴹ', '鸭ˢ', '鸭ˢ'),
    ('melopsitak', '鸟ᴹᴸ', '鹦ᴹ', '鹦ᴹ'),
    ('akantias', '鱼ᴬᴷ', '鲨ᴬ', '鲨ᴬ'),
    ('falen', '虫ᶠᴸ', '蛾ᶠ', '蛾ᶠ'),
    ('zigen', '虫ᶻ', '蛾ᶻ', '蛾ᶻ'),
    ('kopris', '虫ᴷᴾ', '甲ᴷᴾ', '甲ᴷᴾ'),
    ('saturni', '虫ˢᵀ', '蛾ˢᵀ', '蛾ˢᵀ'),
    ('cicindel', '虫ᶜᶜ', '甲ᶜᶜ', '甲ᶜᶜ'),
    ('nekrofor', '虫ᴺᴷ', '甲ᴺ', '甲ᴺ'),
    ('termoreguligil', '热规使具', '热ᵀ规使具', 'termreguligil'),
)


@pytest.mark.parametrize('edition', [CURRENT, LEGACY])
def test_current_and_archived_spellings_in_every_download(edition):
    source = app.load_dictionary_source(edition)
    indexes = [app.build_mapping_index_cached(app.effective_mapping_records(edition, source))]
    effective = app.current_effective_download_data if edition == CURRENT else app.legacy_effective_download_data
    for raw in (*app.edition_download_data(edition), effective(edition)):
        indexes.append(app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))))
    expected = {
        '鸭': 'anas',
        '鸟': 'bird',
        '鱼': 'fiŝ',
        '热': 'hejt',
        '使': 'ig',
        '具': 'il',
        '虫': 'insekt',
        '甲': 'kiras',
        '蛾': 'mote',
        '鹦': 'papag',
        '规': 'regul',
        '鲨': 'ŝark',
        '热ᵀ': 'term',
        '热ᵀo规使具': 'termoreguligil',
        '热ᵀo规使': 'termoregulig',
        '热ᵀo计ᴹ': 'termometr',
    }
    expected['热ᵀ规使'] = 'termoregulig' if edition == CURRENT else 'termregulig'
    expected['热ᵀ计ᴹ'] = 'termometr' if edition == CURRENT else 'termmetr'
    for root, earlier, current, legacy in REGUL_CASES:
        expected[earlier] = {'鱼ᴬᴷ': 'arkiteŭt', '虫ᶠᴸ': 'flebotom'}.get(earlier, root) if edition == CURRENT else root
        expected[current] = root if edition == CURRENT else legacy
    for index in indexes:
        for spelling, reading in expected.items():
            for ending in ENDINGS:
                assert app.convert_kanji_esperanto_to_alphabet(spelling + ending, index) == reading + ending


@pytest.mark.parametrize('root,earlier,current,legacy', REGUL_CASES)
def test_old_aliases_are_scoped_to_the_current_root(root, earlier, current, legacy):
    def build(*pairs):
        return rows_from_all_json({'items': [{'sourceRoot': r, 'body': body} for r, body in pairs]})
    assert {row['kanji'] for row in build((root, current))} == {earlier, current}
    assert [row['kanji'] for row in build((root, 'custom'))] == ['custom']
    with pytest.raises(ValueError, match='conflicts'):
        build((root, current), ('another', earlier))
