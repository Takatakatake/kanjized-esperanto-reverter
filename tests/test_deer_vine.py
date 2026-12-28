"""Check both spellings, fixed readings, and dictionaries downloaded by readers."""
import io

import pytest

from test_free114 import reviewed
import esperanto_converter as app
from test_biont_four import CURRENT, LEGACY, ENDINGS
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json


DEER_VINE_CASES = [
    ('mazam', '兽ᴹᶻ', '鹿ᴹ', '鹿ᴹ'),
    ('gvemul', '兽ᴳᴹ', '鹿ᴳ', '鹿ᴳ'),
    ('blastocer', '兽ᴮˢ', '鹿ᴮᴸ', '鹿ᴮᴸ'),
    ('barbaden', '西番莲', '蔓ᴮ', '蔓ᴮ'),
    ('dikotom', '叉ᴰ', '二ᴰᴷ切ᵀᴼ', '二ᴰᴷ切ᵀᴼ'),
]


@pytest.mark.parametrize('edition', [CURRENT, LEGACY])
def test_current_and_archived_spellings_in_every_download(edition):
    source = app.load_dictionary_source(edition)
    indexes = [app.build_mapping_index_cached(app.effective_mapping_records(edition, source))]
    effective = app.current_effective_download_data if edition == CURRENT else app.legacy_effective_download_data
    for raw in (*app.edition_download_data(edition), effective(edition)):
        indexes.append(app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))))
    expected = {
        '鹿': 'cerv',
        '鹿ᴰ': 'dama',
        '鹿ᴷ': 'kapreol',
        '鹿ᴮ': 'boac',
        '蔓': 'sarment',
        '蔓ᴸ': 'lian',
        '叉': 'fork',
        '叉ᴮ': 'bifid',
        '微切ᵀᴼ': 'mikrotom',
        '二ᴰᴵ子叶': 'dikotiledon',
        '统ᴾ': 'prezident',
        '义': 'justic',
        '千ᴷᴵ足ᴾᴼ': 'kilopod',
        '刺鱼': 'gasteroste',
        '文ᴸ': 'literatur',
        '视': 'televid',
    }
    expected.update({
        '驯鹿ᴮ': 'boac' if edition == CURRENT else 'dresboac',
        '鹿ᴾ': 'pudu' if edition == CURRENT else '鹿ᴾ',
        '西番莲浆果': 'barbadenber',
        '蔓ᴮ浆果': 'barbadenber' if edition == CURRENT else '蔓ᴮber',
        '叉ᴰ性': 'dikotomec',
        '二ᴰᴷ切ᵀᴼ性': 'dikotomec' if edition == CURRENT else '二ᴰᴷ切ᵀᴼec',
    })
    for root, earlier, current, legacy in DEER_VINE_CASES:
        expected[earlier] = root
        expected[current] = root if edition == CURRENT else legacy
    for position, index in enumerate(indexes):
        readings = expected.copy()
        if edition == LEGACY and position in (1, 2):
            # The two archived source files predate the legacy compound override.
            readings['微切ᵀᴼ'] = 'mikro切ᵀᴼ'
        for spelling, reading in readings.items():
            for ending in ENDINGS:
                assert app.convert_kanji_esperanto_to_alphabet(spelling + ending, index) == reviewed(edition, spelling, reading) + ending


@pytest.mark.parametrize('root,earlier,current,legacy', DEER_VINE_CASES)
def test_old_aliases_are_scoped_to_the_current_root(root, earlier, current, legacy):
    def build(*pairs):
        return rows_from_all_json({'items': [{'sourceRoot': r, 'body': body} for r, body in pairs]})
    assert {row['kanji'] for row in build((root, current))} == {earlier, current}
    assert [row['kanji'] for row in build((root, 'custom'))] == ['custom']
    with pytest.raises(ValueError, match='conflicts'):
        build((root, current), ('another', earlier))
