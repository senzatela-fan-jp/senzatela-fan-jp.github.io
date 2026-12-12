# 投球の科学ページ（pitching-science.html）の生成スクリプト。Baseball Savant の Statcast Search CSV（1球ごと）を S/dl/sc_YYYY.csv に置いて実行します。
import csv, json, math, random, statistics as st, collections, re, sys
ROOT = __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))) + '/'
S = ROOT + 'tools/source/'
sci = {int(k): v for k, v in json.load(open(S + 'sci.json')).items()}
sv = json.load(open(S + 'sv.json'))
vid = json.load(open(S + 'vid.json'))
sched = json.load(open(S + 'gl/sched.json'))
JP = {'FF': '4シーム', 'SI': 'シンカー', 'FC': 'カッター', 'SL': 'スライダー', 'CU': 'カーブ', 'CH': 'チェンジアップ'}
COL = {'FF': '#c23b2e', 'SI': '#e0932b', 'FC': '#9a4f16', 'SL': '#c9b53c', 'CU': '#3b8fb8', 'CH': '#4c9a58'}
TEAM = {'San Diego Padres': 'パドレス', 'Miami Marlins': 'マーリンズ', 'San Francisco Giants': 'ジャイアンツ', 'Los Angeles Dodgers': 'ドジャース',
        'Pittsburgh Pirates': 'パイレーツ', 'New York Mets': 'メッツ', 'Texas Rangers': 'レンジャーズ'}
PLAYER = {'Manny Machado': 'マニー・マチャド', 'Rafael Devers': 'ラファエル・デバース', 'Shohei Ohtani': '大谷翔平', 'Oneil Cruz': 'オニール・クルーズ',
          'J.D. Davis': 'J.D.デービス', 'Kyle Stowers': 'カイル・ストワーズ', 'Nate Lowe': 'ネイト・ロウ'}


def R(*n):
    return ''.join('<sup class="ref"><a href="#ref-%d">※%d</a></sup>' % (i, i) for i in n)


def sw(t):
    return '<span class="pt pt-%s" aria-hidden="true"></span>' % t.lower()


def fl(x):
    try:
        return float(x)
    except Exception:
        return None


def rows(y):
    with open(S + 'dl/sc_%d.csv' % y, encoding='utf-8-sig') as f:
        return [r for r in csv.DictReader(f) if r['game_type'] == 'R' and r['pitch_type'] and r['pfx_x']]


# ---------------- line chart (single series, one axis) ----------------
def line_chart(pts, title, unit, ymin, ymax, step, fmt='%.1f', cid='c'):
    W, H, L, Rm, T, B = 560, 250, 44, 40, 16, 34
    xs = [p[0] for p in pts]
    x0, x1 = min(xs), max(xs)
    X = lambda x: L + (x - x0) / (x1 - x0) * (W - L - Rm)
    Y = lambda y: T + (ymax - y) / (ymax - ymin) * (H - T - B)
    g = ['<svg class="chart" viewBox="0 0 %d %d" role="img" aria-labelledby="%s-t">' % (W, H, cid), '<title id="%s-t">%s</title>' % (cid, title)]
    v = ymin
    while v <= ymax + 1e-9:
        g.append('<line class="grid" x1="%d" x2="%d" y1="%.1f" y2="%.1f"/>' % (L, W - Rm, Y(v), Y(v)))
        g.append('<text class="tick" x="%d" y="%.1f" text-anchor="end">%s</text>' % (L - 6, Y(v) + 4, fmt % v))
        v += step
    for x in xs:
        g.append('<text class="tick" x="%.1f" y="%d" text-anchor="middle">%s</text>' % (X(x), H - 12, ("'%02d" % (x % 100))))
    d = ' '.join('%s%.1f,%.1f' % ('M' if i == 0 else 'L', X(x), Y(y)) for i, (x, y) in enumerate(pts))
    g.append('<path class="line" d="%s"/>' % d)
    for x, y in pts:
        g.append('<g class="pt-hit"><circle class="dot" cx="%.1f" cy="%.1f" r="4.5"/><circle class="hit" cx="%.1f" cy="%.1f" r="14"><title>%d年：%s%s</title></circle></g>' % (X(x), Y(y), X(x), Y(y), x, fmt % y, unit))
    lx, ly = pts[-1]
    g.append('<text class="dlabel" x="%.1f" y="%.1f" text-anchor="middle">%s</text>' % (X(lx), Y(ly) - 12, fmt % ly + unit))
    g.append('</svg>')
    return '\n'.join(g)


# ---------------- movement scatter (small multiples) ----------------
def movement(y, cid):
    rs = rows(y)
    random.seed(y)
    W, H, L, Rm, T, B = 360, 360, 36, 12, 12, 34
    lim = 24
    X = lambda v: L + (v + lim) / (2 * lim) * (W - L - Rm)
    Y = lambda v: T + (lim - v) / (2 * lim) * (H - T - B)
    g = ['<svg class="chart chart-move" viewBox="0 0 %d %d" role="img" aria-labelledby="%s-t">' % (W, H, cid),
         '<title id="%s-t">%d年の変化量（捕手から見た図）</title>' % (cid, y)]
    for v in range(-20, 21, 10):
        g.append('<line class="grid%s" x1="%.1f" x2="%.1f" y1="%d" y2="%d"/>' % (' zero' if v == 0 else '', X(v), X(v), T, H - B))
        g.append('<line class="grid%s" x1="%d" x2="%d" y1="%.1f" y2="%.1f"/>' % (' zero' if v == 0 else '', L, W - Rm, Y(v), Y(v)))
        g.append('<text class="tick" x="%.1f" y="%d" text-anchor="middle">%d</text>' % (X(v), H - 18, v))
        g.append('<text class="tick" x="%d" y="%.1f" text-anchor="end">%d</text>' % (L - 5, Y(v) + 4, v))
    g.append('<text class="axis" x="%d" y="%d">← 三塁側</text><text class="axis" x="%d" y="%d" text-anchor="end">一塁側 →</text>' % (L, H - 3, W - Rm, H - 3))
    by = collections.defaultdict(list)
    for r in rs:
        by[r['pitch_type']].append(r)
    means = []
    for k, Ls in sorted(by.items(), key=lambda kv: -len(kv[1])):
        if k not in COL:
            continue
        smp = random.sample(Ls, min(len(Ls), 110))
        for r in smp:
            g.append('<circle cx="%.1f" cy="%.1f" r="2.6" fill="%s" fill-opacity=".42"/>' % (X(fl(r['pfx_x']) * 12), Y(fl(r['pfx_z']) * 12), COL[k]))
        if len(Ls) >= 20:
            mx, mz = st.mean(fl(r['pfx_x']) * 12 for r in Ls), st.mean(fl(r['pfx_z']) * 12 for r in Ls)
            means.append((k, mx, mz, len(Ls) / len(rs) * 100))
    for k, mx, mz, u in means:
        g.append('<g class="pt-hit"><circle class="mean" cx="%.1f" cy="%.1f" r="7" fill="%s"/><circle class="hit" cx="%.1f" cy="%.1f" r="14"><title>%s（%d年・投球の%.0f%%）：横%.1fインチ、縦%.1fインチ</title></circle></g>' % (
            X(mx), Y(mz), COL[k], X(mx), Y(mz), JP[k], y, u, abs(mx), mz))
    # direct labels, nudged to avoid overlap
    placed = []
    for k, mx, mz, u in sorted(means, key=lambda m: -m[2]):
        left = mx < -3
        lx = X(mx) - 11 if left else X(mx) + 11
        ly = Y(mz) + 4
        for _ in range(6):
            hit = [p for p in placed if p[2] == left and abs(p[0] - lx) < 70 and abs(p[1] - ly) < 14]
            if not hit:
                break
            ly = max(p[1] for p in hit) + 15
        placed.append((lx, ly, left))
        if abs(ly - (Y(mz) + 4)) > 2:
            g.append('<line class="leader" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (X(mx), Y(mz), lx + (4 if left else -4), ly - 4))
        g.append('<text class="dlabel" x="%.1f" y="%.1f" text-anchor="%s">%s</text>' % (lx, ly, 'end' if left else 'start', JP[k]))
    g.append('</svg>')
    return '\n'.join(g), means


# ---------------- numbers ----------------
arm = [(y, sci[y]['arm']) for y in range(2020, 2027)]
ffv = [(y, sci[y]['types']['FF']['velo']) for y in range(2017, 2027)]
c_arm = line_chart(arm, '腕の角度の推移（2020〜2026年）', '°', 36, 48, 3, '%.1f', 'arm')
c_vel = line_chart(ffv, '4シームの平均球速の推移（2017〜2026年）', 'mph', 93, 98, 1, '%.1f', 'vel')
m21, mean21 = movement(2021, 'mv21')
m26, mean26 = movement(2026, 'mv26')

# monthly release 2026
mon = collections.OrderedDict()
for r in rows(2026):
    if not r['release_pos_x']:
        continue
    k = r['game_date'][:7]
    mon.setdefault(k, []).append(r)
rel_rows = []
for k, Ls in sorted(mon.items()):
    x = [fl(r['release_pos_x']) * 12 for r in Ls]
    z = [fl(r['release_pos_z']) * 12 for r in Ls]
    a = [fl(r['arm_angle']) for r in Ls if fl(r['arm_angle']) is not None]
    team = 'ブルワーズ' if k >= '2026-08' else 'ロッキーズ'
    rel_rows.append('<tr><th scope="row">%d月</th><td>%s</td><td>%d</td><td>%.1f</td><td>%.1f</td><td>%.1f°</td></tr>' % (
        int(k[5:]), team, len(Ls), abs(st.mean(x)) * 2.54, st.mean(z) * 2.54, st.mean(a)))

# VAA table
vaa_rows = []
for y in range(2017, 2027):
    t = sci[y]['types']['FF']
    cls = ' class="split"' if y in (2023, 2024) else ''
    vaa_rows.append('<tr%s><th scope="row">%d</th><td>%.2f°</td><td>%.0f</td><td>%.1f</td><td>%.1f</td></tr>' % (
        cls, y, t['vaa'], t['relz'] * 2.54, t['pfx_z'], t['velo']))

# spin table
sp = {(x['season'], x['api_pitch_type']): x for x in sv['spinAxis']}
def clock(m):
    return m
spin_rows = []
for k in ['FF', 'SI', 'FC', 'CU', 'CH', 'SL']:
    a, b = sp.get((2021, k)), sp.get((2026, k))
    if not b:
        continue
    def cell(x):
        if not x:
            return '<td>—</td><td>—</td><td>—</td>'
        return '<td>%d%%</td><td>%s → %s</td><td>%s</td>' % (round(x['active_spin'] * 100), x['hawkeye_measured_clock_label'], x['movement_inferred_clock_label'],
                                                         ('%+d分' % x['diff_measured_inferred_minutes']) if x['diff_measured_inferred_minutes'] else '0分')
    spin_rows.append('<tr><th scope="row">%s%s</th><td>{:,}</td>%s%s</tr>'.format(b['spin_rate']) % (sw(k), JP[k], cell(a), cell(b)))

# fatigue
fat_rows = []
for b in ['1-15', '16-30', '31-60', '61-90']:
    c = []
    for y in (2021, 2025, 2026):
        v = sci[y]['fatigue'].get(b)
        c.append('<td>%s</td>' % ('%.1f' % v[0] if v and v[1] >= 25 else '—'))
    fat_rows.append('<tr><th scope="row">%s球目</th>%s</tr>' % (b.replace('-', '〜'), ''.join(c)))

# TTO starts 2017-2025 (計算済み)
tto = {1: (0.368, 1500), 2: (0.358, 1281), 3: (0.374, 801)}

# videos
def vrow(key, label_year):
    x = vid[key]
    g = sched[str(x['game_pk'])]
    opp = g['home'] if g['away'] in ('Colorado Rockies', 'Milwaukee Brewers') else g['away']
    k = x['api_pitch_type']
    title = re.sub(r'\s+', ' ', open(S + 'vt_%s.txt' % key, encoding='utf-8').read()).strip()
    bat = ''
    for en, ja in PLAYER.items():
        if en in title:
            bat = ja
    note = '（地区シリーズ第1戦）' if g['gtype'] == 'D' else ''
    return ('<li class="clip"><a href="https://baseballsavant.mlb.com/sporty-videos?playId=%s">'
            '<span class="clip-pitch">%s%s</span><span class="clip-speed">%s<small>mph</small></span>'
            '<span class="clip-meta">%s年%d月%d日 対%s%s・打者 %s</span></a></li>') % (
        x['play_id'], sw(k), JP[k], x['api_p_release_speed'], g['date'][:4], int(g['date'][5:7]), int(g['date'][8:10]), TEAM.get(opp, opp), note, bat)

clips26 = '\n'.join(vrow(k, 2026) for k in ['FF', 'SI', 'FC', 'CU', 'CH', 'SL'])
clips21 = '\n'.join(vrow(k, 2021) for k in ['2021FF', '2021SL'])

ff21, ff25, ff26 = sci[2021]['types']['FF'], sci[2025]['types']['FF'], sci[2026]['types']['FF']
body = f'''
<header class="page-head">
<p class="page-kicker"><b>06</b>Pitching Science</p>
<h1 class="page-title">投球の科学</h1>
<p class="page-lead">MLBの投球追跡システム（Statcast）が記録した1球ごとのデータ、約15,000球をこのサイトで計算し直して、フォームと球の変化を物理の目で読み解きます。投球映像はMLB公式のクリップにリンクしています。</p>
</header>

<nav class="toc card" aria-label="目次">
<strong>目次</strong>
<ol>
<li><a href="#findings">わかったこと</a></li>
<li><a href="#video">投球映像で見るフォーム</a></li>
<li><a href="#arm">腕の角度とリリース位置</a></li>
<li><a href="#vaa">4シームの「進入角」</a></li>
<li><a href="#spin">回転効率と縫い目の効果</a></li>
<li><a href="#movement">変化量マップ：2021年と2026年</a></li>
<li><a href="#fatigue">球速は疲れで落ちるのか</a></li>
<li><a href="#method">データと計算方法</a></li>
</ol>
</nav>

<h2 class="section" id="findings">わかったこと</h2>
<ol class="findings">
<li><strong>腕の位置が下がった。</strong>腕の角度（Statcastの「アームアングル」）は2024年の46.3°から2026年は39.5°に下がり、記録がある2020年以降で最も低くなりました。ブルワーズ移籍後はさらに下がって36〜37°です。</li>
<li><strong>移籍後、リリースの位置が約35センチ一塁側へ移った。</strong>ロッキーズ時代の2026年6〜7月と、ブルワーズでの9月を比べた数字です。プレートを踏む位置を変えたのか、腕の通り道が変わったのかは、データだけでは断定できません。</li>
<li><strong>4シームの進入角が、キャリアでいちばん「平ら」になった。</strong>2026年は{ff26["vaa"]:.2f}°で、それまでの−5.2〜−5.9°より水平に近い角度です。低いリリースと、ホップ成分（縦変化）の増加が重なった結果で、高めの速球で空振りを取りやすい性質です。</li>
<li><strong>シンカーは「回転では説明できない」動きをしている。</strong>回転軸から予想される方向より、実際の変化の向きが約1時間ぶん（30°）ずれていて、縫い目が空気の流れを変える効果が働いていると考えられます。カッターは逆向きに1時間15分ずれています。</li>
<li><strong>球速アップは「短いイニングだから」だけではない。</strong>先発だった2025年も、試合の1〜15球目の速球は平均95.2マイル。2026年の1〜15球目は96.9マイルで、同じ条件で比べても約1.8マイル速くなっています。</li>
<li><strong>研究と照らし合わせると、フォームの効率は上がった。</strong>手術前より速い球、小さくなったリリースのぶれ、故障の少ないとされる腕の角度と、研究で「良い方向」とされる変化がそろっています。ただし下半身から腕への力の受け渡しは計測データがなく、球速が上がったぶん肘の負担も増えていると考えられます（<a href="#efficiency">詳しくはこちら</a>）。</li>
</ol>
<p class="note">いずれもこのサイトによるデータの計算と読み取りで、本人や球団が説明したものではありません。本人の話や報道は<a href="pitching.html">投球スタイル</a>のページにまとめています。{R(1, 2)}</p>

<h2 class="section" id="video">投球映像で見るフォーム</h2>
<p class="prose">MLBの公式データサイト Baseball Savant で公開されている、1球ごとの映像へのリンクです。センター方向のカメラから投球フォームが見られます。各球種の中から、変化量がその年の平均にいちばん近い「典型的な1球」を選びました。{R(2)}</p>
<h3 class="sub-title">2026年（球種別）</h3>
<ul class="clips">
{clips26}
</ul>
<h3 class="sub-title">比較用：2021年（先発時代）</h3>
<ul class="clips">
{clips21}
</ul>
<p class="note">リンク先はMLB公式のBaseball Savant（英語）です。映像の権利はMLBに帰属し、このサイトには埋め込んでいません。2021年と2026年の映像を並べると、腕の高さとリリースの位置の違いが分かりやすいはずです。</p>

<h2 class="section" id="arm">腕の角度とリリース位置</h2>
<p class="prose">Statcastの「アームアングル」は、リリースの瞬間の腕の角度を、肩と手の位置から計算した数字です（0°が真横、90°が真上）。彼は2025〜26年のオフに下半身を使うフォームへ作り替えており{R(3)}、2026年の腕の角度は<strong>39.5°で、記録がある2020年以降でいちばん低い</strong>数字になりました。</p>
<div class="chart-pair">
<figure class="chart-fig"><figcaption class="chart-title">腕の角度（°）</figcaption>
{c_arm}
</figure>
<figure class="chart-fig"><figcaption class="chart-title">4シームの平均球速（mph）</figcaption>
{c_vel}
</figure>
</div>
<p class="note table-note">点をタップ（パソコンではカーソルを合わせる）と数字が出ます。グラフの下の「数字の一覧」でもまとめて見られます。腕の角度は2020年から記録されています。{R(1)}</p>

<h3 class="sub-title">2026年の月別リリース位置</h3>
<div class="table-scroll">
<table class="stats-table data-table sticky1">
<thead><tr><th scope="col">月</th><th scope="col">球団</th><th scope="col">投球数</th><th scope="col">中心からの横位置(cm)</th><th scope="col">高さ(cm)</th><th scope="col">腕の角度</th></tr></thead>
<tbody>
{chr(10).join(rel_rows)}
</tbody>
</table>
</div>
<p class="note table-note">横位置は、プレートの中心から三塁側へどれだけ離れた位置でボールを放したか（捕手から見て）。ブルワーズに移った8月を境に約35センチ小さく（一塁側に）なり、腕の角度も4°ほど下がりました。8月は移行期で、ばらつきが大きくなっています。{R(1)}</p>

<h2 class="section" id="vaa">4シームの「進入角」</h2>
<p class="prose">進入角（VAA＝Vertical Approach Angle）は、ボールがホームベースを通過するときの下向きの角度です。同じ高さに投げても、角度が平らな速球ほど打者には「浮き上がる」ように見え、バットの上を通りやすくなります。リリースが低く、ホップ成分（重力を除いた縦の変化量）が大きいほど平らになります。</p>
<div class="table-scroll">
<table class="stats-table data-table sticky1">
<thead><tr><th scope="col">年</th><th scope="col">進入角</th><th scope="col">リリースの高さ(cm)</th><th scope="col">縦変化(in)</th><th scope="col">平均球速(mph)</th></tr></thead>
<tbody>
{chr(10).join(vaa_rows)}
</tbody>
</table>
</div>
<p class="note table-note">4シームのみ、レギュラーシーズン。進入角は0°に近いほど平ら。1球ごとの初速・加速度から、このサイトで計算しました（2023・2024年は投球数が少ない年）。{R(1)}</p>
<p class="prose">前の年の2025年と比べると、リリースの高さは{ff25["relz"]*2.54:.0f}センチから{ff26["relz"]*2.54:.0f}センチへ下がり、縦変化は{ff25["pfx_z"]:.1f}インチから{ff26["pfx_z"]:.1f}インチへ増えました。その結果、<strong>進入角は{ff25["vaa"]:.2f}°から{ff26["vaa"]:.2f}°へ</strong>。Baseball Savantによると4シームの空振り率は2025年の12.9%から2026年は28.6%へと2倍以上になっていて、この「平らな速球」がその理由の一つと考えられます。{R(1, 2)}</p>

<h2 class="section" id="spin">回転効率と縫い目の効果</h2>
<p class="prose">ボールの変化は、主に回転による力（マグヌス効果）で生まれます。ただし回転のすべてが変化に使われるわけではなく、進行方向に沿った「ジャイロ回転」は曲がりを生みません。変化を生む回転の割合が<strong>回転効率（アクティブスピン）</strong>です。また、Statcastは実際の回転軸（実測）と、変化量から逆算した回転軸（推定）を時計の針の向きで表しています。この2つがずれるのは、縫い目の向きが空気の流れを変える効果（シーム・シフテッド・ウェイク）によるものと考えられています。{R(4)}</p>
<div class="table-scroll">
<table class="data-table split-table">
<thead><tr><th scope="col" rowspan="2">球種</th><th scope="col" rowspan="2">回転数<br>2026</th><th scope="colgroup" colspan="3" class="grp">2021年</th><th scope="colgroup" colspan="3" class="grp">2026年</th></tr>
<tr><th scope="col">回転効率</th><th scope="col">回転軸 実測→推定</th><th scope="col">ずれ</th><th scope="col">回転効率</th><th scope="col">回転軸 実測→推定</th><th scope="col">ずれ</th></tr></thead>
<tbody>
{chr(10).join(spin_rows)}
</tbody>
</table>
</div>
<p class="note table-note">回転軸は捕手から見た時計の針の向き（例：1:15は右上へ向かう回転）。「ずれ」は実測と推定の差で、1時間＝30°。スライダーは2026年の投球数が21球と少なく参考値です。{R(4)}</p>
<p class="prose">2026年の主力3球種を見ると、<strong>4シームとシンカーは回転効率が80%台</strong>で、回転をほぼそのまま変化に変えています。一方で<strong>シンカーは推定の軸が実測より1時間ぶん（30°）ずれていて</strong>、回転だけで説明できるより大きく三塁側（右打者の内側）へ沈みながら食い込んでいます。<strong>カッターは回転効率46%</strong>とジャイロ回転が多く、変化は小さめでも、速球と見分けにくい球です。{R(4)}</p>

<h2 class="section" id="movement">変化量マップ：2021年と2026年</h2>
<p class="prose">1球ごとの変化量（重力の影響を除いた、回転と空気による曲がり）を、捕手から見た図に並べました。大きな点がその球種の平均です。2021年は4シームとスライダーの2つのかたまりが中心でしたが、2026年は<strong>4シーム・シンカー・カッターの3つの速い球が、異なる方向へ分かれる</strong>形になっています。打者からすると、同じ腕の振りから3方向に動く球が来ることになります。{R(1)}</p>
<div class="chart-pair">
<figure class="chart-fig"><figcaption class="chart-title">2021年（先発）</figcaption>
{m21}
</figure>
<figure class="chart-fig"><figcaption class="chart-title">2026年（救援）</figcaption>
{m26}
</figure>
</div>
<p class="note table-note">横軸＝横の変化量、縦軸＝縦の変化量（いずれもインチ、捕手から見た図）。各球種から最大110球を無作為に抜き出して表示しています。大きな点をタップ（パソコンではカーソルを合わせる）と平均値が出ます。数字の一覧は<a href="pitching.html#data-phys">投球スタイルのページ</a>にあります。{R(1)}</p>

<h2 class="section" id="fatigue">球速は疲れで落ちるのか</h2>
<p class="prose">救援に回ると球速が上がる、とよく言われます。試合の中で何球目に投げたかごとに、速球（4シームとシンカー）の平均球速を比べました。</p>
<div class="table-scroll">
<table class="stats-table data-table sticky1">
<thead><tr><th scope="col">試合での球数</th><th scope="col">2021年（先発）</th><th scope="col">2025年（主に先発）</th><th scope="col">2026年（救援）</th></tr></thead>
<tbody>
{chr(10).join(fat_rows)}
</tbody>
</table>
</div>
<p class="note table-note">単位はmph。レギュラーシーズン。該当する速球が25球未満の欄は「—」。{R(1)}</p>
<p class="prose">先発時代も、90球近くまで投げて落ちる球速は0.5マイル前後で、もともとスタミナで球速が落ちにくい投手でした。そして2026年は、<strong>試合の最初の15球で比べても2025年より約1.8マイル速い</strong>。短いイニングで全力を出せることに加えて、フォーム改造そのものが球速を押し上げたと読み取れます。なお、先発時代（2017〜2025年）の打順の巡目別の被wOBAは、1巡目{tto[1][0]:.3f}・2巡目{tto[2][0]:.3f}・3巡目{tto[3][0]:.3f}で、巡目が進んでも極端には打たれていませんでした。{R(1)}</p>

<h2 class="section" id="method">データと計算方法</h2>
<ul class="method">
<li>1球ごとのデータは Baseball Savant の Statcast Search（2017〜2026年、レギュラーシーズン、計{sum(sci[y]["n"] for y in range(2017, 2027)):,}球）を使い、このサイトで集計しました。</li>
<li>進入角は、各球の初速度（vy0・vz0）と加速度（ay・az）から、ホームベースの前端（本塁から17インチ）を通過する瞬間の角度を計算しています。</li>
<li>回転効率・回転軸は、Baseball Savant の Spin Axis データ（Hawk-Eyeによる実測）によります。</li>
<li>腕の角度は Statcast の「Arm Angle」（2020年以降）。リリース位置・高さは release_pos_x / release_pos_z の平均です。</li>
<li>ここで述べている因果関係は、データからの推測です。正確なフォームの分析には、球団が使うモーションキャプチャーなどの計測が必要です。</li>
</ul>

<section class="refs" id="refs" aria-label="出典">
<h2 class="section">出典</h2>
<ol class="ref-list">
<li id="ref-1"><span class="ref-num">※1</span><span class="ref-body"><a href="https://baseballsavant.mlb.com/statcast_search?hfSea=2026%7C&amp;player_type=pitcher&amp;pitchers_lookup%5B%5D=622608&amp;type=details">Baseball Savant Statcast Search（1球ごとのデータ）</a><span class="ref-url">baseballsavant.mlb.com/statcast_search</span></span></li>
<li id="ref-2"><span class="ref-num">※2</span><span class="ref-body"><a href="https://baseballsavant.mlb.com/savant-player/antonio-senzatela-622608">Baseball Savant 選手ページ（投球映像・アームアングル）</a><span class="ref-url">baseballsavant.mlb.com/savant-player/antonio-senzatela-622608</span></span></li>
<li id="ref-3"><span class="ref-num">※3</span><span class="ref-body"><a href="pitching.html#reliever">投球スタイル（2025〜26年オフのフォーム改造）</a><span class="ref-url">このサイト内</span></span></li>
<li id="ref-4"><span class="ref-num">※4</span><span class="ref-body"><a href="https://baseballsavant.mlb.com/leaderboard/spin-direction-pitches?year=2026&amp;min=10&amp;sort=0&amp;pitch_type=SI&amp;team=">Baseball Savant Spin Axis（回転効率・回転軸）</a><span class="ref-url">baseballsavant.mlb.com/leaderboard/spin-direction-pitches</span></span></li>
</ol>
</section>
'''

tpl = open(ROOT + 'games.html', encoding='utf-8').read()
head = tpl[:tpl.index('<header class="page-head">')]
title = '投球の科学｜センザテーラ応援サイト（非公式）'
desc = 'アントニオ・センザテーラ投手の投球をStatcastの1球ごとのデータで分析：腕の角度、リリース位置、進入角、回転効率、変化量、球速と疲労。投球映像へのリンクつき（非公式ファンサイト）。'
head = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title, head)
head = re.sub(r'(<meta (?:name|property)="(?:og:)?title" content=")[^"]*', lambda m: m.group(1) + title, head)
head = re.sub(r'(<meta (?:name|property)="(?:og:)?description" content=")[^"]*', lambda m: m.group(1) + desc, head)
head = head.replace('games.html', 'pitching-science.html').replace('data-page="games"', 'data-page="science"')
ver = re.search(r'\?v=([0-9a-z]+)', tpl).group(1)
# 手で作った部分（360度の投球モーション）を差し込む
body = body.replace('<li><a href="#vaa">', '<li><a href="#motion">動きで見る：360度回せる投球モーション</a></li>\n<li><a href="#vaa">', 1)
body = body.replace('<h2 class="section" id="vaa">', open(S + 'science_motion_section.html', encoding='utf-8').read() + '<h2 class="section" id="vaa">', 1)
body = re.sub(r'(<li id="ref-4">.*?</li>\n)', lambda m: m.group(1) + open(S + 'science_ref_motion.html', encoding='utf-8').read(), body, count=1, flags=re.S)
# 手で作った部分（フォームの効率の検証）を差し込む
body = body.replace('<li><a href="#method">', '<li><a href="#efficiency">このフォームは効率的か：研究と照らし合わせる</a></li>\n<li><a href="#method">', 1)
body = body.replace('<h2 class="section" id="method">', open(S + 'science_efficiency_section.html', encoding='utf-8').read() + '\n<h2 class="section" id="method">', 1)
body = body.replace('</ol>\n</section>', open(S + 'science_ref_efficiency.html', encoding='utf-8').read() + '</ol>\n</section>', 1)
open(ROOT + 'pitching-science.html', 'w', encoding='utf-8').write(head + body + '\n</main>\n<script src="data/motion.js?v=%s"></script>\n<script src="data/motion-capture.js?v=%s"></script>\n<script src="assets/app.js?v=%s"></script>\n<script src="assets/motion.js?v=%s"></script>\n</body></html>\n' % (ver, ver, ver, ver))
print('ok', [(k, round(mx, 1), round(mz, 1)) for k, mx, mz, u in mean26])
