#!/usr/bin/env python3
"""Build a reverter CSV from kanji-esperanto-monaco all.json."""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

from dictionary_source import CURRENT_CSV, default_monaco_source, validate_current_source


# Esperanto diacritic letters written as a base letter + a marker. Monaco's sourceRoot
# uses BOTH the h-system caret form (g^ -> ĝ) and the x-system form (gx -> ĝ); we must
# restore both to real Unicode so the reverter's roots are valid Esperanto (e.g. the root
# "igx" is iĝ, not a literal "igx"). Esperanto has no native letter x, so an x right after
# c/g/h/j/s/u is always an x-system marker.
ESPERANTO_DIGRAPH_MAP = {
    "c": "ĉ",
    "g": "ĝ",
    "h": "ĥ",
    "j": "ĵ",
    "s": "ŝ",
    "u": "ŭ",
}


def to_unicode_esperanto_root(value: str, fallback: str = "") -> str:
    root = (value or fallback or "").strip().strip(",")
    if "," in root:
        parts = [part.strip() for part in root.split(",") if part.strip()]
        root = parts[0] if parts else root

    out = []
    i = 0
    while i < len(root):
        ch = root[i]
        nxt = root[i + 1] if i + 1 < len(root) else ""
        # Scan left-to-right: a marker (^ or x) modifies the single letter before it.
        if nxt in ("^", "x", "X"):
            mapped = ESPERANTO_DIGRAPH_MAP.get(ch.lower())
            if mapped:
                out.append(mapped)
                i += 2
                continue
        out.append(ch)
        i += 1
    return "".join(out).lower()


def rows_from_all_json(data: dict) -> list[dict[str, object]]:
    rows = []
    for index, item in enumerate(data.get("items", [])):
        kanji = str(item.get("body", "")).strip()
        if not kanji:
            continue
        esperanto = to_unicode_esperanto_root(
            str(item.get("sourceRoot", "")),
            str(item.get("prefix", "")),
        )
        if not esperanto:
            continue
        priority = item.get("priority", index)
        try:
            priority = int(priority)
        except (TypeError, ValueError):
            priority = index
        rows.append(
            {
                "esperanto": esperanto,
                "kanji": kanji,
                "priority": priority,
                "source_root": str(item.get("sourceRoot", "")).strip(),
                "source_line": item.get("sourceLine", ""),
            }
        )

    # Reverse-only aliases preserve texts written before the approved assignment updates.
    # Add them only when the input contains the corresponding current assignment;
    # historical/custom sources keep their own mapping. They never become Monaco
    # forward-completion entries. Longest matching handles 菠萝蜜 before 菠萝/菠.
    aliases = (
        ("magneton", "磁子ᴼ", "磁子", "20261228"),
        ("uratemi", "尿酸盐血ᴱ", "尿酸盐血", "20261228"),
        ("fibrinogen", "纤蛋白生ᴳ", "纤蛋白生", "20261228"),
        ("taoism", "道ᵀ主义", "道主义", "20261228"),
        ("taoist", "道ᵀ家", "道家", "20261228"),
        ("salikilat", "柳基ᴵ盐ᴬ", "柳基盐ᴬ", "20261228"),
        ("butilhidroksi", "丁基ᴵ水ᴴ氧", "丁基水ᴴ氧", "20261228"),
        ("dimetoksi", "二ᴰᴵ甲ᴹᴱ氧", "二甲氧", "20261228"),
        ("dietil", "二ᴰᴵ乙ᴱᵀ基ᴵ", "二乙基", "20261228"),
        ("metodik", "法ᴹ学ᴵ", "法ᴹᴷ", "20261227"),
        ("metoksi", "甲ᴹᴱ氧", "甲氧", "20261227"),
        ("etoksi", "乙ᴱᵀ氧", "乙氧", "20261227"),
        ("eritropoezin", "红ᴱ生ᴾ素", "红生素", "20261227"),
        ("hermafrodit", "两性", "两ᴴ性ᴬᶠ", "20261227"),
        ("vulkaniz", "硫化", "硫ⱽ化", "20261227"),
        ("metodologi", "法ᴹ学ᴸᴳ", "方法学", "20261227"),
        ("ontologi", "在ᴼ学ᴸᴳ", "存在学", "20261227"),
        ("leu^kemi", "白ᴸᴱ血ᴱ病", "白血病", "20261227"),
        ("gau^r", "牛ᴳ", "兽ᴳ", "20261227"),
        ("heteronomi", "他律ᴺ", "他律", "20261227"),
        ("anemi", "贫血ᴱ", "贫血", "20261227"),
        ("notakant", "背刺ᴬ", "刺背", "20261227"),
        ("dafn", "木ᴰᶠ", "瑞香", "20261227"),
        ("guf", "枭ᴳ", "鸟ᴳᶠ", "20261226"),
        ("flog", "棕ᶠᴸ", "木ᶠ", "20261226"),
        ("biceps", "二ᴮ头肌", "二头肌", "20261226"),
        ("diod", "二ᴰᴵ极管", "二极管", "20261226"),
        ("mikoz", "菌ᴹ症ᴼ", "菌症", "20261226"),
        ("konioz", "尘症ᴼ", "尘症", "20261226"),
        ("pneu^monokonioz", "肺ᴾᴺ尘症ᴼ", "肺ᴾᴺ尘症", "20261226"),
        ("plural", "复ᴾᴸ", "复数", "20261226"),
        ("gnidi", "木ᴳᴵ", "草ᴳᴺ", "20261226"),
        ("naftil", "原油基ᴵ", "原油基", "20261224"),
        ("birg", "蟹ᴮ", "虾ᴮ", "20261224"),
        ("raflezi", "花ᴿ", "草ᴿᶠ", "20261224"),
        ("kamemor", "果ᴷᴹ", "草ᴷᴬᴹ", "20261224"),
        ("simfalang", "猿ˢᶠ", "猴ˢᴹ", "20261224"),
        ("gibon", "猿ᴳ", "猴ᴳ", "20261224"),
        ("kondor", "秃鹰ᴷᴺ", "鸟ᴷᴼ", "20261221"),
        ("katart", "秃鹰ᴷ", "鸟ᴷᴬ", "20261221"),
        ("formiat", "蚁盐ᴬ", "形盐ᴬ", "20261221"),
        ("formiil", "蚁基ᴵ", "形基ᴵ", "20261221"),
        ("tonk", "豆ᵀᴺ", "木ᵀᴺ", "20261221"),
        ("elektrodinamism", "电力ᴰᴵ主义", "电力主义", "20261221"),
        ("neologismem", "新ᴺᴱ话ᴸ主义倾", "新话主义倾", "20261221"),
        ("au^stralopitek", "南猿", "猴ᴬᵁ̆", "20261221"),
        ("neologism", "新ᴺᴱ话ᴸ主义", "新ᴺᴸ", "20261221"),
        ("heve", "胶ᴴ", "木ᴴ", "20261221"),
        ("sfinglipid", "蛾ˢ脂ᴸᴾ", "天蛾脂ᴸᴾ", "20261221"),
        ("koturn", "野鸡ᴷ", "鸟ᴷᴼᵀ", "20261221"),
        ("pronom", "代名", "代ᴾ", "20261221"),
        ("unison", "同声", "同ᵁ", "20261221"),
        ("cinamom", "桂ᶜ", "木ᶜᴺ", "20261221"),
        ("agrikultur", "农耕", "农ᴬᴷ", "20261221"),
        ("anagir", "豆ᴬᴳ", "木ᴬᴺ", "20261221"),
        ("sarak", "豆ˢᴿ", "木ˢᴿ", "20261221"),
        ("robini", "豆ᴿ", "木ᴿᴵ", "20261221"),
        ("sparti", "木ˢᴬ", "豆ˢᴾ", "20261221"),
        ("kolute", "木ᴷᴼ", "豆ᴷᴼ", "20261221"),
        ("cercid", "木ᶜᴿ", "豆ᶜᴿ", "20261221"),
        ("strig", "枭", "猫头鹰", "20261221"),
        ("otus", "枭ᴼ", "猫头鹰ᴼ", "20261221"),
        ("noktu", "枭ᴺ", "猫头鹰ᴺ", "20261221"),
        ("nikte", "枭ᴺᴷ", "鸟ᴺᴷ", "20261221"),
        ("simpati", "共ˢ情", "亲ˢ", "20261220"),
        ("pterokarp", "翅果", "木ᴾᴱ", "20261220"),
        ("dipterokarp", "二ᴰᴵ翅果", "木ᴰᵀ", "20261220"),
        ("tragant", "胶ᵀ", "草ᵀ", "20261220"),
        ("monokl", "单镜", "镜ᴹ", "20261220"),
        ("binokl", "二ᴮ镜", "镜ᴮ", "20261220"),
        ("kopaifer", "豆ᴷᴾ", "木ᴷᴼᴾ", "20261220"),
        ("karagan", "豆ᴷᴳ", "木ᴷᴬᴿ", "20261220"),
        ("himene", "豆ᴴᴹ", "木ᴴᴹ", "20261220"),
        ("delonik", "豆ᴰᴸ", "木ᴰᴷ", "20261220"),
        ("eritren", "豆ᴱ", "木ᴱᴺ", "20261220"),
        ("sofor", "豆ˢᶠ", "木ˢᶠ", "20261220"),
        ("kopaiv", "脂ᴷⱽ", "木ᴷᴾ", "20261220"),
        ("spam", "废ˢ", "垃圾", "20261220"),
        ("trap", "菱ᵀ", "草ᵀᴾ", "20261220"),
        ("bas^o", "蕉ᴮˢ̂", "草ᴮˢ̂", "20261220"),
        ("kokolit", "粒石ᴸᵀ", "颗石", "20261220"),
        ("anakardi", "腰果ᴬᴺ", "木ᴬᴺᴬᴷ", "20261220"),
        ("bau^hini", "豆ᴮ", "木ᴮᵁ̆", "20261220"),
        ("der", "豆ᴰᴿ", "木ᴰ", "20261220"),
        ("nucifrag", "鸦ᴺ", "鸟ᴺᶜ", "20261220"),
        ("perisore", "鸦ᴾ", "鸟ᴾˢ", "20261220"),
        ("pirokorak", "鸦ᴾᴷ", "鸟ᴾᴵ", "20261220"),
        ("krakt", "鸦ᴷᴷ", "鸟ᴷᴿᴬ", "20261220"),
        ("kameciparis", "柏ᴷᴹ", "木ᴷᴬᴹᴱ", "20261220"),
        ("gastronomi", "胃ᴳ学ᴺ", "烹ᴳ", "20261220"),
        ("goliat", "甲ᴳᴸ", "虫ᴳᴸ", "20261220"),
        ("partenocis", "葡ᴾ", "草ᴾᴬᴿᵀ", "20261220"),
        ("mirmeleon", "蚁狮", "虫ᴹᴿ", "20261220"),
        ("litops", "生石花", "草ᴸˢ", "20261220"),
        ("ceratoni", "角豆ᶜ", "木ᶜᴱ", "20261220"),
        ("mangifer", "芒果ᴹᶠ", "木ᴹᶠ", "20261220"),
        ("kreks", "秧鸡ᴷ", "鸟ᴷˢ", "20261220"),
        ("porfiri", "秧鸡ᴾ", "鸟ᴾᴼ", "20261220"),
        ("focen", "海豚ᶠ", "兽ᶠ", "20261220"),
        ("parget", "拼", "拼ᴾ", "20261220"),
        ("angiom", "脉ᴬᴺ瘤", "血管瘤", "20261219"),
        ("granulom", "粒ᴳᴺ瘤", "粒瘤", "20261219"),
        ("ikneu^mon", "蜂ᴵ", "虫ᴵᴷ", "20261219"),
        ("bonvol", "良愿", "愿ᴮ", "20261219"),
        ("kakofoni", "劣ᴷ声ᶠᴼ", "噪ᴷ", "20261219"),
        ("s^tern", "鸥ˢ̂", "鸟ˢ̂", "20261219"),
        ("cirkaet", "鹰ᶜᵀ", "鸟ᶜᵀ", "20261219"),
        ("cirku", "鹰ᶜ", "鸟ᶜᵁ", "20261219"),
        ("anaerobi", "无ᴬ气生ᴮᴵ", "无气生", "20261219"),
        ("arkiteu^t", "鱼ᴬᴿᴷ", "贝ᴬᴿ", "20261219"),
        ("kokotrau^st", "雀ᴷᴷ", "鸟ᴷᴷ", "20261219"),
        ("gip", "鹰ᴳᴾ", "鸟ᴳᴾ", "20261219"),
        ("brunfelsi", "茄ᴮᴿ", "木ᴮᶠ", "20261219"),
        ("cestr", "茄ᶜ", "木ᶜˢ", "20261219"),
        ("meteorism", "鼓肠", "陨主义", "20261219"),
        ("kuret", "刮勺", "刮匙", "20261219"),
        ("manometr", "压ᴹᴺ计ᴹ", "压计", "20261219"),
        ("krek", "鸭ᴷᴷ", "鸟ᴷᴿ", "20261219"),
        ("falar", "禾ᶠᴬ", "草ᶠᴬ", "20261219"),
        ("festuk", "禾ᶠˢ", "草ᶠᴱ", "20261219"),
        ("miskant", "禾ᴹᴷ", "草ᴹᴷ", "20261219"),
        ("ze", "禾ᶻ", "草ᶻ", "20261219"),
        ("air", "禾ᴬᴿ", "草ᴬᴿ", "20261219"),
        ("fle", "禾ᶠ", "草ᶠ", "20261219"),
        ("loli", "禾ᴸᴸ", "草ᴸᴸ", "20261219"),
        ("amofil", "禾ᴬᴹ", "草ᴬᶠ", "20261219"),
        ("bromus", "禾ᴮ", "草ᴮˢ", "20261219"),
        ("egilop", "禾ᴱ", "草ᴱᴳ", "20261219"),
        ("molini", "禾ᴹ", "草ᴹᴸ", "20261219"),
        ("falarid", "禾ᶠᴿ", "草ᶠᴰ", "20261219"),
        ("mish^ant", "禾ᴹˢ", "草ᴹˢ", "20261219"),
        ("sesleri", "禾ˢ", "草ˢˢ", "20261219"),
        ("cinodont", "禾ᶜᴺ", "草ᶜᴰ", "20261219"),
        ("daktilis", "禾ᴰᴷ", "草ᴰˢ", "20261219"),
        ("elitrigi", "禾ᴱᴸ", "草ᴱᴵ", "20261219"),
        ("hordelim", "禾ᴴᴿ", "草ᴴᴼ", "20261219"),
        ("antoksant", "禾ᴬᴺ", "草ᴬᴺᵀᴼ", "20261219"),
        ("andropogon", "禾ᴬᴰ", "草ᴬᴺᴰ", "20261219"),
        ("kalamagrostid", "禾ᴷ", "草ᴷᴳ", "20261219"),
        ("fonon", "声ᶠᴼ子ᴼ", "声子", "20261219"),
        ("idiotism", "习语", "愚ᴵ主义", "20261219"),
        ("nukleon", "核ᴺ子ᴼ", "核子", "20261219"),
        ("mezon", "中子ᴼ", "中子", "20261219"),
        ("neu^tron", "中ᴺᴱ子ᴼ", "中子ᴺ", "20261219"),
        ("anti", "反ᴬᴺ", "抗ᴬ", "20261219"),
        ("antibiotik", "反ᴬᴺ生ᴮᴼ素", "抗ᴬ生ᴮᴼ布ᵀᴷ", "20261219"),
        ("anticiklon", "反ᴬᴺ气旋", "反ᴬ气旋", "20261219"),
        ("antifon", "反ᴬᴺ声ᶠᴼ", "反ᴬ声ᶠᴼ", "20261219"),
        ("antifraz", "反ᴬᴺ句", "反ᴬ句", "20261219"),
        ("antigen", "反ᴬᴺ原ᴳ", "抗ᴬ原ᴳ", "20261219"),
        ("antikorp", "反ᴬᴺ体", "抗ᴬ体", "20261219"),
        ("antikorpuskl", "反ᴬᴺ粒ᴷ", "反ᴬ粒ᴷ", "20261219"),
        ("antineu^trin", "反ᴬᴺ中微子", "反ᴬ中微子", "20261219"),
        ("antinomi", "反ᴬᴺ律ᴺ", "反ᴬ律ᴺ", "20261219"),
        ("antipartikl", "反ᴬᴺ粒ᴾ", "反ᴬ粒ᴾ", "20261219"),
        ("antipati", "反ᴬᴺ情", "反ᴬ情", "20261219"),
        ("antipod", "反ᴬᴺ足ᴾᴼ", "反ᴬ足ᴾᴼ", "20261219"),
        ("antiproton", "反ᴬᴺ质子子ᴼ", "反ᴬ质子子ᴼ", "20261219"),
        ("antiseps", "反ᴬᴺ腐ˢ", "抗ᴬ腐ˢ", "20261219"),
        ("antistrof", "反ᴬᴺ节ˢᵀ", "反ᴬ节ˢᵀ", "20261219"),
        ("antitez", "反ᴬᴺ题ᵀᶻ", "反ᴬ题ᵀᶻ", "20261219"),
        ("antitoksin", "反ᴬᴺ毒ᵀᴺ", "抗ᴬ毒ᵀᴺ", "20261219"),
        ("digitari", "禾ᴰ", "草ᴰᴳ", "20261219"),
        ("holk", "禾ᴴ", "草ᴴᴷ", "20261219"),
        ("cinozur", "禾ᶜ", "草ᶜᶻ", "20261219"),
        ("lige", "禾ᴸ", "草ᴸᴳ", "20261219"),
        ("alopekur", "禾ᴬᴸ", "草ᴬᴸᴼᴾ", "20261219"),
        ("mirmekofag", "蚁吞", "兽ᴹ", "20261219"),
        ("haliker", "海豹ᴴ", "兽ᴴᴸ", "20261219"),
        ("halih^er", "海豹ᴴᴴ̂", "兽ᴴᴴ̂", "20261219"),
        ("kiti", "鸥ᴷ", "鸟ᴷᵀ", "20261219"),
        ("karduel", "雀ᴷᴰ", "鸟ᴷᴰ", "20261218"),
        ("serin", "雀ˢ", "鸟ˢᴿ", "20261218"),
        ("elani", "鹰ᴱ", "鸟ᴱ", "20261218"),
        ("aeroplan", "气翼", "气划", "20261218"),
        ("hidroplan", "水ᴴ翼", "水ᴴ划", "20261218"),
        ("hidroaeroplan", "水ᴴ气翼", "水ᴴ气划", "20261218"),
        ("aeroplan", "气翼", "气o翼", "20261218"),
        ("hidroplan", "水ᴴ翼", "水ᴴo翼", "20261218"),
        ("hidroaeroplan", "水ᴴ气翼", "水ᴴo气o翼", "20261218"),
        ("alektor", "野鸡ᴬ", "鸟ᴬᴿ", "20261218"),
        ("sekvoj", "杉ˢ", "木ˢᴱᴷ", "20261218"),
        ("pirul", "雀ᴾᵁ", "鸟ᴾᴿ", "20261218"),
        ("neofron", "鹰ᴺᶠ", "鸟ᴺᶠ", "20261218"),
        ("pinikol", "松雀", "鸟ᴾᴷ", "20261218"),
        ("monoplan", "单翼", "单划", "20261218"),
        ("biplan", "二ᴮ翼", "二ᴮ划", "20261218"),
        ("deltoid", "三角似ᴼ", "三角洲似ᴼ", "20261218"),
        ("lolig", "鱼ᴸᴸ", "贝ᴸᴸ", "20261217"),
        ("telekopi", "远复ᴷ", "远复", "20261217"),
        ("ip", "甲ᴵ", "虫ᴵᴾ", "20261217"),
        ("kantarid", "甲ᴷᴺ", "虫ᴷᴺ", "20261217"),
        ("proton", "质子子ᴼ", "质子子", "20261217"),
        ("elektron", "电子ᴼ", "电子", "20261217"),
        ("foton", "光ᶠ子ᴼ", "光子", "20261217"),
        ("taban", "蝇ᵀ", "虫ᵀᴮ", "20261217"),
        ("perdrik", "野鸡ᴾᴿ", "鸟ᴾᴰ", "20261217"),
        ("frankolin", "野鸡ᶠᴿ", "鸟ᶠᴷ", "20261217"),
        ("tetraon", "松鸡", "鸟ᵀᵀ", "20261217"),
        ("indikator", "指ᴵ具ᴬ", "指ᴵᵀ", "20261217"),
        ("nau^tik", "航ᴺᴬ学ᴵ", "航ᴺᵁ̆", "20261217"),
        ("alcelaf", "羚ᴬᴸ", "兽ᴬᴸ", "20261217"),
        ("boselaf", "羚ᴮ", "兽ᴮᴸ", "20261217"),
        ("tragelaf", "羚ᵀ", "兽ᵀᴳ", "20261217"),
        ("brakin", "甲ᴮᴷ", "虫ᴮᴿ", "20261217"),
        ("brah^in", "甲ᴮᴴ̂", "虫ᴮᴴ̂", "20261217"),
        ("melo", "甲ᴹᴼ", "虫ᴹ", "20261217"),
        ("dietik", "节学ᴵ", "节ᴰᴷ", "20261217"),
        ("antifon", "反ᴬ声ᶠᴼ", "抗ᴬ声ᶠᴼ", "20261217"),
        ("leptinotars", "甲ᴸᴾ", "虫ᴸᴺ", "20261217"),
        ("dendrolag", "袋鼠ᴰ", "兽ᴰᴰ", "20261217"),
        ("biologi", "生ᴮᴼ学ᴸᴳ", "生ᴮ", "20261217"),
        ("geografi", "地ᴳ志ᴳ", "地ᴳᴳ", "20261217"),
        ("psikologi", "心ᴾˢ学ᴸᴳ", "心ᴾ", "20261217"),
        ("zoologi", "兽ᶻ学ᴸᴳ", "兽ᶻᴸ", "20261217"),
        ("ekologi", "境ᴱ学ᴸᴳ", "态ᴱ", "20261217"),
        ("anticiklon", "反ᴬ气旋", "抗ᴬ气旋", "20261217"),
        ("antipati", "反ᴬ情", "抗ᴬ情", "20261217"),
        ("cefalaspid", "头ᶜ甲", "头甲", "20261217"),
        ("cefalaspidomorf", "头ᶜ甲形ᴹ", "头甲形ᴹ", "20261217"),
        ("piral", "蛾ᴾ", "虫ᴾᴿ", "20261217"),
        ("rafi", "棕ᴿᶠ", "木ᴿᶠ", "20261217"),
        ("topinambur", "菊芋", "菊ᵀᴺ", "20261217"),
        ("ananas", "菠", "菠萝", "20261017"),
        ("jakv", "菠蜜", "菠萝蜜", "20261017"),
        ("strut", "鸵", "鸵鸟", "20261017"),
        ("sinergi", "协同", "协同作用", "20261017"),
        ("oliv", "榄", "橄榄", "20261017"),
        ("stafilokok", "葡球菌", "葡萄球菌", "20261017"),
        ("psitak", "鹦ᴾˢ", "鹦鹉", "20261017"),
        ("uv", "葡ᵁ", "葡萄", "20261017"),
        ("limon", "柠", "柠檬", "20261017"),
        ("limonad", "柠水", "柠檬水", "20261017"),
        ("uve", "葡膜", "葡萄膜", "20261017"),
        ("uveit", "葡膜炎ᵀ", "葡萄膜炎ᵀ", "20261017"),
        ("observatori", "观台", "天文台", "20261017"),
        ("risort", "簧", "弹簧", "20261017"),
        ("lantern", "灯ᴸᴺ", "灯笼", "20261017"),
        ("lubrik", "滑ᴸ", "润滑", "20261017"),
        ("protez", "假体", "假肢", "20261017"),
        ("ranc", "酸败", "哈喇", "20261017"),
        ("krep", "皱布", "皱绸", "20261017"),
        ("difrakt", "绕射", "衍射", "20261017"),
        ("mortez", "卯", "卯眼", "20261017"),
        ("meger", "恶女", "悍妇", "20261017"),
        ("sutur", "缝ˢᴿ", "缝合", "20261017"),
        ("fraj", "卵ᶠ", "鱼卵", "20261017"),
        ("nostalgi", "怀ᴺ", "怀旧", "20261017"),
        ("onk", "瘤ᴼ", "肿瘤", "20261017"),
        ("fortres", "堡ᶠᴿ", "堡垒", "20261017"),
        ("onkogen", "瘤ᴼ生ᴳ", "肿瘤生ᴳ", "20261017"),
        ("onkologi", "瘤ᴼ学ᴸᴳ", "肿瘤学ᴸᴳ", "20261017"),
        ("satir", "讽", "讽刺", "20261017"),
        ("sarkasm", "讽ˢᴿ", "讽ˢ", "20261017"),
        ("spermati", "精子ˢᴵ", "精ˢᴵ", "20261018"),
        ("silf", "精ˢ", "精ˢᴸ", "20261018"),
        ("spermatocit", "精子胞ᶜᴵ", "精ˢ胞ᶜᴵ", "20261018"),
        ("spermatofit", "精子植ᶠ", "精ˢ植ᶠ", "20261018"),
        ("spermatogenez", "精子源ᴳ", "精ˢ源ᴳ", "20261018"),
        ("greft", "移植", "嫁接", "20261018"),
        ("dot", "妆", "嫁妆", "20261018"),
        ("frog", "轨叉", "辙叉", "20261107"),
        ("mitoz", "丝分", "等分", "20261108"),
        ("kariokinez", "丝分ᴷ", "等分ᴷ", "20261108"),
        ("ambl", "对侧步", "踱", "20261108"),
        ("spekulativ", "思辨", "猜ˢ", "20261108"),
        ("invit", "招", "邀", "20261111"),
        ("vermic^el", "细面", "粉丝", "20261112"),
        ("piruet", "旋ᴾ", "旋ᴾᴿ", "20261112"),
        ("admir", "赏", "佩", "20261113"),
        ("inteligent", "智ᴵᴳ", "聪", "20261113"),
        ("inund", "洪", "淹", "20261113"),
        ("masaĝ", "揉ᴹ", "摩", "20261114"),
        ("paŭz", "停ᴾ", "歇", "20261114"),
        ("gajn", "获ᴳ", "赢", "20261114"),
        ("sor", "升ˢ", "腾", "20261114"),
        ("sakristi", "圣器室", "圣器", "20261114"),
        ("sambuk", "接骨木", "接骨", "20261114"),
        ("svarm", "群ˢ", "拥", "20261114"),
        ("beton", "混凝土", "混凝", "20261114"),
        ("ego", "我ᴱ", "吾", "20261115"),
        ("egoist", "我ᴱ家", "己ᴱ", "20261115"),
        ("rekrut", "新兵", "征募", "20261115"),
        ("grenat", "榴石", "石榴", "20261115"),
        ("ŝaŭm", "泡", "沫", "20261115"),
        ("kvorum", "够数", "足数", "20261115"),
        ("piktur", "绘", "描ᴾᴷ", "20261116"),
        ("flan", "饼ᶠ", "蛋奶", "20261118"),
        ("aline", "段ᴬ", "换行", "20261118"),
        ("ekvator", "赤道", "赤", "20261118"),
        ("halofit", "盐ᴴ植ᶠ", "草ᴴᶠ", "20261120"),
        ("deodar", "雪松ᴰ", "木ᴰᴰ", "20261120"),
        ("duk", "爵ᴰ", "公爵", "20261120"),
        ("izatis", "狐ᴵ", "兽ᴵ", "20261120"),
        ("mug", "松ᴹ", "木ᴹᵁ", "20261120"),
        ("dig", "堤", "拦", "20261120"),
        ("klementin", "橘ᴷ", "木ᴷᴸᴱ", "20261120"),
        ("hektar", "百亩ᴴ", "公顷", "20261120"),
        ("korsak", "狐ᴷ", "兽ᴷˢ", "20261121"),
        ("hematit", "赤铁矿", "矿ᴴ", "20261121"),
        ("kolokazi", "芋", "草ᴷᶻ", "20261121"),
        ("kolokasi", "芋ᴷˢ", "草ᴷᴼᴸ", "20261121"),
        ("orcin", "虎鲸ᴼᶜ", "兽ᴼᴿ", "20261121"),
        ("grosulari", "醋栗ᴳᴸ", "木ᴳˢ", "20261121"),
        ("unci", "豹ᵁ", "兽ᵁᶜ", "20261123"),
        ("fenikopter", "火烈鸟ᶠᴱ", "鸟ᶠᴾ", "20261123"),
        ("polen", "花粉ᴾᴸ", "粉ᴾᴺ", "20261123"),
        ("otari", "海狮ᴼ", "兽ᴼ", "20261123"),
        ("pakiderm", "厚皮ᴾᴷ", "兽ᴾᴷ", "20261123"),
        ("polenolog", "花粉ᴾᴸ学家", "粉ᴾᴺ学家", "20261123"),
        ("polenologi", "花粉ᴾᴸ学ᴸᴳ", "粉ᴾᴺ学ᴸᴳ", "20261123"),
        ("polenoz", "花粉ᴾᴸ症ᴼ", "粉ᴾᴺ症ᴼ", "20261123"),
        ("hektar", "百亩", "公顷", "20261123"),
        ("polen", "花粉", "粉ᴾᴺ", "20261123"),
        ("otari", "海狮", "兽ᴼ", "20261123"),
        ("pakiderm", "厚皮", "兽ᴾᴷ", "20261123"),
        ("polenolog", "花粉学家", "粉ᴾᴺ学家", "20261123"),
        ("polenologi", "花粉学ᴸᴳ", "粉ᴾᴺ学ᴸᴳ", "20261123"),
        ("polenoz", "花粉症ᴼ", "粉ᴾᴺ症ᴼ", "20261123"),
        ("otari", "海狮", "海狮ᴼ", "20261123"),
        ("pakiderm", "厚皮", "厚皮ᴾᴷ", "20261123"),
        ("polen", "花粉", "花粉ᴾᴸ", "20261123"),
        ("hektar", "百亩", "百亩ᴴ", "20261123"),
        ("tripanosom", "原兽", "原兽ᵀ", "20261123"),
        ("deism", "神主义", "神主义ᴰ", "20261123"),
        ("deist", "神家", "神家ᴰ", "20261123"),
        ("dodekaedr", "十二面ᴱ", "十二面ᴱᴰ", "20261123"),
        ("kseroftalmi", "干ᴷ目ᴼᶠ", "干ᴷ目ᴼᶠᴷ", "20261123"),
        ("metapsiki", "超ᴹ心ᴾˢ", "超ᴹ心ᴾˢᴹ", "20261123"),
        ("pedofili", "童ᴾ爱ᶠ", "童ᴾ爱ᶠᴾ", "20261123"),
        ("polifoni", "多ᴾ声ᶠᴼ", "多ᴾ声ᶠᴼᴾ", "20261123"),
        ("polipodi", "多ᴾ足ᴾᴼ", "多ᴾ足ᴾᴼᴾ", "20261123"),
        ("polenolog", "花粉学家", "花粉ᴾᴸ学家", "20261123"),
        ("polenologi", "花粉学ᴸᴳ", "花粉ᴾᴸ学ᴸᴳ", "20261123"),
        ("polenoz", "花粉症ᴼ", "花粉ᴾᴸ症ᴼ", "20261123"),
        ("impertinent", "无礼", "放肆", "20261123"),
        ("supermarkt", "超市", "市ˢ", "20261123"),
        ("manat", "海牛", "兽ᴹᴬ", "20261123"),
        ("dugong", "海牛ᴰ", "兽ᴰᴳ", "20261123"),
        ("rosmar", "海象", "海豹ᴿ", "20261123"),
        ("universitat", "大学", "学ᵁ", "20261123"),
        ("boac", "驯鹿ᴮ", "鹿ᴮ", "20261123"),
        ("karibu", "驯鹿ᴷ", "兽ᴷᴿ", "20261123"),
        ("apotek", "药店", "药ᴬ", "20261124"),
        ("banjan", "榕ᴮ", "木ᴮᴺ", "20261124"),
        ("koriz", "鼻炎", "炎ᴷᴿ", "20261124"),
        ("knot", "节ᴷ", "结ᴷᵀ", "20261124"),
        ("farmaci", "药学", "药ᶠᶜ", "20261124"),
        ("eksterm", "灭ᴱᴷ", "歼", "20261124"),
        ("kari", "虫牙", "蛀牙", "20261124"),
        ("karton", "纸板", "板ᴷ", "20261124"),
        ("kanin", "犬齿", "齿ᴷ", "20261124"),
        ("tanka", "短歌", "歌ᵀ", "20261124"),
        ("tenis", "网球", "网ᵀ", "20261124"),
        ("antarkt", "反ᴬ极ᴬ", "南ᴬ", "20261125"),
        ("strob", "松ˢ", "木ˢᵀ", "20261125"),
        ("miceli", "菌丝体", "菌ᴹᴱ", "20261125"),
        ("bradip", "树懒ᴮ", "兽ᴮᴿ", "20261125"),
        ("robur", "橡ᴿ", "木ᴿᴮ", "20261127"),
        ("au^rikulari", "木耳", "菌ᴬᵁ̆", "20261127"),
        ("futbal", "足球", "球ᶠ", "20261127"),
        ("negund", "枫ᴺ", "木ᴺᴳ", "20261127"),
        ("citron", "柠ᶜ", "果ᶜ", "20261127"),
        ("pumili", "松ᴾᴹ", "木ᴾᴹ", "20261128"),
        ("labrusk", "葡ᴸ", "草ᴸᴮ", "20261128"),
        ("dafodil", "水仙ᴰ", "草ᴰᶠ", "20261128"),
        ("kontralt", "女低音", "女低", "20261128"),
        ("aplaŭd", "拍手", "鼓ᴬ", "20261128"),
        ("satelit", "卫星", "星ˢᵀ", "20261128"),
        ("licen", "蝶ᴸᶜ", "虫ᴸᶜ", "20261128"),
        ("bibliotek", "书库", "库ᴮ", "20261128"),
        ("kastane", "栗ᴷˢ", "木ᴷᴬˢ", "20261128"),
        ("hipermetrop", "远视", "远ᴴ", "20261128"),
        ("kalson", "内裤", "裤ᴷ", "20261128"),
        ("streptopeli", "鸽ˢ", "鸟ˢᴱ", "20261128"),
        ("malus", "苹ᴹ", "木ᴹˢ", "20261128"),
        ("kolibr", "蜂鸟", "鸟ᴷᴮ", "20261128"),
        ("unau^", "树懒ᵁ", "兽ᵁ", "20261128"),
        ("mebl", "家具", "具ᴹ", "20261128"),
        ("gosipi", "棉ᴳ", "草ᴳˢ", "20261128"),
        ("kupres", "柏ᴷ", "木ᴷˢ", "20261128"),
        ("desmod", "蝠ᴰ", "兽ᴰˢ", "20261128"),
        ("stakis", "水苏ˢˢ", "草ˢᵀᴬ", "20261128"),
        ("legend", "读须", "传ᴸ", "20261128"),
        ("tazet", "水仙ᵀ", "草ᵀᶻ", "20261128"),
        ("makaon", "蝶ᴹ", "虫ᴹᴷ", "20261128"),
        ("turbot", "比目鱼ᵀ", "鱼ᵀᴮ", "20261128"),
        ("uter", "子宫", "宫ᵁ", "20261128"),
        ("pirus", "梨ᴾˢ", "木ᴾᴵ", "20261128"),
        ("eklezi", "教会", "教ᴱ", "20261128"),
        ("uterit", "子宫炎ᵀ", "宫ᵁ炎ᵀ", "20261128"),
        ("karcin", "蟹ᴷᶜ", "虾ᴷᶜ", "20261129"),
        ("ekv", "马ᴱ", "兽ᴱ", "20261129"),
        ("pecaj", "白菜", "草ᴾᶜ", "20261129"),
        ("elektrod", "电极", "极ᴱᴸ", "20261129"),
        ("teleskop", "远镜ˢᴷ", "镜ᵀ", "20261129"),
        ("kiang", "驴ᴷ", "兽ᴷ", "20261129"),
        ("stratus", "层云", "层ˢ", "20261129"),
        ("balot", "投票", "票ᴮᴬ", "20261129"),
        ("bantam", "鸡ᴮ", "鸟ᴮᴺ", "20261129"),
        ("vanes", "蝶ⱽ", "虫ⱽᴺ", "20261129"),
        ("pumik", "浮石", "磨ᴾᴹ", "20261129"),
        ("kilometr", "千ᴷᴵ米", "千ᴷ", "20261129"),
        ("milimetr", "毫米", "毫ᴹᴹ", "20261129"),
        ("pinastr", "松ᴾˢ", "木ᴾᴿ", "20261129"),
        ("pipistrel", "蝠ᴾ", "兽ᴾᴾ", "20261129"),
        ("centimetr", "厘米", "厘ᶜᴹ", "20261129"),
        ("mikoriz", "菌根", "菌ᴹᶻ", "20261129"),
        ("ding", "犬ᴰᴺ", "兽ᴰ", "20261129"),
        ("eglanteri", "玫ᴱ", "草ᴱᴬ", "20261129"),
        ("ocelot", "猫ᴼ", "兽ᴼᶜ", "20261129"),
        ("skvaten", "鲨ˢᵀ", "鱼ˢⱽ", "20261129"),
        ("larici", "松ᴸ", "木ᴸᴿ", "20261129"),
        ("pterop", "蝠ᴾᵀ", "兽ᴾᵀ", "20261129"),
        ("valabi", "袋鼠ⱽ", "兽ⱽᴸ", "20261129"),
        ("filatel", "集邮", "邮ᶠ", "20261129"),
        ("filateli", "集邮ᶠᴵ", "邮ᶠᴵ", "20261129"),
        ("instinkt", "本能", "本", "20261129"),
        ("piĵam", "睡衣", "睡ᴾ", "20261129"),
        ("molekul", "分子", "分ᴹᴸ", "20261129"),
        ("martagon", "百合ᴹ", "草ᴹᴳ", "20261129"),
        ("tine", "蛾ᵀ", "虫ᵀ", "20261129"),
        ("hospital", "医院", "医ᴴ", "20261129"),
        ("dioskore", "薯ᴰ", "草ᴰᴿ", "20261129"),
        ("sfing", "蛾ˢ", "天蛾", "20261129"),
        ("akeronti", "蛾ᴬ", "虫ᴬᴵ", "20261129"),
        ("ah^eronti", "蛾ᴬᴴ̂", "虫ᴬᴴ̂", "20261129"),
        ("atropos", "蛾ᴬᵀ", "虫ᴬᴾ", "20261129"),
        ("agarik", "茸", "菌ᴬᴳ", "20261201"),
        ("macutak", "松茸", "菌ᴹᵀ", "20261201"),
        ("amanit", "茸ᴬᴹ", "鹅膏", "20261201"),
        ("bolet", "茸ᴮ", "菇", "20261201"),
        ("kantarel", "茸ᴷᴺ", "鸡油菌", "20261201"),
        ("ŝitak", "茸ˢ̂", "菌ˢ̂", "20261201"),
        ("tremel", "茸ᵀᴹ", "菌ᵀᴹ", "20261201"),
        ("meruli", "茸ᴹᴸ", "菌ᴹᴸ", "20261201"),
        ("kortici", "茸ᴷᴿ", "菌ᴷᴿ", "20261201"),
        ("armilari", "茸ᴬᴿ", "菌ᴬᴿ", "20261201"),
        ("astre", "茸ᴬ", "菌ᴬ", "20261201"),
        ("boviste", "茸ᴮⱽ", "菌ᴮⱽ", "20261201"),
        ("entolom", "茸ᴱᴺ", "菌ᴱᴺ", "20261201"),
        ("fistulin", "茸ᶠᵀ", "菌ᶠᵀ", "20261201"),
        ("foliot", "茸ᶠᴸ", "菌ᶠᴸ", "20261201"),
        ("geastr", "茸ᴳ", "菌ᴳ", "20261201"),
        ("giromitr", "茸ᴳᴿ", "菌ᴳᴿ", "20261201"),
        ("helvel", "茸ᴴᴸ", "菌ᴴᴸ", "20261201"),
        ("hidn", "茸ᴴ", "菌ᴴ", "20261201"),
        ("hifolom", "茸ᴴᶠ", "菌ᴴᶠ", "20261201"),
        ("higrocib", "茸ᴴᴳ", "菌ᴴᴳ", "20261201"),
        ("higrofor", "茸ᴴᴿ", "菌ᴴᴿ", "20261201"),
        ("inocib", "茸ᴵ", "菌ᴵ", "20261201"),
        ("klatr", "茸ᴷ", "菌ᴷ", "20261201"),
        ("klavari", "茸ᴷⱽ", "菌ᴷⱽ", "20261201"),
        ("klitocib", "茸ᴷᴸ", "菌ᴷᴸ", "20261201"),
        ("kolibi", "茸ᴷᴮ", "菌ᴷᴮ", "20261201"),
        ("kopren", "茸ᴷᴾ", "菌ᴷᴾ", "20261201"),
        ("kortinari", "茸ᴷᴼ", "菌ᴷᴼ", "20261201"),
        ("kraterel", "茸ᴷᵀ", "菌ᴷᵀ", "20261201"),
        ("lakari", "茸ᴸ", "菌ᴸ", "20261201"),
        ("laktari", "茸ᴸᴿ", "菌ᴸᴿ", "20261201"),
        ("lepiot", "茸ᴸᴾ", "菌ᴸᴾ", "20261201"),
        ("lepist", "茸ᴸˢ", "菌ᴸˢ", "20261201"),
        ("likoperd", "茸ᴸᴷ", "菌ᴸᴷ", "20261201"),
        ("marasmi", "茸ᴹˢ", "菌ᴹˢ", "20261201"),
        ("morkel", "茸ᴹᴷ", "菌ᴹᴷ", "20261201"),
        ("paksil", "茸ᴾᴷ", "菌ᴾᴷ", "20261201"),
        ("peziz", "茸ᴾ", "菌ᴾ", "20261201"),
        ("pleu^rot", "茸ᴾᵁ̆", "菌ᴾᵁ̆", "20261201"),
        ("plute", "茸ᴾᴸ", "菌ᴾᴸ", "20261201"),
        ("polipor", "茸ᴾᴾ", "菌ᴾᴾ", "20261201"),
        ("rusul", "茸ᴿ", "菌ᴿ", "20261201"),
        ("strofari", "茸ˢᵀ", "菌ˢᵀ", "20261201"),
        ("trikolom", "茸ᵀᴷ", "菌ᵀᴷ", "20261201"),
        ("truf", "茸ᵀ", "菌ᵀ", "20261201"),
        ("volvariel", "茸ⱽᴸ", "菌ⱽᴸ", "20261201"),
        ("c^ampinjon", "茸ᶜ̂", "菌ᶜ̂", "20261201"),
        ("micen", "茸ᴹᴺ", "菌ᴹᴺ", "20261201"),
        ("kriptomeri", "杉ᴷ", "木ᴷᴿᴵ", "20261201"),
        ("kubeb", "椒ᴷ", "木ᴷᴱ", "20261201"),
        ("bagatel", "小事", "琐", "20261201"),
        ("ciklon", "气旋", "旋ᶜ", "20261201"),
        ("kairin", "鸭ᴷᴬ", "鸟ᴷᴺ", "20261201"),
        ("haliaet", "海雕", "鸟ᴴᴸ", "20261201"),
        ("anticiklon", "抗ᴬ气旋", "抗ᴬ旋ᶜ", "20261201"),
        ("katokal", "蛾ᴷ", "虫ᴷᵀ", "20261202"),
        ("kamerops", "棕ᴷ", "木ᴷᴬᴹ", "20261202"),
        ("ele", "油棕", "木ᴱᴸ", "20261202"),
        ("veter", "天气", "气ⱽ", "20261202"),
        ("stratus", "层ˢ", "层云", "20261202"),
        ("kalosom", "甲ᴷᴹ", "虫ᴷᴸ", "20261203"),
        ("cimbopogon", "香茅ᶜᴹ", "草ᶜᴮ", "20261203"),
        ("spalir", "列ˢᴾ", "系ˢᴾ", "20261203"),
        ("harpal", "甲ᴴ", "虫ᴴ", "20261205"),
        ("spatang", "海胆ˢ", "虫ˢᴾ", "20261205"),
        ("tortrik", "蛾ᵀᴿ", "虫ᵀᵀ", "20261205"),
        ("krizomel", "叶甲", "虫ᴷᴿ", "20261205"),
        ("orangutan", "猩ᴼ", "猴ᴼ", "20261205"),
        ("orangutang", "猩ᴼᴳ", "猴ᴼᴳ", "20261205"),
        ("cetoni", "甲ᶜ", "虫ᶜᵀ", "20261205"),
        ("ditisk", "甲ᴰ", "虫ᴰ", "20261205"),
        ("dermest", "甲ᴰᴿ", "虫ᴰᴿ", "20261205"),
        ("buprest", "甲ᴮᴿ", "虫ᴮᵀ", "20261205"),
        ("blapt", "甲ᴮᴾ", "虫ᴮᴾ", "20261205"),
        ("temperament", "气质", "禀", "20261205"),
        ("smilodont", "刃齿虎", "兽ˢᴹ", "20261205"),
        ("parlament", "议会", "议ᴾᴸ", "20261205"),
        ("taksodi", "杉ᵀ", "木ᵀᴷ", "20261205"),
        ("ksestobi", "甲ᴷˢ", "虫ᴷˢ", "20261206"),
        ("sorp", "果ˢᴿ", "木ˢ", "20261206"),
        ("okrom", "轻木", "木ᴼᴷ", "20261206"),
        ("orikterop", "土豚", "兽ᴼᵀ", "20261206"),
        ("orikteropod", "土豚ᴼᴰ", "兽ᴼᴰ", "20261206"),
        ("pulmonari", "肺草", "草ᴾᵁᴸᴹ", "20261206"),
        ("linc^", "私刑", "刑ᴸ", "20261206"),
        ("antifraz", "反ᴬ句", "抗ᴬ句", "20261206"),
        ("hemion", "驴ᴴ", "马ᴴ", "20261206"),
        ("kulan", "驴ᴷᴸ", "马ᴷ", "20261206"),
        ("biont", "生ᴮᴵ在ᴼ", "生ᴮᴵ将", "20261206"),
        ("verbezen", "菊ⱽᶻ", "草ⱽᶻ", "20261206"),
        ("kokcinel", "甲ᴷᴷ", "虫ᴷᶜ", "20261206"),
        ("izopropil", "异丙", "等丙", "20261206"),
        ("geotrup", "甲ᴳ", "虫ᴳ", "20261206"),
        ("izopropil", "等丙", "异丙", "20261206"),
        ("dromi", "蟹ᴰ", "虾ᴰᴿ", "20261207"),
        ("triceratop", "三角龙", "龙ᵀ", "20261207"),
        ("muskarden", "睡鼠ᴹ", "鼠ᴹᴿ", "20261211"),
        ("anodont", "蚌ᴬ", "贝ᴬ", "20261211"),
        ("serval", "猫ˢ", "兽ˢ", "20261211"),
        ("pudu", "鹿ᴾ", "兽ᴾ", "20261211"),
        ("ojstr", "蝇ᴼ", "虫ᴼ", "20261211"),
        ("s^pat", "锹", "耕ˢ̂", "20261211"),
        ("cece", "蝇ᶜ", "虫ᶜ", "20261211"),
        ("glosin", "蝇ᴳ", "虫ᴳᴺ", "20261211"),
        ("vukeri", "丝虫ⱽ", "虫ⱽᴷ", "20261212"),
        ("paleont", "古ᴾ在ᴼ", "古ᴾᴺ", "20261212"),
        ("paleontolog", "古ᴾ在ᴼ学家", "古ᴾᴺ学家", "20261212"),
        ("paleontologi", "古ᴾ在ᴼ学ᴸᴳ", "古ᴾᴺ学ᴸᴳ", "20261212"),
        ("holoste", "全ᴴ骨", "硬骨", "20261212"),
        ("onkocerk", "丝虫ᴼ", "盘尾", "20261212"),
        ("skafark", "赤贝", "贝ˢ", "20261212"),
        ("mazam", "鹿ᴹ", "兽ᴹᶻ", "20261212"),
        ("gvemul", "鹿ᴳ", "兽ᴳᴹ", "20261212"),
        ("blastocer", "鹿ᴮᴸ", "兽ᴮˢ", "20261212"),
        ("barbaden", "蔓ᴮ", "西番莲", "20261212"),
        ("dikotom", "二ᴰᴷ切ᵀᴼ", "叉ᴰ", "20261212"),
        ("marsupial", "袋ᴹᴸ", "兽ᴹˢ", "20261216"),
        ("koal", "袋ᴷᴸ", "兽ᴷᴸ", "20261216"),
        ("falanger", "袋ᶠ", "兽ᶠᴸ", "20261216"),
        ("kironekt", "袋ᴷ", "兽ᴷᵀ", "20261216"),
        ("h^ironekt", "袋ᴴ̂", "兽ᴴ̂", "20261216"),
        ("kaŭpoks", "牛痘", "痘ᴷ", "20261216"),
        ("paleozoik", "古ᴾ生", "古生", "20261216"),
        ("antheli", "反ᴬ日ᴴᴱ", "抗ᴬᴺ日ᴴᴱ", "20261216"),
        ("antistrof", "反ᴬ节ˢᵀ", "抗ᴬ节ˢᵀ", "20261216"),
        ("ant", "反ᴬ", "抗ᴬᴺ", "20261216"),
        ("efedr", "麻黄", "木ᴱᶠ", "20261216"),
        ("pteraspid", "翅甲", "翼甲", "20261216"),
        ("pteraspidmorf", "翅甲形ᴹ", "翼甲形ᴹ", "20261216"),
        ("ikon", "像ᴵ", "圣像", "20261216"),
        ("grapfrukt", "柑ᴳ", "果ᴳᴿ", "20261216"),
        ("pampelmus", "柑ᴾ", "果ᴾ", "20261216"),
        ("komedi", "喜剧", "剧ᴷ", "20261216"),
        ("tragedi", "悲剧", "悲ᵀ", "20261216"),
        ("ikonografi", "像ᴵ志ᴳ", "圣像志ᴳ", "20261216"),
        ("ikonoklast", "像ᴵ屑", "圣像屑", "20261216"),
        ("ikonologi", "像ᴵ学ᴸᴳ", "圣像学ᴸᴳ", "20261216"),
        ("ikonoskop", "像ᴵ镜ˢᴷ", "圣像镜ˢᴷ", "20261216"),
        ("ikonostaz", "像ᴵ滞ˢᶻ", "圣像滞ˢᶻ", "20261216"),
        ("geometr", "地ᴳ计ᴹ", "地ᴳ测ᴹᴱ", "20261216"),
        ("perimetr", "围ᴾ计ᴹ", "围ᴾ测ᴹᴱ", "20261216"),
        ("diametr", "通ᴰ计ᴹ", "通ᴰ测ᴹᴱ", "20261216"),
        ("metrologi", "计ᴹ学ᴸᴳ", "米学ᴸᴳ", "20261216"),
        ("izometr", "等ᴵ计ᴹ", "等ᴵ米", "20261216"),
        ("metri", "计ᴹᵀ", "测ᴹᵀ", "20261216"),
        ("trigonometri", "三角ᵀᴿ计ᴹᵀ", "三角ᵀᴿ测ᴹᵀ", "20261216"),
        ("adaptometri", "适ᴬ计ᴹᵀ", "适ᴬ测ᴹᵀ", "20261216"),
        ("aerometri", "气计ᴹᵀ", "气测ᴹᵀ", "20261216"),
        ("alkalometri", "碱ᴬ计ᴹᵀ", "碱ᴬ测ᴹᵀ", "20261216"),
        ("altometri", "高计ᴹᵀ", "高测ᴹᵀ", "20261216"),
        ("hipsometri", "高ᴴ计ᴹᵀ", "高ᴴ测ᴹᵀ", "20261216"),
        ("anemometri", "风ᴬ计ᴹᵀ", "风ᴬ测ᴹᵀ", "20261216"),
        ("antropometri", "人ᴬ计ᴹᵀ", "人ᴬ测ᴹᵀ", "20261216"),
        ("batometri", "深ᴮ计ᴹᵀ", "深ᴮ测ᴹᵀ", "20261216"),
        ("biometri", "生ᴮᴼ计ᴹᵀ", "生ᴮᴼ测ᴹᵀ", "20261216"),
        ("ciklometri", "环ᶜ计ᴹᵀ", "环ᶜ测ᴹᵀ", "20261216"),
        ("densometri", "密计ᴹᵀ", "密测ᴹᵀ", "20261216"),
        ("fonometri", "声ᶠᴼ计ᴹᵀ", "声ᶠᴼ测ᴹᵀ", "20261216"),
        ("fotometri", "光ᶠ计ᴹᵀ", "光ᶠ测ᴹᵀ", "20261216"),
        ("geometri", "地ᴳ计ᴹᵀ", "地ᴳ测ᴹᵀ", "20261216"),
        ("goniometri", "角ᴳ计ᴹᵀ", "角ᴳ测ᴹᵀ", "20261216"),
        ("gravimetri", "重ᴳ计ᴹᵀ", "重ᴳ测ᴹᵀ", "20261216"),
        ("gravitometri", "引ᴳ计ᴹᵀ", "引ᴳ测ᴹᵀ", "20261216"),
        ("hidrometri", "水ᴴ计ᴹᵀ", "水ᴴ测ᴹᵀ", "20261216"),
        ("higrometri", "湿ᴴᴳ计ᴹᵀ", "湿ᴴᴳ测ᴹᵀ", "20261216"),
        ("interferometri", "涉ᴵ计ᴹᵀ", "涉ᴵ测ᴹᵀ", "20261216"),
        ("izometri", "等ᴵ计ᴹᵀ", "等ᴵ测ᴹᵀ", "20261216"),
        ("jodometri", "碘计ᴹᵀ", "碘测ᴹᵀ", "20261216"),
        ("kolormetri", "色计ᴹᵀ", "色测ᴹᵀ", "20261216"),
        ("kolorometri", "色计ᴹᵀᴷᴼ", "色测ᴹᵀᴷᴼ", "20261216"),
        ("kraniometri", "颅计ᴹᵀ", "颅测ᴹᵀ", "20261216"),
        ("kriometri", "冻计ᴹᵀ", "冻测ᴹᵀ", "20261216"),
        ("kronometri", "时ᴷ计ᴹᵀ", "时ᴷ测ᴹᵀ", "20261216"),
        ("optometri", "视ᴼ计ᴹᵀ", "视ᴼ测ᴹᵀ", "20261216"),
        ("pelvometri", "盆计ᴹᵀ", "盆测ᴹᵀ", "20261216"),
        ("planimetri", "平ᴾ计ᴹᵀ", "平ᴾ测ᴹᵀ", "20261216"),
        ("sakarometri", "蔗计ᴹᵀ", "蔗测ᴹᵀ", "20261216"),
        ("sensometri", "感ˢˢ计ᴹᵀ", "感ˢˢ测ᴹᵀ", "20261216"),
        ("spektrometri", "谱计ᴹᵀ", "谱测ᴹᵀ", "20261216"),
        ("spirometri", "息计ᴹᵀ", "息测ᴹᵀ", "20261216"),
        ("stekiometri", "配比计ᴹᵀ", "配比测ᴹᵀ", "20261216"),
        ("stereometri", "立体计ᴹᵀ", "立体测ᴹᵀ", "20261216"),
        ("telemetri", "远计ᴹᵀ", "远测ᴹᵀ", "20261216"),
        ("tensimetri", "压ᵀ计ᴹᵀ", "压ᵀ测ᴹᵀ", "20261216"),
        ("termometri", "热ᵀ计ᴹᵀ", "热ᵀ测ᴹᵀ", "20261216"),
        ("metr", "计ᴹ", "测ᴹᴱ", "20261216"),
        ("bonazi", "野鸡", "鸟ᴮᶻ", "20261214"),
        ("poliplektr", "野鸡ᴾ", "鸟ᴾᴼᴸ", "20261214"),
        ("petrol", "岩ᴾ油", "油ᴾ", "20261214"),
        ("ideologi", "意学ᴸᴳ", "观ᴵ", "20261214"),
        ("fortunel", "柑ᶠ", "木ᶠᴿ", "20261214"),
        ("manihot", "薯ᴹᴴ", "草ᴹᴴ", "20261214"),
        ("paleolitik", "古ᴾ石ᴸᵀ纪", "古ᴾ石ᴸᵀ学ᴵ", "20261214"),
        ("mezolitik", "中石ᴸᵀ纪", "中石ᴸᵀ学ᴵ", "20261214"),
        ("neolitik", "新ᴺᴱ石ᴸᵀ纪", "新ᴺᴱ石ᴸᵀ学ᴵ", "20261214"),
        ("epipaleolitik", "后ᴱ古ᴾ石ᴸᵀ纪", "后ᴱ古ᴾ石ᴸᵀ学ᴵ", "20261214"),
        ("mezolitik", "中石ᴸᵀ纪", "中o石ᴸᵀ纪", "20261214"),
        ("sekvojadendr", "巨杉", "木ˢᴶ", "20261213"),
        ("pterodaktil", "翅指ᴰ", "龙ᴾᴰ", "20261213"),
        ("glac^er", "冰河", "冰川", "20261213"),
        ("fenik", "棕ᶠ", "木ᶠᴺ", "20261213"),
        ("metroksil", "棕ᴹ", "木ᴹᴱ", "20261213"),
        ("lori", "鹦ᴸ", "鸟ᴸᴿ", "20261213"),
        ("merg^", "鸭ᴹ", "鸟ᴹᴿ", "20261213"),
        ("ljam", "驼ᴸ", "兽ᴸᴶ", "20261213"),
        ("venad", "鹿ⱽ", "兽ⱽᴺ", "20261213"),
        ("gvanak", "驼ᴳ", "兽ᴳⱽ", "20261213"),
        ("kladik", "支ᴷ学ᴵ", "支学", "20261213"),
        ("akumulator", "累具ᴬ", "蓄电", "20261213"),
        ("geotermik", "地ᴳ热ᵀ学ᴵ", "地热学", "20261213"),
        ("sinonimik", "共ˢ名ᴼ学ᴵ", "共名学", "20261213"),
        ("epigrafik", "表ᴱ记ᴳ学ᴵ", "表记学", "20261213"),
        ("tadorn", "鸭ᵀ", "鸟ᵀᴰ", "20261213"),
        ("somateri", "鸭ˢ", "鸟ˢᴹ", "20261213"),
        ("melopsitak", "鹦ᴹ", "鸟ᴹᴸ", "20261213"),
        ("akantias", "鲨ᴬ", "鱼ᴬᴷ", "20261213"),
        ("falen", "蛾ᶠ", "虫ᶠᴸ", "20261213"),
        ("zigen", "蛾ᶻ", "虫ᶻ", "20261213"),
        ("kopris", "甲ᴷᴾ", "虫ᴷᴾ", "20261213"),
        ("saturni", "蛾ˢᵀ", "虫ˢᵀ", "20261213"),
        ("cicindel", "甲ᶜᶜ", "虫ᶜᶜ", "20261213"),
        ("nekrofor", "甲ᴺ", "虫ᴺᴷ", "20261213"),
        ("termoreguligil", "热ᵀ规使具", "热规使具", "20261213"),
        ("termometr", "热ᵀ计ᴹ", "计ᵀ", "20261213"),
        ("safran", "西红花", "藏红花", "20261213"),
        ("fonetik", "音ᶠᴼ学ᴵ", "音ᶠ", "20261213"),
        ("latir", "豆ᴸᵀ", "香豌豆", "20261213"),
        ("polikromi", "多ᴾ色ᴷᴵ", "彩ᴾ", "20261213"),
        ("feminism", "女ᶠᴱ主义", "女ᶠ", "20261213"),
        ("marki", "边区", "疆", "20261213"),
        ("oniks", "玉ᴼ", "玛瑙", "20261213"),
        ("lukt", "斗", "搏", "20261213"),
        ("astronomi", "星ᴬ学ᴺ", "天ᴬ", "20261213"),
        ("megateri", "巨ᴹᴱ兽ᵀ", "兽ᴹᴳ", "20261213"),
        ("karab", "甲ᴷᴮ", "虫ᴷᴮ", "20261213"),
        ("elafr", "甲ᴱ", "虫ᴱᶠ", "20261213"),
        ("veŝt", "衣ⱽˢ̂", "坎", "20261213"),
        ("telegraf", "远记ᴳ", "报ᵀ", "20261213"),
        ("anobi", "甲ᴬ", "虫ᴬᴺ", "20261213"),
        ("antinomi", "反ᴬ律ᴺ", "抗ᴬ律ᴺ", "20261213"),
        ("lamn", "鲨ᴸ", "鱼ᴸᴹ", "20261213"),
        ("fonograf", "声ᶠᴼ记ᴳ", "声ᶠ", "20261213"),
        ("magnetofon", "磁声ᶠᴼ", "磁ᴹᶠ", "20261213"),
        ("kredit", "信受", "贷", "20261213"),
        ("trilobit", "三叶ᴸ虫", "三叶ᴸ受", "20261213"),
        ("tenebri", "甲ᵀ", "虫ᵀᴺ", "20261212"),
        ("cerambik", "甲ᶜᴿ", "虫ᶜᴹ", "20261212"),
        ("drozofil", "蝇ᴰ", "虫ᴰᶻ", "20261212"),
        ("tang", "摇ᵀ", "颠", "20261212"),
        ("beladon", "茄ᴮ", "颠ᴮ", "20261212"),
        ("atrop", "茄ᴬᵀ", "颠ᴬ", "20261212"),
        ("antipartikl", "反ᴬ粒ᴾ", "抗ᴬ粒ᴾ", "20261212"),
        ("antikorpuskl", "反ᴬ粒ᴷ", "抗ᴬ粒ᴷ", "20261212"),
        ("antineu^trin", "反ᴬ中微子", "抗ᴬ中微子", "20261212"),
        ("antitez", "反ᴬ题ᵀᶻ", "抗ᴬ题ᵀᶻ", "20261212"),
        ("antipod", "反ᴬ足ᴾᴼ", "抗ᴬ足ᴾᴼ", "20261212"),
        ("antiproton", "反ᴬ质子子ᴼ", "抗ᴬ质子子ᴼ", "20261212"),
        ("inĝenier", "技师", "技ᴵ", "20261212"),
        ("sakarid", "蔗子", "糖ˢᴰ", "20261212"),
        ("paleontologi", "古ᴾ在ᴼ学ᴸᴳ", "古学ᴾ", "20261212"),
        ("paleontolog", "古ᴾ在ᴼ学家", "古学家ᴾ", "20261212"),
    )
    for root, current_body, old_body, date in aliases:
        current = [row for row in rows if row["source_root"] == root and row["kanji"] == current_body]
        if not current:
            continue
        if len(current) != 1:
            raise ValueError(f"Expected one current reverse mapping for {root}")
        existing = [row for row in rows if row["kanji"] == old_body]
        if any(row["esperanto"] != to_unicode_esperanto_root(root) for row in existing):
            raise ValueError(f"Historical alias {old_body} conflicts with another root")
        if not existing:
            rows.append({**current[0], "kanji": old_body, "source_line": f"reverse-alias:{date}"})

    rows.sort(key=lambda row: (-len(row["kanji"]), row["priority"], row["kanji"], row["esperanto"]))
    return rows


def current_rows_from_all_json(data: dict) -> list[dict[str, object]]:
    """Add the separately approved current-edition senses, never to custom input.

    The ordinary Monaco completion keeps its existing one-spelling owner. Only
    the current reverter receives this explicitly selected sense's extra key.
    Both the source data and the sense projection are pinned by the manifest.
    """
    import hashlib

    root = Path(__file__).resolve().parents[1]
    manifest = json.loads((root / "data/current_dictionary_source.json").read_bytes())
    bundled_path = root / "data/monaco_source_20261017.json"
    bundled = bundled_path.read_bytes()
    if hashlib.sha256(bundled).hexdigest() != manifest["monaco_all_sha256"]:
        raise ValueError("Current source bytes do not match the approved manifest")
    if data != json.loads(bundled):
        raise ValueError("Current sense assignments require the exact approved source")
    sense_path = root / "data/explicit_sense_assignments_20261111.json"
    raw = sense_path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != manifest["explicit_sense_assignments_sha256"]:
        raise ValueError("Current sense assignments do not match the approved manifest")
    senses = json.loads(raw)
    if senses.get("schema_version") != 1:
        raise ValueError("Unsupported explicit-sense assignment data")
    rows = rows_from_all_json(data)
    # Some normal learner forms retain a literal linking i from their decomposition.
    # Record only the spellings produced by the reviewed forward data in the bundled edition.
    owners = {row["kanji"]: row for row in rows}
    for root_name, body, retained_vowels in (
        ("metapsiki", "超ᴹ心ᴾˢ", ("i",)),
        ("polipodi", "多ᴾ足ᴾᴼ", ("i",)),
        ("kseroftalmi", "干ᴷ目ᴼᶠ", ("io",)),
        ("pedofili", "童ᴾ爱ᶠ", ("io",)),
        ("polifoni", "多ᴾ声ᶠᴼ", ("io", "ia")),
    ):
        base = owners[body]
        if base["esperanto"] != root_name:
            raise ValueError(f"Unexpected single-root owner for {body}")
        for vowels in retained_vowels:
            key = body + vowels
            if key in owners:
                raise ValueError(f"Conflicting normal-form key {key}")
            rows.append({**base, "kanji": key, "esperanto": root_name + vowels[1:],
                         "source_line": "learner-form:20261123"})
    # The prefix 反ᴬ is ant on its own. Only these compound spellings use
    # anti instead. Keep both the normal and explicitly delimited neutron.
    for key, reading in (
        ("反ᴬ中ᴺᴱ子ᴼ", "antineŭtron"),
        ("反ᴬ中子ᴺ", "antineŭtron"),
        ("反ᴬ质ᴹ", "antimateri"),
    ):
        if key in owners:
            raise ValueError(f"Conflicting learner form {key}")
        rows.append({"kanji": key, "esperanto": reading, "priority": 0,
                     "source_root": reading, "source_line": "learner-form:20261212"})
    # Current anti- compounds keep their canonical full spelling as well as the earlier forms above.
    for key, reading in (("反ᴬᴺ中ᴺᴱ子ᴼ", "antineŭtron"), ("反ᴬᴺ质ᴹ", "antimateri")):
        if key in owners:
            raise ValueError(f"Conflicting learner form {key}")
        rows.append({"kanji": key, "esperanto": reading, "priority": 0,
                     "source_root": reading, "source_line": "learner-form:20261219"})
    # Preserve the complete learner displays only. 无ᴬ already supplies an,
    # and the medial o in the pressure gauge name links the two elements.
    for key, reading, canonical in (
        ("无ᴬn气o生ᴮᴵ", "anaerobi", "无ᴬ气生ᴮᴵ"),
        ("压ᴹᴺo计ᴹ", "manometr", "压ᴹᴺ计ᴹ"),
    ):
        if canonical not in owners or owners[canonical]["esperanto"] != reading:
            raise ValueError(f"Missing current spelling for {reading}")
        if key in owners:
            raise ValueError(f"Conflicting learner form {key}")
        rows.append({"kanji": key, "esperanto": reading, "priority": 0,
                     "source_root": reading, "source_line": "learner-form:20261219"})
    # The learner edition keeps the i of form+i. Without full keys 蚁
    # would be read as formik even in these two chemical compounds.
    for root, canonical, body in (("formiat", "蚁盐ᴬ", "蚁i盐ᴬ"),
                                  ("formiil", "蚁基ᴵ", "蚁i基ᴵ"),
                                  # The previous learner form also needs an explicit key
                                  # in plain CSV exports, which omit the 盐ᴬ supplement.
                                  ("formiat", "蚁盐ᴬ", "形i盐ᴬ")):
        if owners.get(canonical, {}).get("esperanto") != root or body in owners:
            raise ValueError(f"Unexpected owner of {canonical} or {body}")
        rows.append({"kanji": body, "esperanto": root, "priority": 0,
                     "source_root": root, "source_line": "learner-form:20261221-formi"})
    # In the previous learner form of orelstrig, 耳猫 would match
    # karakal before the reader reached the owl. Preserve the complete
    # spelling in the current edition while leaving 耳猫 intact on its own.
    if (owners.get("耳", {}).get("esperanto") != "orel"
            or owners.get("猫头鹰", {}).get("esperanto") != "strig"
            or "耳猫头鹰" in owners):
        raise ValueError("Unexpected owner of the historical orelstrig spelling")
    rows.append({"kanji": "耳猫头鹰", "esperanto": "orelstrig", "priority": 0,
                 "source_root": "orelstrig", "source_line": "learner-form:20261221"})
    # Keep the old learner spelling of the rhino confined to this edition.
    if owners.get("犀", {}).get("esperanto") != "rinocer" or "鼻ᴿo角" in owners:
        raise ValueError("Unexpected owner of a rhinoceros spelling")
    rows.append({"kanji": "鼻ᴿo角", "esperanto": "rinocer", "priority": 0,
                 "source_root": "rinocer", "source_line": "learner-form:20261220"})
    # The learner display spells the initial a separately. Keep this
    # alias out of fixed historical dictionaries and arbitrary uploads.
    if owners.get("气候化", {}).get("esperanto") != "aklimatiz" or "a气候化" in owners:
        raise ValueError("Unexpected owner of the acclimatization spelling")
    rows.append({"kanji": "a气候化", "esperanto": "aklimatiz", "priority": 0,
                 "source_root": "aklimatiz", "source_line": "learner-form:20261220"})
    # Chemical in is word-specific. Never expose 碱ᴵ as a standalone suffix.
    for key, owner in (("麻黄", "efedr"), ("麻黄碱", "efedrin"), ("伪ᴾ", "pseŭdo"), ("女", "in")):
        if key not in owners or owners[key]["esperanto"] != owner:
            raise ValueError(f"Unexpected ephedrine component owner for {key}")
    for key, reading in (("麻黄碱ᴵ", "efedrin"), ("伪ᴾ麻黄碱ᴵ", "pseŭdoefedrin")):
        if key in owners:
            raise ValueError(f"Conflicting learner form {key}")
        rows.append({"kanji": key, "esperanto": reading, "priority": 0,
                     "source_root": reading, "source_line": "learner-form:20261216"})
    # Whole normal spellings consume the learner gloss 基 as part of 丙基.
    # A plain leading 异 here belongs to fremd; the marked spelling belongs to izo.
    for key, owner in (("异丙", "izopropil"), ("异", "fremd"), ("丙", "propil"), ("等ᴵ", "izo"), ("等", "egal")):
        if owners[key]["esperanto"] != owner:
            raise ValueError(f"Unexpected component owner for {key}")
    for key, reading in (("异ᴵ丙基", "izopropil"), ("等ᴵ丙基", "izopropil"), ("异丙基", "fremdpropil"), ("等丙基", "egalpropil")):
        if key in owners:
            raise ValueError(f"Conflicting learner form {key}")
        rows.append({"kanji": key, "esperanto": reading, "priority": 0,
                     "source_root": reading, "source_line": "learner-form:20261206"})
    for sense in senses["senses"]:
        if sense.get("edition") != "current" or sense.get("selection") != "explicit_occurrence":
            raise ValueError("Only explicitly selected current-edition senses are supported")
        owner = sense["root"]
        body = sense["display"]
        if not owner or not body or body == sense["reserved_bare"]:
            raise ValueError("Explicit sense needs a distinct nonempty identifier")
        base = [row for row in rows
                if row["source_root"] == owner
                and row["kanji"] == sense["default_display"]]
        if len(base) != 1 or base[0]["esperanto"] != owner:
            raise ValueError("Explicit sense's established base owner has changed")
        if any(row["kanji"] == body for row in rows):
            raise ValueError("Explicit sense key conflicts with an existing key")
        rows.append({**base[0], "kanji": body,
                     "source_line": "explicit-sense:" + sense["sense_key"] + ":20261111"})
    rows.sort(key=lambda row: (-len(row["kanji"]), row["priority"], row["kanji"], row["esperanto"]))
    return rows


def write_rows(rows: list[dict[str, object]], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["esperanto", "kanji", "priority", "source_root", "source_line"],
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    if len(sys.argv) == 1:
        in_path = default_monaco_source()
        out_path = CURRENT_CSV
    elif len(sys.argv) == 3:
        in_path = Path(sys.argv[1])
        out_path = Path(sys.argv[2])
    else:
        print(
            "Usage: tools/build_reverter_dictionary_from_all_json.py [<all.json> <out.csv>]",
            file=sys.stderr,
        )
        return 2

    if out_path.resolve() == CURRENT_CSV.resolve():
        try:
            validate_current_source(in_path)
        except (OSError, ValueError) as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
    data = json.loads(in_path.read_text(encoding="utf-8"))
    rows = (current_rows_from_all_json(data) if out_path.resolve() == CURRENT_CSV.resolve()
            else rows_from_all_json(data))
    write_rows(rows, out_path)

    print(f"wrote {len(rows)} rows to {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
