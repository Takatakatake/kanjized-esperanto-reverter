"""Reviewed component identifiers, preserved old profiles, and boundary collisions."""
from test_mushroom_assignments import CASES as MUSHROOM_CASES
from test_six_and_anticiklon_assignments import CASES as SIX_CASES
from test_veter_palms_assignments import CASES as DEC2_CASES
from test_kalosom_cimbopogon_spalir import CASES as DEC3_CASES
from test_harpal_spatang_tortrik import CASES as DEC5_CASES
from test_beetles_orangutans_temperament import CASES as DEC5_NINE_CASES
from test_smilodont_parlament import CASES as SMILODONT_PARLAMENT_CASES
from test_taksodi import CASES as TAKSODI_CASES
from test_ksestobi import CASES as KSESTOBI_CASES
from test_sorp_six import CASES as SORP_SIX_CASES
from test_antifraz_three import CASES as ANTIFRAZ_THREE_CASES
from test_biont_four import CASES as BIONT_FOUR_CASES, without_learner_rows
from test_geotrup_izo import GEOTRUP_CASES
from test_dromi_triceratop import DROMI_CASES
from test_muskarden_anodont import MUSSEL_CASES
from test_lens17 import LENS17_CASES
from test_short16 import SHORT16_CASES
from test_inherit9 import INHERIT9_CASES
from test_heir import HEIR_CASES
from test_logi_seven import LOGI_SEVEN_CASES
from test_dafn import DAFN_CASES
from test_nine_roots import NINE_CASES
from test_naft import NAFT_CASES
from test_raflezi_five import RAFLEZI_FIVE_CASES
from test_condor import CONDOR_CASES
from test_formi_nine import FORMI_NINE_CASES
from test_seed_twelve import SEED_TWELVE_CASES, RESTORED_TREES
from test_but_simpati import BUT_SIMPATI_CASES
from test_pod_optics import POD_OPTICS_CASES
from test_resin_iz import RESIN_IZ_CASES
from test_trap_basho import TRAP_BASHO_CASES
from test_kokolit_four import KOKOLIT_FOUR_CASES
from test_rhino_six import RHINO_SIX_CASES
from test_antlion_four import ANTLION_FOUR_CASES
from test_ortografi_seven import ORTOGRAFI_SEVEN_CASES
from test_chemistry_ten import CHEMISTRY_TEN_CASES
from test_bonvol_five import BONVOL_FIVE_CASES
from test_anaerobi import ANAEROBI_NINE_CASES, LINKED as ANAEROBI_LINKED
from test_particles_poaceae import PARTICLES_POACEAE_CASES
from test_anti_series import ANTI_SERIES_CASES, LINKED as ANTI_SERIES_LINKED
from test_grass_nine import GRASS_NINE_CASES
from test_aviation_six import AVIATION_SIX_CASES, LINKED as AVIATION_LINKED
from test_wings_eight import WINGS_EIGHT_CASES
from test_eleven_roots import ELEVEN_ROOTS_CASES
from test_indication_nautics import INDICATION_NAUTICS_CASES
from test_gazelle_seven import GAZELLE_SEVEN_CASES
from test_logi_eight import LOGI_EIGHT_CASES
from test_anti_bio import ANTI_BIO_CASES
from test_pouch import POUCH_CASES
from test_anti import ANTI_CASES
from test_ephedra import EPHEDRA_CASES
from test_meter import METER_CASES
from test_grouse import GROUSE_CASES
from test_sequoia import SEQUOIA_CASES
from test_glacier import GLACIER_CASES
from test_venado import VENADO_CASES
from test_regul import REGUL_CASES
from test_termometr import TERMOMETR_CASES
from test_latir import LATIR_CASES
from test_megateri import MEGATERI_CASES
from test_kredit_audio import AUDIO_CASES
from test_kredit_trilobit import KREDIT_CASES
from test_tang_anti import TANG_CASES
from test_engineer_saccharide import ENGINEER_CASES
from test_deer_vine import DEER_VINE_CASES
from test_skafark import SKAFARK_CASES
from test_holoste_onkocerk import HOLOSTE_ONKOCERK_CASES
from test_vukeri_paleont import FILARIAL_FOSSIL_CASES
from test_spat_cece_glosin import FLY_SPADE_CASES
from test_serval_pudu_ojstr_anod import ANIMAL_CASES
import csv
import hashlib
import json
from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest
from test_free114 import before_free114
import esperanto_converter as app
from build_reverter_dictionary_from_all_json import to_unicode_esperanto_root

MANIFEST=json.loads((app.ROOT/'data/mirror-identifiers-20261017.json').read_text(encoding='utf-8'))
# Later reviewed body; retain the original mirror ledger and its internal LG identifier.
LATER_CURRENT_BODIES = {'hermafrodit': '两性', 'mikrobologi': '微生物学ᴸᴳ', 'agorafobi':'场ᴬ怕ᶠ', 'hidrofobi':'水ᴴ怕ᶠ', 'ksenofobi':'外ᴷˢ怕ᶠ', 'hidrofob':'水ᴴ怕ᶠᴼ', 'ksenofob':'外ᴷˢ怕ᶠᴼ', 'simptomologi':'症学ᴸᴳ'}


def index(source):
    return app.build_mapping_index(app.load_dictionary_source(source))


def rows(path):
    with path.open(encoding='utf-8',newline='') as handle:return list(csv.DictReader(handle))


def test_legacy_bytes_and_exact_reviewed_scope():
    assert hashlib.sha256(app.PRE_MIRROR_20261017_CSV.read_bytes()).hexdigest()==MANIFEST['previous_csv_sha256']
    old=rows(app.PRE_MIRROR_20261017_CSV);new=rows(app.PEJVO_PIV_20260620_CSV)
    targets={r['root'] for r in MANIFEST['changes']}
    targets.add('anod')
    targets.update({'stafilokok','psitak','uv','limon','limonad','uve','uveit','observatori','risort','anc^','lantern','lubrik','protez','ranc','krep','difrakt','mortez','meger','sutur','fraj','nostalgi','onk','fortres','onkogen','onkologi','satir','karikatur','sarkasm','spermat','spermati','silf','spermatocit','spermatofit','spermatogenez','spermatozo','dot','greft','tualet'})  # later approved changes have separate tests
    targets.update(({'bedaŭr','raŭk','buf','lofi','aŭtomat','au^tomaci'}|({'mikrob','mikrobicid','mikrobologi','diafragm'}|({'tril','sfinks','alcion','alced'}|({'anksi'}|({'ŝtip','pensi','sankci'}|({'almenaŭ','forniks','karen','naŭz'}|({'armatur','arund','donak','androzac','armoraci','diktamn'}|({'letargi'}|({'madz','tribord'}|({'s^malc','sfeg','simuli'}|(({'klarion','stal','fuz','ligatur','eu^fori','sofism','hibisk','slum','mastik','ekspektor','kokle','arbitr','eklektik','kalejdoskop','streb','vind','steg','fotel','deprim','kompuls','langvor','setl','infest','frog','mitoz','kariokinez','ambl','spekulativ','invit','nefrit','vermic^el','pivot','piruet','admir','aprez','inteligent','inund','diluv','masaĝ','paŭz','gajn','sor','sakristi','sambuk','svarm','beton','ego','egoist','rekrut','grenat','ŝaŭm','ampol','kvorum','desegn','piktur','flan','aline','ekvator','halofit','deodar','duk','mug','izatis','klementin','hektar','dig','g^et','ĝet','korsak','hematit','kolokazi','kolokasi','orcin','grosulari','unci','fenikopter','polen','otari','pakiderm','polenolog','polenologi','polenoz','deism','deist','dodekaedr','kseroftalmi','metapsiki','pedofili','polifoni','polipodi','tripanosom','impertinent','supermarkt','manat','dugong','rosmar','universitat','boac','karibu','apotek','banjan','koriz','knot','farmaci','eksterm','kari','karton','kanin','tanka','tenis','antarkt','strob','miceli','bradip','robur','au^rikulari','futbal','negund','citron','pumili','labrusk','dafodil','kontralt','aplaŭd','satelit','licen','bibliotek','kastane','hipermetrop','kalson','streptopeli','malus','kolibr','unau^','mebl','gosipi','kupres','desmod','stakis','legend','tazet','makaon','turbot','uter','pirus','eklezi','uterit','karcin','ekv','pecaj','elektrod','teleskop','kiang','stratus','balot','bantam','vanes','pumik','kilometr','milimetr','pinastr','pipistrel','centimetr','mikoriz','ding','eglanteri','ocelot','skvaten','larici','pterop','valabi','filatel','filateli','instinkt','piĵam','molekul','martagon','tine','hospital','dioskore','sfing','akeronti','ah^eronti','atropos'} | {case[0] for case in (*MUSHROOM_CASES, *SIX_CASES, *DEC2_CASES, *DEC3_CASES, *DEC5_CASES, *DEC5_NINE_CASES, *SMILODONT_PARLAMENT_CASES, *TAKSODI_CASES, *KSESTOBI_CASES, *SORP_SIX_CASES, *ANTIFRAZ_THREE_CASES, *BIONT_FOUR_CASES, *GEOTRUP_CASES, *DROMI_CASES, *MUSSEL_CASES, *ANIMAL_CASES, *FLY_SPADE_CASES, *FILARIAL_FOSSIL_CASES, *HOLOSTE_ONKOCERK_CASES, *SKAFARK_CASES, *DEER_VINE_CASES, *ENGINEER_CASES, *TANG_CASES, *KREDIT_CASES, *AUDIO_CASES, *MEGATERI_CASES, *LATIR_CASES, *TERMOMETR_CASES, *REGUL_CASES, *VENADO_CASES, *GLACIER_CASES, *SEQUOIA_CASES, *GROUSE_CASES, *METER_CASES, *EPHEDRA_CASES, *ANTI_CASES, *POUCH_CASES, *ANTI_BIO_CASES, *LOGI_EIGHT_CASES, *GAZELLE_SEVEN_CASES, *INDICATION_NAUTICS_CASES, *ELEVEN_ROOTS_CASES, *WINGS_EIGHT_CASES, *AVIATION_SIX_CASES, *GRASS_NINE_CASES, *ANTI_SERIES_CASES, *PARTICLES_POACEAE_CASES, *ANAEROBI_NINE_CASES, *BONVOL_FIVE_CASES, *CHEMISTRY_TEN_CASES, *ORTOGRAFI_SEVEN_CASES, *ANTLION_FOUR_CASES, *RHINO_SIX_CASES, *KOKOLIT_FOUR_CASES, *TRAP_BASHO_CASES, *RESIN_IZ_CASES, *POD_OPTICS_CASES, *BUT_SIMPATI_CASES, *SEED_TWELVE_CASES, *FORMI_NINE_CASES, *CONDOR_CASES, *RAFLEZI_FIVE_CASES, *NAFT_CASES, *NINE_CASES, *DAFN_CASES, *LOGI_SEVEN_CASES, *HEIR_CASES, *INHERIT9_CASES, *SHORT16_CASES, *LENS17_CASES)} | {'ĥironekt','ant','metr','efedrin','pseŭdoefedrin'}|{'instig', 'karoten', 'psilofit', 'panak', 'pense', 'karot', 'pasiflor', 'ginseng', 'delic', 'delekt', 'elegi'})|{'agorafobi','fob','fobi','hidrofob','hidrofobi','ksenofob','ksenofobi','simptom','simptomologi','sozi'}))))))))))))  # six-assignment behavior has a separate exhaustive test
    approved_rows = {case[2]: case[0] for case in BIONT_FOUR_CASES}
    assert len(approved_rows) == 4
    assert {r['kanji']: r['esperanto'] for r in new if r['kanji'] in approved_rows} == approved_rows
    # All 10,933 prior inverse keys keep the same Esperanto owner. This digest
    # is from the preceding public edition, with ordering independent of CSV priorities.
    added_keys = set(approved_rows) | {"蚁i盐ᴬ", "蚁i基ᴵ", "形i盐ᴬ", "a气候化", "鼻ᴿo角", "耳猫头鹰"} | {row[2] for row in LENS17_CASES} | {row[2] for row in SHORT16_CASES} | {row[2] for row in INHERIT9_CASES} | {row[2] for row in HEIR_CASES} | {row[2] for row in LOGI_SEVEN_CASES} | {row[2] for row in DAFN_CASES} | {row[2] for row in NINE_CASES} | {row[2] for row in NAFT_CASES} | {row[2] for row in RAFLEZI_FIVE_CASES} | {row[2] for row in CONDOR_CASES} | {row[2] for row in FORMI_NINE_CASES} | {new for root, _, new in SEED_TWELVE_CASES if root not in RESTORED_TREES} | {row[2] for row in BUT_SIMPATI_CASES} | {row[2] for row in POD_OPTICS_CASES} | {row[2] for row in RESIN_IZ_CASES} | {row[2] for row in TRAP_BASHO_CASES} | {row[2] for row in KOKOLIT_FOUR_CASES} | {row[2] for row in RHINO_SIX_CASES} | {row[2] for row in ANTLION_FOUR_CASES} | {row[2] for row in ORTOGRAFI_SEVEN_CASES} | {row[2] for row in CHEMISTRY_TEN_CASES} | {row[2] for row in BONVOL_FIVE_CASES} | set(ANAEROBI_LINKED) | {row[2] for row in ANAEROBI_NINE_CASES} | {row[2] for row in PARTICLES_POACEAE_CASES} | set(ANTI_SERIES_LINKED) | {row[2] for row in ANTI_SERIES_CASES} | {row[2] for row in GRASS_NINE_CASES} | set(AVIATION_LINKED) | {row[2] for row in AVIATION_SIX_CASES} | {row[2] for row in WINGS_EIGHT_CASES} | {row[2] for row in ELEVEN_ROOTS_CASES} | {row[2] for row in INDICATION_NAUTICS_CASES} | {row[2] for row in GAZELLE_SEVEN_CASES} | {row[2] for row in LOGI_EIGHT_CASES} | {row[2] for row in ANTI_BIO_CASES} | {row[2] for row in POUCH_CASES} | {row[2] for row in ANTI_CASES} | {'麻黄碱ᴵ', '伪ᴾ麻黄碱ᴵ'} | {row[2] for row in EPHEDRA_CASES} | {row[2] for row in METER_CASES} | {row[2] for row in GROUSE_CASES} | {'中o石ᴸᵀ纪'} | {row[2] for row in SEQUOIA_CASES} | {row[2] for row in GLACIER_CASES} | {row[2] for row in VENADO_CASES} | {row[2] for row in REGUL_CASES} | {row[2] for row in TERMOMETR_CASES} | {row[2] for row in LATIR_CASES} | {row[2] for row in MEGATERI_CASES} | {row[2] for row in AUDIO_CASES} | {row[2] for row in KREDIT_CASES} | {row[2] for row in TANG_CASES} | {'反ᴬ中ᴺᴱ子ᴼ', '反ᴬ中子ᴺ', '反ᴬ质ᴹ','技师','蔗子','鹿ᴹ','鹿ᴳ','鹿ᴮᴸ','蔓ᴮ','二ᴰᴷ切ᵀᴼ','赤贝','全ᴴ骨','丝虫ᴼ','古学ᴾ','古学家ᴾ','丝虫ⱽ','古ᴾ在ᴼ','古ᴾ在ᴼ学家','古ᴾ在ᴼ学ᴸᴳ','锹', '蝇ᶜ', '蝇ᴳ', '猫ˢ', '鹿ᴾ', '蝇ᴼ', '阳ᴬ', '睡鼠ᴹ', '蚌ᴬ', '蟹ᴰ', '三角龙', '甲ᴳ', '等丙基', '异ᴵ丙基', '等ᴵ丙基', '异丙基'}
    prior_owners = {r['kanji']: r['esperanto'] for r in before_free114(new) if r['kanji'] not in added_keys}
    assert {r['kanji']: r['esperanto'] for r in new if r['kanji'] in {'三角', '野鸡'}} == {'野鸡': 'bonazi'}
    # Reconstruct the previous owners solely for the unchanged historical digest.
    prior_owners.update({'拼': 'ortografi', '三角': 'trigonometri', '野鸡': 'tetra'})
    assert len(prior_owners) == 10933
    packed = json.dumps(prior_owners, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    assert hashlib.sha256(packed).hexdigest() == '51f280e434283e6caef3d529c63f35ceab8558521a2badb50e24c09f72443691'
    assert len(old)==10642 and len(new)==MANIFEST['current_csv_count']+824
    assert [r for r in old if r['source_root'] not in targets]==[r for r in without_learner_rows(before_free114(new)) if r['source_root'] not in targets]
    assert index('legacy-minimal')==index('pejvo-piv-20260620')
    byroot={}
    for r in new:byroot.setdefault(r['source_root'],set()).add(r['kanji'])
    for change in MANIFEST['changes']:
        assert LATER_CURRENT_BODIES.get(change['root'], change['current']) in byroot[change['root']]
        # Two legacy exports plus the later, explicitly reinstated canonical 两性.
        if change['old'] != change['current']:
            approved_owner = {'古学ᴾ': 'paleontologi', '古学家ᴾ': 'paleontolog', '两性': 'hermafrodit'}.get(change['old'])
            assert (change['old'] in byroot[change['root']]) == (approved_owner == change['root'])


@pytest.mark.parametrize('source',['pejvo-piv-20260620','legacy-minimal'])
def test_every_reviewed_whole_root_reverts(source):
    mapping=index(source)
    for change in MANIFEST['changes']:
        assert app.convert_kanji_esperanto_to_alphabet(LATER_CURRENT_BODIES.get(change['root'], change['current']),mapping)==to_unicode_esperanto_root(change['root'])


def test_all_previous_rows_are_readable_in_the_explicit_legacy_profile():
    mapping=index('pre-mirror-20261017')
    for r in rows(app.PRE_MIRROR_20261017_CSV):
        assert app.convert_kanji_esperanto_to_alphabet(r['kanji'],mapping)==r['esperanto']


@pytest.mark.parametrize('ending',['','o','oj','on','ojn','a','aj','an','ajn','e','i','as','ita'])
def test_internal_and_whole_identifiers_are_not_consumed_as_other_roots(ending):
    current=index('pejvo-piv-20260620');legacy=index('pre-mirror-20261017')
    changes={r['root']:r for r in MANIFEST['changes'] if r['type']!='sep'}
    for root in ('testikit','orkidit','metapsiki','pedofili','polifoni','kseroftalmi','polipodi','endoskop','endoskopi','mikroskop','mikroskopi','tensimetr','tensiometr','dodekaedr'):
        for suffix in (ending,ending.upper()):
            assert app.convert_kanji_esperanto_to_alphabet(changes[root]['current']+suffix,current)==root+ending
            if changes[root]['old_monaco_body'] is not None:
                assert app.convert_kanji_esperanto_to_alphabet(changes[root]['old']+suffix,legacy)==root+ending


def test_bare_sequences_restore_the_current_root_owner():
    mapping=index('pejvo-piv-20260620')
    # Apply the current single-root policy even when an older compound ends in i.
    pairs={'超ᴹ心ᴾˢa': 'metapsikia', '超ᴹ心ᴾˢio': 'metapsikio', '童ᴾ爱ᶠio': 'pedofilio', '多ᴾ声ᶠᴼia': 'polifonia', '多ᴾ声ᶠᴼio': 'polifonio', '干ᴷ目ᴼᶠio': 'kseroftalmio', '多ᴾ足ᴾᴼio': 'polipodio', '内ᴱᴰ镜ˢᴷo': 'endoskopo', '微镜ˢᴷo': 'mikroskopo'}
    for surface,expected in pairs.items():
        assert app.convert_kanji_esperanto_to_alphabet(surface,mapping)==expected
        assert app.convert_kanji_esperanto_to_alphabet(' '+surface+' '+surface+' ',mapping)==' '+expected+' '+expected+' '
    # Existing retained aliases and unrelated earlier decisions.
    assert app.convert_kanji_esperanto_to_alphabet('放i 放ᴱo 菠o 菠蜜o 优先o 鸵o 协同o 榄o 椭圆a 椭圆ᴱo',mapping)=='lasi emancipo ananaso jakvo prioritato struto sinergio olivo ovala elipso'


def test_secondary_whole_identifiers_are_preserved_to_avoid_new_homographs():
    for source in ('pejvo-piv-20260620','pre-mirror-20261017'):
        mapping=index(source)
        assert app.convert_kanji_esperanto_to_alphabet('原兽ᵀo 神主义ᴰo 神家ᴰo',mapping)=='tripanosomo deismo deisto'
    assert app.convert_kanji_esperanto_to_alphabet('十二面ᴱᴰo',index('pejvo-piv-20260620'))=='dodekaedro'


def test_archived_profile_remains_available_but_is_not_a_visible_edition():
    assert 'pre-mirror-20261017' in app.DICTIONARY_SOURCES
    assert 'pre-mirror-20261017' not in app.dictionary_options()
    mapping=app.build_mapping_index(app.load_dictionary_source('pre-mirror-20261017'))
    assert app.convert_kanji_esperanto_to_alphabet('丸炎ᵀo 丸炎o',mapping)=='testikito orkidito'
