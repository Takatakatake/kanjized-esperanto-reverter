"""Check the four approved roots, historical readings, and longer identifiers."""
import io

import pytest

from test_free114 import reviewed
import esperanto_converter as app
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json


CURRENT = 'pejvo-piv-20260620'
LEGACY = 'pre-las-20261017'
# Source root, earlier spelling, approved spelling, fixed-edition reading of the new spelling.
CASES = (
    ('karcin', '虾ᴷᶜ', '蟹ᴷᶜ', '蟹ᴷᶜ'),
    ('ekv', '兽ᴱ', '马ᴱ', '马ᴱ'),
    ('pecaj', '草ᴾᶜ', '白菜', 'blanklegom'),
    ('elektrod', '极ᴱᴸ', '电极', 'elektrekstrem'),
)
ENDINGS = (
    '', 'o', 'on', 'oj', 'ojn', 'a', 'an', 'aj', 'ajn', 'e', 'i', 'as',
    'is', 'os', 'u', 'us', 'anta', 'ita', 'ulo', 'igi', 'aro', 'inta', 'ilo', 'ado',
)
CONTROL_READINGS = {
    '马o': 'ĉevalo',
    '蟹o': 'krabo',
    '虾o': 'kankro',
    '片o': 'peco',
    '欲ᴬo': 'apetito',
    '癌ᴷᴿo': 'karcinomo',
    '草o': 'herbo',
    '电o': 'elektro',
    '白o': 'blanko',
    '菜o': 'legomo',
    '片aj': 'pecaj',
    '片ajn': 'pecajn',
    '片a': 'peca',
    '欲ᴬon': 'apetiton',
    '白菜ᴷo': 'blankkrambo',
    '蟹ᴷᶜᴬo': '蟹ᴷᶜᴬo',
    '马ᴱᴬo': '马ᴱᴬo',
}

@pytest.mark.parametrize('edition', [CURRENT, LEGACY])
def test_four_root_readings_and_downloads(edition):
    source = app.load_dictionary_source(edition)
    indexes = [app.build_mapping_index_cached(app.effective_mapping_records(edition, source))]
    dictionaries = list(app.edition_download_data(edition))
    effective = app.current_effective_download_data if edition == CURRENT else app.legacy_effective_download_data
    dictionaries.append(effective(edition))
    for payload in dictionaries:
        records = app.read_assignment_csv(io.BytesIO(payload))
        indexes.append(app.build_mapping_index(records))

    for name, index in zip(('app', 'full', 'two-column', 'effective'), indexes, strict=True):
        expected = dict(CONTROL_READINGS)
        for root, earlier, current, legacy_reading in CASES:
            earlier_reading = root
            current_reading = root if edition == CURRENT else legacy_reading
            for ending in ENDINGS:
                expected[earlier + ending] = earlier_reading + ending
                expected[current + ending] = current_reading + ending
        for body, result in expected.items():
            assert app.convert_kanji_esperanto_to_alphabet(body, index) == reviewed(edition, body, result), (edition, name, body)


@pytest.mark.parametrize('root,earlier,current,legacy_reading', CASES)
def test_old_reverse_spelling_only_for_corresponding_dictionary(root, earlier, current, legacy_reading):
    def build(items):
        return rows_from_all_json({'items': [{'sourceRoot': r, 'body': body} for r, body in items]})

    assert {row['kanji'] for row in build([(root, current)])} == {current, earlier}
    assert [row['kanji'] for row in build([(root, 'custom')])] == ['custom']
    with pytest.raises(ValueError, match='conflicts'):
        build([(root, current), ('another', earlier)])
