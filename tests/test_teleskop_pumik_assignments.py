"""Check the eleven approved roots, historical readings, and longer identifiers."""
import io

import pytest

from test_free114 import reviewed
import esperanto_converter as app
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json


CURRENT = 'pejvo-piv-20260620'
LEGACY = 'pre-las-20261017'
# Source root, earlier spelling, approved spelling, fixed-edition reading of the new spelling.
CASES = (
    ('teleskop', '镜ᵀ', '远镜ˢᴷ', 'teleskop'),
    ('kiang', '兽ᴷ', '驴ᴷ', '驴ᴷ'),
    ('stratus', '层ˢ', '层云', 'etaĝnub'),
    ('balot', '票ᴮᴬ', '投票', 'ĵetbilet'),
    ('bantam', '鸟ᴮᴺ', '鸡ᴮ', '鸡ᴮ'),
    ('vanes', '虫ⱽᴺ', '蝶ⱽ', '蝶ⱽ'),
    ('pumik', '磨ᴾᴹ', '浮石', 'buŝton'),
    ('kilometr', '千ᴷ', '千ᴷᴵ米', 'kilometr'),
    ('milimetr', '毫ᴹᴹ', '毫米', 'milimetr'),
    ('pinastr', '木ᴾᴿ', '松ᴾˢ', '松ᴾˢ'),
    ('pipistrel', '兽ᴾᴾ', '蝠ᴾ', '蝠ᴾ'),
)
ENDINGS = (
    '', 'o', 'on', 'oj', 'ojn', 'a', 'an', 'aj', 'ajn', 'e', 'i', 'as',
    'is', 'os', 'u', 'us', 'anta', 'ita', 'ulo', 'igi', 'aro', 'inta', 'ilo', 'ado',
)
CONTROL_READINGS = {
    '寓ᶠo': 'fablo',
    '寓o': 'apartamento',
    '松o': 'pino',
    '蝠o': 'vesperto',
    '驴o': 'azeno',
    '鸡o': 'koko',
    '蝶o': 'papilio',
    '米o': 'metro',
    '毫o': 'milio',
    '镜ˢᴷo': 'skopo',
    '浮石ᴬo': 'buagrostemo',
    '蝠ᴾᴬo': '蝠ᴾᴬo',
    '松ᴾˢᴬo': '松ᴾˢᴬo',
    '片aj': 'pecaj',
    '立葵o': 'alteo',
    '高e': 'alte',
}

@pytest.mark.parametrize('edition', [CURRENT, LEGACY])
def test_eleven_root_readings_and_downloads(edition):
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
