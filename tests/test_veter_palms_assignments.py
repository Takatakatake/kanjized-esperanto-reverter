"""Check the five approved assignments, their identifiers and historical readings."""
import io

import pytest

import esperanto_converter as app
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json, to_unicode_esperanto_root


CURRENT = 'pejvo-piv-20260620'
LEGACY = 'pre-las-20261017'
# Source root, earlier spelling, approved spelling, fixed-edition reading of the new spelling.
CASES = (
    ('katokal', '虫ᴷᵀ', '蛾ᴷ', '蛾ᴷ'),
    ('kamerops', '木ᴷᴬᴹ', '棕ᴷ', '棕ᴷ'),
    ('ele', '木ᴱᴸ', '油棕', 'olepalm'),
    ('veter', '气ⱽ', '天气', 'paradizaer'),
    ('stratus', '层云', '层ˢ', 'stratus'),
)
ENDINGS = (
    '', 'o', 'on', 'oj', 'ojn', 'a', 'an', 'aj', 'ajn', 'e', 'i', 'as',
    'is', 'os', 'u', 'us', 'anta', 'ita', 'ulo', 'igi', 'aro', 'inta', 'ilo', 'ado',
)
CONTROL_READINGS = {'层o': 'etaĝo', '层ˢᴹo': 'stratumo', '积ᴷo': 'kumuluso', '卷ᶜo': 'ciruso', '棕o': 'palmo', '蛾o': 'moteo', '草ᴬᴸᴼo': 'alokazio', '出e': 'ele', '油o棕o': 'oleopalmo', '气o': 'aero', '天ᶜ̂o': 'ĉielo', '卷ᶜ积ᴷo': 'ciruskumuluso', '层ˢ积ᴷo': 'stratuskumuluso'}

@pytest.mark.parametrize('edition', [CURRENT, LEGACY])
def test_veter_palms_readings_and_downloads(edition):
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
            earlier_reading = "etaĝnub" if edition == LEGACY and root == "stratus" else to_unicode_esperanto_root(root)
            current_reading = to_unicode_esperanto_root(root) if edition == CURRENT else legacy_reading
            for ending in ENDINGS:
                expected[earlier + ending] = ("eleagn" if earlier == "木ᴱᴸ" and edition == CURRENT else earlier_reading) + ending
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
