"""Check both spellings, fixed readings, and dictionaries downloaded by readers."""
import io

import pytest

import esperanto_converter as app
from test_biont_four import CURRENT, LEGACY, ENDINGS
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json


MUSSEL_CASES = [('muskarden', '鼠ᴹᴿ', '睡鼠ᴹ', 'dorm鼠ᴹ'), ('anodont', '贝ᴬ', '蚌ᴬ', '蚌ᴬ')]


@pytest.mark.parametrize('edition', [CURRENT, LEGACY])
def test_current_and_archived_spellings_in_every_download(edition):
    source = app.load_dictionary_source(edition)
    indexes = [app.build_mapping_index_cached(app.effective_mapping_records(edition, source))]
    effective = app.current_effective_download_data if edition == CURRENT else app.legacy_effective_download_data
    for raw in (*app.edition_download_data(edition), effective(edition)):
        indexes.append(app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))))
    expected = {'睡鼠': 'glir', '蚌': 'ostr', '蚌ᴹ': 'mitul', '蚌ᴸ': 'lima', '洗': 'lav', '洗ᴮ': 'bapt', '学': 'lern', '学ˢ': 'student', '胶': 'glu', '胶ᴷᴸ': 'koloid'}
    for root, earlier, current, legacy in MUSSEL_CASES:
        expected[earlier] = root
        expected[current] = root if edition == CURRENT else legacy
    for index in indexes:
        for spelling, reading in expected.items():
            for ending in ENDINGS:
                assert app.convert_kanji_esperanto_to_alphabet(spelling + ending, index) == reading + ending


@pytest.mark.parametrize('root,earlier,current,legacy', MUSSEL_CASES)
def test_old_aliases_are_scoped_to_the_current_root(root, earlier, current, legacy):
    def build(*pairs):
        return rows_from_all_json({'items': [{'sourceRoot': r, 'body': body} for r, body in pairs]})
    assert {row['kanji'] for row in build((root, current))} == {earlier, current}
    assert [row['kanji'] for row in build((root, 'custom'))] == ['custom']
    with pytest.raises(ValueError, match='conflicts'):
        build((root, current), ('another', earlier))
