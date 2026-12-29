"""Check the eleven approved roots, historical readings, and longer identifiers."""
import io

import pytest

from test_free114 import reviewed
import esperanto_converter as app
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json, to_unicode_esperanto_root


CURRENT = 'pejvo-piv-20260620'
LEGACY = 'pre-las-20261017'
# Source root, earlier spelling, approved spelling, fixed-edition reading of the new spelling.
CASES = (
    ('instinkt', '本', '本能', 'instinktpov'),
    ('piĵam', '睡ᴾ', '睡衣', 'dormvest'),
    ('molekul', '分ᴹᴸ', '分子', 'onid'),
    ('martagon', '草ᴹᴳ', '百合ᴹ', 'cent合ᴹ'),
    ('tine', '虫ᵀ', '蛾ᵀ', '蛾ᵀ'),
    ('hospital', '医ᴴ', '医院', 'kurackort'),
    ('dioskore', '草ᴰᴿ', '薯ᴰ', '薯ᴰ'),
    ('sfing', '天蛾', '蛾ˢ', '蛾ˢ'),
    ('akeronti', '虫ᴬᴵ', '蛾ᴬ', '蛾ᴬ'),
    ('ah^eronti', '虫ᴬᴴ̂', '蛾ᴬᴴ̂', '蛾ᴬᴴ̂'),
    ('atropos', '虫ᴬᴾ', '蛾ᴬᵀ', '蛾ᴬᵀ'),
)
ENDINGS = (
    '', 'o', 'on', 'oj', 'ojn', 'a', 'an', 'aj', 'ajn', 'e', 'i', 'as',
    'is', 'os', 'u', 'us', 'anta', 'ita', 'ulo', 'igi', 'aro', 'inta', 'ilo', 'ado',
)
CONTROL_READINGS = {
    '蛾o': 'moteo',
    '蛾ᴴo': 'herminio',
    '蛾ᴮo': 'bombikso',
    '百合o': 'lilio',
    '薯o': 'manioko',
    '薯ᴵo': 'ignamo',
    '蛾ˢ科ᴱoj': 'sfingedoj',
    '天蛾科ᴱoj': 'sfingedoj',
    '天蛾脂ᴸᴾo': 'sfinglipido',
    '蛾ˢ脂ᴸᴾo': 'sfinglipido',
    '蛾ˢo脂ᴸᴾo': 'sfingolipido',
    '天蛾o脂ᴸᴾo': 'sfingolipido',
    '副本o': 'duplikato',
    '睡i': 'dormi',
    '衣o': 'vesto',
    '门': 'pord',
    '使ᴬᴾo': 'apostolo',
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
        if edition == LEGACY:
            expected['蛾ˢ科ᴱoj'] = '蛾ˢedoj'
            expected['蛾ˢ脂ᴸᴾo'] = '蛾ˢlipido'
            expected['蛾ˢo脂ᴸᴾo'] = '蛾ˢolipido'
        for root, earlier, current, legacy_reading in CASES:
            earlier_reading = to_unicode_esperanto_root(root)
            current_reading = to_unicode_esperanto_root(root) if edition == CURRENT else legacy_reading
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
