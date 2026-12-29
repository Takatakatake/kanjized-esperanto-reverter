"""Check the eight approved roots, historical readings, and longer identifiers."""
import io

import pytest

from test_free114 import reviewed
import esperanto_converter as app
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json


CURRENT = 'pejvo-piv-20260620'
LEGACY = 'pre-las-20261017'
# Source root, earlier spelling, approved spelling, fixed-edition reading of the new spelling.
CASES = (
    ('eglanteri', '草ᴱᴬ', '玫ᴱ', '玫ᴱ'),
    ('ocelot', '兽ᴼᶜ', '猫ᴼ', '猫ᴼ'),
    ('skvaten', '鱼ˢⱽ', '鲨ˢᵀ', '鲨ˢᵀ'),
    ('larici', '木ᴸᴿ', '松ᴸ', '松ᴸ'),
    ('pterop', '兽ᴾᵀ', '蝠ᴾᵀ', '蝠ᴾᵀ'),
    ('valabi', '兽ⱽᴸ', '袋鼠ⱽ', 'sakvizon'),
    ('filatel', '邮ᶠ', '集邮', 'kolektpoŝt'),
    ('filateli', '邮ᶠᴵ', '集邮ᶠᴵ', 'kolektfilateli'),
)
ENDINGS = (
    '', 'o', 'on', 'oj', 'ojn', 'a', 'an', 'aj', 'ajn', 'e', 'i', 'as',
    'is', 'os', 'u', 'us', 'anta', 'ita', 'ulo', 'igi', 'aro', 'inta', 'ilo', 'ado',
)
CONTROL_READINGS = {
    '玫o': 'rozo',
    '猫o': 'kato',
    '鲨o': 'ŝarko',
    '鲨ˢo': 'skvalo',
    '松o': 'pino',
    '蝠o': 'vesperto',
    '蝠ᴾo': 'pipistrelo',
    '袋鼠o': 'makropo',
    '袋鼠ᴷo': 'kanguruo',
    '邮o': 'poŝto',
    '翅o足ᴾᴼo': 'pteropodo',
    '集邮家o': 'filatelisto',
    '邮ᶠ家o': 'filatelisto',
    '千ᴷᴵ米o': 'kilometro',
    '唯e': 'sole',
}

@pytest.mark.parametrize('edition', [CURRENT, LEGACY])
def test_eight_root_readings_and_downloads(edition):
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
        if edition == LEGACY:
            expected['蝠ᴾo'] = '蝠ᴾo'
            expected['集邮家o'] = 'kolektpoŝtisto'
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
