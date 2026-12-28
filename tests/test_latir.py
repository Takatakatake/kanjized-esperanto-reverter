"""Check both spellings, fixed readings, and dictionaries downloaded by readers."""
import io

import pytest

from test_free114 import reviewed
import esperanto_converter as app
from test_biont_four import CURRENT, LEGACY, ENDINGS
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json


LATIR_CASES = (
    ('latir', '香豌豆', '豆ᴸᵀ', '豆ᴸᵀ'),
    ('polikromi', '彩ᴾ', '多ᴾ色ᴷᴵ', 'polikromi'),
    ('feminism', '女ᶠ', '女ᶠᴱ主义', 'feminism'),
    ('marki', '疆', '边区', 'randregion'),
    ('oniks', '玛瑙', '玉ᴼ', '玉ᴼ'),
    ('lukt', '搏', '斗', '斗'),
    ('astronomi', '天ᴬ', '星ᴬ学ᴺ', 'astrnomi'),
)


@pytest.mark.parametrize('edition', [CURRENT, LEGACY])
def test_current_and_archived_spellings_in_every_download(edition):
    source = app.load_dictionary_source(edition)
    indexes = [app.build_mapping_index_cached(app.effective_mapping_records(edition, source))]
    effective = app.current_effective_download_data if edition == CURRENT else app.legacy_effective_download_data
    for raw in (*app.edition_download_data(edition), effective(edition)):
        indexes.append(app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))))
    expected = {
        '豆': 'fab',
        '豆ᴸ': 'legumen',
        '玉': 'gem',
        '多ᴾ': 'poli',
        '标ᴹ': 'mark',
        '区': 'region',
        '边': 'rand',
        '天': 'paradiz',
        '三色ᴷᴵ': 'trikromi',
        '星ᴬ': 'astr',
        '学ᴺ': 'nomi',
        '三金ᴷᴿ': 'trikromi',
        '律ᴺ': 'nomi',
    }
    for root, earlier, current, legacy in LATIR_CASES:
        expected[earlier] = root
        expected[current] = root if edition == CURRENT else legacy
    for index in indexes:
        for spelling, reading in expected.items():
            for ending in ENDINGS:
                assert app.convert_kanji_esperanto_to_alphabet(spelling + ending, index) == reviewed(edition, spelling, reading) + ending


@pytest.mark.parametrize('root,earlier,current,legacy', LATIR_CASES)
def test_old_aliases_are_scoped_to_the_current_root(root, earlier, current, legacy):
    def build(*pairs):
        return rows_from_all_json({'items': [{'sourceRoot': r, 'body': body} for r, body in pairs]})
    assert {row['kanji'] for row in build((root, current))} == {earlier, current}
    assert [row['kanji'] for row in build((root, 'custom'))] == ['custom']
    with pytest.raises(ValueError, match='conflicts'):
        build((root, current), ('another', earlier))
