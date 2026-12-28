"""Check both spellings, fixed readings, and dictionaries downloaded by readers."""
import io

import pytest

from test_free114 import reviewed
import esperanto_converter as app
from test_biont_four import CURRENT, LEGACY, ENDINGS
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json


ANIMAL_CASES = [('serval', '兽ˢ', '猫ˢ', '猫ˢ'), ('pudu', '兽ᴾ', '鹿ᴾ', '鹿ᴾ'), ('ojstr', '虫ᴼ', '蝇ᴼ', '蝇ᴼ')]


@pytest.mark.parametrize('edition', [CURRENT, LEGACY])
def test_current_and_archived_spellings_in_every_download(edition):
    source = app.load_dictionary_source(edition)
    indexes = [app.build_mapping_index_cached(app.effective_mapping_records(edition, source))]
    effective = app.current_effective_download_data if edition == CURRENT else app.legacy_effective_download_data
    for raw in (*app.edition_download_data(edition), effective(edition)):
        indexes.append(app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))))
    expected = {'猫': 'kat', '鹿': 'cerv', '蝇': 'muŝ', '蝇ˢ': 'sirfed', '阳': 'sun', '阴': 'katod', '贝ᴬ': 'anodont'}
    expected['阳ᴬ'] = 'anod' if edition == CURRENT else '阳ᴬ'
    expected['蚌ᴬ'] = 'anodont' if edition == CURRENT else '蚌ᴬ'
    expected['无ᴬodont'] = 'anodont'
    expected['a结ᴺ'] = 'anod'
    expected['anod'] = 'anod'
    for root, earlier, current, legacy in ANIMAL_CASES:
        expected[earlier] = root
        expected[current] = root if edition == CURRENT else legacy
    for index in indexes:
        for spelling, reading in expected.items():
            for ending in ENDINGS:
                assert app.convert_kanji_esperanto_to_alphabet(spelling + ending, index) == reviewed(edition, spelling, reading) + ending


@pytest.mark.parametrize('root,earlier,current,legacy', ANIMAL_CASES)
def test_old_aliases_are_scoped_to_the_current_root(root, earlier, current, legacy):
    def build(*pairs):
        return rows_from_all_json({'items': [{'sourceRoot': r, 'body': body} for r, body in pairs]})
    assert {row['kanji'] for row in build((root, current))} == {earlier, current}
    assert [row['kanji'] for row in build((root, 'custom'))] == ['custom']
    with pytest.raises(ValueError, match='conflicts'):
        build((root, current), ('another', earlier))


def without_new_anode(old_rows, new_rows):
    assert not any(row['source_root'] == 'anod' for row in old_rows)
    added = [row for row in new_rows if row['source_root'] == 'anod']
    assert [(r['kanji'], r['esperanto']) for r in added] == [('阳ᴬ', 'anod')]
    return [row for row in new_rows if row['source_root'] != 'anod']
