"""Check both spellings, fixed readings, and dictionaries downloaded by readers."""
import io

import pytest

from test_free114 import reviewed
import esperanto_converter as app
from test_biont_four import CURRENT, LEGACY, ENDINGS
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json


TERMOMETR_CASES = (
    ('termometr', '计ᵀ', '热ᵀ计ᴹ', 'termmetr'),
    ('safran', '藏红花', '西红花', 'okcidentruĝflor'),
    ('fonetik', '音ᶠ', '音ᶠᴼ学ᴵ', 'fonetik'),
)


@pytest.mark.parametrize('edition', [CURRENT, LEGACY])
def test_current_and_archived_spellings_in_every_download(edition):
    source = app.load_dictionary_source(edition)
    indexes = [app.build_mapping_index_cached(app.effective_mapping_records(edition, source))]
    effective = app.current_effective_download_data if edition == CURRENT else app.legacy_effective_download_data
    for raw in (*app.edition_download_data(edition), effective(edition)):
        indexes.append(app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))))
    expected = {
        '汇ᴷ': 'kambi',
        '汇': 'trat',
        '热ᵀ': 'term',
        '温': 'temperatur',
        '米': 'metr',
        '计': 'statistik',
        '音ᶠᴼ': 'fonet',
        '音': 'prononc',
        '学ᴵ': 'ik',
        '学': 'lern',
        '西': 'okcident',
        '花': 'flor',
        '红': 'ruĝ',
        '藏': 'kaŝ',
        '三色ᴷᴵ': 'trikromi',
        '计ᴹ': 'metr',
        '热ᵀo计ᴹ': 'termometr',
        '红花': 'ruĝflor',
        '诺汇ᴷ': 'promeskambi',
        '汇ᴷᴺ': 'konverĝ',
        '音ᶠᴼ主义': 'fonetism',
    }
    for root, earlier, current, legacy in TERMOMETR_CASES:
        expected[earlier] = root
        expected[current] = root if edition == CURRENT else legacy
    for index in indexes:
        for spelling, reading in expected.items():
            for ending in ENDINGS:
                assert app.convert_kanji_esperanto_to_alphabet(spelling + ending, index) == reviewed(edition, spelling, reading) + ending


@pytest.mark.parametrize('root,earlier,current,legacy', TERMOMETR_CASES)
def test_old_aliases_are_scoped_to_the_current_root(root, earlier, current, legacy):
    def build(*pairs):
        return rows_from_all_json({'items': [{'sourceRoot': r, 'body': body} for r, body in pairs]})
    assert {row['kanji'] for row in build((root, current))} == {earlier, current}
    assert [row['kanji'] for row in build((root, 'custom'))] == ['custom']
    with pytest.raises(ValueError, match='conflicts'):
        build((root, current), ('another', earlier))
