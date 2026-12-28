#!/usr/bin/env python3
"""
シーズン別ページ（season-YYYY.html）を作るスクリプト

  python3 tools/build_seasons.py

- 登板ごとの記録・シーズン成績は MLB Stats API（statsapi.mlb.com）から毎回取得します。
- 球種別データ（Baseball Savant）と評価指標（FanGraphs / Baseball Prospectus /
  Baseball-Reference）は data/season-metrics.json に年ごとに保存してあります。
  新しいシーズンを足すときは、このファイルに年を追加してから実行してください。
- 「この年の投球スタイル」「この年の歩み」は pitching.html / biography.html の
  年表から、その年の項目を自動で抜き出して載せます（本文は元ページで編集）。
"""
import json
import os
import re
import urllib.request
from collections import OrderedDict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PID = 622608
API = "https://statsapi.mlb.com/api/v1"


def load_version():
    s = open(os.path.join(ROOT, "games.html"), encoding="utf-8").read()
    return re.search(r"\?v=([0-9a-z]+)", s).group(1)


def get(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.load(r)


TEAM = {
    "Arizona Diamondbacks": "ダイヤモンドバックス", "Atlanta Braves": "ブレーブス", "Baltimore Orioles": "オリオールズ",
    "Boston Red Sox": "レッドソックス", "Chicago Cubs": "カブス", "Chicago White Sox": "ホワイトソックス",
    "Cincinnati Reds": "レッズ", "Cleveland Guardians": "ガーディアンズ", "Cleveland Indians": "インディアンス",
    "Colorado Rockies": "ロッキーズ", "Detroit Tigers": "タイガース", "Houston Astros": "アストロズ",
    "Kansas City Royals": "ロイヤルズ", "Los Angeles Angels": "エンゼルス", "Los Angeles Dodgers": "ドジャース",
    "Miami Marlins": "マーリンズ", "Milwaukee Brewers": "ブルワーズ", "Minnesota Twins": "ツインズ",
    "New York Mets": "メッツ", "New York Yankees": "ヤンキース", "Oakland Athletics": "アスレチックス",
    "Athletics": "アスレチックス", "Philadelphia Phillies": "フィリーズ", "Pittsburgh Pirates": "パイレーツ",
    "San Diego Padres": "パドレス", "San Francisco Giants": "ジャイアンツ", "Seattle Mariners": "マリナーズ",
    "St. Louis Cardinals": "カージナルス", "Tampa Bay Rays": "レイズ", "Texas Rangers": "レンジャーズ",
    "Toronto Blue Jays": "ブルージェイズ", "Washington Nationals": "ナショナルズ",
    "Venezuela": "ベネズエラ代表", "Dominican Republic": "ドミニカ共和国", "Japan": "日本", "United States": "アメリカ",
    "Israel": "イスラエル", "Netherlands": "オランダ", "Nicaragua": "ニカラグア",
}
WBC_ROUND = {"Exhibition Game": "強化試合（公式戦ではない）", "World Baseball Classic Pool Play": "1次ラウンド",
             "World Baseball Classic Quarterfinals": "準々決勝", "World Baseball Classic Semifinals": "準決勝",
             "World Baseball Classic Championship": "決勝"}
ROUND = {"Wild Card": "ワイルドカード", "Wild Card Game": "ワイルドカード", "Division Series": "地区シリーズ",
         "League Championship Series": "リーグ優勝決定シリーズ", "World Series": "ワールドシリーズ"}
PT = OrderedDict([("FF", "4シーム"), ("SI", "シンカー"), ("FC", "カッター"), ("SL", "スライダー"),
                  ("CU", "カーブ"), ("CH", "チェンジアップ")])
YEARS = list(range(2017, 2027))


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def outs(ip):
    a, _, b = str(ip).partition(".")
    return int(a) * 3 + int(b or 0)


def ipstr(o):
    return "%d.%d" % (o // 3, o % 3)


def ip_ja(o):
    w, f = o // 3, o % 3
    return "%d回%s" % (w, ("" if not f else " %d/3" % f))


def era(er, o):
    return "—" if o == 0 else "%.2f" % (er * 27 / o)


def f(v, fmt="%.1f"):
    return "—" if v is None else fmt % v


def ref(n):
    return '<sup class="ref"><a href="#ref-%d">※%d</a></sup>' % (n, n)


# ------------------------------------------------------------------ fetch
def fetch():
    yby = get("%s/people/%d/stats?stats=yearByYear&group=pitching&sportId=1" % (API, PID))["stats"][0]["splits"]
    logs, wbc, pks = {}, {}, set()
    for y in YEARS:
        d = get("%s/people/%d/stats?stats=gameLog&group=pitching&season=%d&sportId=51&gameType=R,F,D,L,W,E,S" % (API, PID, y))
        wbc[y] = d["stats"][0]["splits"] if d["stats"] else []
        pks.update(s["game"]["gamePk"] for s in wbc[y])
        d = get("%s/people/%d/stats?stats=gameLog&group=pitching&season=%d&gameType=R,F,D,L,W" % (API, PID, y))
        sp = d["stats"][0]["splits"] if d["stats"] else []
        logs[y] = sp
        pks.update(s["game"]["gamePk"] for s in sp)
    sched = {}
    pks = sorted(pks)
    for i in range(0, len(pks), 40):
        d = get("%s/schedule?gamePks=%s&hydrate=linescore" % (API, ",".join(map(str, pks[i:i + 40]))))
        for dt in d["dates"]:
            for g in dt["games"]:
                sched[g["gamePk"]] = g
    return yby, logs, sched, wbc


# ------------------------------------------------------------------ timeline excerpts
def years_of(label):
    """年表の日付ラベル（例 "2019〜2021年" "2025〜26年オフ"）から対象の年を返す。"""
    m = re.match(r"(\d{4})(?:年[^〜→]*)?(?:[〜→](\d{2,4}))?", label)
    if not m:
        return []
    a = int(m.group(1))
    if not m.group(2):
        return [a]
    b = int(m.group(2))
    if b < 100:
        b += 2000
    if "オフ" in label:
        return [b]
    if b - a > 2:
        return []
    return list(range(a, b + 1))


def excerpts(page):
    s = open(os.path.join(ROOT, page), encoding="utf-8").read()
    out = {}
    for m in re.finditer(r'<div class="tl-item">\s*<p class="tl-date">([^<]*)</p>\s*<div class="tl-body">(.*?)</div>\s*</div>', s, re.S):
        label, body = m.group(1), m.group(2)
        body = re.sub(r'href="#', 'href="%s#' % page, body)
        body = re.sub(r"<figure.*?</figure>", "", body, flags=re.S)
        for y in years_of(label):
            out.setdefault(y, []).append((label, body.strip()))
    return out


# ------------------------------------------------------------------ games
def build_games(y, splits, sched, wbc_mode=False):
    reg, post = [], []
    w = l = sv = 0
    for s in sorted(splits, key=lambda s: (s["date"], s["game"]["gamePk"])):
        st, g = s["stat"], sched[s["game"]["gamePk"]]
        t = g["teams"]
        my_home = s.get("isHome")
        me, op = (t["home"], t["away"]) if my_home else (t["away"], t["home"])
        inn = (g.get("linescore") or {}).get("currentInning") or 9
        sched_inn = (g.get("linescore") or {}).get("scheduledInnings") or 9
        res = None
        if me.get("score") is not None:
            res = ("○" if me["score"] > op["score"] else "●") + "%d-%d" % (me["score"], op["score"])
            if inn > sched_inn:
                res += "（延長%d回）" % inn
        dec = []
        regular = s.get("gameType") == "R" and not wbc_mode
        if st.get("wins"):
            w += regular
            dec.append("勝" + ("（%d-%d）" % (w, l) if regular else ""))
        if st.get("losses"):
            l += regular
            dec.append("敗" + ("（%d-%d）" % (w, l) if regular else ""))
        if st.get("saves"):
            sv += regular
            dec.append("セーブ" + ("（%d）" % sv if regular else ""))
        if st.get("holds"):
            dec.append("ホールド")
        if st.get("blownSaves"):
            dec.append("セーブ失敗")
        row = dict(date=s["date"], opp=TEAM.get(s["opponent"]["name"], s["opponent"]["name"]), home=bool(my_home),
                   team=TEAM.get(s["team"]["name"], s["team"]["name"]), gs=bool(st.get("gamesStarted")),
                   res=res, dec="・".join(dec), o=outs(st["inningsPitched"]), H=st["hits"], R=st["runs"],
                   ER=st["earnedRuns"], HR=st["homeRuns"], BB=st["baseOnBalls"], SO=st["strikeOuts"],
                   P=st.get("numberOfPitches"), S=st.get("strikes"), ERA=st.get("era"), pk=s["game"]["gamePk"])
        if wbc_mode:
            row["round"] = WBC_ROUND.get(g.get("seriesDescription"), g.get("seriesDescription"))
            post.append(row)
        elif regular:
            reg.append(row)
        else:
            row["round"] = "%s 第%s戦" % (ROUND.get(g.get("seriesDescription"), g.get("seriesDescription")), g.get("seriesGameNumber"))
            post.append(row)
    return reg, post


def game_table(rows, post=False):
    head = ["日付", "相手", "先/救", "結果", "勝敗等", "投球回", "被安打", "失点", "自責点", "被本塁打", "与四球", "奪三振", "球数"]
    head += [] if post else ["防御率"]
    if post:
        head.insert(1, "シリーズ")
    out = ['<div class="table-scroll">', '<table class="stats-table games-table season-games sticky1">',
           "<thead><tr>" + "".join('<th scope="col">%s</th>' % h for h in head) + "</tr></thead>", "<tbody>"]
    team = None
    for r in rows:
        if not post and r["team"] != team and team is not None:
            out.append('<tr class="team-change"><td colspan="%d">ここから%sでの登板</td></tr>' % (len(head), esc(r["team"])))
        team = r["team"]
        res = r["res"] or "—"
        cls = "res-w" if res.startswith("○") else ("res-l" if res.startswith("●") else "")
        cells = [
            '<th scope="row">%d/%d</th>' % (int(r["date"][5:7]), int(r["date"][8:10])),
        ]
        if post:
            cells.append("<td>%s</td>" % esc(r["round"]))
        cells += [
            "<td>%s%s</td>" % ("" if r["home"] else "@", esc(r["opp"])),
            "<td>%s</td>" % ("先発" if r["gs"] else "救援"),
            '<td class="%s">%s</td>' % (cls, esc(res)),
            "<td>%s</td>" % (esc(r["dec"]) if r["dec"] else "—"),
            "<td>%s</td>" % ipstr(r["o"]),
        ] + ["<td>%s</td>" % r[k] for k in ("H", "R", "ER", "HR", "BB", "SO")] + [
            "<td>%s</td>" % (r["P"] if r["P"] is not None else "—")]
        if not post:
            cells.append("<td>%s</td>" % (r["ERA"] or "—"))
        out.append("<tr>" + "".join(cells) + "</tr>")
    out += ["</tbody>", "</table>", "</div>"]
    return "\n".join(out)


def monthly(rows):
    mon = OrderedDict()
    for r in rows:
        m = int(r["date"][5:7])
        x = mon.setdefault(m, dict(G=0, GS=0, o=0, H=0, ER=0, BB=0, SO=0, W=0, L=0))
        x["G"] += 1
        x["GS"] += r["gs"]
        for k in ("o", "H", "ER", "BB", "SO"):
            x[k] += r[k]
        x["W"] += r["dec"].startswith("勝")
        x["L"] += "敗" in r["dec"]
    head = ["月", "登板", "先発", "勝敗", "投球回", "被安打", "自責点", "与四球", "奪三振", "防御率"]
    out = ['<div class="table-scroll">', '<table class="stats-table data-table sticky1">',
           "<thead><tr>" + "".join('<th scope="col">%s</th>' % h for h in head) + "</tr></thead><tbody>"]
    for m, x in mon.items():
        label = "%d月" % m if m >= 4 else ("3月" if m == 3 else "%d月" % m)
        out.append('<tr><th scope="row">%s</th><td>%d</td><td>%d</td><td>%d-%d</td><td>%s</td><td>%d</td><td>%d</td><td>%d</td><td>%d</td><td>%s</td></tr>' % (
            label, x["G"], x["GS"], x["W"], x["L"], ipstr(x["o"]), x["H"], x["ER"], x["BB"], x["SO"], era(x["ER"], x["o"])))
    out += ["</tbody></table>", "</div>"]
    return "\n".join(out)


def jdate(d):
    return "%d月%d日" % (int(d[5:7]), int(d[8:10]))


def highlights(rows):
    if not rows:
        return ""
    best_ip = max(rows, key=lambda r: (r["o"], -r["ER"]))
    best_so = max(rows, key=lambda r: (r["SO"], r["o"]))
    zero = sum(1 for r in rows if r["R"] == 0)
    starts = [r for r in rows if r["gs"]]
    qs = sum(1 for r in starts if r["o"] >= 18 and r["ER"] <= 3)
    items = [
        ("最長の登板", "%s（%s%s）%s・%d失点" % (jdate(best_ip["date"]), "" if best_ip["home"] else "@", best_ip["opp"], ip_ja(best_ip["o"]), best_ip["R"])),
        ("最多奪三振", "%d個　%s（%s%s）" % (best_so["SO"], jdate(best_so["date"]), "" if best_so["home"] else "@", best_so["opp"])),
        ("無失点の登板", "%d試合（全%d試合中）" % (zero, len(rows))),
    ]
    if starts:
        items.append(("クオリティ・スタート", "%d回（先発%d試合中）" % (qs, len(starts))))
    else:
        holds = sum(1 for r in rows if "ホールド" in r["dec"])
        items.append(("ホールド", "%d" % holds))
    return '<dl class="season-facts">' + "".join("<div><dt>%s</dt><dd>%s</dd></div>" % (a, esc(b)) for a, b in items) + "</dl>"


# ------------------------------------------------------------------ pitch data
def arsenal(y, M):
    t = M["types"]
    keys = sorted(t, key=lambda k: -(t[k]["usage"] or 0))
    has_stuff = any(t[k]["stuff"] is not None for k in keys)
    head = ["球種", "割合", "平均球速<br>(mph)", "最速", "回転数<br>(rpm)", "縦変化<br>(in)", "横変化<br>(in)", "空振り率", "決め球率", "被xwOBA", "得点価値"]
    if has_stuff:
        head += ["Stuff+"]
    out = ['<div class="table-scroll">', '<table class="stats-table data-table sticky1">',
           "<thead><tr>" + "".join('<th scope="col">%s</th>' % h for h in head) + "</tr></thead><tbody>"]
    for k in keys:
        v = t[k]
        xw = "—" if v["xwoba"] is None else ("%.3f" % v["xwoba"]).lstrip("0")
        rv = "—" if v["rv"] is None else "%+d" % v["rv"]
        row = ['<th scope="row"><span class="pt pt-%s" aria-hidden="true"></span>%s</th>' % (k.lower(), PT.get(k, k)),
               "<td>%s%%</td>" % f(v["usage"]), "<td>%s</td>" % f(v["velo"]), "<td>%s</td>" % f(v["vmax"]),
               "<td>{:,}</td>".format(v["spin"]), "<td>%s</td>" % f(v["ivb"]), "<td>%s</td>" % f(abs(v["hb"]) if v["hb"] is not None else None),
               "<td>%s%%</td>" % f(v["whiff"]), "<td>%s%%</td>" % f(v["putaway"]), "<td>%s</td>" % xw, "<td>%s</td>" % rv]
        if has_stuff:
            row.append("<td>%s</td>" % f(v["stuff"], "%.0f"))
        out.append("<tr>" + "".join(row) + "</tr>")
    out += ["</tbody></table>", "</div>"]
    return "\n".join(out), keys


def metrics(M):
    a, fg, bp, br = M["all"], M["fg"], M["bp"], M["bref"]
    items = [("FIP", br.get("FIP")), ("xFIP", f(fg["xFIP"], "%.2f")), ("xERA", br.get("xERA")),
             ("ERA+", br.get("ERAplus")), ("bWAR", br.get("bWAR")), ("fWAR", f(fg["fWAR"])),
             ("Stuff+", f(fg["stuff"], "%.0f")), ("Location+", f(fg["location"], "%.0f")),
             ("DRA-", f(bp["DRAminus"], "%.0f")), ("WARP", f(bp["WARP"])),
             ("ストライク率", "%.1f%%" % a["strike"]), ("初球ストライク", "%.1f%%" % a["fstrike"]),
             ("ゾーン率", "%.1f%%" % a["zone"]), ("ボール球スイング率", "%.1f%%" % a["chase"]),
             ("空振り率", "%.1f%%" % a["whiff"]), ("ゴロ率", "%.1f%%" % a["gb"])]
    return '<dl class="season-metrics">' + "".join("<div><dt>%s</dt><dd>%s</dd></div>" % (k, esc(v if v not in (None, "") else "—")) for k, v in items) + "</dl>"


def style_text(y, M, keys, prev):
    t = M["types"]
    main = [k for k in keys if (t[k]["usage"] or 0) >= 10][:3]
    s = "この年の主な球種は" + "、".join("%s（%.1f%%）" % (PT.get(k, k), t[k]["usage"]) for k in main) + "。"
    fast = [k for k in ("FF", "SI") if k in t and (t[k]["usage"] or 0) >= 5]
    if fast:
        k = fast[0]
        s += "%sの平均球速は%.1fマイル（約%dキロ）、最速は%.1fマイルでした。" % (PT[k], t[k]["velo"], round(t[k]["velo"] * 1.609), t[k]["vmax"])
    if prev:
        pt_ = prev["types"]
        ch = []
        for k in keys:
            d = (t[k]["usage"] or 0) - ((pt_.get(k) or {}).get("usage") or 0)
            if abs(d) >= 8:
                ch.append("%sを%s（%.1f%%→%.1f%%）" % (PT.get(k, k), "増やし" if d > 0 else "減らし", (pt_.get(k) or {}).get("usage") or 0, t[k]["usage"]))
        for k in pt_:
            if k not in t and (pt_[k]["usage"] or 0) >= 8:
                ch.append("%sを投げなくなり" % PT.get(k, k))
        if ch:
            s += "前の年と比べると、" + "、".join(ch) + "ました。"
    return s


# ------------------------------------------------------------------ page
def page(y, ctx):
    v = ctx["ver"]
    head_tpl = ctx["head"]
    lines = ctx["lines"][y]
    total = lines[-1][1]
    teams = [n for n, _ in lines if n != "合計"]
    reg, post = ctx["games"][y]
    M = ctx["metrics"].get(str(y))
    prevM = ctx["metrics"].get(str(y - 1))
    starts = sum(r["gs"] for r in reg)
    role = "先発" if starts == len(reg) else ("救援" if starts == 0 else "先発%d試合・救援%d試合" % (starts, len(reg) - starts))
    lead = "%s。%s、%d試合に登板しました。" % ("・".join(teams), role if "試合" in role else role + "として", len(reg))
    title = "%d年シーズン｜センザテーラ応援サイト（非公式）" % y
    desc = "アントニオ・センザテーラ投手の%d年シーズン：全%d登板の記録、月別成績、球種別データ、評価指標（非公式ファンサイト）。" % (y, len(reg) + len(post))
    h = head_tpl.replace("__TITLE__", title).replace("__DESC__", desc).replace("__URL__", "season-%d.html" % y)

    def stat_dl(st):
        items = [("登板", st["gamesPlayed"]), ("先発", st["gamesStarted"]), ("勝敗", "%d-%d" % (st["wins"], st["losses"])),
                 ("セーブ", st["saves"]), ("ホールド", st["holds"]), ("投球回", st["inningsPitched"]), ("防御率", st["era"]), ("奪三振", st["strikeOuts"])]
        return '<dl class="totals">' + "".join("<div%s><dt>%s</dt><dd>%s</dd></div>" % (' class="key"' if a in ("登板", "勝敗", "防御率", "奪三振") else "", a, b) for a, b in items) + "</dl>"

    nav = '<nav class="season-nav" aria-label="シーズンを選ぶ"><a href="stats.html">年度別成績</a><ul>' + "".join(
        '<li><a href="season-%d.html"%s>%d</a></li>' % (x, ' aria-current="page"' if x == y else "", x) for x in YEARS) + "</ul></nav>"

    body = ['<header class="page-head">',
            '<p class="crumb"><a href="stats.html">年度別成績</a></p>',
            '<h1 class="page-title">%d年シーズン</h1>' % y,
            '<p class="page-lead">%s</p>' % esc(lead), "</header>", nav,
            stat_dl(total), '<div class="reel" data-reel="%d"></div>' % y]
    if len(teams) > 1:
        body.append('<p class="note">' + "／".join(
            "%s：%d試合 %d勝%d敗 %dセーブ 防御率%s" % (n, st["gamesPlayed"], st["wins"], st["losses"], st["saves"], st["era"]) for n, st in lines if n != "合計") + "</p>")
    # summary
    body.append('<h2 class="section" id="summary">この年のまとめ</h2>')
    arsenal_html, keys = arsenal(y, M)
    body.append('<p class="prose">%s%s</p>' % (esc(style_text(y, M, keys, prevM)), ref(2)))
    body.append(highlights(reg))
    if y in (2023, 2024):
        body.append('<p class="note">けがからの復帰の年で、登板数が少ないシーズンです。</p>')
    # narrative
    ex_p, ex_b = ctx["ex_p"].get(y, []), ctx["ex_b"].get(y, [])
    if ex_b or ex_p:
        body.append('<h2 class="section" id="story">この年の歩みと投球スタイル</h2>')
        body.append('<p class="note">「経歴」「投球スタイル」ページの年表から、%d年に関する項目を載せています。※印の出典は元のページにつながります。</p>' % y)
        for src, items, name in (("biography.html", ex_b, "経歴"), ("pitching.html", ex_p, "投球スタイル")):
            for label, b in items:
                body.append('<article class="season-story"><p class="season-story-src"><a href="%s">%s</a>｜%s</p>%s</article>' % (src, name, esc(label), b))
    # games
    body.append('<h2 class="section" id="games">全登板の記録（%d試合）</h2>' % len(reg))
    body.append('<p class="note">新しい順ではなく、日付の古い順です。相手の「@」は敵地での試合、防御率はその試合終了時点のシーズン累計。%s</p>' % ref(1))
    body.append(game_table(reg))
    if post:
        body.append('<h3 class="sub-title" id="postseason">ポストシーズン（%d試合）</h3>' % len(post))
        body.append(game_table(post, post=True))
    wb = ctx["wbc"].get(y) or []
    if wb:
        body.append('<h3 class="sub-title" id="wbc">ワールド・ベースボール・クラシック（ベネズエラ代表、%d試合）</h3>' % len(wb))
        body.append(game_table(wb, post=True).replace(">シリーズ<", ">区分<"))
        body.append('<p class="note table-note">シーズンの成績には含まれません。大会の様子は<a href="biography.html#wbc">経歴ページ</a>にまとめています。%s</p>' % ref(6))
    body.append('<h2 class="section" id="monthly">月別成績</h2>')
    body.append(monthly(reg))
    # pitch data
    body.append('<h2 class="section" id="pitches">球種別データ</h2>')
    body.append(arsenal_html)
    body.append('<p class="note table-note">レギュラーシーズンの全%s球。縦変化は重力の影響を除いた変化量、横変化は曲がり幅の大きさ。決め球率＝2ストライクから投げた球のうち三振になった割合。得点価値（Run Value）はプラスほど投手に有利。Stuff+は100がMLB平均（FanGraphs、2020年以降）。%s%s</p>' % (
        "{:,}".format(M["all"]["n"]), ref(2), ref(3) if M["fg"]["stuff"] is not None else ""))
    body.append('<h2 class="section" id="metrics">評価指標と投球内容</h2>')
    body.append(metrics(M))
    body.append('<p class="note table-note">FIP・xERA・ERA+・bWAR：Baseball-Reference／Baseball Savant、xFIP・fWAR・Stuff+・Location+：FanGraphs、DRA-・WARP：Baseball Prospectus（DRA-は100が平均で低いほど良い）、ストライク率などはStatcastの1球ごとのデータから計算。%s%s%s%s</p>' % (ref(4), ref(2), ref(3), ref(5)))
    # prev / next
    pn = []
    if y - 1 in YEARS:
        pn.append('<a class="season-prev" href="season-%d.html">← %d年</a>' % (y - 1, y - 1))
    if y + 1 in YEARS:
        pn.append('<a class="season-next" href="season-%d.html">%d年 →</a>' % (y + 1, y + 1))
    body.append('<p class="season-pager">%s</p>' % "".join(pn))
    # refs
    refs = [
        ("MLB Stats API（試合別記録・シーズン成績）", "https://statsapi.mlb.com/api/v1/people/%d/stats?stats=gameLog&group=pitching&season=%d" % (PID, y)),
        ("Baseball Savant（Statcast）", "https://baseballsavant.mlb.com/savant-player/antonio-senzatela-622608?stats=statcast-r-pitching-mlb&season=%d" % y),
        ("FanGraphs", "https://www.fangraphs.com/players/antonio-senzatela/15488/stats/pitching"),
        ("Baseball-Reference（%d年の登板記録）" % y, "https://www.baseball-reference.com/players/gl.fcgi?id=senzaan01&t=p&year=%d" % y),
        ("Baseball Prospectus", "https://www.baseballprospectus.com/player/101060/antonio-senzatela/"),
    ]
    if ctx["wbc"].get(y):
        refs.append(("MLB Stats API（WBC・強化試合の記録）", "https://statsapi.mlb.com/api/v1/people/%d/stats?stats=gameLog&group=pitching&season=%d&sportId=51&gameType=E,F,D,L,W" % (PID, y)))
    body.append('<section class="refs" id="refs" aria-label="出典"><h2 class="section">出典</h2><ol class="ref-list">' + "".join(
        '<li id="ref-%d"><span class="ref-num">※%d</span><span class="ref-body"><a href="%s">%s</a><span class="ref-url">%s</span></span></li>' % (
            i + 1, i + 1, esc(u), esc(l), esc(re.sub(r"^https?://(www\.)?", "", u))) for i, (l, u) in enumerate(refs)) + "</ol></section>")
    return h + "\n".join(body) + '\n</main>\n<script src="data/videos.js?v=%s"></script>\n<script src="assets/app.js?v=%s"></script>\n</body></html>\n' % (v, v)


def head_template(ver):
    s = open(os.path.join(ROOT, "games.html"), encoding="utf-8").read()
    head = s[:s.index('<header class="page-head">')]
    head = re.sub(r"<title>.*?</title>", "<title>__TITLE__</title>", head)
    head = re.sub(r'(<meta (?:name|property)="(?:og:)?title" content=")[^"]*', r"\1__TITLE__", head)
    head = re.sub(r'(<meta (?:name|property)="(?:og:)?description" content=")[^"]*', r"\1__DESC__", head)
    head = head.replace("games.html", "__URL__")
    head = head.replace('data-page="games"', 'data-page="stats"')
    return head


def main():
    ver = load_version()
    yby, logs, sched, wbc = fetch()
    lines = {}
    for s in yby:
        y = int(s["season"])
        name = TEAM.get(s.get("team", {}).get("name"), "合計") if s.get("team") else "合計"
        lines.setdefault(y, []).append((name, s["stat"]))
    for y in lines:
        if len(lines[y]) == 1:
            lines[y].append(("合計", lines[y][0][1]))
        else:  # 合計を最後に
            lines[y].sort(key=lambda x: x[0] == "合計")
    games = {y: build_games(y, logs[y], sched) for y in YEARS}
    wbcg = {y: build_games(y, wbc[y], sched, True)[1] for y in YEARS}
    metrics_ = json.load(open(os.path.join(ROOT, "data", "season-metrics.json"), encoding="utf-8"))
    ctx = dict(wbc=wbcg, ver=ver, head=head_template(ver), lines=lines, games=games, metrics=metrics_,
               ex_p=excerpts("pitching.html"), ex_b=excerpts("biography.html"))
    update_index(ctx)
    for y in YEARS:
        with open(os.path.join(ROOT, "season-%d.html" % y), "w", encoding="utf-8") as fh:
            fh.write(page(y, ctx))
        reg, post = games[y]
        print(y, "games", len(reg), "post", len(post), "story", len(ctx["ex_b"].get(y, [])), len(ctx["ex_p"].get(y, [])))


def update_index(ctx):
    """stats.html の <!-- seasons:start --> 〜 <!-- seasons:end --> にシーズン一覧を書き込む。"""
    p = os.path.join(ROOT, "stats.html")
    s = open(p, encoding="utf-8").read()
    items = []
    for y in YEARS:
        lines = ctx["lines"][y]
        st = lines[-1][1]
        teams = "・".join(n for n, _ in lines if n != "合計")
        items.append('<li><a href="season-%d.html"><b>%d</b><span>%s<br>%d勝%d敗 防御率%s</span></a></li>' % (y, y, teams, st["wins"], st["losses"], st["era"]))
    block = '<!-- seasons:start -->\n<ul class="season-index">\n' + "\n".join(items) + "\n</ul>\n<!-- seasons:end -->"
    s = re.sub(r"<!-- seasons:start -->.*?<!-- seasons:end -->", lambda m: block, s, flags=re.S)
    open(p, "w", encoding="utf-8").write(s)


if __name__ == "__main__":
    main()
