"""Check both spellings, fixed readings, and dictionaries downloaded by readers."""
import io

import pytest

import esperanto_converter as app
from test_biont_four import CURRENT, LEGACY, ENDINGS
from tools.build_reverter_dictionary_from_all_json import rows_from_all_json


ENGINEER_CASES = [('inĝenier', '技ᴵ', '技师', 'teknikmajstr'), ('sakarid', '糖ˢᴰ', '蔗子', 'sakarid')]


@pytest.mark.parametrize('edition', [CURRENT, LEGACY])
def test_current_and_archived_spellings_in_every_download(edition):
    source = app.load_dictionary_source(edition)
    indexes = [app.build_mapping_index_cached(app.effective_mapping_records(edition, source))]
    effective = app.current_effective_download_data if edition == CURRENT else app.legacy_effective_download_data
    for raw in (*app.edition_download_data(edition), effective(edition)):
        indexes.append(app.build_mapping_index(app.read_assignment_csv(io.BytesIO(raw))))
    expected = {
        '技': 'teknik',
        '师': 'majstr',
        '糖': 'suker',
        '子ᴬ': 'atom',
        '子叶': 'kotiledon',
        '子宫': 'uter',
        '叶': 'foli',
        '宫': 'palac',
        '奇ᴹ': 'mirakl',
        '蔗': 'sakar',
        '蔗糖ᴼ': 'sakaroz',
        '子': 'id',
        '单蔗子': 'monosakarid',
        '二ᴰᴵ蔗子': 'disakarid',
        '三蔗子': 'trisakarid',
        '多ᴾ蔗子': 'polisakarid',
    }
    expected.update({'蔗糖': 'sakarsuker' if edition == CURRENT else 'sakaroz', '寡ᴼ蔗子':'oligosakarid','寡ᴼ糖ˢᴰ':'oligosakarid','蔗子叶':'sakarkotiledon','蔗子宫':'sakaruter','蔗子午':'sakarmeridian','蔗子ᴬ':'sakaratom','蔗子宫炎ᵀ':'sakaruterit','蔗in':'sakarin'})
    if edition == LEGACY:
        expected.update({"子宫": "idpalac", "蔗子宫": "sakaridpalac", "蔗子宫炎ᵀ": "sakaridpalacit"})
    for root, earlier, current, legacy in ENGINEER_CASES:
        expected[earlier] = root
        expected[current] = root if edition == CURRENT else legacy
    for index_number, index in enumerate(indexes):
        for spelling, reading in expected.items():
            # Raw legacy CSVs lack the alternate reading of medical 炎ᵀ.
            if edition == LEGACY and index_number in (1, 2) and spelling == "蔗子宫炎ᵀ":
                reading = "sakaridpalac炎ᵀ"
            for ending in ENDINGS:
                assert app.convert_kanji_esperanto_to_alphabet(spelling + ending, index) == reading + ending


@pytest.mark.parametrize('root,earlier,current,legacy', ENGINEER_CASES)
def test_old_aliases_are_scoped_to_the_current_root(root, earlier, current, legacy):
    def build(*pairs):
        return rows_from_all_json({'items': [{'sourceRoot': r, 'body': body} for r, body in pairs]})
    assert {row['kanji'] for row in build((root, current))} == {earlier, current}
    assert [row['kanji'] for row in build((root, 'custom'))] == ['custom']
    with pytest.raises(ValueError, match='conflicts'):
        build((root, current), ('another', earlier))


def test_custom_saccharide_keys_and_longer_matches_take_precedence():
    def read(*custom):
        items = (("sakar", "蔗", "0"), ("id", "子", "0"), ("foli", "叶", "0"),
                 ("kotiledon", "子叶", "0")) + custom
        index = app.build_mapping_index_cached(items)
        return app.convert_kanji_esperanto_to_alphabet("蔗子叶o", index)
    assert read(("custom", "蔗子", "0")) == "customfolio"
    assert read(("sakarid", "蔗子", "0"), ("custom", "蔗子叶", "0")) == "customo"
