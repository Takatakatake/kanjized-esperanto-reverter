"""Check the four approved assignments and complete learner spellings."""
import io

import pytest

import esperanto_converter as app
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json, to_unicode_esperanto_root


CURRENT = 'pejvo-piv-20260620'
LEGACY = 'pre-las-20261017'
# Source root, earlier spelling, approved spelling, fixed-edition reading of the new spelling.
CASES = (
    ('biont', '生ᴮᴵ将', '生ᴮᴵ在ᴼ', 'biont'),
    ('verbezen', '草ⱽᶻ', '菊ⱽᶻ', '菊ⱽᶻ'),
    ('kokcinel', '虫ᴷᶜ', '甲ᴷᴷ', '甲ᴷᴷ'),
    ('izopropil', '等丙', '异丙', 'fremdpropil'),
)
ENDINGS = (
    '', 'o', 'on', 'oj', 'ojn', 'a', 'an', 'aj', 'ajn', 'e', 'i', 'as',
    'is', 'os', 'u', 'us', 'anta', 'ita', 'ulo', 'igi', 'aro', 'inta', 'ilo', 'ado',
)
CONTROL_READINGS = {
    "锅ᴿo": "retorto",
    "异o": "fremdo",
    "丙o": "propilo",
    "在ᴼo": "onto",
    "将o": "onto",
    "等ᴵo": "izoo",
    "基o": "bazo",
}

@pytest.mark.parametrize('edition', [CURRENT, LEGACY])
def test_biont_four_readings_and_downloads(edition):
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
        for form, reading, legacy in (
            ('异ᴵ丙基', 'izopropil', '异ᴵpropilbaz'),
            ('等ᴵ丙基', 'izopropil', 'izopropilbaz'),
            ('异丙基', 'fremdpropil', 'fremdpropilbaz'),
        ):
            for ending in (*ENDINGS, 'benzeno', '群o'):
                expected[form + ending] = (reading if edition == CURRENT else legacy) + ending.replace('群', 'ar')
        expected.update({
            '异 丙o': 'fremd propilo', '异o丙o': 'fremdopropilo', '等ᴵ丙o': 'izopropilo',
            '生ᴮᴵ 在ᴼo': 'bi onto', '等ᴵ压ᴮo': 'izobaro', '等ᴵ热ᵀo': 'izotermo',
            '锅ᴿ群o': 'retortaro',
            '等丙祝禅o': 'izopropilbenzeno', '等丙benzeno': 'izopropilbenzeno',
            '异丙祝禅o': 'izopropilbenzeno' if edition == CURRENT else 'fremdpropilbenzeno',
            '异丙benzeno': 'izopropilbenzeno' if edition == CURRENT else 'fremdpropilbenzeno',
            '做将o': 'faronto', '菊o': 'krizantemo',
            '生ᴮᴵ在ᴼ学ᴸᴳo': 'biontologio' if edition == CURRENT else 'biontlogio',
            '甲ᴷᴹo': 'kalosomo' if edition == CURRENT else '甲ᴷᴹo',
        })
        for root, earlier, current, legacy_reading in CASES:
            earlier_reading = to_unicode_esperanto_root(root)
            current_reading = to_unicode_esperanto_root(root) if edition == CURRENT else legacy_reading
            for ending in ENDINGS:
                expected[earlier + ending] = earlier_reading + ending
                expected[current + ending] = current_reading + ending
        for body, result in expected.items():
            assert app.convert_kanji_esperanto_to_alphabet(body, index) == result, (edition, name, body)


@pytest.mark.parametrize('root,earlier,current,legacy_reading', CASES)
def test_old_reverse_spelling_only_for_corresponding_dictionary(root, earlier, current, legacy_reading):
    def build(items):
        return rows_from_all_json({'items': [{'sourceRoot': r, 'body': body} for r, body in items]})

    assert {row['kanji'] for row in build([(root, current)])} == {current, earlier}
    assert [row['kanji'] for row in build([(root, 'custom')])] == ['custom']
    with pytest.raises(ValueError, match='conflicts'):
        build([(root, current), ('another', earlier)])


def without_learner_rows(rows, *, before_anti_series=False):
    entries = [r for r in rows if r['source_line'] == 'learner-form:20261206']
    assert len(entries) == 4
    assert {(r['kanji'], r['esperanto']) for r in entries} == {
        ('异ᴵ丙基', 'izopropil'), ('等ᴵ丙基', 'izopropil'), ('异丙基', 'fremdpropil'), ('等丙基', 'egalpropil'),
    }
    anti = [r for r in rows if r['source_line'] == 'learner-form:20261212']
    assert len(anti) == 3
    assert {(r['kanji'], r['esperanto']) for r in anti} == {
        ('反ᴬ中ᴺᴱ子ᴼ', 'antineŭtron'), ('反ᴬ中子ᴺ', 'antineŭtron'), ('反ᴬ质ᴹ', 'antimateri'),
    }
    unified = [r for r in rows if r['source_line'] == 'learner-form:20261219']
    if before_anti_series:
        # The snapshot reconstruction has already checked and removed the four reviewed learner forms.
        assert not unified
    else:
        assert len(unified) == 4
        assert {(r['kanji'], r['esperanto']) for r in unified} == {
            ('反ᴬᴺ中ᴺᴱ子ᴼ', 'antineŭtron'), ('反ᴬᴺ质ᴹ', 'antimateri'),
            ('无ᴬn气o生ᴮᴵ', 'anaerobi'), ('压ᴹᴺo计ᴹ', 'manometr'),
        }
    latest = [(r['kanji'], r['esperanto']) for r in rows if r['source_line'] == 'learner-form:20261220']
    assert sorted(latest) == ([] if before_anti_series else [('a气候化', 'aklimatiz'), ('鼻ᴿo角', 'rinocer')])
    owls = [(r['kanji'], r['esperanto']) for r in rows if r['source_line'] == 'learner-form:20261221']
    assert owls == ([] if before_anti_series else [('耳猫头鹰', 'orelstrig')])
    formi = {r['kanji']: r['esperanto'] for r in rows if r['source_line'] == 'learner-form:20261221-formi'}
    assert formi == ({} if before_anti_series else {"蚁i盐ᴬ": "formiat", "蚁i基ᴵ": "formiil", "形i盐ᴬ": "formiat"})
    return [r for r in rows if r['source_line'] not in ('learner-form:20261221-formi', 'learner-form:20261221', 'learner-form:20261220', 'learner-form:20261206', 'learner-form:20261212', 'learner-form:20261219')]
