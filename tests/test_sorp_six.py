"""Check the six revised assignments, legacy readings, and retained owners."""
import io

import pytest

from test_free114 import reviewed
import esperanto_converter as app
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json, to_unicode_esperanto_root


CURRENT = 'pejvo-piv-20260620'
LEGACY = 'pre-las-20261017'
# Source root, earlier spelling, approved spelling, fixed-edition reading of the new spelling.
CASES = (
    ('sorp', '木ˢ', '果ˢᴿ', '果ˢᴿ'),
    ('okrom', '木ᴼᴷ', '轻木', 'leĝerlign'),
    ('orikterop', '兽ᴼᵀ', '土豚', 'grund豚'),
    ('orikteropod', '兽ᴼᴰ', '土豚ᴼᴰ', 'grund豚ᴼᴰ'),
    ('pulmonari', '草ᴾᵁᴸᴹ', '肺草', 'pulmherb'),
    ('linc^', '刑ᴸ', '私刑', 'privatkriminal'),
)
ENDINGS = (
    '', 'o', 'on', 'oj', 'ojn', 'a', 'an', 'aj', 'ajn', 'e', 'i', 'as',
    'is', 'os', 'u', 'us', 'anta', 'ita', 'ulo', 'igi', 'aro', 'inta', 'ilo', 'ado',
)
CONTROL_READINGS = {
    "果o": "frukto",
    "果ˢo": "silikvo",
    "草ᴬᴸᴼᴾo": "alopekuro",
    "木o": "ligno",
    "兽o": "besto",
    "草o": "herbo",
    "刑o": "kriminalo",
}

@pytest.mark.parametrize('edition', [CURRENT, LEGACY])
def test_sorp_six_readings_and_downloads(edition):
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
            "木ˢ器o": "simarubujo" if edition == CURRENT else "sorpujo", "刑ᴸ行o": "linĉado",
            "果ˢᴿ器o": "sorpujo" if edition == CURRENT else "果ˢᴿujo",
            "私刑行o": "linĉado" if edition == CURRENT else "privatkriminalado",
        })
        expected["杉ᴷo"] = "kriptomerio" if edition == CURRENT else "杉ᴷo"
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
