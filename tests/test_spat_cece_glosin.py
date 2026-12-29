"""Check both spellings, fixed readings, and dictionaries downloaded by readers."""
import io

import pytest

from test_free114 import reviewed
import esperanto_converter as app
from test_biont_four import CURRENT, LEGACY, ENDINGS
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json


FLY_SPADE_CASES = [('s^pat', '耕ˢ̂', '锹', '锹'), ('cece', '虫ᶜ', '蝇ᶜ', '蝇ᶜ'), ('glosin', '虫ᴳᴺ', '蝇ᴳ', '蝇ᴳ')]


@pytest.mark.parametrize('edition', [CURRENT, LEGACY])
def test_current_and_archived_spellings_in_every_download(edition):
    source = app.load_dictionary_source(edition)
    indexes = [app.build_mapping_index_cached(app.effective_mapping_records(edition, source))]
    effective = app.current_effective_download_data if edition == CURRENT else app.legacy_effective_download_data
    for raw in (*app.edition_download_data(edition), effective(edition)):
        indexes.append(app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))))
    expected = {'锹甲': 'lukan', '烟ᶜ': 'cigared', '蝇': 'muŝ', '蝇ˢ': 'sirfed', '烟': 'fum', '烟ᵀ': 'tabak', '烟ᶜᴵ': 'cigar'}
    expected['蝇ᴼ'] = 'ojstr' if edition == CURRENT else '蝇ᴼ'
    for root, earlier, current, legacy in FLY_SPADE_CASES:
        reading = root.replace("s^", "ŝ")
        expected[earlier] = reading
        expected[current] = reading if edition == CURRENT else legacy
    for index in indexes:
        for spelling, reading in expected.items():
            for ending in ENDINGS:
                assert app.convert_kanji_esperanto_to_alphabet(spelling + ending, index) == reviewed(edition, spelling, reading) + ending


@pytest.mark.parametrize('root,earlier,current,legacy', FLY_SPADE_CASES)
def test_old_aliases_are_scoped_to_the_current_root(root, earlier, current, legacy):
    def build(*pairs):
        return rows_from_all_json({'items': [{'sourceRoot': r, 'body': body} for r, body in pairs]})
    assert {row['kanji'] for row in build((root, current))} == {earlier, current}
    assert [row['kanji'] for row in build((root, 'custom'))] == ['custom']
    with pytest.raises(ValueError, match='conflicts'):
        build((root, current), ('another', earlier))
