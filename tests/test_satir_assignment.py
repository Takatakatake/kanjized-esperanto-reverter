"""Preserve pre-satir text explicitly; only the three satir sharing-group rows change."""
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
from test_seed_twelve import SEED_TWELVE_CASES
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
from test_anaerobi import ANAEROBI_NINE_CASES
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
import csv,hashlib,io,json
from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest
from test_free114 import reviewed, before_free114
import esperanto_converter as app
from build_reverter_dictionary_from_all_json import rows_from_all_json, current_rows_from_all_json
PROFILE='pre-satir-20261017'
CHANGES={'satir':('讽刺','讽'),'karikatur':('讽','讽ᴷ'),'sarkasm':('讽ˢ','讽ˢᴿ')}
CONTROLS={'精液':'sperm','精液ᶜ̂':'ĉur','精ˢ':'silf','精ˢᴵ':'spermati','种ˢᴿ':'sperm','嫁接':'greft','嫁妆':'dot','没收':'konfisk','君主':'monark','怀ᴺ':'nostalgi','瘤ᴼ':'onk','堡ᶠᴿ':'fortres','巧合':'koincid'}
def index(source):return app.build_mapping_index(app.load_dictionary_source(source))
@pytest.mark.parametrize('source',['pejvo-piv-20260620','legacy-minimal'])
def test_current_senses_ids_aliases_and_unapproved_roots(source):
    mapping=index(source)
    targets={'讽':'satir','讽刺':'satir','讽ᴷ':'karikatur','讽ˢᴿ':'sarkasm','讽ˢ':'sarkasm',**CONTROLS}
    for body,root in targets.items():
        for suffix in ('','o','oj','on','ojn','a','aj','ajn','e','i','as','ita','igi'):
            for ending in (suffix,suffix.upper()):assert app.convert_kanji_esperanto_to_alphabet(body+ending,mapping)==root+suffix
def test_snapshot_is_complete_and_changes_only_reviewed_rows():
    source=json.loads((app.ROOT/'data/current_dictionary_source.json').read_bytes())
    oldrows=list(csv.DictReader(io.StringIO(app.PRE_SATIR_20261017_CSV.read_text(encoding='utf-8'))))
    newrows=list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding='utf-8'))))
    assert len(oldrows)==10668 and len(newrows)==11536
    scope=set(CHANGES)|{'spermat','spermati','silf','spermatocit','spermatofit','spermatogenez','spermatozo','dot','greft','tualet'}
    scope |= ({'bedaŭr','raŭk','buf','lofi','aŭtomat','au^tomaci'}|({'mikrob','mikrobicid','mikrobologi','diafragm'}|({'tril','sfinks','alcion','alced'}|({'anksi'}|({'ŝtip','pensi','sankci'}|({'almenaŭ','forniks','karen','naŭz'}|({'armatur','arund','donak','androzac','armoraci','diktamn'}|({'letargi'}|({'madz','tribord'}|({'s^malc','sfeg','simuli'}|(({'klarion','stal','fuz','ligatur','eu^fori','sofism','hibisk','slum','mastik','ekspektor','kokle','arbitr','eklektik','kalejdoskop','streb','vind','steg','fotel','deprim','kompuls','langvor','setl','infest','frog','mitoz','kariokinez','ambl','spekulativ','invit','nefrit','vermic^el','pivot','piruet','admir','aprez','inteligent','inund','diluv','masaĝ','paŭz','gajn','sor','sakristi','sambuk','svarm','beton','ego','egoist','rekrut','grenat','ŝaŭm','ampol','kvorum','desegn','piktur','flan','aline','ekvator','halofit','deodar','duk','mug','izatis','klementin','hektar','dig','g^et','ĝet','korsak','hematit','kolokazi','kolokasi','orcin','grosulari','unci','fenikopter','polen','otari','pakiderm','polenolog','polenologi','polenoz','deism','deist','dodekaedr','kseroftalmi','metapsiki','pedofili','polifoni','polipodi','tripanosom','impertinent','supermarkt','manat','dugong','rosmar','universitat','boac','karibu','apotek','banjan','koriz','knot','farmaci','eksterm','kari','karton','kanin','tanka','tenis','antarkt','strob','miceli','bradip','robur','au^rikulari','futbal','negund','citron','pumili','labrusk','dafodil','kontralt','aplaŭd','satelit','licen','bibliotek','kastane','hipermetrop','kalson','streptopeli','malus','kolibr','unau^','mebl','gosipi','kupres','desmod','stakis','legend','tazet','makaon','turbot','uter','pirus','eklezi','uterit','karcin','ekv','pecaj','elektrod','teleskop','kiang','stratus','balot','bantam','vanes','pumik','kilometr','milimetr','pinastr','pipistrel','centimetr','mikoriz','ding','eglanteri','ocelot','skvaten','larici','pterop','valabi','filatel','filateli','instinkt','piĵam','molekul','martagon','tine','hospital','dioskore','sfing','akeronti','ah^eronti','atropos'} | {case[0] for case in (*MUSHROOM_CASES, *SIX_CASES, *DEC2_CASES, *DEC3_CASES, *DEC5_CASES, *DEC5_NINE_CASES, *SMILODONT_PARLAMENT_CASES, *TAKSODI_CASES, *KSESTOBI_CASES, *SORP_SIX_CASES, *ANTIFRAZ_THREE_CASES, *BIONT_FOUR_CASES, *GEOTRUP_CASES, *DROMI_CASES, *MUSSEL_CASES, *ANIMAL_CASES, *FLY_SPADE_CASES, *FILARIAL_FOSSIL_CASES, *HOLOSTE_ONKOCERK_CASES, *SKAFARK_CASES, *DEER_VINE_CASES, *ENGINEER_CASES, *TANG_CASES, *KREDIT_CASES, *AUDIO_CASES, *MEGATERI_CASES, *LATIR_CASES, *TERMOMETR_CASES, *REGUL_CASES, *VENADO_CASES, *GLACIER_CASES, *SEQUOIA_CASES, *GROUSE_CASES, *METER_CASES, *EPHEDRA_CASES, *ANTI_CASES, *POUCH_CASES, *ANTI_BIO_CASES, *LOGI_EIGHT_CASES, *GAZELLE_SEVEN_CASES, *INDICATION_NAUTICS_CASES, *ELEVEN_ROOTS_CASES, *WINGS_EIGHT_CASES, *AVIATION_SIX_CASES, *GRASS_NINE_CASES, *ANTI_SERIES_CASES, *PARTICLES_POACEAE_CASES, *ANAEROBI_NINE_CASES, *BONVOL_FIVE_CASES, *CHEMISTRY_TEN_CASES, *ORTOGRAFI_SEVEN_CASES, *ANTLION_FOUR_CASES, *RHINO_SIX_CASES, *KOKOLIT_FOUR_CASES, *TRAP_BASHO_CASES, *RESIN_IZ_CASES, *POD_OPTICS_CASES, *BUT_SIMPATI_CASES, *SEED_TWELVE_CASES, *FORMI_NINE_CASES, *CONDOR_CASES, *RAFLEZI_FIVE_CASES, *NAFT_CASES, *NINE_CASES, *DAFN_CASES, *LOGI_SEVEN_CASES, *HEIR_CASES, *INHERIT9_CASES, *SHORT16_CASES, *LENS17_CASES)} | {'ĥironekt','ant','metr','efedrin','pseŭdoefedrin'}|{'instig', 'karoten', 'psilofit', 'panak', 'pense', 'karot', 'pasiflor', 'ginseng', 'delic', 'delekt', 'elegi'})|{'agorafobi','fob','fobi','hidrofob','hidrofobi','ksenofob','ksenofobi','simptom','simptomologi','sozi'})))))))))))
    # This independent root was added after the snapshot. Remove its exact row
    # once, so a missing, changed, or duplicate entry still fails comparison.
    newrows.remove({
        'esperanto': 'anod', 'kanji': '阳ᴬ', 'priority': '0',
        'source_root': 'anod', 'source_line': '10471',
    })
    assert [r for r in oldrows if r['source_root'] not in scope]==[r for r in without_learner_rows(before_free114(newrows)) if r['source_root'] not in scope]
    profile=source['pre_satir_profile'];assert profile['id']==PROFILE
    assert profile['csv_sha256']=='ec6d04c11d3bee9fc2063342b73b884c1fc02819a736dc033f5b6e99e320f6c8'
    assert profile['snippet_csv_sha256']=='803a60e0b5b7017601378681876b30f15d926d4b2028694f116c009e0f7ec416'
    for name in ('csv','snippet_csv'):assert hashlib.sha256((app.ROOT/profile[name]).read_bytes()).hexdigest()==profile[name+'_sha256']
    old=index(PROFILE);now=index('pejvo-piv-20260620')
    assert old==app.build_mapping_index(app.read_assignment_csv(app.PRE_SATIR_SNIPPET_20261017_CSV))
    for r in oldrows:assert app.convert_kanji_esperanto_to_alphabet(r['kanji'],old)==r['esperanto']
    changes=[r['kanji'] for r in oldrows if r['source_root'] not in ({'bedaŭr','raŭk','buf','lofi','aŭtomat','au^tomaci'}|({'mikrob','mikrobicid','mikrobologi','diafragm'}|({'tril','sfinks','alcion','alced'}|({'anksi'}|({'ŝtip','pensi','sankci'}|({'almenaŭ','forniks','karen','naŭz'}|({'armatur','arund','donak','androzac','armoraci','diktamn'}|({'letargi'}|({'madz','tribord'}|({'s^malc','sfeg','simuli'}|(({'klarion','stal','fuz','ligatur','eu^fori','sofism','hibisk','slum','mastik','ekspektor','kokle','arbitr','eklektik','kalejdoskop','streb','vind','steg','fotel','deprim','kompuls','langvor','setl','infest','frog','mitoz','kariokinez','ambl','spekulativ','invit','nefrit','vermic^el','pivot','piruet','admir','aprez','inteligent','inund','diluv','masaĝ','paŭz','gajn','sor','sakristi','sambuk','svarm','beton','ego','egoist','rekrut','grenat','ŝaŭm','ampol','kvorum','desegn','piktur','flan','aline','ekvator','halofit','deodar','duk','mug','izatis','klementin','hektar','dig','g^et','ĝet','korsak','hematit','kolokazi','kolokasi','orcin','grosulari','unci','fenikopter','polen','otari','pakiderm','polenolog','polenologi','polenoz','deism','deist','dodekaedr','kseroftalmi','metapsiki','pedofili','polifoni','polipodi','tripanosom','impertinent','supermarkt','manat','dugong','rosmar','universitat','boac','karibu','apotek','banjan','koriz','knot','farmaci','eksterm','kari','karton','kanin','tanka','tenis','antarkt','strob','miceli','bradip','robur','au^rikulari','futbal','negund','citron','pumili','labrusk','dafodil','kontralt','aplaŭd','satelit','licen','bibliotek','kastane','hipermetrop','kalson','streptopeli','malus','kolibr','unau^','mebl','gosipi','kupres','desmod','stakis','legend','tazet','makaon','turbot','uter','pirus','eklezi','uterit','karcin','ekv','pecaj','elektrod','teleskop','kiang','stratus','balot','bantam','vanes','pumik','kilometr','milimetr','pinastr','pipistrel','centimetr','mikoriz','ding','eglanteri','ocelot','skvaten','larici','pterop','valabi','filatel','filateli','instinkt','piĵam','molekul','martagon','tine','hospital','dioskore','sfing','akeronti','ah^eronti','atropos'} | {case[0] for case in (*MUSHROOM_CASES, *SIX_CASES, *DEC2_CASES, *DEC3_CASES, *DEC5_CASES, *DEC5_NINE_CASES, *SMILODONT_PARLAMENT_CASES, *TAKSODI_CASES, *KSESTOBI_CASES, *SORP_SIX_CASES, *ANTIFRAZ_THREE_CASES, *BIONT_FOUR_CASES, *GEOTRUP_CASES, *DROMI_CASES, *MUSSEL_CASES, *ANIMAL_CASES, *FLY_SPADE_CASES, *FILARIAL_FOSSIL_CASES, *HOLOSTE_ONKOCERK_CASES, *SKAFARK_CASES, *DEER_VINE_CASES, *ENGINEER_CASES, *TANG_CASES, *KREDIT_CASES, *AUDIO_CASES, *MEGATERI_CASES, *LATIR_CASES, *TERMOMETR_CASES, *REGUL_CASES, *VENADO_CASES, *GLACIER_CASES, *SEQUOIA_CASES, *GROUSE_CASES, *METER_CASES, *EPHEDRA_CASES, *ANTI_CASES, *POUCH_CASES, *ANTI_BIO_CASES, *LOGI_EIGHT_CASES, *GAZELLE_SEVEN_CASES, *INDICATION_NAUTICS_CASES, *ELEVEN_ROOTS_CASES, *WINGS_EIGHT_CASES, *AVIATION_SIX_CASES, *GRASS_NINE_CASES, *ANTI_SERIES_CASES, *PARTICLES_POACEAE_CASES, *ANAEROBI_NINE_CASES, *BONVOL_FIVE_CASES, *CHEMISTRY_TEN_CASES, *ORTOGRAFI_SEVEN_CASES, *ANTLION_FOUR_CASES, *RHINO_SIX_CASES, *KOKOLIT_FOUR_CASES, *TRAP_BASHO_CASES, *RESIN_IZ_CASES, *POD_OPTICS_CASES, *BUT_SIMPATI_CASES, *SEED_TWELVE_CASES, *FORMI_NINE_CASES, *CONDOR_CASES, *RAFLEZI_FIVE_CASES, *NAFT_CASES, *NINE_CASES, *DAFN_CASES, *LOGI_SEVEN_CASES, *HEIR_CASES, *INHERIT9_CASES, *SHORT16_CASES, *LENS17_CASES)} | {'ĥironekt','ant','metr','efedrin','pseŭdoefedrin'}|{'instig', 'karoten', 'psilofit', 'panak', 'pense', 'karot', 'pasiflor', 'ginseng', 'delic', 'delekt', 'elegi'})|{'agorafobi','fob','fobi','hidrofob','hidrofobi','ksenofob','ksenofobi','simptom','simptomologi','sozi'}))))))))))) and app.convert_kanji_esperanto_to_alphabet(r['kanji'],now)!=reviewed(app.CURRENT_INVERSE_SOURCE_ID, r['kanji'], r['esperanto'])]
    assert set(changes)=={'讽','精ˢ','妆', '照'}
    assert app.convert_kanji_esperanto_to_alphabet('照o', old) == 'fotografo'
    assert app.convert_kanji_esperanto_to_alphabet('鱼ᴬᴷo', old) == 'akantiaso'
    assert app.convert_kanji_esperanto_to_alphabet('鱼ᴬᴷo 鲨ᴬo', now) == 'arkiteŭto akantiaso'
    assert app.convert_kanji_esperanto_to_alphabet('照o 照ᴵo 拍记ᴳo', now) == 'ilumino ilumino fotografo'
    assert app.convert_kanji_esperanto_to_alphabet('讽o 讽刺o 讽ˢo 精液o 精液ᶜ̂o 精ˢo',old)=='karikaturo satiro sarkasmo spermo ĉuro spermato'
    assert app.convert_kanji_esperanto_to_alphabet('怀ᴺo 瘤ᴼo 堡ᶠᴿo',old)=='nostalgio onko fortreso'
def test_safe_aliases_cannot_overwrite_owners_and_bare_feng_has_one_owner():
    for root,old,new in [('satir','讽刺','讽'),('sarkasm','讽ˢ','讽ˢᴿ')]:
        with pytest.raises(ValueError,match='conflicts with another root'):rows_from_all_json({'items':[{'sourceRoot':root,'body':new},{'sourceRoot':'other','body':old}]})
    data=json.loads((app.ROOT/'data/monaco_source_20261017.json').read_bytes());source=json.loads((app.ROOT/'data/current_dictionary_source.json').read_bytes())
    rows=current_rows_from_all_json(data);assert len(data['items'])==source['current_item_count']==10639 and len(rows)==source['current_csv_count']==11536
    assert [(r['kanji'],r['esperanto']) for r in rows if r['kanji']=='讽']==[('讽','satir')]
    assert '讽' not in source['reverse_only_aliases']
    assert [r['body'] for r in data['items'] if r['sourceRoot']=='spermatozo']==['精子ˢᶻ']
    assert hashlib.sha256((app.ROOT/'data/satir-assignment-20261017.json').read_bytes()).hexdigest()==source['satir_assignment_manifest_sha256']
def test_archived_profile_remains_available_but_is_not_a_visible_edition():
    assert 'pre-satir-20261017' in app.DICTIONARY_SOURCES
    assert 'pre-satir-20261017' not in app.dictionary_options()
    mapping=app.build_mapping_index(app.load_dictionary_source('pre-satir-20261017'))
    assert app.convert_kanji_esperanto_to_alphabet('讽o 讽刺o 讽ˢo',mapping)=='karikaturo satiro sarkasmo'
