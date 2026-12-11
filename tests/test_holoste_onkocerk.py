"""Check both spellings, fixed readings, and dictionaries downloaded by readers."""
import io

import pytest

import esperanto_converter as app
from test_biont_four import CURRENT, LEGACY, ENDINGS
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json


HOLOSTE_ONKOCERK_CASES = [
    ('holoste', '硬骨', '全ᴴ骨', 'holoost'),
    ('onkocerk', '盘尾', '丝虫ᴼ', 'silkojstr'),
]


@pytest.mark.parametrize('edition', [CURRENT, LEGACY])
def test_current_and_archived_spellings_in_every_download(edition):
    source = app.load_dictionary_source(edition)
    indexes = [app.build_mapping_index_cached(app.effective_mapping_records(edition, source))]
    effective = app.current_effective_download_data if edition == CURRENT else app.legacy_effective_download_data
    for raw in (*app.edition_download_data(edition), effective(edition)):
        indexes.append(app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))))
    expected = {
        '碎ᶠᴳ': 'fragment',
        '盲蛛': 'opilion',
        '蛛ᶠ': 'falangi',
        '顶ᵀ': 'tegment',
        '丝虫': 'filari',
        '全ᴴ': 'holo',
        '骨': 'ost',
        '草ᴴˢ': 'holost',
    }
    expected['丝虫ⱽ'] = 'vukeri' if edition == CURRENT else 'silkverm'
    expected['盘尾症ᴼ'] = 'onkocerkoz'
    expected['丝虫ᴼ症ᴼ'] = 'onkocerkoz' if edition == CURRENT else 'silkojstroz'
    for root, earlier, current, legacy in HOLOSTE_ONKOCERK_CASES:
        expected[earlier] = root
        expected[current] = root if edition == CURRENT else legacy
    for index in indexes:
        for spelling, reading in expected.items():
            for ending in ENDINGS:
                assert app.convert_kanji_esperanto_to_alphabet(spelling + ending, index) == reading + ending


@pytest.mark.parametrize('root,earlier,current,legacy', HOLOSTE_ONKOCERK_CASES)
def test_old_aliases_are_scoped_to_the_current_root(root, earlier, current, legacy):
    def build(*pairs):
        return rows_from_all_json({'items': [{'sourceRoot': r, 'body': body} for r, body in pairs]})
    assert {row['kanji'] for row in build((root, current))} == {earlier, current}
    assert [row['kanji'] for row in build((root, 'custom'))] == ['custom']
    with pytest.raises(ValueError, match='conflicts'):
        build((root, current), ('another', earlier))
