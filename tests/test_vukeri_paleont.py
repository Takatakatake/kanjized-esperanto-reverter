"""Check both spellings, fixed readings, and dictionaries downloaded by readers."""
import io

import pytest

import esperanto_converter as app
from test_biont_four import CURRENT, LEGACY, ENDINGS
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json


ARCHIVED_PALEONT_FORMS = {'古学ᴾ': 'paleontologi', '古学家ᴾ': 'paleontolog'}

FILARIAL_FOSSIL_CASES = [
    ('vukeri', '虫ⱽᴷ', '丝虫ⱽ', 'silkverm'),
    ('paleont', '古ᴾᴺ', '古ᴾ在ᴼ', 'paleoont'),
    ('paleontolog', '古ᴾᴺ学家', '古ᴾ在ᴼ学家', 'paleoontlog'),
    ('paleontologi', '古ᴾᴺ学ᴸᴳ', '古ᴾ在ᴼ学ᴸᴳ', 'paleoontlogi'),
]


@pytest.mark.parametrize('edition', [CURRENT, LEGACY])
def test_current_and_archived_spellings_in_every_download(edition):
    source = app.load_dictionary_source(edition)
    indexes = [app.build_mapping_index_cached(app.effective_mapping_records(edition, source))]
    effective = app.current_effective_download_data if edition == CURRENT else app.legacy_effective_download_data
    for raw in (*app.edition_download_data(edition), effective(edition)):
        indexes.append(app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))))
    expected = {
        '丝虫': 'filari', '虫ⱽ': 'verm', '标ᴱ': 'etiked', '宣ᴿ': 'reklam',
        '标签': 'cellot', '广告': 'vastinform', '古ᴾ': 'paleo', '内壳ont': 'paleont',
        '古学ᴾ': 'paleontologi', '古学家ᴾ': 'paleontolog',
        '古ᴾᴺo学ᴸᴳ': 'paleontologi', '古ᴾᴺo学家': 'paleontolog',
        '古ᴾ在ᴼo学ᴸᴳ': 'paleontologi' if edition == CURRENT else 'paleoontologi',
        '古ᴾ在ᴼo学家': 'paleontolog' if edition == CURRENT else 'paleoontolog',
        '微古ᴾ在ᴼo学ᴸᴳ': 'mikropaleontologi' if edition == CURRENT else 'mikropaleoontologi',
    }
    # Older unsegmented data omitted the linking vowel after the first root.
    fixed_old = {'paleontolog': 'paleontlog', 'paleontologi': 'paleontlogi'}
    for root, earlier, current, legacy in FILARIAL_FOSSIL_CASES:
        expected[earlier] = root if edition == CURRENT else fixed_old.get(root, root)
        expected[current] = root if edition == CURRENT else legacy
    for index in indexes:
        for spelling, reading in expected.items():
            for ending in ENDINGS:
                assert app.convert_kanji_esperanto_to_alphabet(spelling + ending, index) == reading + ending


@pytest.mark.parametrize('root,earlier,current,legacy', FILARIAL_FOSSIL_CASES)
def test_old_aliases_are_scoped_to_the_current_root(root, earlier, current, legacy):
    def build(*pairs):
        return rows_from_all_json({'items': [{'sourceRoot': r, 'body': body} for r, body in pairs]})
    historical = {key for key, owner in ARCHIVED_PALEONT_FORMS.items() if owner == root}
    assert {row['kanji'] for row in build((root, current))} == {earlier, current} | historical
    assert [row['kanji'] for row in build((root, 'custom'))] == ['custom']
    with pytest.raises(ValueError, match='conflicts'):
        build((root, current), ('another', earlier))
