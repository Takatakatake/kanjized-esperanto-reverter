"""Check the nine approved assignments and their earlier readings."""
import io

import pytest

from test_free114 import reviewed
import esperanto_converter as app
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json, to_unicode_esperanto_root


CURRENT = 'pejvo-piv-20260620'
LEGACY = 'pre-las-20261017'
# Source root, earlier spelling, approved spelling, fixed-edition reading of the new spelling.
CASES = (
    ('krizomel', '虫ᴷᴿ', '叶甲', 'folikiras'),
    ('orangutan', '猴ᴼ', '猩ᴼ', '猩ᴼ'),
    ('orangutang', '猴ᴼᴳ', '猩ᴼᴳ', '猩ᴼᴳ'),
    ('cetoni', '虫ᶜᵀ', '甲ᶜ', '甲ᶜ'),
    ('ditisk', '虫ᴰ', '甲ᴰ', '甲ᴰ'),
    ('dermest', '虫ᴰᴿ', '甲ᴰᴿ', '甲ᴰᴿ'),
    ('buprest', '虫ᴮᵀ', '甲ᴮᴿ', '甲ᴮᴿ'),
    ('blapt', '虫ᴮᴾ', '甲ᴮᴾ', '甲ᴮᴾ'),
    ('temperament', '禀', '气质', 'aeresenc'),
)
ENDINGS = (
    '', 'o', 'on', 'oj', 'ojn', 'a', 'an', 'aj', 'ajn', 'e', 'i', 'as',
    'is', 'os', 'u', 'us', 'anta', 'ita', 'ulo', 'igi', 'aro', 'inta', 'ilo', 'ado',
)
CONTROL_READINGS = {'猩o': 'gorilo', '猩ᶜ̂o': 'ĉimpanzo', '甲o': 'kiraso', '甲ᴮo': 'blendo', '称ˢo': 'simetrio', '对称o': 'kontraŭpretendo', '温o': 'temperaturo'}

@pytest.mark.parametrize('edition', [CURRENT, LEGACY])
def test_beetles_orangutans_temperament_readings_and_downloads(edition):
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
