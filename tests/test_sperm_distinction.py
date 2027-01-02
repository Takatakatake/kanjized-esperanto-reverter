"""Approved sperm distinction and explicit old-text version."""
import csv,hashlib,io,json
from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest
from test_free114 import reviewed
import esperanto_converter as app
from assignment_history_rows import rows_outside_verified_changes
from test_tazet_eklezi_assignments import CASES as NOV28_CHANGES
from test_karcin_pecaj_assignments import CASES as NOV29_CHANGES
from test_teleskop_pumik_assignments import CASES as NOV29_ELEVEN
from test_centimetr_mikoriz_ding_assignments import CASES as NOV29_THREE
from test_rose_bat_pine_eight_assignments import CASES as NOV29_ROSE
from test_instinkt_moth_eleven_assignments import CASES as NOV29_MOTH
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
from test_geotrup_izo import GEOTRUP_CASES, rows_outside_restored_isopropyl
from test_dromi_triceratop import DROMI_CASES
from test_muskarden_anodont import MUSSEL_CASES
from test_logi_eight import before_logi_eight
from test_anti_bio import before_anti_bio
from test_pouch import before_pouch
from test_anti import before_anti
from test_ephedra import before_ephedra
from test_meter import before_meter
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
from test_vukeri_paleont import ARCHIVED_PALEONT_FORMS, FILARIAL_FOSSIL_CASES
from test_spat_cece_glosin import FLY_SPADE_CASES
from test_serval_pudu_ojstr_anod import ANIMAL_CASES, without_new_anode
from build_reverter_dictionary_from_all_json import rows_from_all_json, current_rows_from_all_json
PROFILE='pre-sperm-distinction-20261018'
CHANGES={'spermat':('精ˢ','精子'),'spermati':('精ˢᴵ','精子ˢᴵ'),'silf':('精ˢᴸ','精ˢ'),'spermatocit':('精ˢ胞ᶜᴵ','精子胞ᶜᴵ'),'spermatofit':('精ˢ植ᶠ','精子植ᶠ'),'spermatogenez':('精ˢ源ᴳ','精子源ᴳ'),'spermatozo':(None,'精子ˢᶻ')}
CONTROLS={'精液':'sperm','精液ᶜ̂':'ĉur','种ˢᴿ':'sperm','讽':'satir','讽ᴷ':'karikatur','讽ˢᴿ':'sarkasm','嫁接':'greft','嫁妆':'dot','没收':'konfisk','君主':'monark','怀ᴺ':'nostalgi','瘤ᴼ':'onk','堡ᶠᴿ':'fortres','巧合':'koincid'}
def index(source):return app.build_mapping_index(app.load_dictionary_source(source))
@pytest.mark.parametrize('source',['pejvo-piv-20260620','legacy-minimal'])
def test_current_ids_safe_old_aliases_and_preserved_roots(source):
 mapping=index(source)
 targets={body:root for root,(old,body) in CHANGES.items()}
 targets.update({old:root for root,(old,new) in CHANGES.items() if old and root!='spermat'})
 targets.update(CONTROLS)
 for body,root in targets.items():
  for ending in ('','o','oj','on','ojn','a','aj','an','ajn','e','i','as','ita','igi'):
   for suffix in (ending,ending.upper()):assert app.convert_kanji_esperanto_to_alphabet(body+suffix,mapping)==root+ending
def test_complete_snapshot_and_approved_scope():
 source=json.loads((app.ROOT/'data/current_dictionary_source.json').read_bytes())
 oldrows=list(csv.DictReader(io.StringIO(app.PRE_SPERM_DISTINCTION_20261018_CSV.read_text(encoding='utf-8'))))
 newrows=list(csv.DictReader(io.StringIO(app.PEJVO_PIV_20260620_CSV.read_text(encoding='utf-8'))))
 assert len(oldrows)==10670 and len(newrows)==11538
 previous_other_rows, current_other_rows = rows_outside_verified_changes(oldrows, before_meter(before_ephedra(before_anti(before_pouch(before_anti_bio(before_logi_eight(newrows)))))), NOV28_CHANGES, '20261128')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, NOV29_CHANGES, '20261129')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, [c for c in NOV29_ELEVEN if c[0] != 'stratus'], '20261129')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, NOV29_THREE, '20261129')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, NOV29_ROSE, '20261129')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, NOV29_MOTH, '20261129')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, MUSHROOM_CASES, '20261201')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, SIX_CASES, '20261201')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, [c for c in DEC2_CASES if c[0] != 'stratus'], '20261202')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, DEC3_CASES, '20261203')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, DEC5_CASES, '20261205')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, DEC5_NINE_CASES, '20261205')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, SMILODONT_PARLAMENT_CASES, '20261205')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, TAKSODI_CASES, '20261205')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, KSESTOBI_CASES, '20261206')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, SORP_SIX_CASES, '20261206')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, ANTIFRAZ_THREE_CASES, '20261206')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, without_learner_rows(current_other_rows, before_anti_series=True), [c for c in BIONT_FOUR_CASES if c[0] != 'izopropil'], '20261206')
 previous_other_rows, current_other_rows = rows_outside_restored_isopropyl(previous_other_rows, current_other_rows)
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, GEOTRUP_CASES, '20261206')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, DROMI_CASES, '20261207')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, MUSSEL_CASES, '20261211')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, ANIMAL_CASES, '20261211')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, FLY_SPADE_CASES, '20261211')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, FILARIAL_FOSSIL_CASES, '20261212', archived=ARCHIVED_PALEONT_FORMS)
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, HOLOSTE_ONKOCERK_CASES, '20261212')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, SKAFARK_CASES, '20261212')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, DEER_VINE_CASES, '20261212')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, ENGINEER_CASES, '20261212')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, TANG_CASES, '20261212')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, KREDIT_CASES, '20261213')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, AUDIO_CASES, '20261213')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, MEGATERI_CASES, '20261213')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, LATIR_CASES, '20261213')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, TERMOMETR_CASES, '20261213')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, REGUL_CASES, '20261213')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, VENADO_CASES, '20261213')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, GLACIER_CASES, '20261213')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, SEQUOIA_CASES, '20261213')
 previous_other_rows, current_other_rows = rows_outside_verified_changes(previous_other_rows, current_other_rows, GROUSE_CASES, '20261214', {'中o石ᴸᵀ纪': 'mezolitik'})
 current_other_rows = without_new_anode(previous_other_rows, current_other_rows)
 old_stratus = [r for r in previous_other_rows if r['source_root'] == 'stratus']
 assert len(old_stratus) == 1 and old_stratus[0]['kanji'] == '层ˢ'
 assert [r for r in current_other_rows if r['source_root'] == 'stratus'] == [old_stratus[0], dict(old_stratus[0], kanji='层云', source_line='reverse-alias:20261202')]
 previous_other_rows = [r for r in previous_other_rows if r['source_root'] != 'stratus']
 current_other_rows = [r for r in current_other_rows if r['source_root'] != 'stratus']
 assert [r for r in previous_other_rows if r['source_root'] not in (set(CHANGES)|{'dot','greft','tualet'}|({'bedaŭr','raŭk','buf','lofi','aŭtomat','au^tomaci'}|({'mikrob','mikrobicid','mikrobologi','diafragm'}|({'tril','sfinks','alcion','alced'}|({'anksi'}|({'ŝtip','pensi','sankci'}|({'almenaŭ','forniks','karen','naŭz'}|({'armatur','arund','donak','androzac','armoraci','diktamn'}|({'letargi'}|({'madz','tribord'}|({'s^malc','sfeg','simuli'}|(({'klarion','stal','fuz','ligatur','eu^fori','sofism','hibisk','slum','mastik','ekspektor','kokle','arbitr','eklektik','kalejdoskop','streb','vind','steg','fotel','deprim','kompuls','langvor','setl','infest','frog','mitoz','kariokinez','ambl','spekulativ','invit','nefrit','vermic^el','pivot','piruet','admir','aprez','inteligent','inund','diluv','masaĝ','paŭz','gajn','sor','sakristi','sambuk','svarm','beton','ego','egoist','rekrut','grenat','ŝaŭm','ampol','kvorum','desegn','piktur','flan','aline','ekvator','halofit','deodar','duk','mug','izatis','klementin','hektar','dig','g^et','ĝet','korsak','hematit','kolokazi','kolokasi','orcin','grosulari','unci','fenikopter','polen','otari','pakiderm','polenolog','polenologi','polenoz','deism','deist','dodekaedr','kseroftalmi','metapsiki','pedofili','polifoni','polipodi','tripanosom','impertinent','supermarkt','manat','dugong','rosmar','universitat','boac','karibu','apotek','banjan','koriz','knot','farmaci','eksterm','kari','karton','kanin','tanka','tenis','antarkt','strob','miceli','bradip','robur','au^rikulari','futbal','negund','citron','pumili','labrusk','dafodil','kontralt','aplaŭd','satelit','licen','bibliotek','kastane','hipermetrop','kalson','streptopeli','malus','kolibr','unau^','mebl','gosipi','kupres','desmod','stakis','legend'}|{'instig', 'karoten', 'psilofit', 'panak', 'pense', 'karot', 'pasiflor', 'ginseng', 'delic', 'delekt', 'elegi'})|{'agorafobi','fob','fobi','hidrofob','hidrofobi','ksenofob','ksenofobi','simptom','simptomologi','sozi'}))))))))))))]==[r for r in current_other_rows if r['source_root'] not in (set(CHANGES)|{'dot','greft','tualet'}|({'bedaŭr','raŭk','buf','lofi','aŭtomat','au^tomaci'}|({'mikrob','mikrobicid','mikrobologi','diafragm'}|({'tril','sfinks','alcion','alced'}|({'anksi'}|({'ŝtip','pensi','sankci'}|({'almenaŭ','forniks','karen','naŭz'}|({'armatur','arund','donak','androzac','armoraci','diktamn'}|({'letargi'}|({'madz','tribord'}|({'s^malc','sfeg','simuli'}|(({'klarion','stal','fuz','ligatur','eu^fori','sofism','hibisk','slum','mastik','ekspektor','kokle','arbitr','eklektik','kalejdoskop','streb','vind','steg','fotel','deprim','kompuls','langvor','setl','infest','frog','mitoz','kariokinez','ambl','spekulativ','invit','nefrit','vermic^el','pivot','piruet','admir','aprez','inteligent','inund','diluv','masaĝ','paŭz','gajn','sor','sakristi','sambuk','svarm','beton','ego','egoist','rekrut','grenat','ŝaŭm','ampol','kvorum','desegn','piktur','flan','aline','ekvator','halofit','deodar','duk','mug','izatis','klementin','hektar','dig','g^et','ĝet','korsak','hematit','kolokazi','kolokasi','orcin','grosulari','unci','fenikopter','polen','otari','pakiderm','polenolog','polenologi','polenoz','deism','deist','dodekaedr','kseroftalmi','metapsiki','pedofili','polifoni','polipodi','tripanosom','impertinent','supermarkt','manat','dugong','rosmar','universitat','boac','karibu','apotek','banjan','koriz','knot','farmaci','eksterm','kari','karton','kanin','tanka','tenis','antarkt','strob','miceli','bradip','robur','au^rikulari','futbal','negund','citron','pumili','labrusk','dafodil','kontralt','aplaŭd','satelit','licen','bibliotek','kastane','hipermetrop','kalson','streptopeli','malus','kolibr','unau^','mebl','gosipi','kupres','desmod','stakis','legend'}|{'instig', 'karoten', 'psilofit', 'panak', 'pense', 'karot', 'pasiflor', 'ginseng', 'delic', 'delekt', 'elegi'})|{'agorafobi','fob','fobi','hidrofob','hidrofobi','ksenofob','ksenofobi','simptom','simptomologi','sozi'}))))))))))))]
 profile=source['pre_sperm_distinction_profile'];assert profile['id']==PROFILE
 assert profile['csv_sha256']=='87e9317a0fc35ef1ae50462002ec8143b129c3e64112f4eda360336796fe50fb'
 assert profile['snippet_csv_sha256']=='d9aa07044691264d371b2e526b7167264e3cc41790e8e6bb948ed829997d7ff7'
 for name in ('csv','snippet_csv'):assert hashlib.sha256((app.ROOT/profile[name]).read_bytes()).hexdigest()==profile[name+'_sha256']
 old=index(PROFILE);now=index('pejvo-piv-20260620')
 assert old==app.build_mapping_index(app.read_assignment_csv(app.PRE_SPERM_DISTINCTION_SNIPPET_20261018_CSV))
 for r in oldrows:assert app.convert_kanji_esperanto_to_alphabet(r['kanji'],old)==r['esperanto']
 for r in newrows:assert app.convert_kanji_esperanto_to_alphabet(r['kanji'],now)==r['esperanto']
 assert [r['kanji'] for r in oldrows if r['source_root'] not in ({'bedaŭr','raŭk','buf','lofi','aŭtomat','au^tomaci'}|({'mikrob','mikrobicid','mikrobologi','diafragm'}|({'tril','sfinks','alcion','alced'}|({'anksi'}|({'ŝtip','pensi','sankci'}|({'almenaŭ','forniks','karen','naŭz'}|({'armatur','arund','donak','androzac','armoraci','diktamn'}|({'letargi'}|({'madz','tribord'}|({'s^malc','sfeg','simuli'}|(({'klarion','stal','fuz','ligatur','eu^fori','sofism','hibisk','slum','mastik','ekspektor','kokle','arbitr','eklektik','kalejdoskop','streb','vind','steg','fotel','deprim','kompuls','langvor','setl','infest','frog','mitoz','kariokinez','ambl','spekulativ','invit','nefrit','vermic^el','pivot','piruet','admir','aprez','inteligent','inund','diluv','masaĝ','paŭz','gajn','sor','sakristi','sambuk','svarm','beton','ego','egoist','rekrut','grenat','ŝaŭm','ampol','kvorum','desegn','piktur','flan','aline','ekvator','halofit','deodar','duk','mug','izatis','klementin','hektar','dig','g^et','ĝet','korsak','hematit','kolokazi','kolokasi','orcin','grosulari','unci','fenikopter','polen','otari','pakiderm','polenolog','polenologi','polenoz','deism','deist','dodekaedr','kseroftalmi','metapsiki','pedofili','polifoni','polipodi','tripanosom','impertinent','supermarkt','manat','dugong','rosmar','universitat','boac','karibu','apotek','banjan','koriz','knot','farmaci','eksterm','kari','karton','kanin','tanka','tenis','antarkt','strob','miceli','bradip','robur','au^rikulari','futbal','negund','citron','pumili','labrusk','dafodil','kontralt','aplaŭd','satelit','licen','bibliotek','kastane','hipermetrop','kalson','streptopeli','malus','kolibr','unau^','mebl','gosipi','kupres','desmod','stakis','legend'}|{'instig', 'karoten', 'psilofit', 'panak', 'pense', 'karot', 'pasiflor', 'ginseng', 'delic', 'delekt', 'elegi'})|{'agorafobi','fob','fobi','hidrofob','hidrofobi','ksenofob','ksenofobi','simptom','simptomologi','sozi'}))))))))))) and app.convert_kanji_esperanto_to_alphabet(r['kanji'],now)!=reviewed(app.CURRENT_INVERSE_SOURCE_ID, r['kanji'], r['esperanto'])]==['三角', '精ˢ', '野鸡', '妆', '拼', '照']
 assert app.convert_kanji_esperanto_to_alphabet('照o', old) == 'fotografo'
 assert app.convert_kanji_esperanto_to_alphabet('鱼ᴬᴷo', old) == 'akantiaso'
 assert app.convert_kanji_esperanto_to_alphabet('鱼ᴬᴷo 鲨ᴬo', now) == 'arkiteŭto akantiaso'
 assert app.convert_kanji_esperanto_to_alphabet('照o 照ᴵo 拍记ᴳo', now) == 'ilumino ilumino fotografo'
 assert app.convert_kanji_esperanto_to_alphabet('拼o 拼ᴾo',now)=='pargeto pargeto'
 assert app.convert_kanji_esperanto_to_alphabet('拼o',old)=='ortografio'
 assert app.convert_kanji_esperanto_to_alphabet('精ˢo 精ˢᴸo 精ˢᴵo 精液o 精液ᶜ̂o 讽o',old)=='spermato silfo spermatio spermo ĉuro satiro'
def test_aliases_reject_conflicts_and_current_source_is_pinned():
 for root,(old,new) in CHANGES.items():
  if not old or root=='spermat':continue
  with pytest.raises(ValueError,match='conflicts with another root'):rows_from_all_json({'items':[{'sourceRoot':root,'body':new},{'sourceRoot':'other','body':old}]})
 data=json.loads((app.ROOT/'data/monaco_source_20261017.json').read_bytes())
 source=json.loads((app.ROOT/'data/current_dictionary_source.json').read_bytes())
 rows=current_rows_from_all_json(data)
 assert len(data['items'])==source['current_item_count']==10639
 assert len(rows)==source['current_csv_count']==11538
 assert [(r['kanji'],r['esperanto']) for r in rows if r['kanji']=='精ˢ']==[('精ˢ','silf')]
 assert '精ˢ' not in source['reverse_only_aliases']
 assert [r['body'] for r in data['items'] if r['sourceRoot']=='spermatozo']==['精子ˢᶻ']
 assert hashlib.sha256((app.ROOT/'data/sperm-distinction-20261018.json').read_bytes()).hexdigest()==source['sperm_distinction_manifest_sha256']
def test_archived_profile_remains_available_but_is_not_a_visible_edition():
    assert 'pre-sperm-distinction-20261018' in app.DICTIONARY_SOURCES
    assert 'pre-sperm-distinction-20261018' not in app.dictionary_options()
    mapping=app.build_mapping_index(app.load_dictionary_source('pre-sperm-distinction-20261018'))
    assert app.convert_kanji_esperanto_to_alphabet('精ˢo 精ˢᴸo 精液o',mapping)=='spermato silfo spermo'
