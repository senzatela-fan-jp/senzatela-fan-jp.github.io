# MLB Stats API から今季の成績と直近10登板を取り込み、data/stats.js と data/games.js を書き換えます。
#
#   python3 tools/update_stats.py          … 今年の成績で更新
#   python3 tools/update_stats.py 2026     … 年を指定
#   python3 tools/update_stats.py --check  … ファイルは書き換えず、差分の有無だけ表示
#
# 数字が今のファイルと同じなら何もしません（オフシーズンに動かしても安全です）。
# GitHub Actions（.github/workflows/update-stats.yml）がシーズン中に毎日実行します。
import datetime, json, os, re, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PID = 622608
API = "https://statsapi.mlb.com/api/v1"
JP = {
    "Arizona Diamondbacks": "ダイヤモンドバックス", "Athletics": "アスレチックス", "Atlanta Braves": "ブレーブス",
    "Baltimore Orioles": "オリオールズ", "Boston Red Sox": "レッドソックス", "Chicago Cubs": "カブス",
    "Chicago White Sox": "ホワイトソックス", "Cincinnati Reds": "レッズ", "Cleveland Guardians": "ガーディアンズ",
    "Colorado Rockies": "ロッキーズ", "Detroit Tigers": "タイガース", "Houston Astros": "アストロズ",
    "Kansas City Royals": "ロイヤルズ", "Los Angeles Angels": "エンゼルス", "Los Angeles Dodgers": "ドジャース",
    "Miami Marlins": "マーリンズ", "Milwaukee Brewers": "ブルワーズ", "Minnesota Twins": "ツインズ",
    "New York Mets": "メッツ", "New York Yankees": "ヤンキース", "Philadelphia Phillies": "フィリーズ",
    "Pittsburgh Pirates": "パイレーツ", "San Diego Padres": "パドレス", "San Francisco Giants": "ジャイアンツ",
    "Seattle Mariners": "マリナーズ", "St. Louis Cardinals": "カージナルス", "Tampa Bay Rays": "レイズ",
    "Texas Rangers": "レンジャーズ", "Toronto Blue Jays": "ブルージェイズ", "Washington Nationals": "ナショナルズ",
}


def get(path):
    req = urllib.request.Request(API + path, headers={"User-Agent": "fan-site-stats-updater"})
    return json.load(urllib.request.urlopen(req, timeout=30))


def line(st):
    return ('G: %d, GS: %d, W: %d, L: %d, SV: %d,\n      IP: "%s", SO: %d, BB: %d, HR: %d,\n      ERA: "%s", WHIP: "%s"'
            % (st["gamesPlayed"], st["gamesStarted"], st["wins"], st["losses"], st["saves"], st["inningsPitched"],
               st["strikeOuts"], st["baseOnBalls"], st["homeRuns"], st["era"], "%.3f" % float(st["whip"])))


def season_block(year, splits, abbr, today):
    total = [s for s in splits if not s.get("team")] or splits
    teams = [s for s in splits if s.get("team")] if len(splits) > 1 else []
    tag = "＋".join(abbr[s["team"]["id"]] for s in teams)
    out = ["window.SITE_DATA.season = {", "  year: %d," % year,
           "  // 成績を確認した日（tools/update_stats.py が自動で書き換えます）",
           '  asOf: "%s",' % today,
           '  note: "%s時点の成績です（MLB Stats API から自動更新）。",' % today,
           "  // 今季通算" + ("（%s）" % tag if tag else ""),
           "  total: {", '    label: "%d年 通算%s",' % (year, "（%s）" % tag if tag else ""),
           "    " + line(total[0]["stat"]).replace("\n      ", "\n    "), "  },",
           "  // チーム別（移籍した年だけ）", "  splits: ["]
    rows = []
    for i, s in enumerate(teams):
        name = JP.get(s["team"]["name"], s["team"]["name"])
        label = name + ("（移籍前）" if i == 0 else "（移籍後）")
        rows.append('    {\n      label: "%s",\n      %s\n    }' % (label, line(s["stat"])))
    out.append(",\n".join(rows))
    out.append("  ],")
    return "\n".join(x for x in out if x != "")


def games_block(log, abbr):
    reg = [g for g in log if g.get("gameType") == "R"]
    w = l = sv = 0
    rows = []
    for g in reg:
        st = g["stat"]
        w += st.get("wins", 0); l += st.get("losses", 0); sv += st.get("saves", 0)
        if st.get("wins"):
            dec = "勝(%d-%d)" % (w, l)
        elif st.get("losses"):
            dec = "敗(%d-%d)" % (w, l)
        elif st.get("saves"):
            dec = "セーブ(%d)" % sv
        elif st.get("blownSaves"):
            dec = "セーブ失敗"
        elif st.get("holds"):
            dec = "ホールド"
        else:
            dec = None
        rows.append((g, st, dec))
    rows = rows[-10:]
    out = []
    for g, st, dec in rows:
        sc = get("/schedule?gamePk=%d" % g["game"]["gamePk"])["dates"][0]["games"][0]
        me, op = ("home", "away") if g["isHome"] else ("away", "home")
        a, b = sc["teams"][me].get("score"), sc["teams"][op].get("score")
        inn = sc.get("scheduledInnings", 9)
        ls = get("/game/%d/linescore" % g["game"]["gamePk"])
        extra = "(延長%d回)" % ls["currentInning"] if ls.get("currentInning", 9) > inn else ""
        res = "%s%d-%d%s" % ("○" if g["isWin"] else "●", a, b, extra)
        out.append(
            '  {\n    date: "%s",\n    opponent: "%s",\n    home: %s,\n    result: "%s",\n    decision: %s,\n'
            '    IP: "%s", H: %d, R: %d, ER: %d, HR: %d, BB: %d, SO: %d,\n    pitches: %d,\n    ERA: "%s"\n  }'
            % (g["date"], abbr[g["opponent"]["id"]], "true" if g["isHome"] else "false", res,
               json.dumps(dec, ensure_ascii=False) if dec else "null", st["inningsPitched"], st["hits"], st["runs"],
               st["earnedRuns"], st["homeRuns"], st["baseOnBalls"], st["strikeOuts"], st["numberOfPitches"], st["era"]))
    return "window.SITE_DATA.games = [\n" + ",\n".join(out) + "\n];"


def numbers(text):
    """比較用：日付や注記を除いた数字だけを取り出す"""
    text = re.sub(r'(asOf|note|label): "[^"]*"', "", text)
    return re.sub(r"//[^\n]*", "", re.sub(r"\s+", "", text))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    check = "--check" in sys.argv
    year = int(args[0]) if args else datetime.date.today().year
    today = datetime.date.today().isoformat()
    splits = get("/people/%d/stats?stats=season&group=pitching&season=%d" % (PID, year))["stats"]
    splits = splits[0]["splits"] if splits else []
    if not splits:
        print("%d年の成績はまだありません。何もしません。" % year)
        return
    abbr = {t["id"]: t["abbreviation"] for t in get("/teams?sportId=1&season=%d" % year)["teams"]}
    log = get("/people/%d/stats?stats=gameLog&group=pitching&season=%d" % (PID, year))["stats"][0]["splits"]

    sp = os.path.join(ROOT, "data", "stats.js")
    s = open(sp, encoding="utf-8").read()
    m = re.search(r"window\.SITE_DATA\.season = \{.*?\n  \],\n", s, re.S)
    new_season = season_block(year, splits, abbr, today) + "\n"
    gp = os.path.join(ROOT, "data", "games.js")
    g = open(gp, encoding="utf-8").read()
    gm = re.search(r"window\.SITE_DATA\.games = \[.*?\n\];", g, re.S)
    new_games = games_block(log, abbr)

    changed_s = numbers(m.group(0)) != numbers(new_season)
    changed_g = numbers(gm.group(0)) != numbers(new_games)
    print("成績:", "変更あり" if changed_s else "変更なし", "／登板記録:", "変更あり" if changed_g else "変更なし")
    if check:
        return
    if changed_s:
        open(sp, "w", encoding="utf-8").write(s[:m.start()] + new_season + s[m.end():])
    if changed_g:
        open(gp, "w", encoding="utf-8").write(g[:gm.start()] + new_games + g[gm.end():])


if __name__ == "__main__":
    main()
