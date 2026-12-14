"""
決まった形の文（球団名・日付・試合結果・シーズン別ページの定型文など）を、規則で英語・スペイン語にする。
tools/build_i18n.py から使います。手で書いた翻訳（tools/i18n/<言語>/*.txt）があれば、そちらが優先です。
"""
import re

TEAMS = {
    "ブルワーズ": "Brewers", "パドレス": "Padres", "ジャイアンツ": "Giants", "ナショナルズ": "Nationals",
    "カブス": "Cubs", "ドジャース": "Dodgers", "レッズ": "Reds", "カージナルス": "Cardinals", "マリナーズ": "Mariners",
    "インディアンス": "Indians", "ガーディアンズ": "Guardians", "ダイヤモンドバックス": "D-backs", "Dバックス": "D-backs",
    "ホワイトソックス": "White Sox", "メッツ": "Mets", "フィリーズ": "Phillies", "パイレーツ": "Pirates",
    "ブレーブス": "Braves", "マーリンズ": "Marlins", "アスレチックス": "Athletics", "アストロズ": "Astros",
    "レンジャーズ": "Rangers", "エンゼルス": "Angels", "ロイヤルズ": "Royals", "ツインズ": "Twins",
    "タイガース": "Tigers", "オリオールズ": "Orioles", "ヤンキース": "Yankees", "レッドソックス": "Red Sox",
    "ブルージェイズ": "Blue Jays", "レイズ": "Rays", "ロッキーズ": "Rockies",
}
COUNTRIES = {
    "en": {"ベネズエラ代表": "Venezuela", "ドミニカ共和国": "Dominican Republic", "日本": "Japan", "アメリカ": "United States",
           "イスラエル": "Israel", "オランダ": "Netherlands", "ニカラグア": "Nicaragua"},
    "es": {"ベネズエラ代表": "Venezuela", "ドミニカ共和国": "República Dominicana", "日本": "Japón", "アメリカ": "Estados Unidos",
           "イスラエル": "Israel", "オランダ": "Países Bajos", "ニカラグア": "Nicaragua"},
}
PITCHES = {
    "en": {"4シーム": "four-seamer", "シンカー": "sinker", "カッター": "cutter", "スライダー": "slider", "カーブ": "curveball",
           "チェンジアップ": "changeup", "スイーパー": "sweeper", "スプリット": "splitter", "ナックルカーブ": "knuckle curve"},
    "es": {"4シーム": "recta de cuatro costuras", "シンカー": "sinker", "カッター": "cutter", "スライダー": "slider",
           "カーブ": "curva", "チェンジアップ": "cambio", "スイーパー": "sweeper", "スプリット": "splitter",
           "ナックルカーブ": "nudillo-curva"},
}
MONTHS = {
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
    "es": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"],
}
SITE = {"en": "Senzatela Fan Site (unofficial)", "es": "Sitio de fans de Senzatela (no oficial)"}
FRAC = {"1/3": "⅓", "2/3": "⅔"}


def team(lang, s):
    s = s.strip()
    at = s.startswith("@")
    name = s[1:] if at else s
    if name in TEAMS:
        n = TEAMS[name]
    elif name in COUNTRIES[lang]:
        n = COUNTRIES[lang][name]
    else:
        return None
    return ("@" if at else "") + n


def md(lang, m, d):
    m, d = int(m), int(d)
    return "%s %d" % (MONTHS["en"][m - 1][:3] + ("." if m not in (5, 6, 7) else ""), d) if lang == "en" else "%d de %s" % (d, MONTHS["es"][m - 1])


def month(lang, m):
    return MONTHS[lang][int(m) - 1]


def ip(lang, s):
    """'6回 2/3' → '6⅔'"""
    m = re.match(r"^(\d+)回(?: ?(\d/3))?$", s.strip())
    if not m:
        return None
    return m.group(1) + (FRAC[m.group(2)] if m.group(2) else "")


def when(lang, s):
    """年表の見出しの日付（2017年、2022年4月23日、2025〜26年オフ など）"""
    s = s.strip()
    en = lang == "en"
    M = MONTHS[lang]
    pats = [
        (r"^(\d{4})$", lambda g: g[0]),
        (r"^(\d{4})年$", lambda g: g[0]),
        (r"^(\d{4})年(\d+)月(\d+)日$", lambda g: (("%s %s, %s" % (M[int(g[1]) - 1], g[2], g[0])) if en else ("%s de %s de %s" % (g[2], M[int(g[1]) - 1], g[0])))),
        (r"^(\d{4})年(\d+)月$", lambda g: ("%s %s" % (M[int(g[1]) - 1], g[0])) if en else ("%s de %s" % (M[int(g[1]) - 1], g[0]))),
        (r"^(\d{4})年(\d+)月〜$", lambda g: ("from %s %s" % (M[int(g[1]) - 1], g[0])) if en else ("desde %s de %s" % (M[int(g[1]) - 1], g[0]))),
        (r"^(\d{4})年(\d+)〜(\d+)月$", lambda g: ("%s–%s %s" % (M[int(g[1]) - 1], M[int(g[2]) - 1], g[0])) if en else ("%s–%s de %s" % (M[int(g[1]) - 1], M[int(g[2]) - 1], g[0]))),
        (r"^(\d{4})年(\d+)月〜(\d+)月$", lambda g: ("%s–%s %s" % (M[int(g[1]) - 1], M[int(g[2]) - 1], g[0])) if en else ("%s–%s de %s" % (M[int(g[1]) - 1], M[int(g[2]) - 1], g[0]))),
        (r"^(\d{4})〜(\d{4})年$", lambda g: "%s–%s" % (g[0], g[1])),
        (r"^(\d{4})〜(\d{2})年$", lambda g: "%s–%s" % (g[0], g[1])),
        (r"^(\d{4})〜(\d{2})年オフ$", lambda g: ("%s–%s offseason" % (g[0], g[1])) if en else ("receso %s-%s" % (g[0], g[1]))),
        (r"^(\d{4})年オフ$", lambda g: ("%s offseason" % g[0]) if en else ("receso de %s" % g[0])),
        (r"^(\d{4})年シーズン$", lambda g: ("%s season" % g[0]) if en else ("temporada %s" % g[0])),
        (r"^(\d{4})年通年$", lambda g: ("all of %s" % g[0]) if en else ("todo %s" % g[0])),
        (r"^(\d{4})年春$", lambda g: ("spring %s" % g[0]) if en else ("primavera de %s" % g[0])),
        (r"^(\d{4})年夏$", lambda g: ("summer %s" % g[0]) if en else ("verano de %s" % g[0])),
        (r"^(\d{4})年秋$", lambda g: ("fall %s" % g[0]) if en else ("otoño de %s" % g[0])),
        (r"^(\d{4})→(\d{4})$", lambda g: "%s → %s" % (g[0], g[1])),
        (r"^(\d{4})年(\d+)月(\d+)日〜$", lambda g: ("from %s %s, %s" % (M[int(g[1]) - 1], g[2], g[0])) if en else ("desde el %s de %s de %s" % (g[2], M[int(g[1]) - 1], g[0]))),
    ]
    for p, f in pats:
        m = re.match(p, s)
        if m:
            return f(m.groups())
    return None


def result(lang, s):
    m = re.match(r"^([○●△])(\d+-\d+)(?:（延長(\d+)回）|\(延長(\d+)回\))?$", s)
    if not m:
        return None
    w = {"○": {"en": "W", "es": "G"}, "●": {"en": "L", "es": "P"}, "△": {"en": "T", "es": "E"}}[m.group(1)][lang]
    ex = m.group(3) or m.group(4)
    return "%s %s%s" % (w, m.group(2), (" (%s inn.)" % ex if lang == "en" else " (%s entr.)" % ex) if ex else "")


def decision(lang, s):
    parts = s.split("・")
    out = []
    lab = {"en": {"勝": "W", "敗": "L", "セーブ": "SV", "ホールド": "HLD", "セーブ失敗": "BS"},
           "es": {"勝": "G", "敗": "P", "セーブ": "SV", "ホールド": "HLD", "セーブ失敗": "SV fallido"}}[lang]
    for p in parts:
        m = re.match(r"^(勝|敗|セーブ失敗|セーブ|ホールド)(?:（([\d-]+)）|\(([\d-]+)\))?$", p)
        if not m:
            return None
        n = m.group(2) or m.group(3)
        out.append(lab[m.group(1)] + (" (%s)" % n if n else ""))
    return ", ".join(out)


def pitch_list(lang, s):
    items = re.findall(r"([^、（]+)（([\d.]+%)）", s)
    names = []
    for n, p in items:
        nn = PITCHES[lang].get(n.strip())
        if not nn:
            return None
        names.append("%s (%s)" % (nn, p))
    if not names:
        return None
    if len(names) == 1:
        return names[0]
    j = " and " if lang == "en" else " y "
    return ", ".join(names[:-1]) + j + names[-1]


def changes(lang, s):
    out = []
    for n, verb, a, b in re.findall(r"([^、（]+?)を(増やし|減らし)（([\d.]+%)→([\d.]+%)）", s):
        p = PITCHES[lang].get(n.strip())
        if not p:
            return None
        if lang == "en":
            out.append("%s %s (%s → %s)" % ("more" if verb == "増やし" else "fewer", p if p.endswith("s") else p + "s", a, b))
        else:
            out.append("%s %s (%s → %s)" % ("más" if verb == "増やし" else "menos", p, a, b))
    if not out:
        return None
    return (", ".join(out[:-1]) + (" and " if lang == "en" else " y ") + out[-1]) if len(out) > 1 else out[0]


REF_LABEL = [
    (r"^MLB Stats API（試合別記録・シーズン成績）$", {"en": "MLB Stats API (game logs and season stats)", "es": "MLB Stats API (registros por juego y temporada)"}),
    (r"^Baseball-Reference（(\d{4})年の登板記録）$", {"en": "Baseball-Reference ({0} game log)", "es": "Baseball-Reference (registro de juegos de {0})"}),
    (r"^MLB Stats API（(\d{4})年の登板記録）$", {"en": "MLB Stats API ({0} game log)", "es": "MLB Stats API (registro de juegos de {0})"}),
    (r"^MLB Stats API（WBC 2026の登板記録）$", {"en": "MLB Stats API (WBC 2026 game log)", "es": "MLB Stats API (registro del Clásico Mundial 2026)"}),
    (r"^MLB Stats API（マイナー・ウィンターリーグ年度別成績）$", {"en": "MLB Stats API (minor league and winter league stats by year)", "es": "MLB Stats API (números por año en las menores y la liga invernal)"}),
    (r"^MLB.com球団発表$", {"en": "MLB.com team announcement", "es": "Anuncio del equipo en MLB.com"}),
    (r"^ロッキーズ球団発表$", {"en": "Rockies announcement", "es": "Anuncio de los Rockies"}),
    (r"^MLB Stats API（WBC・強化試合の記録）$", {"en": "MLB Stats API (WBC and exhibition games)", "es": "MLB Stats API (Clásico Mundial y juegos de exhibición)"}),
]


LANGNAME = {"en": {"スペイン語": "Spanish", "英語": "English", "日本語": "Japanese", "ベネズエラ": "Venezuela", "アメリカ": "U.S."},
            "es": {"スペイン語": "en español", "英語": "en inglés", "日本語": "en japonés", "ベネズエラ": "Venezuela", "アメリカ": "EE. UU."}}
SRC = {
    "MLB.com スペイン語版": {"en": "MLB.com en Español", "es": "MLB.com en español"},
    "MLB.com 日本語版": {"en": "MLB.com (Japanese)", "es": "MLB.com (en japonés)"},
    "MLB.com球団発表": {"en": "MLB.com team announcement", "es": "Anuncio del equipo en MLB.com"},
    "ロッキーズ球団発表": {"en": "Rockies announcement", "es": "Anuncio de los Rockies"},
    "ブルワーズ球団発表": {"en": "Brewers announcement", "es": "Anuncio de los Brewers"},
    "スポーツナビ": {"en": "Sportsnavi", "es": "Sportsnavi"},
    "日刊スポーツ": {"en": "Nikkan Sports", "es": "Nikkan Sports"},
    "スポニチ": {"en": "Sponichi", "es": "Sponichi"},
}


def ref_label(lang, s):
    """出典名「Full-Count（2026年7月8日）」「LVBP.com（2015年12月、スペイン語）」など"""
    for p, d in REF_LABEL:
        r = re.match(p, s)
        if r:
            return d[lang].format(*r.groups())
    m = re.match(r"^([^（]+?)（(.+)）$", s)
    if m and m.group(1).strip() in SRC:
        m = re.match(r"^(.+?)（(.+)）$", SRC[m.group(1).strip()][lang] + "（" + m.group(2) + "）")
    if m and not re.search(r"[\u3040-\u30ff\u4e00-\u9fff]", m.group(1)):
        parts = []
        for x in m.group(2).split("、"):
            w = when(lang, x) or LANGNAME[lang].get(x)
            if w is None:
                r = re.match(r"^(\d{4})年(\d+)月(\d+)日$", x)
                return None
            parts.append(w)
        return "%s (%s)" % (m.group(1).strip(), ", ".join(parts))
    return None


def rule(lang, key, lookup):
    """key（{tN} 付きの日本語）を規則で訳す。訳せなければ None。lookup(key) で手訳の辞書を引ける"""
    en = lang == "en"
    k = key.strip()
    g = None

    def m(p):
        nonlocal g
        r = re.match(p, k)
        g = r.groups() if r else None
        return r is not None

    # 「<b>1555</b>年」のような年だけの欄
    if m(r"^\{t1\}(\d{4})\{/t1\}年$"):
        return "{t1}%s{/t1}" % g[0]
    # 写真のクレジット（Photo: 撮影者 / ライセンス（Wikimedia Commons））
    if k.startswith("Photo: ") and re.sub(r"[（）]|パブリックドメイン", "", k) and not re.search(r"[\u3040-\u30ff\u4e00-\u9fff]", re.sub(r"[（）]|パブリックドメイン", "", k)):
        out = k.replace("パブリックドメイン", "Public domain" if en else "Dominio público").replace("（", " (").replace("）", ")")
        return out if en else "Foto: " + out[len("Photo: "):]

    # 球種名だけ（表やグラフの凡例）
    def cap(x):
        return x[0].upper() + x[1:]
    if m(r"^((?:\{t\d+\}\{/t\d+\})?)(\S+)$") and g[1] in PITCHES[lang]:
        return g[0] + cap(PITCHES[lang][g[1]])
    # 変化量マップの点: カッター（2026年・投球の34%）：横2.7インチ、縦7.0インチ
    if m(r"^(\S+)（(\d{4})年・投球の(\d+)%）：横(-?[\d.]+)インチ、縦(-?[\d.]+)インチ$") and g[0] in PITCHES[lang]:
        f = "%s (%s, %s%% of pitches): horizontal %s in, vertical %s in" if en else \
            "%s (%s, %s%% de los lanzamientos): horizontal %s pulg., vertical %s pulg."
        return f % (cap(PITCHES[lang][g[0]]), g[1], g[2], g[3], g[4])
    # 球種と割合（グラフの説明）: 4シーム 72.1%
    if m(r"^(\S+) ([\d.]+%)$") and g[0] in PITCHES[lang]:
        n = PITCHES[lang][g[0]]
        return "%s %s" % (n[0].upper() + n[1:], g[1])
    # パーセンタイルの行: {t1}項目{/t1}{t2}…{/t2}{t4}88{/t4}{t5}62{/t5}
    if m(r"^\{t1\}([^{]+)\{/t1\}(\{t2\}\{t3\}\{/t3\}\{/t2\}\{t4\}[\d.]+\{/t4\}\{t5\}[\d.]+\{/t5\})$"):
        lab = lookup(g[0])
        if lab:
            return "{t1}%s{/t1}%s" % (lab, g[1])
    if m(r"^(\d{4})年シーズン｜センザテーラ応援サイト（非公式）$"):
        return ("%s season | " if en else "Temporada %s | ") % g[0] + SITE[lang]
    if m(r"^(\d{4})年シーズン$"):
        return ("%s season" if en else "Temporada %s") % g[0]
    if m(r"^(.+?)。先発(\d+)試合・救援(\d+)試合、(\d+)試合に登板しました。$"):
        t = teamlist(lang, g[0])
        if t:
            return ("%s. %s games: %s starts and %s in relief." if en else "%s. %s juegos: %s aperturas y %s como relevista.") % (t, g[3], g[1], g[2])
    if m(r"^(.+?)。(先発|救援)として、(\d+)試合に登板しました。$"):
        t = teamlist(lang, g[0])
        if t:
            if en:
                return "%s. %s games, all %s." % (t, g[2], "as a starter" if g[1] == "先発" else "in relief")
            return "%s. %s juegos, todos %s." % (t, g[2], "como abridor" if g[1] == "先発" else "como relevista")
    if m(r"^この年の主な球種は(.+?)。4シームの平均球速は([\d.]+)マイル（約(\d+)キロ）、最速は([\d.]+)マイルでした。(?:前の年と比べると、(.+?)ました。)?((?:\[\^\d+\])*)$"):
        pl = pitch_list(lang, g[0])
        if pl:
            if en:
                s = "His main pitches this year were the %s. His four-seamer averaged %s mph (about %s km/h) and topped out at %s mph." % (pl, g[1], g[2], g[3])
            else:
                s = "Sus lanzamientos principales este año fueron %s. Su recta de cuatro costuras promedió %s mph (unos %s km/h), con un máximo de %s mph." % (pl, g[1], g[2], g[3])
            if g[4]:
                c = changes(lang, g[4])
                if not c:
                    return None
                s += (" Compared with the previous year, he threw %s." if en else " Frente al año anterior, lanzó %s.") % c
            return s + g[5]
    if m(r"^(\d+)月(\d+)日（(@?[^）]+)）(\d+回(?: \d/3)?)・(\d+)失点$"):
        t = team(lang, g[2])
        if t:
            vs = ("at " + t[1:] if t.startswith("@") else "vs. " + t) if en else ("en " + t[1:] if t.startswith("@") else "vs. " + t)
            return ("%s (%s): %s IP, %s R" if en else "%s (%s): %s entradas, %s carreras") % (md(lang, g[0], g[1]), vs, ip(lang, g[3]), g[4])
    if m(r"^(\d+)個 (\d+)月(\d+)日（(@?[^）]+)）$"):
        t = team(lang, g[3])
        if t:
            vs = ("at " + t[1:] if t.startswith("@") else "vs. " + t) if en else ("en " + t[1:] if t.startswith("@") else "vs. " + t)
            return ("%s — %s (%s)" if en else "%s — %s (%s)") % (g[0], md(lang, g[1], g[2]), vs)
    if m(r"^(\d+)試合（全(\d+)試合中）$"):
        return ("%s (of %s games)" if en else "%s (de %s juegos)") % g
    if m(r"^(\d+)回（先発(\d+)試合中）$"):
        return ("%s (in %s starts)" if en else "%s (en %s aperturas)") % g
    if m(r"^「経歴」「投球スタイル」ページの年表から、(\d{4})年に関する項目を載せています。※印の出典は元のページにつながります。$"):
        return ("Entries about %s from the timelines on the Biography and Pitching style pages. Reference marks link to the sources on those pages." if en
                else "Entradas sobre %s de las cronologías de las páginas de Biografía y Estilo de pitcheo. Las marcas de referencia llevan a las fuentes de esas páginas.") % g[0]
    if m(r"^\{t1\}(経歴|投球スタイル)\{/t1\}｜(.+)$"):
        w = when(lang, g[1])
        if w:
            name = {"経歴": ("Biography", "Biografía"), "投球スタイル": ("Pitching style", "Estilo de pitcheo")}[g[0]][0 if en else 1]
            return "{t1}%s{/t1} | %s" % (name, w)
    if m(r"^全登板の記録（(\d+)試合）$"):
        return ("Every appearance (%s games)" if en else "Todas sus salidas (%s juegos)") % g[0]
    if m(r"^ポストシーズン（(\d+)試合）$"):
        n = int(g[0])
        return ("Postseason (%d game%s)" % (n, "" if n == 1 else "s")) if en else ("Postemporada (%d juego%s)" % (n, "" if n == 1 else "s"))
    if m(r"^ワールド・ベースボール・クラシック（ベネズエラ代表、(\d+)試合）$"):
        return ("World Baseball Classic (Venezuela, %s games)" if en else "Clásico Mundial de Béisbol (Venezuela, %s juegos)") % g[0]
    if m(r"^NL Division Series 第(\d+)戦$"):
        return ("NL Division Series, Game %s" if en else "Serie Divisional de la Liga Nacional, Juego %s") % g[0]
    if m(r"^ワールドシリーズ 第(\d+)戦$"):
        return ("World Series, Game %s" if en else "Serie Mundial, Juego %s") % g[0]
    if m(r"^レギュラーシーズンの全([\d,]+)球。縦変化は重力の影響を除いた変化量、横変化は曲がり幅の大きさ。決め球率＝2ストライクから投げた球のうち三振になった割合。得点価値（Run Value）はプラスほど投手に有利。Stuff\+は100がMLB平均（FanGraphs、2020年以降）。((?:\[\^\d+\])*)$"):
        if en:
            return ("All %s regular-season pitches. Vertical movement is induced movement (gravity removed); horizontal movement is the size of the break. "
                    "Putaway %% = share of two-strike pitches that ended in a strikeout. Run Value: higher is better for the pitcher. "
                    "Stuff+: 100 is MLB average (FanGraphs, 2020 onward).%s") % (g[0], g[1])
        return ("Los %s lanzamientos de la temporada regular. El movimiento vertical es el inducido (sin el efecto de la gravedad); el horizontal es el tamaño del quiebre. "
                "%% de putaway = proporción de lanzamientos con dos strikes que terminaron en ponche. Run Value: cuanto más alto, mejor para el lanzador. "
                "Stuff+: 100 es el promedio de MLB (FanGraphs, desde 2020).%s") % (g[0].replace(",", "."), g[1])
    if m(r"^アントニオ・センザテーラ投手の(\d{4})年シーズン：全(\d+)登板の記録、月別成績、球種別データ、評価指標（非公式ファンサイト）。$"):
        return ("Antonio Senzatela’s %s season: all %s appearances, monthly splits, pitch data and advanced metrics (unofficial fan site)." if en
                else "La temporada %s de Antonio Senzatela: sus %s salidas, números por mes, datos por lanzamiento y métricas avanzadas (sitio de fans no oficial).") % g
    if m(r"^\{t1\}\{t2\}(\d{4})\{/t2\}\{t3\}(.+?)\{t4/\}(\d+)勝(\d+)敗 防御率([\d.]+)\{/t3\}\{/t1\}$"):
        t = teamlist(lang, g[1])
        if t:
            return ("{t1}{t2}%s{/t2}{t3}%s{t4/}%s-%s, %s ERA{/t3}{/t1}" if en else "{t1}{t2}%s{/t2}{t3}%s{t4/}%s-%s, %s de efectividad{/t3}{/t1}") % (g[0], t, g[2], g[3], g[4])
    # 前後の年への移動
    plain = re.sub(r"\{/?t\d+/?\}", "", k)
    if re.fullmatch(r"[←→\s\d年]+", plain):
        return re.sub(r"(\d{4})年", r"\1", k)
    if m(r"^(\d{4})年：([^぀-ヿ一-鿿]+)$"):
        return "%s: %s" % g
    if m(r"^\{t1\}※(\d+)\{/t1\}\{t2\}\{t3\}(.+?)\{/t3\}\{t4\}(.+?)\{/t4\}\{/t2\}$"):
        lab = lookup(g[1])
        if lab is None:
            lab = ref_label(lang, g[1])
        if lab is None and not re.search(r"[\u3040-\u30ff\u4e00-\u9fff]", g[1]):
            lab = g[1].replace("（", " (").replace("）", ")").replace("、", ", ")
        if lab is not None:
            return "{t1}※%s{/t1}{t2}{t3}%s{/t3}{t4}%s{/t4}{/t2}" % (g[0], lab, g[2])
    if m(r"^(\d+)月(\d+)日$"):
        return md(lang, *g)
    if m(r"^(\d+)月$"):
        return month(lang, g[0]).capitalize() if en else month(lang, g[0])
    r = result(lang, k)
    if r:
        return r
    r = decision(lang, k)
    if r:
        return r
    t = team(lang, k)
    if t:
        return t
    return None


def teamlist(lang, s):
    parts = s.split("・")
    out = [team(lang, p) for p in parts]
    if None in out:
        return None
    return " / ".join(out)
