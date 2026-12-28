"""Check both spellings, fixed readings, and dictionaries downloaded by readers."""
import io

import pytest

from test_free114 import reviewed
import esperanto_converter as app
from test_biont_four import CURRENT, LEGACY, ENDINGS
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json


AUDIO_CASES = (
    ('fonograf', '声ᶠ', '声ᶠᴼ记ᴳ', 'fongraf'),
    ('magnetofon', '磁ᴹᶠ', '磁声ᶠᴼ', 'magnetfon'),
)


@pytest.mark.parametrize('edition', [CURRENT, LEGACY])
def test_current_and_archived_spellings_in_every_download(edition):
    source = app.load_dictionary_source(edition)
    indexes = [app.build_mapping_index_cached(app.effective_mapping_records(edition, source))]
    effective = app.current_effective_download_data if edition == CURRENT else app.legacy_effective_download_data
    for raw in (*app.edition_download_data(edition), effective(edition)):
        indexes.append(app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))))
    expected = {
        '声': 'son',
        '响': 'sonor',
        '磁': 'magnet',
        '记ᴳ': 'graf',
        '借': 'prunt',
        '信受': 'kredit',
        '三叶ᴸ虫': 'trilobit',
        '微信受': 'mikrokredit',
        '散信受': 'diskredit',
        '声ᶠᴼ': 'fon',
        '响ᶠ': 'fon',
        '底ᶠᴼ': 'fon',
        '贷': 'kredit',
        '三叶ᴸ受': 'trilobit',
    }
    expected['三叶ᴸ虫'] = 'trilobit' if edition == CURRENT else 'trilobinsekt'
    expected['声ᶠᴼo记ᴳ'] = 'fonograf'
    expected['磁o声ᶠᴼ'] = 'magnetofon'
    expected['微声ᶠᴼ'] = 'mikrofon'
    expected['图ᴳᴹo声ᶠᴼ'] = 'gramofon'
    for root, earlier, current, legacy in AUDIO_CASES:
        expected[earlier] = root
        expected[current] = root if edition == CURRENT else legacy
    for index in indexes:
        for spelling, reading in expected.items():
            for ending in ENDINGS:
                assert app.convert_kanji_esperanto_to_alphabet(spelling + ending, index) == reviewed(edition, spelling, reading) + ending


@pytest.mark.parametrize('root,earlier,current,legacy', AUDIO_CASES)
def test_old_aliases_are_scoped_to_the_current_root(root, earlier, current, legacy):
    def build(*pairs):
        return rows_from_all_json({'items': [{'sourceRoot': r, 'body': body} for r, body in pairs]})
    assert {row['kanji'] for row in build((root, current))} == {earlier, current}
    assert [row['kanji'] for row in build((root, 'custom'))] == ['custom']
    with pytest.raises(ValueError, match='conflicts'):
        build((root, current), ('another', earlier))
