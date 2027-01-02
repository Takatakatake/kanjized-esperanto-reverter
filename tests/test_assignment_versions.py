"""The 2026-10-17 assignment is explicit; old texts keep a separate dictionary."""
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
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest
from streamlit.testing.v1 import AppTest

from test_free114 import before_free114
import esperanto_converter as app
from dictionary_source import BUNDLED_MONACO_ALL, MANIFEST, default_monaco_source, validate_current_source

OLD_CSV_SHA256 = "eed2a8bfc21a97b719e40b703ca356a6b9cd37e772811bd6d62203cfc00c4c14"
TARGETS = {"las", "emancip", "ananas", "jakv", "prioritat", "strut", "sinergi", "oliv"}
MIRROR = json.loads((app.ROOT / "data/mirror-identifiers-20261017.json").read_text(encoding="utf-8"))
TARGETS |= {row["root"] for row in MIRROR["changes"]}
TARGETS.add("stafilokok")
TARGETS.add("observatori")
TARGETS.add('anod')
TARGETS.update({"protez", "ranc"})
TARGETS.update({"sutur", "fraj"})
TARGETS.update({"nostalgi", "onk", "fortres", "onkogen", "onkologi"})
TARGETS.update({"satir", "karikatur", "sarkasm"})
TARGETS.update({"dot", "greft", "tualet"})
TARGETS.update({"spermat", "spermati", "silf", "spermatocit", "spermatofit", "spermatogenez", "spermatozo"})
TARGETS.update({"krep", "difrakt", "mortez", "meger"})
TARGETS.update({"risort", "anc^", "lantern", "lubrik"})
TARGETS.update({"uve", "uveit"})
TARGETS.update({"psitak", "uv", "limon", "limonad"})
TARGETS.update(({'bedaŭr','raŭk','buf','lofi','aŭtomat','au^tomaci'}|({'mikrob','mikrobicid','mikrobologi','diafragm'}|({'tril','sfinks','alcion','alced'}|({'anksi'}|({'ŝtip','pensi','sankci'}|({'almenaŭ','forniks','karen','naŭz'}|({'armatur','arund','donak','androzac','armoraci','diktamn'}|({'letargi'}|({'madz','tribord'}|({'s^malc','sfeg','simuli'}|(({'klarion','stal','fuz','ligatur','eu^fori','sofism','hibisk','slum','mastik','ekspektor','kokle','arbitr','eklektik','kalejdoskop','streb','vind','steg','fotel','deprim','kompuls','langvor','setl','infest','frog','mitoz','kariokinez','ambl','spekulativ','invit','nefrit','vermic^el','pivot','piruet','admir','aprez','inteligent','inund','diluv','masaĝ','paŭz','gajn','sor','sakristi','sambuk','svarm','beton','ego','egoist','rekrut','grenat','ŝaŭm','ampol','kvorum','desegn','piktur','flan','aline','ekvator','halofit','deodar','duk','mug','izatis','klementin','hektar','dig','g^et','ĝet','korsak','hematit','kolokazi','kolokasi','orcin','grosulari','unci','fenikopter','polen','otari','pakiderm','polenolog','polenologi','polenoz','deism','deist','dodekaedr','kseroftalmi','metapsiki','pedofili','polifoni','polipodi','tripanosom','impertinent','supermarkt','manat','dugong','rosmar','universitat','boac','karibu','apotek','banjan','koriz','knot','farmaci','eksterm','kari','karton','kanin','tanka','tenis','antarkt','strob','miceli','bradip','robur','au^rikulari','futbal','negund','citron','pumili','labrusk','dafodil','kontralt','aplaŭd','satelit','licen','bibliotek','kastane','hipermetrop','kalson','streptopeli','malus','kolibr','unau^','mebl','gosipi','kupres','desmod','stakis','legend','tazet','makaon','turbot','uter','pirus','eklezi','uterit','karcin','ekv','pecaj','elektrod','teleskop','kiang','stratus','balot','bantam','vanes','pumik','kilometr','milimetr','pinastr','pipistrel','centimetr','mikoriz','ding','eglanteri','ocelot','skvaten','larici','pterop','valabi','filatel','filateli','instinkt','piĵam','molekul','martagon','tine','hospital','dioskore','sfing','akeronti','ah^eronti','atropos'} | {case[0] for case in (*MUSHROOM_CASES, *SIX_CASES, *DEC2_CASES, *DEC3_CASES, *DEC5_CASES, *DEC5_NINE_CASES, *SMILODONT_PARLAMENT_CASES, *TAKSODI_CASES, *KSESTOBI_CASES, *SORP_SIX_CASES, *ANTIFRAZ_THREE_CASES, *BIONT_FOUR_CASES, *GEOTRUP_CASES, *DROMI_CASES, *MUSSEL_CASES, *ANIMAL_CASES, *FLY_SPADE_CASES, *FILARIAL_FOSSIL_CASES, *HOLOSTE_ONKOCERK_CASES, *SKAFARK_CASES, *DEER_VINE_CASES, *ENGINEER_CASES, *TANG_CASES, *KREDIT_CASES, *AUDIO_CASES, *MEGATERI_CASES, *LATIR_CASES, *TERMOMETR_CASES, *REGUL_CASES, *VENADO_CASES, *GLACIER_CASES, *SEQUOIA_CASES, *GROUSE_CASES, *METER_CASES, *EPHEDRA_CASES, *ANTI_CASES, *POUCH_CASES, *ANTI_BIO_CASES, *LOGI_EIGHT_CASES, *GAZELLE_SEVEN_CASES, *INDICATION_NAUTICS_CASES, *ELEVEN_ROOTS_CASES, *WINGS_EIGHT_CASES, *AVIATION_SIX_CASES, *GRASS_NINE_CASES, *ANTI_SERIES_CASES, *PARTICLES_POACEAE_CASES, *ANAEROBI_NINE_CASES, *BONVOL_FIVE_CASES, *CHEMISTRY_TEN_CASES, *ORTOGRAFI_SEVEN_CASES, *ANTLION_FOUR_CASES, *RHINO_SIX_CASES, *KOKOLIT_FOUR_CASES, *TRAP_BASHO_CASES, *RESIN_IZ_CASES, *POD_OPTICS_CASES, *BUT_SIMPATI_CASES, *SEED_TWELVE_CASES, *FORMI_NINE_CASES, *CONDOR_CASES, *RAFLEZI_FIVE_CASES, *NAFT_CASES, *NINE_CASES, *DAFN_CASES, *LOGI_SEVEN_CASES, *HEIR_CASES, *INHERIT9_CASES, *SHORT16_CASES, *LENS17_CASES)} | {'ĥironekt','ant','metr','efedrin','pseŭdoefedrin'}|{'instig', 'karoten', 'psilofit', 'panak', 'pense', 'karot', 'pasiflor', 'ginseng', 'delic', 'delekt', 'elegi'})|{'agorafobi','fob','fobi','hidrofob','hidrofobi','ksenofob','ksenofobi','simptom','simptomologi','sozi'}))))))))))))  # later user-approved six assignments


def mapping(source_id):
    return app.build_mapping_index(app.read_assignment_csv(app.DICTIONARY_SOURCES[source_id]["path"]))


def csv_rows(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def test_historical_csv_is_byte_exact_and_only_target_rows_changed():
    assert hashlib.sha256(app.PRE_LAS_20261017_CSV.read_bytes()).hexdigest() == OLD_CSV_SHA256
    old = csv_rows(app.PRE_LAS_20261017_CSV)
    new = csv_rows(app.PEJVO_PIV_20260620_CSV)
    assert len(old) == 10636
    assert len(new) == MIRROR["current_csv_count"] + 892  # 29 new readings, twelve new readings, five new readings, 28 new spellings and seven learner forms, two photo3 keys, nine reverse keys, seven primary spellings, seventeen approved readings, sixteen inherited identifiers, nine inherited identifiers, inherited markings, logi seven, dafn, 9 reviewed spellings, naftil notation, 5 plant and animal keys, 2 bird keys, 12 new keys, 13 additional keys, Previous simpati spelling, 14 previous spellings, 2 prior resin/spam spellings, 2 prior plant spellings, 4 previous spellings and 1 learner form, 6 previous spellings and 1 learner form, 4 previous spellings, 6 previous spellings, 3 previous spellings, 5 previous spellings, 9 previous spellings and 2 learner forms, 27 previous spellings, 18 earlier anti spellings and 2 compound forms, 9 prior spellings of grasses and animals, 6 prior spellings and 3 connected aviation forms, 8 wings-eight aliases, 11 eleven-roots aliases, 2 indication-nautics aliases, 7 gazelle-seven aliases, 8 logi-eight aliases, 7 anti-bio aliases, 7 pouch aliases, 2 ant- aliases, 13 ephedra release aliases and 2 learner forms, 46 meter aliases, eleven grouse release aliases, two sequoia and pterodactyl aliases and one glacier alias and twelve venado aliases and eleven regul aliases and three termometr aliases and seven latir aliases and eight megateri aliases and audio and kredit/trilobit and tang/anti and engineer/saccharide and deer-vine and skafark and dot/greft aliases and sperm root/aliases and satir aliases, nostalgi/onk/fortres/mirrors, sutur/fraj, krep/difrakt/mortez/meger, protez/ranc, stafilokok, four shared assignments, uve/uveit, observatori, and three-short aliases
    assert [r for r in old if r["source_root"] not in TARGETS] == [r for r in without_learner_rows(before_free114(new)) if r["source_root"] not in TARGETS]
    assert {r["esperanto"]: r["kanji"] for r in new if r["source_root"] in {"las", "emancip"}} == {"las": "放", "emancip": "放ᴱ"}


@pytest.mark.parametrize("source_id", ["pejvo-piv-20260620", "legacy-minimal", "pre-mirror-20261017", "pre-las-20261017"])
def test_profile_roots_and_inflections_round_trip(source_id):
    index = mapping(source_id)
    old = source_id == "pre-las-20261017"
    roots = {"las": "留" if old else "放", "emancip": "放" if old else "放ᴱ"}
    for root, body in roots.items():
        for ending in ("", "i", "as", "is", "os", "u", "ita", "itaj", "itan", "intojn", "igi"):
            for suffix in (ending, ending.upper()):
                assert app.convert_kanji_esperanto_to_alphabet(body + suffix, index) == root + ending
    # A different root containing 放 is unchanged; do not blanket-replace the character.
    assert app.convert_kanji_esperanto_to_alphabet("放肆a", index) == "impertinenta"


def test_ambiguous_bare_character_requires_the_selected_profile():
    assert app.convert_kanji_esperanto_to_alphabet("留is 放is 放ᴱis", mapping("pejvo-piv-20260620")) == "留is lasis emancipis"
    assert app.convert_kanji_esperanto_to_alphabet("留is 放is 放ᴱis", mapping("pre-las-20261017")) == "lasis emancipis 放ᴱis"
    assert mapping("legacy-minimal") == mapping("pejvo-piv-20260620")


def test_current_source_guard_rejects_missing_or_unreviewed_input(tmp_path):
    with pytest.raises(ValueError, match="source is missing"):
        validate_current_source(tmp_path / "missing.json")
    wrong = tmp_path / "old-or-modified.json"
    wrong.write_text('{"items": []}', encoding="utf-8")
    with pytest.raises(ValueError, match="SHA256 differs"):
        validate_current_source(wrong)
    before = app.PEJVO_PIV_20260620_CSV.read_bytes()
    command = [sys.executable, "-B", str(app.ROOT / "tools" / "build_reverter_dictionary_from_all_json.py"), str(wrong), str(app.PEJVO_PIV_20260620_CSV)]
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    assert result.returncode == 1
    assert "SHA256 differs" in result.stderr
    assert app.PEJVO_PIV_20260620_CSV.read_bytes() == before
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert hashlib.sha256(before).hexdigest() == manifest["current_csv_sha256"]


def test_standalone_source_is_reviewed_and_sibling_takes_precedence(tmp_path):
    validate_current_source(BUNDLED_MONACO_ALL)
    sibling = tmp_path / "all.json"
    assert default_monaco_source(sibling, BUNDLED_MONACO_ALL) == BUNDLED_MONACO_ALL
    sibling.write_text('{"items": []}', encoding="utf-8")
    assert default_monaco_source(sibling, BUNDLED_MONACO_ALL) == sibling
    with pytest.raises(ValueError, match="SHA256 differs"):
        validate_current_source(default_monaco_source(sibling, BUNDLED_MONACO_ALL))


def test_ui_selects_old_and_new_without_guessing_and_invalidates_stale_result():
    at = AppTest.from_file(str(Path(app.__file__)), default_timeout=20).run()
    assert not at.exception
    assert at.sidebar.selectbox[0].value == app.DEFAULT_DICTIONARY_ID
    assert app.dictionary_label("pre-las-20261017") in at.sidebar.selectbox[0].options
    at.text_area[0].set_value("留IS 放IS 放ᴱIS")
    at.button[0].click().run()
    assert not at.exception
    assert at.text_area[1].value == "留is lasis emancipis"
    at.sidebar.selectbox[0].set_value("pre-las-20261017").run()
    assert at.warning
    at.button[0].click().run()
    assert not at.exception
    assert at.text_area[1].value == "lasis emancipis 放ᴱis"
    assert not at.warning
    at.sidebar.selectbox[0].set_value("pejvo-piv-20260620").run()
    assert at.warning
    at.button[0].click().run()
    assert not at.exception
    assert at.text_area[1].value == "留is lasis emancipis"
