"""Approved framework/reed changes; fixed legacy and identifier ownership."""
import csv,hashlib,io,json
import pandas as pd
import pytest
import esperanto_converter as app
from html_source_recovery import recover_standard_html

CURRENT='pejvo-piv-20260620';OLD='pre-las-20261017'
CHANGES={'armatur':('配筋','骨架'),'arund':('草ᴬᴰ','苇ᴬ'),'donak':('草ᴰᴷ','苇ᴰ'),'androzac':('草ᴬᶜ','草ᴬᴰ'),'armoraci':('草ᴬᴿᴹ','草ᴬᶜ'),'diktamn':('草ᴰᵀ','草ᴰᴷ')}
SUFFIXES=('', 'o','oj','on','ojn','a','aj','an','ajn','e','i','as','is','os','us','u','ado','ita','intajn','igi','ĉjo')
CONTROLS={'暴躁':'brusk','云杉':'pice','躁':'nervoz','苇':'kan','苇ᶠ':'fragmit'}

def index(source):
    return app.build_mapping_index_cached(app.effective_mapping_records(source,app.load_dictionary_source(source)))

@pytest.mark.parametrize('source',(CURRENT,OLD))
def test_six_roots_all_endings_and_preserved_neighbours(source):
    mapping=index(source)
    for root,pair in CHANGES.items():
        body=pair[source==CURRENT]
        for suffix in SUFFIXES:
            for ending in (suffix,suffix.upper()):
                assert app.convert_kanji_esperanto_to_alphabet(body+ending,mapping)==root+suffix
    for body,root in CONTROLS.items():
        for suffix in SUFFIXES:
            assert app.convert_kanji_esperanto_to_alphabet(body+suffix,mapping)==root+suffix

@pytest.mark.parametrize('source',(CURRENT,OLD))
def test_complete_identifiers_and_preserved_spacing(source):
    mapping=index(source)
    flat={key:owner for bucket in mapping.by_length.values() for key,owner in bucket.items()}
    for root,pair in CHANGES.items():
        body=pair[source==CURRENT]
        if not body.startswith(('草','苇')):continue
        for char in sorted(app._IDENTIFIER_CONTINUATION_CHARS):
            key=body+char;text=key+'o';actual=app.convert_kanji_esperanto_to_alphabet(text,mapping)
            if key in flat:assert actual==flat[key]+'o'
            else:assert not actual.startswith(root),(text,actual)
    body='苇ᴬ' if source==CURRENT else '草ᴬᴰ'
    assert app.convert_kanji_esperanto_to_alphabet('  '+body+'o\n\t'+body+'as & <x>  ',mapping)=='  arundo\n\tarundas & <x>  '

def test_no_intermediate_profile_or_ambiguous_old_spelling_aliases():
    assert app.dictionary_options()==[CURRENT,OLD] and len(app.DICTIONARY_SOURCES)==8
    provenance=json.loads((app.ROOT/'data/current_dictionary_source.json').read_bytes())
    records=app.effective_mapping_records(CURRENT,app.load_dictionary_source(CURRENT))
    new_bodies={pair[1] for pair in CHANGES.values()}
    for root,(old,new) in CHANGES.items():
        if old not in new_bodies:assert not [r for r in records if r[1]==old]
        assert {r[0] for r in records if r[1]==new}=={root}
        assert old not in provenance['reverse_only_aliases'] and new not in provenance['reverse_only_aliases']
        assert old not in app.CURRENT_INVERSE_ALIAS_PAIRS and new not in app.CURRENT_INVERSE_ALIAS_PAIRS
        assert app.convert_kanji_esperanto_to_alphabet(old+'o',index(OLD))==root+'o'
    for body,old_owner,new_owner in [('草ᴬᴰ','arund','androzac'),('草ᴬᶜ','androzac','armoraci'),('草ᴰᴷ','donak','diktamn')]:
        assert app.convert_kanji_esperanto_to_alphabet(body+'o',index(OLD))==old_owner+'o'
        assert app.convert_kanji_esperanto_to_alphabet(body+'o',index(CURRENT))==new_owner+'o'

def test_current_manifest_downloads_and_group_descriptions():
    source=json.loads((app.ROOT/'data/current_dictionary_source.json').read_bytes())
    path=app.ROOT/source['armatur_reeds_manifest'];manifest=json.loads(path.read_bytes())
    assert source['revision']=='flower8-20270101'
    assert manifest['revision']=='2026-10-25-armatur-reeds'
    assert manifest['changes']=={r:list(v) for r,v in CHANGES.items()}
    assert manifest['safe_reverse_aliases']=={}
    assert manifest['ownership_transfers']=={'草ᴬᴰ':['arund','androzac'],'草ᴬᶜ':['androzac','armoraci'],'草ᴰᴷ':['donak','diktamn']}
    assert manifest['user_adopted_roots']==['armatur','arund','donak']
    assert manifest['identifier_propagated_roots']==['androzac','armoraci','diktamn']
    assert manifest['current_item_count']==manifest['baseline_item_count']==10640
    assert manifest['assignment_unchanged_item_count']==10634
    assert hashlib.sha256(path.read_bytes()).hexdigest()==source['armatur_reeds_manifest_sha256']
    monaco=json.loads((app.ROOT/'data/monaco_source_20261017.json').read_bytes())
    items={row['sourceRoot']:row for row in monaco['items']}
    latest=json.loads((app.ROOT/source['adopted_20261101_manifest']).read_bytes())
    plant_path = app.ROOT / source['halofit_deodar_20261120_manifest']
    assert hashlib.sha256(plant_path.read_bytes()).hexdigest() == source['halofit_deodar_20261120_manifest_sha256']
    plants = json.loads(plant_path.read_bytes())
    six_path = app.ROOT / source['six_roots_20261121_manifest']
    assert hashlib.sha256(six_path.read_bytes()).hexdigest() == source['six_roots_20261121_manifest_sha256']
    six = json.loads(six_path.read_bytes())
    shared_path = app.ROOT / source['pumili_labrusk_dafodil_kontralt_20261128_manifest']
    shared_bytes = shared_path.read_bytes()
    assert hashlib.sha256(shared_bytes).hexdigest() == source['pumili_labrusk_dafodil_kontralt_20261128_manifest_sha256']
    shared = json.loads(shared_bytes)
    assert shared['group_counts']['草'] == [379, 377]
    assert set(manifest['documentation_only_changes']) & shared['changes'].keys() == {'labrusk', 'dafodil'}
    reviewed_path = app.ROOT / source['gosipi_kupres_desmod_stakis_legend_20261128_manifest']
    reviewed_bytes = reviewed_path.read_bytes()
    assert hashlib.sha256(reviewed_bytes).hexdigest() == source['gosipi_kupres_desmod_stakis_legend_20261128_manifest_sha256']
    reviewed = json.loads(reviewed_bytes)
    new_plant_ids = {'gosipi': ('棉', 'g'), 'stakis': ('水苏', 'ss')}
    assert set(manifest['documentation_only_changes']) & reviewed['changes'].keys() == new_plant_ids.keys()
    later_path = app.ROOT / source['tazet_makaon_turbot_uter_pirus_eklezi_20261128_manifest']
    later_bytes = later_path.read_bytes()
    assert hashlib.sha256(later_bytes).hexdigest() == source['tazet_makaon_turbot_uter_pirus_eklezi_20261128_manifest_sha256']
    later = json.loads(later_bytes)
    assert set(manifest['documentation_only_changes']) & later['changes'].keys() == {'tazet'}
    newest_path = app.ROOT / source['karcin_ekv_pecaj_elektrod_20261129_manifest']
    newest_bytes = newest_path.read_bytes()
    assert hashlib.sha256(newest_bytes).hexdigest() == source['karcin_ekv_pecaj_elektrod_20261129_manifest_sha256']
    newest = json.loads(newest_bytes)
    assert set(manifest['documentation_only_changes']) & newest['changes'].keys() == {'pecaj'}
    eleven_path = app.ROOT / source['teleskop_pumik_eleven_20261129_manifest']
    eleven_bytes = eleven_path.read_bytes()
    assert hashlib.sha256(eleven_bytes).hexdigest() == source['teleskop_pumik_eleven_20261129_manifest_sha256']
    eleven = json.loads(eleven_bytes)
    assert set(manifest['documentation_only_changes']).isdisjoint(eleven['changes'])
    three_path = app.ROOT / source['centimetr_mikoriz_ding_20261129_manifest']
    three_bytes = three_path.read_bytes()
    assert hashlib.sha256(three_bytes).hexdigest() == source['centimetr_mikoriz_ding_20261129_manifest_sha256']
    three = json.loads(three_bytes)
    assert set(manifest['documentation_only_changes']).isdisjoint(three['changes'])
    eight_path = app.ROOT / source['rose_bat_pine_eight_20261129_manifest']
    eight_bytes = eight_path.read_bytes()
    assert hashlib.sha256(eight_bytes).hexdigest() == source['rose_bat_pine_eight_20261129_manifest_sha256']
    eight = json.loads(eight_bytes)
    assert set(manifest['documentation_only_changes']) & eight['changes'].keys() == {'eglanteri'}
    moth_path = app.ROOT / source['instinkt_moth_eleven_20261129_manifest']
    moth_bytes = moth_path.read_bytes()
    assert hashlib.sha256(moth_bytes).hexdigest() == source['instinkt_moth_eleven_20261129_manifest_sha256']
    moth = json.loads(moth_bytes)
    assert set(manifest['documentation_only_changes']) & moth['changes'].keys() == {'martagon', 'dioskore'}
    mushroom_path = app.ROOT / source['mushrooms_49_20261201_manifest']
    mushroom_bytes = mushroom_path.read_bytes()
    assert hashlib.sha256(mushroom_bytes).hexdigest() == source['mushrooms_49_20261201_manifest_sha256']
    mushroom = json.loads(mushroom_bytes)
    assert set(manifest['documentation_only_changes']).isdisjoint(mushroom['changes'])
    weather_path = app.ROOT / source['six_and_anticiklon_20261201_manifest']
    weather_bytes = weather_path.read_bytes()
    assert hashlib.sha256(weather_bytes).hexdigest() == source['six_and_anticiklon_20261201_manifest_sha256']
    weather = json.loads(weather_bytes)
    assert set(manifest['documentation_only_changes']).isdisjoint(weather['changes'])
    weather_now = json.loads((app.ROOT / source['veter_palms_20261202_manifest']).read_bytes())
    assert set(manifest['documentation_only_changes']).isdisjoint(weather_now['changes'])
    beetle_grass_espalier = json.loads((app.ROOT / source['kalosom_cimbopogon_spalir_20261203_manifest']).read_bytes())
    assert set(manifest['documentation_only_changes']) & beetle_grass_espalier['changes'].keys() == {'cimbopogon'}
    reviewed_invertebrates = json.loads((app.ROOT / source['harpal_spatang_tortrik_20261205_manifest']).read_bytes())
    assert set(manifest['documentation_only_changes']).isdisjoint(reviewed_invertebrates['changes'])
    reviewed_nine = json.loads((app.ROOT / source['beetles_orangutans_temperament_20261205_manifest']).read_bytes())
    assert set(manifest['documentation_only_changes']).isdisjoint(reviewed_nine['changes'])
    smilodont_parlament = json.loads((app.ROOT / source['smilodont_parlament_20261205_manifest']).read_bytes())
    assert set(manifest['documentation_only_changes']).isdisjoint(smilodont_parlament['changes'])
    taksodi = json.loads((app.ROOT / source['taksodi_20261205_manifest']).read_bytes())
    assert set(manifest['documentation_only_changes']).isdisjoint(taksodi['changes'])
    ksestobi = json.loads((app.ROOT / source['ksestobi_20261206_manifest']).read_bytes())
    assert set(manifest['documentation_only_changes']).isdisjoint(ksestobi['changes'])
    sorp_six = json.loads((app.ROOT / source['sorp_six_20261206_manifest']).read_bytes())
    assert set(manifest['documentation_only_changes']) & sorp_six['changes'].keys() == {'pulmonari'}
    biont_four = json.loads((app.ROOT / source['biont_four_20261206_manifest']).read_bytes())
    assert set(manifest['documentation_only_changes']) & biont_four['changes'].keys() == {'verbezen'}
    grouse_path = app.ROOT / source['grouse_20261214_manifest']
    assert hashlib.sha256(grouse_path.read_bytes()).hexdigest() == source['grouse_20261214_manifest_sha256']
    grouse = json.loads(grouse_path.read_bytes())
    anti_bio_path = app.ROOT / source['anti_bio_20261217_manifest']
    assert hashlib.sha256(anti_bio_path.read_bytes()).hexdigest() == source['anti_bio_20261217_manifest_sha256']
    anti_bio = json.loads(anti_bio_path.read_bytes())
    # Verbezen keeps 菊ⱽᶻ while topinambur leaves the 菊 group.
    assert anti_bio['group_counts']['菊'] == [70, 69]
    assert set(manifest['documentation_only_changes']).isdisjoint(anti_bio['changes'])
    assert set(manifest['documentation_only_changes']) & grouse['changes'].keys() == {'manihot'}
    grass_path = app.ROOT / source['grass_nine_20261219_manifest']
    assert hashlib.sha256(grass_path.read_bytes()).hexdigest() == source['grass_nine_20261219_manifest_sha256']
    grass_nine = json.loads(grass_path.read_bytes())
    grass_ids = {'digitari': ('禾', 'd'), 'holk': ('禾', 'h'), 'cinozur': ('禾', 'c'),
                 'lige': ('禾', 'l'), 'alopekur': ('禾', 'al')}
    assert set(manifest['documentation_only_changes']) & grass_nine['changes'].keys() == grass_ids.keys()
    assert grass_nine['group_counts']['草'] == [366, 361]
    assert grass_nine['group_counts']['禾'] == [4, 9]
    particle_path = app.ROOT / source['particles_poaceae_20261219_manifest']
    assert hashlib.sha256(particle_path.read_bytes()).hexdigest() == source['particles_poaceae_20261219_manifest_sha256']
    particles_poaceae = json.loads(particle_path.read_bytes())
    poaceae_ids = {
        'air': ('禾', 'ar'),
        'amofil': ('禾', 'am'),
        'andropogon': ('禾', 'ad'),
        'antoksant': ('禾', 'an'),
        'bromus': ('禾', 'b'),
        'cinodont': ('禾', 'cn'),
        'daktilis': ('禾', 'dk'),
        'egilop': ('禾', 'e'),
        'elitrigi': ('禾', 'el'),
        'falar': ('禾', 'fa'),
        'falarid': ('禾', 'fr'),
        'festuk': ('禾', 'fs'),
        'fle': ('禾', 'f'),
        'hordelim': ('禾', 'hr'),
        'kalamagrostid': ('禾', 'k'),
        'loli': ('禾', 'll'),
        'mish^ant': ('禾', 'ms'),
        'miskant': ('禾', 'mk'),
        'molini': ('禾', 'm'),
        'sesleri': ('禾', 's'),
        'ze': ('禾', 'z'),
    }
    assert set(manifest['documentation_only_changes']) & particles_poaceae['changes'].keys() == poaceae_ids.keys()
    assert particles_poaceae['group_counts']['草'] == [361, 340]
    assert particles_poaceae['group_counts']['禾'] == [9, 30]
    free114_path = app.ROOT / source['free114_manifest']
    assert hashlib.sha256(free114_path.read_bytes()).hexdigest() == source['free114_manifest_sha256']
    free114 = json.loads(free114_path.read_bytes())
    revised_ids = {'eki': 'ei', 'filant': 'fi', 'lobeli': 'll', 'miozot': 'mi', 'hiperik': 'he', 'kampanul': 'kam', 'heliantem': 'ha', 'tam': 't', 'arum': 'ar', 'floks': 'f', 'armeri': 'am', 'fikari': 'fk', 'arenari': 'ae', 'mirabil': 'ml', 'zigofil': 'z', 'patienc': 'pc', 'helikoni': 'hk', 'paroniki': 'pa', 'pulsatil': 'pi', 'sansevier': 'ss', 'hidrokarit': 'ho', 'helode': 'hel'}
    assert set(manifest['documentation_only_changes']) & free114['changes'].keys() == revised_ids.keys()
    lens17_path = app.ROOT / source['lens17_manifest']
    assert hashlib.sha256(lens17_path.read_bytes()).hexdigest() == source['lens17_manifest_sha256']
    lens17 = json.loads(lens17_path.read_bytes())
    assert set(manifest['documentation_only_changes']).isdisjoint(lens17['changes'])
    assert lens17['group_counts']['微镜ˢᴷ'] == [2, 1]
    short16_path = app.ROOT / source['short16_manifest']
    assert hashlib.sha256(short16_path.read_bytes()).hexdigest() == source['short16_manifest_sha256']
    short16 = json.loads(short16_path.read_bytes())
    assert set(manifest['documentation_only_changes']).isdisjoint(short16['changes'])
    assert short16['group_counts']['多色'] == [2, 1]
    inherit_path = app.ROOT / source['inherit9_manifest']
    assert hashlib.sha256(inherit_path.read_bytes()).hexdigest() == source['inherit9_manifest_sha256']
    inherit = json.loads(inherit_path.read_bytes())
    assert set(manifest['documentation_only_changes']).isdisjoint(inherit['changes'])
    assert inherit['group_counts']['磁子ᴼ'] == [0, 1]
    heir_path = app.ROOT / source['heir_manifest']
    assert hashlib.sha256(heir_path.read_bytes()).hexdigest() == source['heir_manifest_sha256']
    heir = json.loads(heir_path.read_bytes())
    assert set(manifest['documentation_only_changes']).isdisjoint(heir['changes'])
    assert heir['group_counts']['法'] == [4, 3]
    logi_path = app.ROOT / source['logi_seven_manifest']
    assert hashlib.sha256(logi_path.read_bytes()).hexdigest() == source['logi_seven_manifest_sha256']
    logi = json.loads(logi_path.read_bytes())
    assert set(manifest['documentation_only_changes']).isdisjoint(logi['changes'])
    assert logi['group_counts']['兽'] == [33, 32] and logi['group_counts']['牛'] == [4, 5]
    naut30_path = app.ROOT / source['naut30_manifest']
    assert hashlib.sha256(naut30_path.read_bytes()).hexdigest() == source['naut30_manifest_sha256']
    naut30 = json.loads(naut30_path.read_bytes())
    assert set(manifest['documentation_only_changes']).isdisjoint(naut30['changes'])
    assert naut30['group_counts'] == {
        '木': [219, 215], '鱼': [104, 103], '矛尾鱼': [1, 2],
        '红ᴱ木ᴷ': [0, 1], '血ᴴᵀ木ᴷ': [0, 1], '足ᴾᴼ果': [0, 1], '面包果': [0, 1],
    }
    lip8_path = app.ROOT / source['lip8_manifest']
    assert hashlib.sha256(lip8_path.read_bytes()).hexdigest() == source['lip8_manifest_sha256']
    lip8 = json.loads(lip8_path.read_bytes())
    assert set(manifest['documentation_only_changes']) & set(lip8['changes']) == {'hipurid'}
    assert lip8['group_counts'] == {'学': [6, 5], '心ᴷᴰ记ᴳi': [0, 1], '心记': [1, 0], '木': [215, 214], '火ᴾ刺ᴬ': [0, 1], '脂ᴸᴵ瘤': [0, 1], '脂ᴸᴵ蛋白': [0, 1], '脂ᴸᴵ解ᴸ': [0, 1], '脂瘤': [1, 0], '脂蛋白': [1, 0], '脂解ᴸ': [1, 0], '草': [332, 331], '语学ᴵ': [0, 1], '间学ᴸᴺ': [1, 0], '间语学ᴵ': [0, 1], '马ᴴ尾': [0, 1]}
    assert naut30['group_counts']['木'][1] == lip8['group_counts']['木'][0]
    om19_path = app.ROOT / source['om19_manifest']
    assert hashlib.sha256(om19_path.read_bytes()).hexdigest() == source['om19_manifest_sha256']
    om19 = json.loads(om19_path.read_bytes())
    assert om19['group_counts']['脂ᴸᴵ瘤'] == [1, 0]
    assert om19['group_counts']['脂ᴸᴵ瘤ᴼᴹ'] == [0, 1]
    assert len(om19['group_counts']) == 38
    om8_path = app.ROOT / source['om8_manifest']
    assert hashlib.sha256(om8_path.read_bytes()).hexdigest() == source['om8_manifest_sha256']
    om8 = json.loads(om8_path.read_bytes())
    om8_ids = {'saponari': ('皂草', 'なし'), 'cinar': ('菊', 'ci'), 'hesperid': ('草', 'hp'), 'hidrastid': ('草', 'hd'), 'hidrokarit': ('草', 'hi'), 'hormin': ('草', 'ho')}
    assert set(manifest['documentation_only_changes']) & set(om8['changes']) == set(om8_ids)
    assert om8['group_counts']['草'] == [331, 329]
    assert om8['group_counts']['菊'] == [69, 70]
    sap4_path = app.ROOT / source['sap4_manifest']
    assert hashlib.sha256(sap4_path.read_bytes()).hexdigest() == source['sap4_manifest_sha256']
    sap4 = json.loads(sap4_path.read_bytes())
    sap4_ids = {'stratiot': 'so', 'strelici': 'str'}
    assert set(manifest['documentation_only_changes']) & set(sap4['changes']) == set(sap4_ids)
    assert sap4['group_counts'] == {'剑鱼': [0, 1], '木': [214, 213], '皂树': [0, 1], '鱼': [103, 102]}
    mem6_path = app.ROOT / source['mem6_manifest']
    assert hashlib.sha256(mem6_path.read_bytes()).hexdigest() == source['mem6_manifest_sha256']
    mem6 = json.loads(mem6_path.read_bytes())
    mem6_ids = {'melampir': 'mp', 'centau^ri': 'cn', 'litosperm': 'なし', 'menisperm': 'なし'}
    assert set(manifest['documentation_only_changes']) & set(mem6['changes']) == set(mem6_ids)
    assert mem6['group_counts'] == {'月种ˢᴿ': [0, 1], '石ᴸᵀ种ˢᴿ': [0, 1], '穿': [5, 4], '草': [329, 327], '透': [1, 2]}
    tet6_path = app.ROOT / source['tet6_manifest']
    assert hashlib.sha256(tet6_path.read_bytes()).hexdigest() == source['tet6_manifest_sha256']
    tet6 = json.loads(tet6_path.read_bytes())
    tet6_ids = {'tetragoni': 'なし', 'kalitrik': 'kk', 'krokiz': 'kz'}
    assert set(manifest['documentation_only_changes']) & set(tet6['changes']) == set(tet6_ids)
    assert tet6['group_counts'] == {'四ᵀᴬ角ᴳ': [0, 1], '木': [213, 212], '草': [327, 326], '黄木ᴷ': [0, 1]}
    flower8_path = app.ROOT / source['flower8_manifest']
    assert hashlib.sha256(flower8_path.read_bytes()).hexdigest() == source['flower8_manifest_sha256']
    flower8 = json.loads(flower8_path.read_bytes())
    flower8_ids = {'hemerokal': 'h', 'hemerokalid': 'hd'}
    assert set(manifest['documentation_only_changes']) & set(flower8['changes']) == set(flower8_ids)
    assert flower8['group_counts'] == {'草': [326, 324], '花': [21, 23]}
    for group, (_, count) in {**naut30['group_counts'], **lip8['group_counts'], **om19['group_counts'], **om8['group_counts'], **sap4['group_counts'], **mem6['group_counts'], **tet6['group_counts'], **flower8['group_counts']}.items():
        members = [r for r in monaco['items'] if r['kanji'] == group]
        alternatives = {r['sourceRoot'] for r in members if r['type'] in ('amb', 'sep')}
        assert alternatives == {'学': {'nom'}, '草': {'line', 'mung', 'po', 'sed'}}.get(group, set())
        members = [r for r in members if r['type'] not in ('amb', 'sep')]
        assert len(members) == count
        assert all(f'\nグループ数: {count}\n' in r['documentation'] for r in members)
    dafn_path = app.ROOT / source['dafn_manifest']
    assert hashlib.sha256(dafn_path.read_bytes()).hexdigest() == source['dafn_manifest_sha256']
    dafn = json.loads(dafn_path.read_bytes())
    assert set(manifest['documentation_only_changes']).isdisjoint(dafn['changes'])
    assert dafn['group_counts'] == {'木': [218, 219], '瑞香': [1, 0]}
    nine_path = app.ROOT / source['nine_manifest']
    assert hashlib.sha256(nine_path.read_bytes()).hexdigest() == source['nine_manifest_sha256']
    nine = json.loads(nine_path.read_bytes())
    nine_ids = {'gnidi': ('木', 'gi')}
    assert set(manifest['documentation_only_changes']) & nine['changes'].keys() == nine_ids.keys()
    naft_path = app.ROOT / source['naft_manifest']
    assert hashlib.sha256(naft_path.read_bytes()).hexdigest() == source['naft_manifest_sha256']
    naft = json.loads(naft_path.read_bytes())
    assert set(manifest['documentation_only_changes']).isdisjoint(naft['changes'])
    assert naft['group_counts'] == {'原油基': [1, 0], '原油基ᴵ': [0, 1]}
    raflezi_path = app.ROOT / source['raflezi_five_manifest']
    assert hashlib.sha256(raflezi_path.read_bytes()).hexdigest() == source['raflezi_five_manifest_sha256']
    raflezi = json.loads(raflezi_path.read_bytes())
    raflezi_ids = {'raflezi': ('花', 'r'), 'kamemor': ('果', 'km')}
    assert set(manifest['documentation_only_changes']) & raflezi['changes'].keys() == raflezi_ids.keys()
    assert raflezi['group_counts'] == {'果': [22, 23], '猴': [29, 27], '猿': [1, 3], '花': [20, 21], '草': [335, 333], '虾': [18, 17], '蟹': [5, 6]}
    condor_path = app.ROOT / source['condor_manifest']
    assert hashlib.sha256(condor_path.read_bytes()).hexdigest() == source['condor_manifest_sha256']
    condor = json.loads(condor_path.read_bytes())
    assert not (set(manifest['documentation_only_changes']) & condor['changes'].keys())
    assert condor['group_counts'] == {'秃鹰': [1, 3], '鸟': [106, 104]}
    formi_path = app.ROOT / source['formi_nine_manifest']
    assert hashlib.sha256(formi_path.read_bytes()).hexdigest() == source['formi_nine_manifest_sha256']
    formi = json.loads(formi_path.read_bytes())
    assert not (set(manifest['documentation_only_changes']) & formi['changes'].keys())
    assert formi['group_counts'] == {'南猿': [0, 1], '天蛾脂ᴸᴾ': [1, 0], '形基ᴵ': [1, 0], '形盐ᴬ': [1, 0], '新': [3, 2], '新ᴺᴱ话ᴸ主义': [0, 1], '新ᴺᴱ话ᴸ主义倾': [0, 1], '新话主义倾': [1, 0], '木': [220, 218], '猴': [30, 29], '电力ᴰᴵ主义': [0, 1], '电力主义': [1, 0], '胶': [7, 8], '蚁基ᴵ': [0, 1], '蚁盐ᴬ': [0, 1], '蛾ˢ脂ᴸᴾ': [0, 1], '豆': [47, 48]}
    seed_path = app.ROOT / source['seed_twelve_manifest']
    assert hashlib.sha256(seed_path.read_bytes()).hexdigest() == source['seed_twelve_manifest_sha256']
    seed = json.loads(seed_path.read_bytes())
    assert not (set(manifest['documentation_only_changes']) & seed['changes'].keys())
    assert seed['group_counts'] == {'代': [7, 6], '代名': [0, 1], '农': [2, 1], '农耕': [0, 1], '同': [5, 4], '同声': [0, 1], '木': [221, 220], '枭': [0, 4], '桂': [2, 3], '猫头鹰': [3, 0], '野鸡': [8, 9], '鸟': [108, 106]}
    simpati_path = app.ROOT / source['but_simpati_manifest']
    assert hashlib.sha256(simpati_path.read_bytes()).hexdigest() == source['but_simpati_manifest_sha256']
    simpati = json.loads(simpati_path.read_bytes())
    assert not (set(manifest['documentation_only_changes']) & simpati['changes'].keys())
    assert simpati['group_counts'] == {'亲': [4, 3], '共ˢ情': [0, 1]}
    pod_path = app.ROOT / source['pod_optics_manifest']
    assert hashlib.sha256(pod_path.read_bytes()).hexdigest() == source['pod_optics_manifest_sha256']
    pod = json.loads(pod_path.read_bytes())
    pod_ids = {'tragant': ('胶', 't')}
    assert set(manifest['documentation_only_changes']) & pod['changes'].keys() == pod_ids.keys()
    assert pod['group_counts'] == {'二ᴮ镜': [0, 1], '二ᴰᴵ翅果': [0, 1], '单镜': [0, 1], '木': [232, 221],
                                   '翅果': [0, 1], '胶': [6, 7], '草': [336, 335], '豆': [38, 47], '镜': [8, 6]}
    resin_path = app.ROOT / source['resin_iz_manifest']
    assert hashlib.sha256(resin_path.read_bytes()).hexdigest() == source['resin_iz_manifest_sha256']
    resin_iz = json.loads(resin_path.read_bytes())
    assert set(manifest['documentation_only_changes']).isdisjoint(resin_iz['changes'])
    assert resin_iz['group_counts'] == {'垃圾': [1, 0], '废': [7, 8], '木': [233, 232], '脂': [10, 11]}
    trap_path = app.ROOT / source['trap_basho_manifest']
    assert hashlib.sha256(trap_path.read_bytes()).hexdigest() == source['trap_basho_manifest_sha256']
    trap_basho = json.loads(trap_path.read_bytes())
    trap_ids = {'trap': ('菱', 't'), 'bas^o': ('蕉', 'bŝ')}
    assert set(manifest['documentation_only_changes']) & trap_basho['changes'].keys() == trap_ids.keys()
    assert trap_basho['group_counts'] == {'草': [338, 336], '菱': [2, 3], '蕉': [2, 3]}
    kokolit_path = app.ROOT / source['kokolit_four_manifest']
    assert hashlib.sha256(kokolit_path.read_bytes()).hexdigest() == source['kokolit_four_manifest_sha256']
    kokolit = json.loads(kokolit_path.read_bytes())
    assert not (set(manifest['documentation_only_changes']) & kokolit['changes'].keys())
    rhino_path = app.ROOT / source['rhino_six_manifest']
    assert hashlib.sha256(rhino_path.read_bytes()).hexdigest() == source['rhino_six_manifest_sha256']
    rhino = json.loads(rhino_path.read_bytes())
    assert not (set(manifest['documentation_only_changes']) & rhino['changes'].keys())
    antlion_path = app.ROOT / source['antlion_four_manifest']
    assert hashlib.sha256(antlion_path.read_bytes()).hexdigest() == source['antlion_four_manifest_sha256']
    antlion = json.loads(antlion_path.read_bytes())
    antlion_ids = {'partenocis': ('葡', 'p'), 'litops': ('生石花', 'なし')}
    assert set(manifest['documentation_only_changes']) & antlion['changes'].keys() == antlion_ids.keys()
    assert antlion['group_counts']['草'] == [340, 338]
    for root in manifest['documentation_only_changes']:
        expected = latest['expected_target_items'].get(root, manifest['expected_target_items'][root])
        if root in plants['expected_target_items']:
            expected = plants['expected_target_items'][root]
        expected_doc = expected['documentation']
        if root not in plants['changes'] and expected['kanji'] in plants['group_counts']:
            before, after = plants['group_counts'][expected['kanji']]
            old_count_line = f'\nグループ数: {before}\n'
            assert old_count_line in expected_doc
            expected_doc = expected_doc.replace(old_count_line, f'\nグループ数: {after}\n')
        if root in six['changes']:
            expected = six['expected_target_items'][root]
            expected_doc = expected['documentation']
        elif expected['kanji'] in six['group_counts']:
            before, after = six['group_counts'][expected['kanji']]
            count_line = f'\nグループ数: {before}\n'
            assert count_line in expected_doc
            expected_doc = expected_doc.replace(count_line, f'\nグループ数: {after}\n')
        if root in shared['changes']:
            assert expected['body'] == shared['changes'][root]['old']
            expected = shared['expected_target_items'][root]
            assert expected['body'] == shared['changes'][root]['current']
            expected_doc = expected['documentation']
        elif expected['kanji'] in shared['group_counts']:
            before, after = shared['group_counts'][expected['kanji']]
            count_line = f'\nグループ数: {before}\n'
            assert count_line in expected_doc
            expected_doc = expected_doc.replace(count_line, f'\nグループ数: {after}\n')
        body = expected['body']
        before_kanji = expected['kanji']
        for update, identifiers in ((reviewed, new_plant_ids), (later, {'tazet': ('水仙', 't')}),
                                   (newest, {'pecaj': ('白菜', 'なし')}), (eleven, {}), (three, {}), (eight, {'eglanteri': ('玫', 'e')}), (moth, {'martagon': ('百合', 'm'), 'dioskore': ('薯', 'd')}), (mushroom, {}), (weather, {}), (weather_now, {}), (beetle_grass_espalier, {'cimbopogon': ('香茅', 'cm')}), (reviewed_invertebrates, {}), (reviewed_nine, {}), (smilodont_parlament, {}), (taksodi, {}), (ksestobi, {}), (sorp_six, {'pulmonari': ('肺草', 'なし')}), (biont_four, {'verbezen': ('菊', 'vz')}), (grouse, {'manihot': ('薯', 'mh')}), (anti_bio, {}), (grass_nine, grass_ids), (particles_poaceae, poaceae_ids),
                                   (antlion, antlion_ids), (rhino, {}), (kokolit, {}), (trap_basho, trap_ids), (resin_iz, {}), (pod, pod_ids), (simpati, {}), (seed, {}), (formi, {}), (condor, {}), (raflezi, raflezi_ids), (naft, {}), (nine, nine_ids), (dafn, {}), (logi, {}), (heir, {}), (inherit, {}), (short16, {}), (lens17, {}), (naut30, {}), (lip8, {'hipurid': ('马ᴴ尾', 'なし')})):
            if root in identifiers:
                assert body == update['changes'][root]['old']
                body = update['changes'][root]['current']
                after_kanji, identifier = identifiers[root]
                fields = dict(line.split(': ', 1) for line in expected_doc.splitlines())
                assert fields['最終形'] == update['changes'][root]['old'] and fields['漢字'] == before_kanji
                assert fields['グループ数'] == str(update['group_counts'][before_kanji][0])
                if update is nine and root == 'gnidi':
                    # One tree leaves and one enters, so 木 is absent from the group deltas.
                    assert '木' not in nine['group_counts']
                    after_count = dafn['group_counts']['木'][0]
                    assert after_count == 218
                else:
                    after_count = update['group_counts'][after_kanji][1]
                fields.update({'最終形': body, '漢字': after_kanji, '識別子': identifier,
                               'グループ数': str(after_count)})
                if identifier == 'なし':
                    fields['基本形'] = 'yes'
                expected_doc = '\n'.join(f'{name}: {value}' for name, value in fields.items())
                before_kanji = after_kanji
            elif before_kanji in update['group_counts']:
                before, after = update['group_counts'][before_kanji]
                count_line = f'\nグループ数: {before}\n'
                assert count_line in expected_doc
                expected_doc = expected_doc.replace(count_line, f'\nグループ数: {after}\n')
        if root in revised_ids:
            assert body == free114['changes'][root]['old']
            body = free114['changes'][root]['current']
            fields = dict(line.split(': ', 1) for line in expected_doc.splitlines())
            assert fields['漢字'] == '草'
            fields.update({'最終形': body, '識別子': revised_ids[root]})
            expected_doc = '\n'.join(f'{name}: {value}' for name, value in fields.items())
        if root in om8_ids:
            assert body == om8['changes'][root]['old']
            body = om8['changes'][root]['current']
            kanji, identifier = om8_ids[root]
            fields = dict(line.split(': ', 1) for line in expected_doc.splitlines())
            assert fields['漢字'] == '草' and fields['グループ数'] == '331'
            if root == 'saponari':
                assert fields['基本形'] == 'no'
                fields['基本形'] = 'yes'
            fields.update({'最終形': body, '漢字': kanji, '識別子': identifier, 'グループ数': str(om8['group_counts'][kanji][1])})
            expected_doc = '\n'.join(f'{name}: {value}' for name, value in fields.items())
        elif before_kanji in om8['group_counts']:
            before, after = om8['group_counts'][before_kanji]
            mark = f'\nグループ数: {before}\n'
            assert mark in expected_doc
            expected_doc = expected_doc.replace(mark, f'\nグループ数: {after}\n')
        if root in sap4_ids:
            assert body == sap4['changes'][root]['old']
            body = sap4['changes'][root]['current']
            fields = dict(line.split(': ', 1) for line in expected_doc.splitlines())
            assert fields['漢字'] == '草' and fields['グループ数'] == '329'
            fields.update({'最終形': body, '識別子': sap4_ids[root]})
            expected_doc = '\n'.join(f'{name}: {value}' for name, value in fields.items())
        elif before_kanji in sap4['group_counts']:
            before, after = sap4['group_counts'][before_kanji]
            mark = f'\nグループ数: {before}\n'
            assert mark in expected_doc, root
            expected_doc = expected_doc.replace(mark, f'\nグループ数: {after}\n')
        before_kanji = dict(line.split(': ', 1) for line in expected_doc.splitlines())['漢字']
        if root in mem6_ids:
            assert body == mem6['changes'][root]['old']
            body = mem6['changes'][root]['current']
            fields = dict(line.split(': ', 1) for line in expected_doc.splitlines())
            assert fields['漢字'] == '草' and fields['グループ数'] == '329'
            fields.update({'最終形': body, '識別子': mem6_ids[root], 'グループ数': '327'})
            if mem6_ids[root] == 'なし':
                fields.update({'漢字': body, 'グループ数': '1', '基本形': 'yes'})
            expected_doc = '\n'.join(f'{name}: {value}' for name, value in fields.items())
        elif before_kanji in mem6['group_counts']:
            before, after = mem6['group_counts'][before_kanji]
            mark = f'\nグループ数: {before}\n'
            assert mark in expected_doc, root
            expected_doc = expected_doc.replace(mark, f'\nグループ数: {after}\n')
        latest_kanji = dict(line.split(': ', 1) for line in expected_doc.splitlines())['漢字']
        if root in tet6_ids:
            assert body == tet6['changes'][root]['old']
            body = tet6['changes'][root]['current']
            fields = dict(line.split(': ', 1) for line in expected_doc.splitlines())
            assert fields['漢字'] == '草' and fields['グループ数'] == '327'
            fields.update({'最終形': body, '識別子': tet6_ids[root], 'グループ数': '326'})
            if tet6_ids[root] == 'なし':
                fields.update({'漢字': body, 'グループ数': '1', '基本形': 'yes'})
            expected_doc = '\n'.join(f'{name}: {value}' for name, value in fields.items())
        elif latest_kanji in tet6['group_counts']:
            before, after = tet6['group_counts'][latest_kanji]
            mark = f'\nグループ数: {before}\n'
            assert mark in expected_doc, root
            expected_doc = expected_doc.replace(mark, f'\nグループ数: {after}\n')
        fields = dict(line.split(': ', 1) for line in expected_doc.splitlines())
        if root in flower8_ids:
            assert body == flower8['changes'][root]['old']
            body = flower8['changes'][root]['current']
            assert fields['漢字'] == '草' and fields['グループ数'] == '326'
            fields.update({'最終形': body, '識別子': flower8_ids[root], '漢字': '花', 'グループ数': '23'})
        elif fields['漢字'] in flower8['group_counts']:
            before, after = flower8['group_counts'][fields['漢字']]
            assert fields['グループ数'] == str(before), root
            fields['グループ数'] = str(after)
        expected_doc = '\n'.join(f'{name}: {value}' for name, value in fields.items())
        row = next(row for row in monaco['items'] if row['sourceRoot']==root and row['body']==body)
        assert row['documentation'] == expected_doc
    for body,root in CONTROLS.items():assert items[root]['body']==body
    rows=list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding='utf-8'))));assert len(rows)==11530
    for root,(_,new) in CHANGES.items():assert [r['kanji'] for r in rows if r['source_root']==root]==[new]
    full,two=app.edition_download_data(CURRENT)
    assert hashlib.sha256(full).hexdigest()==source['current_csv_sha256']
    assert hashlib.sha256(two).hexdigest()==source['current_snippet_csv_sha256']
    assert app.build_mapping_index(app.read_assignment_csv(io.BytesIO(full)))==app.build_mapping_index(app.read_assignment_csv(io.BytesIO(two)))
    legacy,legacy_two=app.edition_download_data(OLD)
    assert hashlib.sha256(legacy).hexdigest()==app.EDITION_POLICY['fixed_csv_sha256']
    assert hashlib.sha256(legacy_two).hexdigest()==app.EDITION_POLICY['fixed_two_column_sha256']

def test_shared_composition_is_not_falsely_claimed_unique():
    # The new whole-root key takes priority over ost+rak; source segmentation is unchanged.
    for suffix in SUFFIXES:
        assert app.convert_kanji_esperanto_to_alphabet('骨架'+suffix,index(OLD))=='ostrak'+suffix
        assert app.convert_kanji_esperanto_to_alphabet('骨架'+suffix,index(CURRENT))=='armatur'+suffix

@pytest.mark.parametrize('edition',('current','legacy'))
@pytest.mark.parametrize('mode',('kanji','annotation'))
def test_standard_html_keeps_original_spelling_meanings_and_protected_text(edition,mode):
    annotations={'armatur':'骨組み・補強部材・接極子・極板','arund':'ダンチク属','donak':'ダンチク','androzac':'トチナイソウ属','armoraci':'セイヨウワサビ','diktamn':'ハクセン属'}
    pieces=[]
    for root,pair in CHANGES.items():
        body=pair[edition=='current']
        pieces.append((f'<ruby>{body}<rt>{root}</rt></ruby>' if mode=='kanji' else f'<ruby>{root}<rt>{annotations[root]}</rt></ruby>')+'o')
    content='  '+' '.join(pieces)+'<br>\n\tbruska piceo nervoza &lt;保護&gt; &amp;  '
    source=f'<!-- assignment-edition:{edition} signature:abcdef created-utc:2026-10-25T12:00:00Z -->\n<!DOCTYPE html>\n<html lang="ja"><head><meta charset="UTF-8"></head><body>\n<p class="text-M_M">\n{content}</p></body></html>'
    result=recover_standard_html(source,mode)
    assert result['text']=='  '+' '.join(r+'o' for r in CHANGES)+'\n\tbruska piceo nervoza <保護> &  '
    assert result['assignment_edition']==edition and result['ruby_count']==6

def test_custom_assignment_is_not_replaced_by_bundled_profile():
    frame=pd.DataFrame([('custom','草ᴬᴰ','0')],columns=['esperanto','kanji','priority'])
    records=app.effective_mapping_records('custom',frame)
    assert records==app.dataframe_to_mapping_records(frame)
    assert app.convert_kanji_esperanto_to_alphabet('草ᴬᴰo',app.build_mapping_index_cached(records))=='customo'
