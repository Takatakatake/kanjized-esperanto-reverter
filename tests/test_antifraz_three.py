"""Check antiphrasis and the two wild ass assignments."""
import io

import pytest

import esperanto_converter as app
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json, to_unicode_esperanto_root


CURRENT = 'pejvo-piv-20260620'
LEGACY = 'pre-las-20261017'
# Source root, earlier spelling, approved spelling, fixed-edition reading of the new spelling.
CASES = (
    ('antifraz', '抗ᴬ句', '反ᴬ句', 'antfraz'),
    ('hemion', '马ᴴ', '驴ᴴ', '驴ᴴ'),
    ('kulan', '马ᴷ', '驴ᴷᴸ', '驴ᴷᴸ'),
)
ENDINGS = (
    '', 'o', 'on', 'oj', 'ojn', 'a', 'an', 'aj', 'ajn', 'e', 'i', 'as',
    'is', 'os', 'u', 'us', 'anta', 'ita', 'ulo', 'igi', 'aro', 'inta', 'ilo', 'ado',
)
CONTROL_READINGS = {
    "句o": "frazo",
    "反ᴬ名ᴼo": "antonimo",
    "反ᴬ名o": "antnomo",
    "反ᴬo": "anto",
    "抗ᴬo": "antio",
    "驴o": "azeno",
    "马ᴼo": "onagro",
    "马ᴹo": "mulo",
    "马o": "ĉevalo",
    "慢o": "kroniko",
    "慢a": "kronika",
    "统o": "tradicio",
    "舰o": "floto",
    "反": "mal",
}

@pytest.mark.parametrize('edition', [CURRENT, LEGACY])
def test_antifraz_three_readings_and_downloads(edition):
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
        expected.update({
            '驴ᴷo': 'kiango' if edition == CURRENT else '驴ᴷo',
            '反ᴬ 句o': 'ant frazo', '反ᴬo句o': 'antofrazo', '反ᴬi句o': 'antifrazo',
            '马ᴴ群o': 'hemionaro', '马ᴷ群o': 'kulanaro',
            '驴ᴴ群o': 'hemionaro' if edition == CURRENT else '驴ᴴaro',
            '驴ᴷᴸ群o': 'kulanaro' if edition == CURRENT else '驴ᴷᴸaro',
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
