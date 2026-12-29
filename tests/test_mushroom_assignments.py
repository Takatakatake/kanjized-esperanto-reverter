"""Check the 49 mushroom roots, historical readings, and longer identifiers."""
import io

import pytest

from test_free114 import reviewed
import esperanto_converter as app
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json, to_unicode_esperanto_root


CURRENT = 'pejvo-piv-20260620'
LEGACY = 'pre-las-20261017'
# Source root, earlier spelling, approved spelling, fixed-edition reading of the new spelling.
CASES = (
    ('agarik', '菌ᴬᴳ', '茸', '茸'),
    ('macutak', '菌ᴹᵀ', '松茸', 'pin茸'),
    ('amanit', '鹅膏', '茸ᴬᴹ', '茸ᴬᴹ'),
    ('bolet', '菇', '茸ᴮ', '茸ᴮ'),
    ('kantarel', '鸡油菌', '茸ᴷᴺ', '茸ᴷᴺ'),
    ('ŝitak', '菌ˢ̂', '茸ˢ̂', '茸ˢ̂'),
    ('tremel', '菌ᵀᴹ', '茸ᵀᴹ', '茸ᵀᴹ'),
    ('meruli', '菌ᴹᴸ', '茸ᴹᴸ', '茸ᴹᴸ'),
    ('kortici', '菌ᴷᴿ', '茸ᴷᴿ', '茸ᴷᴿ'),
    ('armilari', '菌ᴬᴿ', '茸ᴬᴿ', '茸ᴬᴿ'),
    ('astre', '菌ᴬ', '茸ᴬ', '茸ᴬ'),
    ('boviste', '菌ᴮⱽ', '茸ᴮⱽ', '茸ᴮⱽ'),
    ('entolom', '菌ᴱᴺ', '茸ᴱᴺ', '茸ᴱᴺ'),
    ('fistulin', '菌ᶠᵀ', '茸ᶠᵀ', '茸ᶠᵀ'),
    ('foliot', '菌ᶠᴸ', '茸ᶠᴸ', '茸ᶠᴸ'),
    ('geastr', '菌ᴳ', '茸ᴳ', '茸ᴳ'),
    ('giromitr', '菌ᴳᴿ', '茸ᴳᴿ', '茸ᴳᴿ'),
    ('helvel', '菌ᴴᴸ', '茸ᴴᴸ', '茸ᴴᴸ'),
    ('hidn', '菌ᴴ', '茸ᴴ', '茸ᴴ'),
    ('hifolom', '菌ᴴᶠ', '茸ᴴᶠ', '茸ᴴᶠ'),
    ('higrocib', '菌ᴴᴳ', '茸ᴴᴳ', '茸ᴴᴳ'),
    ('higrofor', '菌ᴴᴿ', '茸ᴴᴿ', '茸ᴴᴿ'),
    ('inocib', '菌ᴵ', '茸ᴵ', '茸ᴵ'),
    ('klatr', '菌ᴷ', '茸ᴷ', '茸ᴷ'),
    ('klavari', '菌ᴷⱽ', '茸ᴷⱽ', '茸ᴷⱽ'),
    ('klitocib', '菌ᴷᴸ', '茸ᴷᴸ', '茸ᴷᴸ'),
    ('kolibi', '菌ᴷᴮ', '茸ᴷᴮ', '茸ᴷᴮ'),
    ('kopren', '菌ᴷᴾ', '茸ᴷᴾ', '茸ᴷᴾ'),
    ('kortinari', '菌ᴷᴼ', '茸ᴷᴼ', '茸ᴷᴼ'),
    ('kraterel', '菌ᴷᵀ', '茸ᴷᵀ', '茸ᴷᵀ'),
    ('lakari', '菌ᴸ', '茸ᴸ', '茸ᴸ'),
    ('laktari', '菌ᴸᴿ', '茸ᴸᴿ', '茸ᴸᴿ'),
    ('lepiot', '菌ᴸᴾ', '茸ᴸᴾ', '茸ᴸᴾ'),
    ('lepist', '菌ᴸˢ', '茸ᴸˢ', '茸ᴸˢ'),
    ('likoperd', '菌ᴸᴷ', '茸ᴸᴷ', '茸ᴸᴷ'),
    ('marasmi', '菌ᴹˢ', '茸ᴹˢ', '茸ᴹˢ'),
    ('morkel', '菌ᴹᴷ', '茸ᴹᴷ', '茸ᴹᴷ'),
    ('paksil', '菌ᴾᴷ', '茸ᴾᴷ', '茸ᴾᴷ'),
    ('peziz', '菌ᴾ', '茸ᴾ', '茸ᴾ'),
    ('pleu^rot', '菌ᴾᵁ̆', '茸ᴾᵁ̆', '茸ᴾᵁ̆'),
    ('plute', '菌ᴾᴸ', '茸ᴾᴸ', '茸ᴾᴸ'),
    ('polipor', '菌ᴾᴾ', '茸ᴾᴾ', '茸ᴾᴾ'),
    ('rusul', '菌ᴿ', '茸ᴿ', '茸ᴿ'),
    ('strofari', '菌ˢᵀ', '茸ˢᵀ', '茸ˢᵀ'),
    ('trikolom', '菌ᵀᴷ', '茸ᵀᴷ', '茸ᵀᴷ'),
    ('truf', '菌ᵀ', '茸ᵀ', '茸ᵀ'),
    ('volvariel', '菌ⱽᴸ', '茸ⱽᴸ', '茸ⱽᴸ'),
    ('c^ampinjon', '菌ᶜ̂', '茸ᶜ̂', '茸ᶜ̂'),
    ('micen', '菌ᴹᴺ', '茸ᴹᴺ', '茸ᴹᴺ'),
)
ENDINGS = (
    '', 'o', 'on', 'oj', 'ojn', 'a', 'an', 'aj', 'ajn', 'e', 'i', 'as',
    'is', 'os', 'u', 'us', 'anta', 'ita', 'ulo', 'igi', 'aro', 'inta', 'ilo', 'ado',
)
CONTROL_READINGS = {
    '菌o': 'fungo',
    '菌ˢo': 'serpulo',
    '木耳o': 'aŭrikulario',
    '耳菌o': 'orelfungo',
    '松菌o': 'pinfungo',
    '菌丝o': 'hifo',
    '菌丝体o': 'micelio',
}

@pytest.mark.parametrize('edition', [CURRENT, LEGACY])
def test_mushroom_readings_and_downloads(edition):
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
            expected['木耳o'] = 'lignorelo'
            expected['菌丝体o'] = 'hifkorpo'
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
