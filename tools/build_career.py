#!/usr/bin/env python3
"""メジャー全シーズンの年度別成績・先発/救援別成績・球種別データを取り込み、data/career.js を書き換えます。

    python3 tools/build_career.py           # 書き換える
    python3 tools/build_career.py --check   # 書き換えずに差分の有無だけ表示

- 年度別成績と先発・救援別の成績は MLB Stats API（レギュラーシーズン）から。
- 球種別の割合と平均球速は Baseball Savant の Pitch Arsenals リーダーボードから。
  Savant に届かないときは、前回の data/career.js の値をそのまま残します（成績のほうは更新します）。
- トップページと年度別成績ページのグラフ（assets/app.js の renderCareer）がこのファイルを読みます。
- 成績の自動更新（.github/workflows/update-stats.yml）でも毎日実行されます。
"""
import csv
import datetime
import io
import json
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "career.js")
PID = 622608
API = "https://statsapi.mlb.com/api/v1"
SAVANT = "https://baseballsavant.mlb.com/leaderboard/pitch-arsenals?year={y}&min=1&type={t}&hand=&csv=true"
FIRST = 2017
PITCHES = [("ff", "4シーム"), ("si", "シンカー"), ("fc", "カッター"), ("sl", "スライダー"), ("ch", "チェンジアップ"), ("cu", "カーブ")]
UA = {"User-Agent": "Mozilla/5.0 (fan-site stats updater)"}


def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
        return r.read().decode("utf-8-sig")


def outs(ip):
    a, _, b = str(ip).partition(".")
    return int(a) * 3 + int(b or 0)


def ip_str(o):
    return "%d.%d" % (o // 3, o % 3)


def seasons():
    d = json.loads(fetch(API + "/people/%d/stats?stats=yearByYear&group=pitching&gameType=R" % PID))
    by = {}
    for s in d["stats"][0]["splits"]:
        y = int(s["season"])
        if y < FIRST:
            continue
        st = s["stat"]
        abbr = {115: "COL", 158: "MIL"}.get((s.get("team") or {}).get("id"), (s.get("team") or {}).get("abbreviation", ""))
        e = by.setdefault(y, {"teams": [], "total": None})
        if "team" in s:
            e["teams"].append((abbr, st))
        else:
            e["total"] = st
    rows = []
    for y in sorted(by):
        e = by[y]
        st = e["total"] or e["teams"][0][1]
        rows.append({
            "year": y, "team": "+".join(t for t, _ in e["teams"]) or "",
            "G": st["gamesPlayed"], "GS": st["gamesStarted"], "IP": st["inningsPitched"],
            "ER": st["earnedRuns"], "SO": st["strikeOuts"], "BB": st["baseOnBalls"], "BF": st["battersFaced"],
            "HR": st["homeRuns"], "H": st["hits"],
            "ERA": st["era"], "K9": st["strikeoutsPer9Inn"], "BB9": st["walksPer9Inn"]})
    return rows


def roles(years):
    """先発（全期間）と、救援（連続する年ごとのまとまり）に分けて合計する。"""
    per = []
    for y in years:
        d = json.loads(fetch(API + "/people/%d/stats?stats=statSplits&group=pitching&sitCodes=sp,rp&season=%d&gameType=R" % (PID, y)))
        sp = d["stats"][0]["splits"]
        # 複数球団の年は球団別と合計の両方が来るので、合計（team なし）があればそれだけを使う
        for code in ("sp", "rp"):
            rows = [s for s in sp if s["split"]["code"] == code]
            tot = [s for s in rows if "team" not in s]
            for s in (tot or rows):
                per.append((y, code, s["stat"]))
    groups = []

    def add(label, items):
        if not items:
            return
        a = {"G": 0, "o": 0, "ER": 0, "SO": 0, "BB": 0, "BF": 0, "HR": 0, "H": 0}
        for _, _, st in items:
            a["G"] += st["gamesPlayed"]; a["o"] += outs(st["inningsPitched"])
            for k, f in (("ER", "earnedRuns"), ("SO", "strikeOuts"), ("BB", "baseOnBalls"), ("BF", "battersFaced"), ("HR", "homeRuns"), ("H", "hits")):
                a[k] += st[f]
        ys = sorted({y for y, _, _ in items})
        ip = a["o"] / 3
        groups.append({
            "role": label, "from": ys[0], "to": ys[-1], "G": a["G"], "IP": ip_str(a["o"]),
            "ERA": round(a["ER"] * 9 / ip, 2), "WHIP": round((a["H"] + a["BB"]) / ip, 2),
            "Kpct": round(100 * a["SO"] / a["BF"], 1), "BBpct": round(100 * a["BB"] / a["BF"], 1),
            "HR9": round(9 * a["HR"] / ip, 2)})

    add("先発", [p for p in per if p[1] == "sp"])
    rp = sorted([p for p in per if p[1] == "rp"], key=lambda p: p[0])
    # 救援は、間があいた年で区切る（2017〜2018年と2025年以降など）
    chunk = []
    for p in rp:
        if chunk and p[0] - chunk[-1][0] > 1:
            add("救援", chunk); chunk = []
        chunk.append(p)
    add("救援", chunk)
    return groups


def arsenal(years, old):
    out = {}
    for y in years:
        try:
            rows = {}
            for t in ("avg_speed", "n_"):
                data = list(csv.reader(io.StringIO(fetch(SAVANT.format(y=y, t=t)))))
                head = data[0]
                me = [r for r in data[1:] if len(r) > 1 and r[1] == str(PID)]
                if not me:
                    raise ValueError("no row")
                rows[t] = dict(zip(head, me[0]))
            d = []
            for code, name in PITCHES:
                u = rows["n_"].get("n_" + code) or ""
                v = rows["avg_speed"].get(code + "_avg_speed") or ""
                if u.strip():
                    d.append({"code": code.upper(), "pitch": name, "usage": float(u), "velo": float(v) if v.strip() else None})
            out[str(y)] = d
        except Exception as e:  # Savant に届かない・まだ数字がない年は前回の値を残す
            if str(y) in old:
                out[str(y)] = old[str(y)]
            print("Savant %d: %s（前回の値を使います）" % (y, e), file=sys.stderr)
    return out


def appearances(rows, old):
    """1試合ずつの [アウト数, 先発なら1, 負け投手なら1] を年ごとに（トップの登板の線）。
    登板数・投球回が年度別成績と合わない年は、前回の値を残す。"""
    out = {}
    for r in rows:
        y = r["year"]
        try:
            d = json.loads(fetch(API + "/people/%d/stats?stats=gameLog&group=pitching&season=%d&gameType=R" % (PID, y)))
            sp = sorted(d["stats"][0]["splits"], key=lambda s: s["date"])
            a = [[outs(s["stat"]["inningsPitched"]), int(s["stat"]["gamesStarted"]), int(s["stat"]["losses"])] for s in sp]
            if len(a) != r["G"] or sum(x[0] for x in a) != outs(r["IP"]) or sum(x[1] for x in a) != r["GS"]:
                raise ValueError("年度別成績と合いません")
            out[str(y)] = a
        except Exception as e:
            if str(y) in old:
                out[str(y)] = old[str(y)]
            print("登板 %d: %s（前回の値を使います）" % (y, e), file=sys.stderr)
    return out


def load_old():
    if not os.path.exists(OUT):
        return {}
    s = open(OUT, encoding="utf-8").read()
    m = re.search(r"window\.SITE_DATA\.career = (\{.*\});", s, re.S)
    return json.loads(m.group(1)) if m else {}


def main():
    check = "--check" in sys.argv
    old = load_old()
    rows = seasons()
    years = [r["year"] for r in rows]
    new = {
        "seasons": rows,
        "roles": roles(years),
        "arsenal": arsenal(years, old.get("arsenal", {})),
        "apps": appearances(rows, old.get("apps", {})),
    }
    same = old and all(old.get(k) == new[k] for k in new)
    if same:
        print("変更なし")
        return
    if check:
        print("変更あり")
        return
    today = datetime.date.today().isoformat()
    new["asOf"] = today
    new["arsenalAsOf"] = today if new["arsenal"] != old.get("arsenal") else old.get("arsenalAsOf", today)
    new["sources"] = {
        "stats": {"label": "MLB Stats API（年度別・先発救援別、レギュラーシーズン）",
                  "url": "https://statsapi.mlb.com/api/v1/people/%d/stats?stats=yearByYear&group=pitching&gameType=R" % PID},
        "arsenal": {"label": "Baseball Savant Pitch Arsenals",
                    "url": "https://baseballsavant.mlb.com/leaderboard/pitch-arsenals?year=%d&min=1&type=n_&hand=" % years[-1]},
    }
    body = json.dumps(new, ensure_ascii=False, indent=1)
    body = re.sub(r"\[\s*(\d+),\s*(\d+),\s*(\d+)\s*\]", r"[\1,\2,\3]", body)  # 登板の3つ組は1行に
    open(OUT, "w", encoding="utf-8").write(
        "/*\n * メジャー全シーズンの年度別成績・先発/救援別・球種別データ（グラフ用）\n"
        " * tools/build_career.py が自動で作るファイルです（直接編集しないでください）。\n */\n"
        "window.SITE_DATA = window.SITE_DATA || {};\n"
        "window.SITE_DATA.career = " + body + ";\n")
    print("data/career.js を書き換えました（%d シーズン）" % len(rows))


if __name__ == "__main__":
    main()
