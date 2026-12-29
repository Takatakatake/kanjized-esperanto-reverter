"""Check the displayed geotrup and restored isopropyl spellings in both editions."""
import io

import pytest

from test_free114 import reviewed
import esperanto_converter as app
from test_biont_four import CURRENT, LEGACY, ENDINGS
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json

GEOTRUP_CASES = [('geotrup', '虫ᴳ', '甲ᴳ', '甲ᴳ')]


@pytest.mark.parametrize('edition', [CURRENT, LEGACY])
def test_geotrup_izo_downloads_and_families(edition):
    current = edition == CURRENT
    source = app.load_dictionary_source(edition)
    indexes = [app.build_mapping_index_cached(app.effective_mapping_records(edition, source))]
    effective = app.current_effective_download_data if current else app.legacy_effective_download_data
    for payload in (*app.edition_download_data(edition), effective(edition)):
        indexes.append(app.build_mapping_index(app.read_assignment_csv(io.BytesIO(payload))))
    spellings = {
        '甲ᴳ': 'geotrup' if current else '甲ᴳ', '虫ᴳ': 'geotrup',
        '等丙': 'izopropil', '异丙': 'izopropil' if current else 'fremdpropil',
        '等ᴵ丙基': 'izopropil' if current else 'izopropilbaz',
        '异ᴵ丙基': 'izopropil' if current else '异ᴵpropilbaz',
        '异丙基': 'fremdpropil' if current else 'fremdpropilbaz',
        '等丙基': 'egalpropil' if current else 'izopropilbaz', '甲': 'kiras', '鱼ᴷᴹ': 'kalmar', '超ᴹ稳': 'metastabil', '等ᴵ亮ᴸ': 'izoleŭcin',
    }
    for index in indexes:
        for form, reading in spellings.items():
            for ending in ENDINGS:
                assert app.convert_kanji_esperanto_to_alphabet(form + ending, index) == reviewed(edition, form, reading) + ending
        for form, reading in spellings.items():
            if '丙' in form:
                assert app.convert_kanji_esperanto_to_alphabet(form + '祝禅o', index) == reading + 'benzeno'


@pytest.mark.parametrize('root,previous,current', [
    ('geotrup', '虫ᴳ', '甲ᴳ'), ('izopropil', '异丙', '等丙'),
])
def test_aliases_respect_source_dictionary(root, previous, current):
    def build(items):
        return rows_from_all_json({'items': [{'sourceRoot': r, 'body': body} for r, body in items]})
    rows = build([(root, current)])
    assert {r['kanji'] for r in rows} == {previous, current}
    assert [r['kanji'] for r in rows if r['source_line'] == 'reverse-alias:20261206'] == [previous]
    assert [r['kanji'] for r in build([(root, 'custom')])] == ['custom']
    with pytest.raises(ValueError, match='conflicts'):
        build([(root, current), ('another', previous)])


def rows_outside_restored_isopropyl(oldrows, newrows):
    old = [row for row in oldrows if row['source_root'] == 'izopropil']
    new = [row for row in newrows if row['source_root'] == 'izopropil']
    assert len(old) == 1 and old[0]['kanji'] == '等丙' and old[0]['esperanto'] == 'izopropil'
    assert sorted(new, key=lambda row: row['kanji']) == sorted([
        old[0], dict(old[0], kanji='异丙', source_line='reverse-alias:20261206'),
    ], key=lambda row: row['kanji'])
    return ([row for row in oldrows if row['source_root'] != 'izopropil'],
            [row for row in newrows if row['source_root'] != 'izopropil'])
