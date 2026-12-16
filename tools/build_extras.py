"""アルバム（album.html）・登場曲（music.html）・道具（gear.html）の3ページを作る。

  python3 tools/build_extras.py

- 写真のURL・撮影者・ライセンスは tools/source/commons_photos.json（Wikimedia Commons）から読みます。
  写真を足すときは、JSON にファイルを追加してから、下の ALBUM に1行足してください。
- 登場曲は YEARS（年ごとの表）と SONGS（曲の紹介）、道具は GEAR を書き換えてください。出典のURLは REFS にまとめています。
- 作ったあとは、いつもの手順（build_i18n → build_sitemap → prerender）を実行します。
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
S = ROOT + 'tools/source/'
CP = json.load(open(S + 'commons_photos.json', encoding='utf-8'))
LOCAL = {  # サイト内に保存済みの写真（Commons のファイル名 → assets/img のファイル）
    'Antonio Senzatela Colorado Rockies (33945081480) (cropped).jpg': 'assets/img/antonio-senzatela-colorado-rockies-33945081480-cropped.jpg',
    'Antonio Senzatela (47114817704) (cropped).jpg': 'assets/img/antonio-senzatela-47114817704-cropped.jpg',
    'McCormick Field entrance.JPG': 'assets/img/mccormick-field-entrance.jpg',
    'Miller Park in Milwaukee, Wisconsin.jpg': 'assets/img/miller-park-in-milwaukee-wisconsin.jpg',
    'Coors Field July 2015.jpg': 'assets/img/coors-field-july-2015.jpg',
    'LOAN DEPOT PARK.jpg': 'assets/img/loan-depot-park.jpg',
    'Parque Urb Prebo Valencia Edo. Carabobo.JPG': 'assets/img/parque-urb-prebo-valencia-edo-carabobo.jpg',
}


def head(fname, title, desc, page):
    tpl = open(ROOT + 'games.html', encoding='utf-8').read()
    h = tpl[:tpl.index('<header class="page-head">')]
    h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title, h)
    h = re.sub(r'(<meta (?:name|property)="(?:og:)?title" content=")[^"]*', lambda m: m.group(1) + title, h)
    h = re.sub(r'(<meta (?:name|property)="(?:og:)?description" content=")[^"]*', lambda m: m.group(1) + desc, h)
    h = re.sub(r'<!--pre-->.*?<!--/pre-->', '<!--pre--><!--/pre-->', h, flags=re.S)  # prerender.js が作り直す
    return h.replace('games.html', fname).replace('data-page="games"', 'data-page="%s"' % page), re.search(r'\?v=([0-9a-z]+)', tpl).group(1)


def foot(ver, refs):
    return refs.html() + '\n</main>\n<script src="assets/app.js?v=%s"></script>\n</body></html>\n' % ver


class Refs:
    def __init__(self, table):
        self.table, self.items = table, []

    def __call__(self, *keys):
        out = ''
        for k in keys:
            if k not in self.items:
                self.items.append(k)
            n = self.items.index(k) + 1
            out += '<sup class="ref"><a href="#ref-%d">※%d</a></sup>' % (n, n)
        return out

    def html(self):
        li = []
        for i, k in enumerate(self.items, 1):
            url, label = self.table[k]
            disp = re.sub(r'^https?://(www\.)?', '', url).replace('&', '&amp;')
            li.append('<li id="ref-%d"><span class="ref-num">※%d</span><span class="ref-body"><a href="%s">%s</a><span class="ref-url">%s</span></span></li>' % (i, i, url.replace('&', '&amp;'), label, disp))
        return '<section class="refs" id="refs" aria-label="出典">\n<h2 class="section">出典</h2>\n<ol class="ref-list">\n' + '\n'.join(li) + '\n</ol>\n</section>'


def credit(fname):
    c = CP[fname]
    who = f'<a href="{c["author_url"]}">{c["author"]}</a>' if c['author_url'] else c['author']
    lic = 'パブリックドメイン' if c['license'].lower() == 'public domain' else c['license']
    lic = f'<a href="{c["license_url"]}">{lic}</a>' if c['license_url'] else lic
    return f'Photo: {who + " / " if who else ""}{lic}（<a href="{c["page"]}">Wikimedia Commons</a>）'


def src(fname):
    return LOCAL.get(fname, CP[fname]['thumb'])


# ======================================================================= アルバム
# 本人の写真は Wikimedia Commons の3枚（これで全部）。写真が撮られた試合は、Commons の撮影日時と MLB の試合記録で確かめています。
# インタビュー映像は YouTube の動画です。CC BY の動画はライセンス表記を付けます。それ以外は YouTube の埋め込みプレーヤーで再生するだけです。
# 名場面は MLB.com の公式映像へのリンクだけを載せます（MLB の映像や画像はサイトに埋め込みません）。
REFS_ALBUM = {
    'gl2017': ('https://www.mlb.com/player/antonio-senzatela-622608', 'MLB.com 選手ページ（2017年の試合記録）'),
    'gl2019': ('https://www.mlb.com/player/antonio-senzatela-622608', 'MLB.com 選手ページ（2019年の試合記録）'),
    'gl2021': ('https://www.mlb.com/player/antonio-senzatela-622608', 'MLB.com 選手ページ（2021年の試合記録）'),
    'gl2023': ('https://www.mlb.com/player/antonio-senzatela-622608', 'MLB.com 選手ページ（2023年の試合記録）'),
    'gl2026ws': ('https://www.mlb.com/player/antonio-senzatela-622608', 'MLB.com 選手ページ（2026年ワールドシリーズの試合記録）'),
    'c2017': ('https://commons.wikimedia.org/wiki/File:Antonio_Senzatela_Colorado_Rockies_(33945081480).jpg', 'Wikimedia Commons「Antonio Senzatela Colorado Rockies (33945081480).jpg」（撮影日時 2017年4月27日 13:39）'),
    'c2019': ('https://commons.wikimedia.org/wiki/File:Antonio_Senzatela_(47114817704).jpg', 'Wikimedia Commons「Antonio Senzatela (47114817704).jpg」（撮影日時 2019年5月18日）'),
    'c2026': ('https://commons.wikimedia.org/wiki/File:Antonio_Senzatela_(VH13Qw8V43U).png', 'Wikimedia Commons「Antonio Senzatela (VH13Qw8V43U).png」（2026年ワールドシリーズ後のロッカールーム）'),
    'yt2026': ('https://www.youtube.com/watch?v=VH13Qw8V43U', 'YouTube：Latinos En Pelota「Asi reaccionaron los compañeros de William Contreras a su MVP」（2026年10月29日公開、CC BY）'),
}

# 本人の写真：(ファイル, 撮影日, 場所, 対戦, 試合の結果, 本人の投球, このころ, 出典キー)
SPREADS = [
    ('Antonio Senzatela Colorado Rockies (33945081480) (cropped).jpg', '2017年4月27日', 'デンバー、クアーズ・フィールド',
     'ナショナルズ戦', 'ナショナルズ 16−5 ロッキーズ', '先発 6回 7安打 4自責点 1奪三振（負け投手）',
     'メジャー1年目、5度目の先発の日です。前の4試合は26回を投げて自責点6。この日は打ち込まれましたが、4月は5試合で3勝1敗、防御率2.81の成績を残し、ナ・リーグの月間最優秀新人に選ばれました。',
     ('c2017', 'gl2017')),
    ('Antonio Senzatela (47114817704) (cropped).jpg', '2019年5月18日', 'フィラデルフィア、シチズンズ・バンク・パーク',
     'フィリーズ戦', 'フィリーズ 2−1 ロッキーズ', '先発 5回 5安打 1自責点 2奪三振（負け投手）',
     '先発ローテーションに定着した3年目。6日前の母の日には、地元のパドレス戦で7奪三振の勝利を挙げていました。この日は5回を1点に抑えながら、打線の援護がなく負け投手になっています。',
     ('c2019', 'gl2019')),
    ('Antonio Senzatela (VH13Qw8V43U).png', '2026年10月28日', 'セントピーターズバーグ、トロピカーナ・フィールドのロッカールーム',
     'ワールドシリーズ第5戦（レイズ戦）', 'ブルワーズ 4−1 レイズ（4勝1敗で優勝）', 'この試合は登板なし。シリーズでは第3戦で2回無安打無失点、第4戦で2/3回無失点',
     'ブルワーズが球団初のワールドシリーズ制覇を決めた夜、ロッカールームで取材に答える姿です。8月にロッキーズから移ってきて、3か月後の世界一でした。この写真は、下の動画から切り出されたものです。',
     ('c2026', 'gl2026ws', 'yt2026')),
]

# インタビュー映像：(動画ID, 日付, 場所, 対戦と結果, 本人の投球, 動画の題名, チャンネル, チャンネルURL, CC BY か, 説明, 出典キー)
INTERVIEWS = [
    ('8v7NmiYmjEc', '2021年5月16日', 'デンバー、クアーズ・フィールド', 'レッズ 7−6 ロッキーズ', '先発 7回 4安打 1自責点 3奪三振 1四球',
     '[MLB 인터뷰] Colorado Rockies, Postgame interview - Bud Black, Antonio Senzatela 05-16-2021', 'GooddaySports', 'https://www.youtube.com/@GooddaySportsinc', True,
     '7回を1点に抑えた試合のあと、ブラック監督とセンザテーラ投手が取材に答える映像です。勝ち負けはつきませんでした。', ('gl2021',)),
    ('GbY2wKy4MNE', '2021年6月13日', 'シンシナティ、グレートアメリカン・ボールパーク', 'レッズ 6−2 ロッキーズ', '先発 6回 8安打 5自責点 4奪三振',
     '[MLB Interview] Colorado Rockies, postgame/ Manager Bud Black, Antonio Senzatela / 06-13-21', 'GooddaySports', 'https://www.youtube.com/@GooddaySportsinc', True,
     '敵地での登板のあとのインタビューです。この試合は負け投手になりました。', ('gl2021',)),
    ('F_5REZdkb3g', '2021年8月23日', 'シカゴ、リグレー・フィールド', 'カブス 6−4 ロッキーズ', '先発 6回 5安打 1自責点 6奪三振 2四球',
     '[MLB Interview] Colorado Rockies/ 8-23-21/Manager Bud Black, starting pitcher Antonio Senzatela', 'GooddaySports', 'https://www.youtube.com/@GooddaySportsinc', True,
     '6回1失点、6奪三振。この年のシーズン終盤、ロッキーズと5年の延長契約を結びました。', ('gl2021',)),
    ('GyFCnPlnfj4', '2023年5月5日', 'ニューヨーク、シティ・フィールド', 'メッツ 1−0 ロッキーズ', '先発 5回 3安打 1自責点 3奪三振',
     'Antonio Senzatela nos habla de como se sintio en su primera salida del 2023.', 'Latinos En Pelota', 'https://www.youtube.com/@latinosenpelota9355', False,
     '膝の前十字靱帯の断裂から戻った、2023年の初登板。スペイン語のチャンネルの取材に、どう感じたかを語っています。', ('gl2023',)),
]

# 名場面：(日付, 場面, MLB.com 動画のスラッグ, 動画の題名)
MOMENTS = [
    ('2019年5月12日', '母の日に、自分にとっての母の日の意味を語る', 'senzatela-on-mother-s-day', 'SD@COL: Senzatela on what Mother’s Day means to him'),
    ('2020年8月18日', 'アストロズ戦、8回無失点・6奪三振', 'antonio-senzatela-ks-six-astros', 'Antonio Senzatela fans six over eight shutout innings'),
    ('2020年9月15日', 'アスレチックス戦、初めての完投勝利', 'antonio-senzatela-s-complete-game', 'Antonio Senzatela fans three in complete-game win'),
    ('2021年4月7日', 'ダイヤモンドバックス戦、8回無失点で勝利', 'senzatela-s-8-scoreless-innings', 'Antonio Senzatela tosses 8 scoreless innings, K’s 3'),
    ('2022年4月23日', 'タイガース戦、カブレラの通算3000本目の安打', 'cabrera-reaches-3-000th-hit', 'Miguel Cabrera notches his 3,000th hit'),
    ('2022年5月5日', 'ナショナルズ戦の登板', 'antonio-senzatela-s-outing', 'Antonio Senzatela fans one batter over 4 1/3 innings'),
    ('2024年9月16日', 'ダイヤモンドバックス戦、約16か月ぶりのメジャー登板', 'antonio-senzatela-fans-two-batters', 'Antonio Senzatela fans two over three innings'),
    ('2024年9月22日', 'ドジャース戦、ミゲル・ロハスから三振', 'miguel-rojas-called-out-on-strikes-8ws53e', 'Antonio Senzatela strikes out Miguel Rojas'),
    ('2025年4月3日', 'フィリーズ戦、3奪三振', 'antonio-senzatela-strikes-out-three', 'Antonio Senzatela strikes out three'),
    ('2026年4月7日', 'アストロズ戦、メジャー10年目の初セーブ', 'antonio-senzatela-in-play-out-s-to-christian-walker-x2667', 'Antonio Senzatela seals the Rockies’ 5-1 win'),
    ('2026年10月26日', 'ワールドシリーズ第3戦、ジョニー・デルーカから三振', 'jonny-deluca-strikes-out-swinging-nrvvma', 'Antonio Senzatela strikes out Jonny DeLuca'),
]

# ゆかりの場所：(年, Commons のファイル, 説明)
PLACES = [
    ('1995年〜', 'CatedraldeValencia.JPG', '生まれ故郷バレンシアの大聖堂'),
    ('2015年冬', 'Estadio Jose Bernardo Perez 2007.jpg', '地元マガジャネスの本拠地、ホセ・ベルナルド・ペレス球場（2007年）'),
    ('2014年', 'McCormick Field entrance.JPG', 'A級アッシュビル・ツーリスツの本拠地、マコーミック・フィールド'),
    ('2015年', 'Modesto Arch.JPG', 'ハイA級モデスト・ナッツの町のシンボル、モデスト・アーチ'),
    ('2017年4月6日', 'Miller Park in Milwaukee, Wisconsin.jpg', 'メジャーデビューの球場、ミラー・パーク（現アメリカンファミリー・フィールド）'),
    ('2017〜2026年', 'Coors Field July 2015.jpg', '10年間の本拠地、クアーズ・フィールド'),
    ('2026年3月', 'LOAN DEPOT PARK.jpg', 'WBCで優勝した決勝の球場、マイアミのローンデポ・パーク'),
    ('2026年8月〜', 'Cincinnati Reds vs. Milwaukee Brewers September 2025 01 (American Family Field).jpg', '新しい本拠地、アメリカンファミリー・フィールド'),
    ('2026年秋', 'Milwaukee July 2022 022 (Fiserv Forum).jpg', '優勝後に招かれたNBAバックスの本拠地、ファイサーブ・フォーラム'),
]


def album():
    r = Refs(REFS_ALBUM)
    spreads = []
    for i, (f, when, place, opp, score, line, text, refs) in enumerate(SPREADS):
        c = CP[f]
        side = ' spread-flip' if i % 2 else ''
        extra = ''
        if f.endswith('(VH13Qw8V43U).png'):
            vid, vt = 'VH13Qw8V43U', 'Asi reaccionaron los compañeros de William Contreras a su MVP'
            extra = (f'<div class="video-card spread-video"><div class="video-frame"><a class="video-thumb" href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener noreferrer" aria-label="{vt}（YouTube で開く）">'
                     f'<img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" width="480" height="360" loading="lazy" decoding="async"><span class="icon" aria-hidden="true">▶</span></a></div>'
                     f'<p class="spread-video-cap">もとの映像：Latinos En Pelota「<span lang="es">{vt}</span>」（ウィリアム・コントレラス選手のMVP受賞に、チームメートがどう反応したかを伝える動画。CC BY）</p>'
                     f'<div class="links"><a href="https://www.youtube.com/watch?v={vid}">YouTube で見る ↗</a><button type="button" class="video-play" data-id="{vid}" data-title="{vt}">ここで再生</button></div></div>')
        spreads.append(f'''<article class="spread{side}">
<figure class="spread-photo"><img src="{src(f)}" alt="センザテーラ投手（{when}、{place}）" width="{c["w"]}" height="{c["h"]}" loading="{"eager" if i == 0 else "lazy"}" decoding="async" referrerpolicy="no-referrer">
<figcaption class="credit">{credit(f)}</figcaption></figure>
<div class="spread-text">
<p class="spread-no">{i + 1} / {len(SPREADS)}</p>
<h3 class="spread-date">{when}</h3>
<p class="spread-place">{place}</p>
<dl class="spread-card">
<div><dt>試合</dt><dd>{opp}</dd></div>
<div><dt>結果</dt><dd>{score}</dd></div>
<div><dt>本人</dt><dd>{line}</dd></div>
</dl>
<p class="spread-story">{text}{r(*refs)}</p>
{extra}
</div>
</article>''')

    iv = []
    for vid, when, place, score, line, vt, ch, chu, cc, text, refs in INTERVIEWS:
        lic = f'<a href="https://creativecommons.org/licenses/by/3.0/">CC BY</a>' if cc else 'YouTube 標準ライセンス（埋め込みプレーヤーで再生）'
        iv.append(f'''<article class="video-card reel">
<div class="video-frame"><a class="video-thumb" href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener noreferrer" aria-label="{when}のインタビュー（YouTube で開く）"><img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" width="480" height="360" loading="lazy" decoding="async"><span class="icon" aria-hidden="true">▶</span></a></div>
<p class="reel-date">{when}</p>
<p class="reel-place">{place}　{score}</p>
<p class="reel-line">{line}{r(*refs)}</p>
<p class="reel-text">{text}</p>
<p class="reel-src">映像：<a href="{chu}">{ch}</a>「<span lang="{"es" if ch.startswith("Latinos") else "en"}">{vt}</span>」／{lic}</p>
<div class="links"><a href="https://www.youtube.com/watch?v={vid}">YouTube で見る ↗</a><button type="button" class="video-play" data-id="{vid}" data-title="{vt}">ここで再生</button></div>
</article>''')

    mo = ''.join(f'<li><span class="mo-date">{d}</span><span class="mo-what">{w}</span><a class="mo-link" href="https://www.mlb.com/video/{s}" target="_blank" rel="noopener noreferrer"><span lang="en">{t}</span></a></li>' for d, w, s, t in MOMENTS)

    pc = []
    for when, f, cap in PLACES:
        c = CP[f]
        pc.append(f'<figure class="postcard"><img src="{src(f)}" alt="{cap}" width="{c["w"]}" height="{c["h"]}" loading="lazy" decoding="async" referrerpolicy="no-referrer">'
                  f'<figcaption><b>{when}</b>{cap}<span class="credit">{credit(f)}</span></figcaption></figure>')

    body = f'''
<header class="page-head">
<h1 class="page-title">写真で見る歩み</h1>
<p class="page-lead">センザテーラ投手の写真と映像を集めたアルバムです。写真が撮られた日の試合や、試合後のインタビューの映像、公式映像に残る名場面、ゆかりの場所を、時代の順に並べました。</p>
</header>

<nav class="album-index" aria-label="このページの内容"><ol>
<li><a href="#photos"><b>写真</b>本人の写真3枚と、その日の試合</a></li>
<li><a href="#interviews"><b>インタビュー</b>試合のあとに語る映像</a></li>
<li><a href="#moments"><b>名場面</b>MLB.com の公式映像</a></li>
<li><a href="#places"><b>ゆかりの場所</b>生まれ故郷から優勝の地まで</a></li>
</ol></nav>

<h2 class="section" id="photos">写真と、その日の試合</h2>
<p class="note">だれでも使えるライセンスで公開されている本人の写真は、Wikimedia Commons にあるこの{len(SPREADS)}枚がすべてです（2026年12月に確認）。写真の撮影日時と MLB の試合記録を照らし合わせて、どの試合の日に撮られたかを確かめました。</p>
{chr(10).join(spreads)}

<h2 class="section" id="interviews">試合のあとのインタビュー</h2>
<p class="note">記者が撮影した試合後のインタビューの映像です。GooddaySports の3本は、出典を示せばだれでも使える CC BY ライセンスで公開されています。動画は「ここで再生」を押したときだけ読み込みます。</p>
<div class="reels">
{chr(10).join(iv)}
</div>

<h2 class="section" id="moments">公式映像に残る名場面</h2>
<p class="note">MLB.com の公式映像へのリンクです（MLB の映像や画像はこのサイトに載せていません）。リンクは MLB.com のページを開きます。</p>
<ol class="moments">{mo}</ol>

<h2 class="section" id="places">ゆかりの場所</h2>
<p class="note">生まれ故郷から、マイナーの町、メジャーの球場、優勝の地まで。くわしくは<a href="places.html">ゆかりの地</a>と<a href="biography.html">経歴</a>のページで紹介しています。</p>
<div class="postcards">
{chr(10).join(pc)}
</div>
'''
    h, ver = head('album.html', '写真で見る歩み（アルバム）｜センザテーラ応援サイト（非公式）', 'アントニオ・センザテーラ投手の写真と、写真が撮られた日の試合、試合後のインタビュー映像、MLB.comの公式映像に残る名場面、ゆかりの場所をまとめたアルバム（非公式ファンサイト）。', 'album')
    open(ROOT + 'album.html', 'w', encoding='utf-8').write(h + body + foot(ver, r))


# ======================================================================= 登場曲
REFS_MUSIC = {
    'pr2017': ('https://www.purplerow.com/2017/4/27/15429166/colorado-rockies-walk-up-music-rankings-ox-tracks', 'Purple Row（2017年4月27日）'),
    'pr2021': ('https://www.purplerow.com/2021/4/12/22377745/colorado-rockies-walk-up-songs-music-blackmon-gray-tapia-cron-story-mcmahon-nunez-senzatela', 'Purple Row（2021年4月12日）'),
    'lib2018': ('https://arapahoelibraries.bibliocommons.com/list/share/667967369/1278095534', 'アラパホ図書館（コロラド州）の職員作成リスト「2018 Colorado Rockies Walk-Up Songs」（MLB.comの登場曲ページをもとに作成）'),
    'pr2025': ('https://www.purplerow.com/2025/6/13/24445657/the-2025-colorado-rockies-walk-up-songs-kris-bryant-ezequiel-tovar-ryan-mcmahon', 'Purple Row（2025年6月13日）'),
    'kbco2026': ('https://kbco.iheart.com/content/2026-04-03-here-are-the-rockies-walk-up-songs-for-2026-jordans-is-pink-pony-club/', 'KBCO（2026年4月3日、WalkUpDBのデータを引用）'),
    'walkuppro': ('https://walkuppro.com/teams/brewers/', 'WalkUpPro「Milwaukee Brewers」（2026年12月に確認）'),
    'wdbp': ('https://walkupdb.com/players/3466', 'WalkUpDB「Antonio Senzatela」の曲の登録履歴（2026年12月に確認）'),
    'yt_saxo': ('https://www.youtube.com/watch?v=FNJhwmbMM-E', 'YouTube：djesliVEVO「Dj Esli, Darek Sotelo - SaxoSuelta Oriente Tribe (Video Oficial) ft. Darek Sotelo」'),
    'walkupdb': ('https://walkupdb.com/teams/18', 'WalkUpDB「Milwaukee Brewers」（2026年12月に確認）'),
    'yt_pegaito': ('https://www.youtube.com/watch?v=7ddBc_Jxbw0', 'YouTube：Elvis Crespo 公式チャンネル「Pegaito Suavecito (Video Oficial)」'),
    'yt_estavida': ('https://www.youtube.com/watch?v=BudVsICXxF8', 'YouTube：Jorge Celedón 公式チャンネル「Esta Vida (Video Oficial)」'),
    'wp_fito': ('https://en.wikipedia.org/wiki/Fito_Blanko', 'Wikipedia英語版「Fito Blanko」'),
    'wp_crespo': ('https://en.wikipedia.org/wiki/Elvis_Crespo', 'Wikipedia英語版「Elvis Crespo」'),
    'wp_merengue': ('https://en.wikipedia.org/wiki/Merengue_music', 'Wikipedia英語版「Merengue music」'),
    'wp_celedon': ('https://en.wikipedia.org/wiki/Jorge_Celed%C3%B3n', 'Wikipedia英語版「Jorge Celedón」'),
    'wp_vallenato': ('https://en.wikipedia.org/wiki/Vallenato', 'Wikipedia英語版「Vallenato」'),
}
# 年ごとの表：(年, 球団, 曲ID または None, 出典キー, 補足)
YEARS = [
    ('2017年', 'ロッキーズ', 'pegaito', ('pr2017',), ''),
    ('2018年', 'ロッキーズ', 'estavida', ('lib2018',), ''),
    ('2019年', 'ロッキーズ', None, (), '曲名を伝える記事・名簿なし（前後の2018年と2020年8月以降は「Esta Vida」）'),
    ('2020年7月', 'ロッキーズ', 'saxo', ('wdbp',), '7月30日〜8月10日'),
    ('2020年8月〜', 'ロッキーズ', 'estavida', ('wdbp',), '8月10日から'),
    ('2021年', 'ロッキーズ', 'estavida', ('pr2021', 'wdbp'), ''),
    ('2022年', 'ロッキーズ', 'estavida', ('wdbp',), ''),
    ('2023年', 'ロッキーズ', 'estavida', ('wdbp',), ''),
    ('2024年', 'ロッキーズ', 'estavida', ('wdbp',), '9月1日にも記録を更新'),
    ('2025年', 'ロッキーズ', 'estavida', ('wdbp', 'pr2025'), 'Purple Rowの一覧には未掲載'),
    ('2026年', 'ロッキーズ', 'estavida', ('kbco2026', 'wdbp'), ''),
    ('2026年', 'ブルワーズ', 'estavida', ('walkuppro', 'walkupdb'), ''),
]
# (曲ID, 曲名, 読み, アーティスト, 曲の情報 [(項目, 内容, 出典キー)], 本文の段落 [(文, 出典キー)], 動画ID, 動画の題名, 動画の出典キー)
SONGS = [
    ('pegaito', 'Pegaito Suavecito', 'ペガイート・スアベシート', 'フィト・ブランコ、エルビス・クレスポ',
     [('使った年', '2017年（ロッキーズ）', ()),
      ('ジャンル', 'トロピカル・アーバン、メレンゲ', ('wp_fito', 'wp_crespo')),
      ('ヒット', '2012年11月、ビルボードのラテン・チャートで1位', ('wp_fito',))],
     [('メジャー1年目の2017年に使っていた曲です。地元ファンサイトPurple Rowはこの年、ロッキーズの選手たちの登場曲33曲を順位づけし、センザテーラ投手の曲を10位にしました。記事では、エルビス・クレスポの曲として紹介しています。', ('pr2017',)),
      ('もとはパナマ系カナダ人の歌手フィト・ブランコの曲です。Wikipedia英語版によると、2012年夏に南フロリダのラジオで1か月近く1位を続け、エルビス・クレスポを迎えて出し直した版が、2012年11月にブランコにとって初めてのビルボードのラテン・チャート1位になりました。', ('wp_fito',)),
      ('エルビス・クレスポはメレンゲの歌手で、ニューヨークでプエルトリコ人の両親のもとに生まれました。1998年の「Suavemente」が大ヒットし、2000年にはグラミー賞の最優秀メレンゲ・パフォーマンス賞を受けています。メレンゲは、ドミニカ共和国で生まれた音楽とダンスです。', ('wp_crespo', 'wp_merengue'))],
     '7ddBc_Jxbw0', 'Elvis Crespo, Fito Blanko | Pegaito Suavecito (Video Oficial)', 'yt_pegaito'),
    ('saxo', 'SaxoSuelta Oriente Tribe', 'サクソスエルタ・オリエンテ・トライブ', 'DJエスリ、ダレク・ソテロ',
     [('使った年', '2020年7月30日〜8月10日（ロッキーズ）', ('wdbp',)),
      ('アーティスト', 'Dj Esli（DJエスリ）、Darek Sotelo（ダレク・ソテロ）', ('yt_saxo',))],
     [('60試合の短縮シーズンが始まった2020年7月の曲です。登場曲のデータベースWalkUpDBの登録履歴では、7月30日に登録され、8月10日に「Esta Vida」と入れ替わっています。', ('wdbp',)),
      ('DJエスリがダレク・ソテロを迎えた曲で、公式の動画はDJエスリのVEVOチャンネルで公開されています。', ('yt_saxo',))],
     'FNJhwmbMM-E', 'Dj Esli, Darek Sotelo - SaxoSuelta Oriente Tribe (Video Oficial) ft. Darek Sotelo', 'yt_saxo'),
    ('estavida', 'Esta Vida', 'エスタ・ビダ', 'ホルヘ・セレドン、ジミー・サンブラーノ',
     [('使った年', '2018年、2020年8月〜2026年（ロッキーズ・ブルワーズ）', ()),
      ('ジャンル', 'バジェナート（コロンビアの音楽）', ('wp_vallenato',)),
      ('曲名の意味', '「この人生」', ('pr2021',))],
     [('メジャー2年目の2018年には、もうこの曲に替えていました。コロラド州のアラパホ図書館が、MLB.comの登場曲ページをもとに作った2018年のロッキーズの登場曲リストに「Antonio Senzatela: Esta Vida」と載っています。', ('lib2018',)),
      ('2020年は別の曲でシーズンを始めましたが、8月10日にこの曲に戻しました。WalkUpDBの登録履歴では、この日から2026年12月まで一度も外れていません。2024年9月1日、約16か月ぶりのメジャー復帰の直前にも記録が更新されています。', ('wdbp',)),
      ('2021年もこの曲でした。Purple Rowは「とても楽しく明るい曲。『Esta Vida』は英語で『この人生』という意味で、自分たちの幸運をかみしめたくなる」と紹介しています。', ('pr2021',)),
      ('2026年も、ロッキーズの登場曲として地元ラジオ局KBCOの一覧に載り、8月にブルワーズへ移ってからも、登場曲のデータベースに同じ曲が載っています。8年以上、同じ曲とともにマウンドへ向かっていることになります。', ('kbco2026', 'walkuppro', 'walkupdb')),
      ('ホルヘ・セレドンはコロンビアのバジェナート歌手です。1998年にアコーディオン奏者ジミー・サンブラーノと組み、2007年には二人のアルバム「Son... Para El Mundo」でラテン・グラミー賞（クンビア／バジェナート部門）を受けました。', ('wp_celedon',)),
      ('バジェナートは、コロンビアのカリブ海地方で生まれた民衆音楽です。伝統的な楽器は、アコーディオン、カハ（小さな太鼓）、グアチャラカ（こすって鳴らす打楽器）の3つです。', ('wp_vallenato',))],
     'BudVsICXxF8', 'Esta Vida - Jorge Celedón l Video Oficial', 'yt_estavida'),
]


def music():
    r = Refs(REFS_MUSIC)
    names = {s[0]: (s[1], s[3]) for s in SONGS}
    rows = []
    for year, team, sid, refs, note in YEARS:
        if sid:
            t, a = names[sid]
            sub = f'<span class="song-sub">{note}</span>' if note else ''
            rows.append(f'<tr><td>{year}</td><td>{team}</td><td class="left"><a href="#{sid}" lang="es">{t}</a>{sub}</td><td class="left">{a}</td><td>{r(*refs)}</td></tr>')
        else:
            msg = note
            rows.append(f'<tr class="song-none"><td>{year}</td><td>{team}</td><td class="left" colspan="2">{msg}</td><td>{r(*refs) if refs else "—"}</td></tr>')
    songs = []
    for sid, title, kana, artist, facts, paras, vid, vtitle, vref in SONGS:
        dl = ''.join(f'<div><dt>{k}</dt><dd>{v}{r(*x) if x else ""}</dd></div>' for k, v, x in facts)
        ps = ''.join(f'<p>{t}{r(*x)}</p>' for t, x in paras)
        songs.append(f'''<article class="song" id="{sid}">
<h3 lang="es">{title}</h3>
<p class="song-kana">{kana}／{artist}</p>
<div class="song-cols">
<div class="song-media">
<div class="video-frame"><a class="video-thumb" href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener noreferrer" aria-label="{vtitle}（YouTube で開く）"><img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" width="480" height="360" loading="lazy" decoding="async"><span class="icon" aria-hidden="true">▶</span></a></div>
<div class="links"><a href="https://www.youtube.com/watch?v={vid}">YouTube で見る ↗</a><button type="button" class="video-play" data-id="{vid}" data-title="{vtitle}">ここで再生</button></div>
<p class="note">原曲：アーティスト公式チャンネルの動画「<span lang="es">{vtitle}</span>」{r(vref)}</p>
<dl class="song-facts">{dl}</dl>
</div>
<div class="song-body">{ps}</div>
</div>
</article>''')
    body = f'''
<header class="page-head">
<h1 class="page-title">歴代の登場曲</h1>
<p class="page-lead">マウンドに向かうとき、球場に流れる曲。センザテーラ投手が選んできたのは、メレンゲの歌手が加わったヒット曲や、コロンビアのバジェナート。どれもスペイン語のラテン音楽です。報道や登場曲のデータベースで確認できた曲と、その原曲、曲の背景を紹介します。</p>
</header>

<p class="note">登場曲は、地元メディアや登場曲のデータベースが伝えたものだけを載せています。2020年以降は、登場曲のデータベースWalkUpDBに残る曲の登録履歴（登録日と入れ替わった日）で確認しています。原曲の動画はアーティストの公式チャンネルのもので、「ここで再生」を押したときだけ読み込みます。</p>

<h2 class="section" id="list">年ごとの登場曲</h2>
<div class="table-scroll">
<table class="song-table">
<thead><tr><th>年</th><th>球団</th><th class="left">曲</th><th class="left">アーティスト</th><th>出典</th></tr></thead>
<tbody>{''.join(rows)}</tbody>
</table>
</div>
<p class="note">メジャー1年目の2017年は「Pegaito Suavecito」、2年目の2018年からは「Esta Vida」。2020年は7月30日〜8月10日の記録だけ「SaxoSuelta Oriente Tribe」で、8月10日からはずっと「Esta Vida」です。2026年はロッキーズでもブルワーズでも同じ曲でした。</p>

<h2 class="section" id="songs">曲の紹介と原曲</h2>
{chr(10).join(songs)}
'''
    h, ver = head('music.html', '歴代の登場曲｜センザテーラ応援サイト（非公式）', 'アントニオ・センザテーラ投手の歴代の登場曲（2017年のPegaito Suavecito、2020年のSaxoSuelta Oriente Tribe、2018年からのEsta Vida）を年ごとに整理し、曲の背景と原曲の公式動画を紹介（非公式ファンサイト）。', 'music')
    open(ROOT + 'music.html', 'w', encoding='utf-8').write(h + body + foot(ver, r))


# ======================================================================= 道具
REFS_GEAR = {
    'wpw2017': ('https://www.whatproswear.com/baseball/news/antonio-senzatela-not-what-he-wears-but-why/', 'What Pros Wear（2017年5月20日）'),
    'pw2017': ('https://www.mlb.com/news/breakdown-of-rockies-players-weekend-nicknames-c250358110', 'MLB.com（2017年8月24日）'),
    'pw2018': ('https://www.mlb.com/news/2018-mlb-players-weekend-nicknames-c289419008', 'MLB.com（2018年8月8日）'),
    'v2019': ('https://www.mlb.com/video/senzatela-on-mother-s-day', 'MLB.com 動画「SD@COL: Senzatela on what Mother’s Day means to him」（2019年5月12日）'),
    'v2020': ('https://www.mlb.com/video/antonio-senzatela-ks-six-astros', 'MLB.com 動画「Antonio Senzatela fans six over eight shutout innings」（2020年8月18日）'),
    'v2021': ('https://www.mlb.com/video/senzatela-s-8-scoreless-innings', 'MLB.com 動画「Antonio Senzatela tosses 8 scoreless innings, K’s 3」（2021年4月7日）'),
    'v2022': ('https://www.mlb.com/video/antonio-senzatela-s-outing', 'MLB.com 動画「Antonio Senzatela fans one batter over 4 1/3 innings」（2022年5月5日）'),
    'v2024': ('https://www.mlb.com/video/miguel-rojas-called-out-on-strikes-8ws53e', 'MLB.com 動画「Antonio Senzatela strikes out Miguel Rojas」（2024年9月22日）'),
    'v2025': ('https://www.mlb.com/video/antonio-senzatela-strikes-out-three', 'MLB.com 動画「Antonio Senzatela strikes out three」（2025年4月3日）'),
    'au2019': ('https://rockies.auctions.mlb.com/iSynApp/productDisplay.action?sid=1102403&productId=1543329', 'ロッキーズ公式オークション「Antonio "SENZE" Senzatela Colorado Rockies Game-Used 2019 Players\' Weekend Jersey」'),
    'gl2019': ('https://www.mlb.com/player/antonio-senzatela-622608', 'MLB.com 選手ページ（2019年の試合記録）'),
    'au2024': ('https://www.milbauctions.com/49-antonio-senzatela-rockies-size-2xl-game-used--autographed/isynmv1/aucd/5323220', 'MiLB公式オークション「#49 Antonio Senzatela (Rockies) Game Used & Autographed Spokane Indians Cafecitos Jersey」'),
    'au2026': ('https://rockies.auctions.mlb.com/antonio-senzatela-game-used-stars-and-stripes-jersey/isynmv1/aucd/6336527', 'ロッキーズ公式オークション「Antonio Senzatela Game Used Stars and Stripes Jersey Worn for America 250 7/4/2026」'),
    'gl2024': ('https://www.mlb.com/player/antonio-senzatela-622608', 'MLB.com 選手ページ（2024年の試合記録）'),
    'c2017': ('https://commons.wikimedia.org/wiki/File:Antonio_Senzatela_Colorado_Rockies_(33945081480).jpg', 'Wikimedia Commons「Antonio Senzatela Colorado Rockies (33945081480).jpg」（2017年4月27日撮影、Jeff Warrington、CC BY 2.0）'),
    'c2019': ('https://commons.wikimedia.org/wiki/File:Antonio_Senzatela_(47114817704).jpg', 'Wikimedia Commons「Antonio Senzatela (47114817704).jpg」（2019年5月18日撮影、Ian D\'Andrea、CC BY-SA 2.0）'),
    'bgm2026': ('https://www.baseballgearmagazine.com/players/antonio-senzatela/', 'Baseball Gear Magazine（2026年7月3日）'),
}
# (アンカー, 年, 場面, [(種類, 道具, 説明)], [(本文, 出典キー)])
GEAR = [
    ('y2017', '2017年', '5月14日・母の日のドジャース戦', [
        ('グラブ', 'ウィルソン A2K D33', '黒とチャコールの2017年の試合用グラブ。母の日に合わせてピンクの刺しゅう入り'),
        ('スパイク', 'ナイキ アルファ・ハラチ 2KFilth Mid', 'ピンクと白の母の日仕様'),
        ('ソックス', 'スタンス 母の日モデル', 'タイダイ柄のロングソックス'),
        ('お守り', '金のロザリオ', 'お母さまのもの。ユニフォームの後ろのポケットに入れていました'),
     ],
     [('道具の専門サイトWhat Pros Wearに、グラブにくわしい書き手が寄せた記事です。前年の夏にお母さまを亡くしたメジャー1年目の母の日、球団は先発の順番を入れ替えて彼を登板させました。', ('wpw2017',)),
      ('スパイク・帽子の裏・グラブには「I LOVE YOU MOM」という言葉を書き入れていました。試合は5回4失点と本調子ではなかったものの、9対6で勝って勝利投手になっています。', ('wpw2017',))]),
    ('players-weekend', '2017〜2019年', 'プレイヤーズ・ウィークエンドのユニフォーム', [
        ('2017年の背中', 'SENZ', ''),
        ('2017年のパッチ', 'Dios y Mi Familia', 'スペイン語で「神と家族」'),
        ('2018年の背中', 'SENZE', ''),
        ('2019年の背中', 'SENZE', '8月25日のカージナルス戦で着たもの'),
     ],
     [('プレイヤーズ・ウィークエンドは、選手が名前の代わりに好きなニックネームを背中に入れて戦う週末です。MLB.comによると、2017年の背中は「SENZ」。記念のパッチには「Dios y Mi Familia（神と家族）」と入れました。', ('pw2017',)),
      ('同じ記事で彼は、野球選手ではなかった両親が自分の野球好きを応援してくれたこと、大工だった祖父が毎日のように球場の裏へ連れて行って投げてくれ、「いつも自信を持て」と言ってくれたことを話しています。', ('pw2017',)),
      ('2018年のプレイヤーズ・ウィークエンドでは、背中のニックネームは「SENZE」でした。', ('pw2018',)),
      ('2019年も「SENZE」でした。ロッキーズ公式オークションには、8月25日の試合で着た2019年のプレイヤーズ・ウィークエンドのユニフォームが出品されています。MLBの試合記録では、この日はセントルイスでのカージナルス戦に先発しています（1回2/3で降板）。', ('au2019', 'gl2019'))]),
    ('y2019', '2019年5月12日', '母の日のピンク', [
        ('帽子', 'つばがピンクの帽子', '母の日の特別仕様'),
        ('アームスリーブ', 'ピンク', ''),
        ('グラブ', '茶色のグラブ', 'メーカーのロゴは画像では読み取れません'),
     ],
     [('MLB.comがこの日公開した映像「母の日が自分にとってどんな意味を持つか」の画像では、ピンクのつばの帽子とピンクのアームスリーブ姿で、茶色のグラブを抱えて外野のフェンス際を歩く姿が写っています。', ('v2019',)),
      ('映像の紹介文によると、中継の解説者は、彼が毎試合お母さまをたたえていることを伝えています。', ('v2019',))]),
    ('cleats-photo', '2017年4月27日・2019年5月18日', '写真に写ったスパイク', [
        ('2017年4月27日', '紫と灰色のナイキのスパイク', '白いスウッシュ入り。足首にストラップの付いたミッドカット。ナショナルズ戦'),
        ('2017年4月27日のグラブ', '黒とグレーのウィルソン', '「Wilson」のパッチと「W」のマークが写っています'),
        ('2019年5月18日', '黒地に黄色の模様のスパイク', 'メーカーのロゴは写真では読み取りにくい。フィリーズ戦'),
        ('2019年5月18日のグラブ', '茶色のグラブ', ''),
     ],
     [('<a href="album.html#photos">アルバム</a>で紹介している、だれでも使えるライセンスで公開された本人の写真のうち2枚には、足元まで写っています。', ()),
      ('2017年4月27日、クアーズ・フィールドでのナショナルズ戦の日の写真では、紫と灰色のナイキのスパイクをはいています。白いスウッシュが入り、足首にストラップの付いたミッドカットです。紫はロッキーズのチームカラーです。グラブは黒とグレーで、「Wilson」のパッチと「W」のマークがはっきり写っています。', ('c2017',)),
      ('2019年5月18日、フィラデルフィアでのフィリーズ戦で投げる写真では、黒地に黄色の模様が入ったスパイクをはいています。グラブは茶色で、6日前の母の日の映像に写っていたグラブと同じ色です。', ('c2019', 'v2019'))]),
    ('wilson', '2020〜2025年', '試合の映像に写ったウィルソンのグラブ', [
        ('2020年8月18日', '黒のグラブ', '手首と親指に黄色のロゴ。アストロズ戦で8回無失点の試合'),
        ('2021年4月7日', '青のウィルソン', '黄色の「Wilson」の文字がはっきり写っています。ダイヤモンドバックス戦で8回無失点の試合'),
        ('2022年5月5日', '黒のグラブ', '紫のひもと黄色のロゴ'),
        ('2024年9月22日', '黒と紫のウィルソン', '手首に「W」のマーク。ドジャース戦'),
        ('2025年4月3日', '黒のウィルソン', '親指に黄色の「W」のマーク。フィリーズ戦'),
     ],
     [('MLB.comの試合映像の画像から、グラブを確かめました。2021年4月の青いグラブには黄色の「Wilson」の文字が、2024年と2025年のグラブには「W」のマークが写っていて、2017年の記事で紹介されたウィルソンを長く使っていたことがわかります。', ('v2021', 'v2024', 'v2025')),
      ('2020年と2022年のグラブも、同じ黄色のロゴが付いた黒のグラブです。色は、紫のひもを使った2022年、黒と紫の2024年と、ロッキーズのチームカラーに合わせたものが目立ちます。', ('v2020', 'v2022')),
      ('2026年4月の写真ではグラブが44 Proに変わっています（下の「2026年」を参照）。', ())]),
    ('y2024', '2024年8月', 'リハビリ登板で着たスポケーンのユニフォーム', [
        ('ユニフォーム', 'スポケーン・インディアンス「Cafecitos（カフェシートス）」', '背番号49。試合で着用し、サイン入りでチャリティー・オークションに出されました'),
     ],
     [('トミー・ジョン手術からの復帰に向けて、2024年8月にはマイナーのスポケーン・インディアンス（ハイA）でリハビリ登板をしました。MLBの試合記録では、8月18日のバンクーバー戦（2回1/3）と8月23日のヒルズボロ戦（3回）に投げています。', ('gl2024',)),
      ('MiLB公式オークションには、このとき着た「Cafecitos（スペイン語で『小さなコーヒー』）」の特別ユニフォームが、背番号49・サイン入りで出品されていました。', ('au2024',))]),
    ('july4', '2026年7月4日', 'アメリカ建国250年の星条旗ユニフォーム', [
        ('ユニフォーム', 'Stars and Stripes（星条旗）ジャージー', 'アメリカ建国250年を記念した7月4日の特別仕様'),
     ],
     [('2026年7月4日、ロッキーズはジャイアンツ戦で、アメリカ建国250年を記念した星条旗デザインのユニフォームを着ました。センザテーラ投手はこの試合にリリーフで1回を投げています。', ('au2026',)),
      ('このとき着た本人のユニフォームは、ロッキーズ公式オークションに出品されました。', ('au2026',))]),
    ('y2026', '2026年', '4月8日の時点', [
        ('グラブ', '44 Pro（フォーティーフォー・プロ）', ''),
        ('スパイク', 'ナイキ アルファ・ハラチ・エリート 4 Low', ''),
     ],
     [('Baseball Gear Magazineによる情報です。同誌は、4月8日のインスタグラムの写真1枚から道具を調べたとしていて、写真に写っている道具だけを載せています。', ('bgm2026',)),
      ('同誌によると、ナイキはこのスパイクについて、アッパーのメッシュの窓はバスケットボールシューズのハラチから受け継いだもので、ミッドソールにはReactフォームを使っていると説明しています。', ('bgm2026',))]),
]


def gear():
    r = Refs(REFS_GEAR)
    blocks = []
    for anchor, year, scene, items, paras in GEAR:
        lis = ''.join(f'<div><dt>{k}</dt><dd><b>{n}</b>{"<span>" + d + "</span>" if d else ""}</dd></div>' for k, n, d in items)
        ps = ''.join(f'<p>{t}{r(*x)}</p>' for t, x in paras)
        blocks.append(f'''<section class="gear-year" id="{anchor}">
<h3 class="gear-when"><b>{year}</b>{scene}</h3>
<dl class="gear-list">{lis}</dl>
<div class="prose">{ps}</div>
</section>''')
    body = f'''
<header class="page-head">
<h1 class="page-title">使ってきた道具</h1>
<p class="page-lead">グラブ、スパイク、ソックス、そしてユニフォームの背中の文字。試合で身につけてきたものには、その時々の思いが込められていました。道具の専門メディアやMLB公式サイトの記事と映像から紹介します。</p>
</header>

<p class="note">道具の情報は、出典が確認できたものだけを載せています。その試合・その時期に使っていたものとして報じられた道具で、ずっと同じものを使っているとは限りません。メーカーのロゴや商品写真は載せていません。家族の名前など私生活に関わることは省いています。</p>

<h2 class="section" id="summary">グラブとスパイクの移り変わり</h2>
<div class="table-scroll">
<table class="song-table gear-table">
<thead><tr><th>時期</th><th class="left">グラブ</th><th class="left">スパイク</th><th>出典</th></tr></thead>
<tbody>
<tr><td>2017年4月</td><td class="left">ウィルソン（黒とグレー）</td><td class="left">紫と灰色のナイキ</td><td>{r('c2017')}</td></tr>
<tr><td>2017年5月</td><td class="left">ウィルソン A2K D33</td><td class="left">ナイキ アルファ・ハラチ 2KFilth Mid</td><td>{r('wpw2017')}</td></tr>
<tr><td>2019年5月</td><td class="left">茶色のグラブ（ロゴは読み取れず）</td><td class="left">黒地に黄色の模様</td><td>{r('v2019', 'c2019')}</td></tr>
<tr><td>2020年8月</td><td class="left">黒のグラブ、黄色のロゴ</td><td class="left song-none-cell">画像に写っていない</td><td>{r('v2020')}</td></tr>
<tr><td>2021年4月</td><td class="left">ウィルソン（青）</td><td class="left song-none-cell">画像に写っていない</td><td>{r('v2021')}</td></tr>
<tr><td>2022年5月</td><td class="left">黒のグラブ、紫のひも、黄色のロゴ</td><td class="left song-none-cell">画像に写っていない</td><td>{r('v2022')}</td></tr>
<tr><td>2024年9月</td><td class="left">ウィルソン（黒と紫）</td><td class="left song-none-cell">画像に写っていない</td><td>{r('v2024')}</td></tr>
<tr><td>2025年4月</td><td class="left">ウィルソン（黒）</td><td class="left song-none-cell">画像に写っていない</td><td>{r('v2025')}</td></tr>
<tr><td>2026年4月</td><td class="left">44 Pro</td><td class="left">ナイキ アルファ・ハラチ・エリート 4 Low</td><td>{r('bgm2026')}</td></tr>
</tbody>
</table>
</div>
<p class="note">グラブは2017年から2025年までウィルソン、2026年は44 Proに変わっています。2017年4月と2019年5月は本人の写真、2019〜2025年のグラブはMLB.comの試合映像の画像で確かめました。2020〜2025年の試合映像の画像には、スパイクは写っていません。銘柄までわかるスパイクは、2017年5月と2026年4月のナイキのアルファ・ハラチのシリーズです。</p>

<h2 class="section" id="gear">場面ごとの道具</h2>
<div class="gear">
{chr(10).join(blocks)}
</div>
<p class="note">母への思いについては<a href="personality.html#mother">人柄</a>のページもご覧ください。</p>
'''
    h, ver = head('gear.html', '使ってきた道具｜センザテーラ応援サイト（非公式）', 'アントニオ・センザテーラ投手が試合で使ってきたグラブやスパイク、プレイヤーズ・ウィークエンドのユニフォームを紹介（非公式ファンサイト）。', 'gear')
    open(ROOT + 'gear.html', 'w', encoding='utf-8').write(h + body + foot(ver, r))


album()
music()
gear()
print('ok')
