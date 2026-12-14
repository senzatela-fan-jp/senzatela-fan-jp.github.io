"""アルバム（album.html）・登場曲（music.html）・道具（gear.html）の3ページを作る。

  python3 tools/build_extras.py

- 写真のURL・撮影者・ライセンスは tools/source/commons_photos.json（Wikimedia Commons）から読みます。
  写真を足すときは、JSON にファイルを追加してから、下の ALBUM に1行足してください。
- 登場曲・道具は、下の SONGS / GEAR を書き換えてください。出典のURLは REFS にまとめています。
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
# (年月, 見出し, 説明, Commons のファイル名, 本人の写真か, 経歴ページの節)
ALBUM = [
    ('1995年1月', 'バレンシアに生まれる', 'ベネズエラ・カラボボ州の州都バレンシアで生まれました。少年時代のあこがれは、同じバレンシア出身のフェリックス・ヘルナンデス投手でした。写真は故郷の中心に建つ大聖堂です。',
     'CatedraldeValencia.JPG', False, 'venezuela'),
    ('2011年7月', '16歳でロッキーズと契約', '15歳のころは三塁を守る痩せた少年。ロッキーズのスカウトに見いだされ、16歳でコロラド・ロッキーズと契約しました。翌2012年から、ドミニカ共和国ボカチカのアカデミーでプロ生活が始まります。写真はボカチカの浜辺です。',
     'DOM Boca Chica, Playa Boca Chica 0007.jpg', False, 'venezuela'),
    ('2014年', 'アッシュビルで15勝', 'A級アッシュビル・ツーリスツで15勝2敗。チームはリーグ優勝しました。写真は本拠地マコーミック・フィールドの入口です。',
     'McCormick Field entrance.JPG', False, 'minors'),
    ('2015年', 'モデストでリーグ最優秀投手', 'ハイA級モデスト・ナッツで防御率2.51のリーグ1位。カリフォルニアリーグ最優秀投手に選ばれました。写真は町のシンボル、モデスト・アーチです。',
     'Modesto Arch.JPG', False, 'minors'),
    ('2017年4月6日', 'ミルウォーキーでメジャーデビュー', 'ミルウォーキーでのブルワーズ戦でメジャーデビュー。5回無失点、6奪三振でした。9年後、この球場が自分の本拠地になります。写真は当時のミラー・パーク（現アメリカンファミリー・フィールド）です。',
     'Miller Park in Milwaukee, Wisconsin.jpg', False, 'majors'),
    ('2017年4月27日', 'メジャー1年目、クアーズ・フィールドで', 'デンバーでのナショナルズ戦の日のセンザテーラ投手。この月、ナ・リーグの月間最優秀新人に選ばれました。',
     'Antonio Senzatela Colorado Rockies (33945081480) (cropped).jpg', True, 'majors'),
    ('2019年5月', 'ロッキーズの先発として', '2019年は11勝を挙げた年です。写真は2019年5月に撮影されたもの（撮影日は写真データによる）。',
     'Antonio Senzatela (47114817704) (cropped).jpg', True, 'majors'),
    ('2017〜2026年', '10年間投げたクアーズ・フィールド', '標高1マイルの、打者に有利な球場。2021年には5年の延長契約を結び、ここで10年間投げ続けました。',
     'Coors Field July 2015.jpg', False, 'majors'),
    ('2026年3月', 'WBCで世界一', 'ベネズエラ代表としてWBCに出場。マイアミのローンデポ・パークで行われた決勝で、ベネズエラがアメリカを破って初優勝しました。',
     'LOAN DEPOT PARK.jpg', False, 'wbc'),
    ('2026年8月', 'ブルワーズへ', '8月3日のトレードで、15年在籍したロッキーズからブルワーズへ。チームは球団初のシーズン100勝を挙げました。写真はアメリカンファミリー・フィールドです。',
     'Cincinnati Reds vs. Milwaukee Brewers September 2025 01 (American Family Field).jpg', False, 'brewers'),
    ('2026年10月', 'ワールドシリーズ制覇', 'ポストシーズンは4登板で自責点0。球団初の世界一を経験しました。写真はワールドシリーズを終えたロッカールームで取材に答えるセンザテーラ投手です。',
     'Antonio Senzatela (VH13Qw8V43U).png', True, 'worldseries'),
]


def album():
    cards = []
    for when, title, text, f, me, anchor in ALBUM:
        c = CP[f]
        cls = 'album-item album-me' if me else 'album-item'
        cards.append(f'''<li class="{cls}">
<figure><img src="{src(f)}" alt="{title}" width="{c['w']}" height="{c['h']}" loading="lazy" decoding="async" referrerpolicy="no-referrer"></figure>
<div class="album-text"><p class="album-when">{when}</p><h3>{title}</h3><p>{text}</p>
<p class="album-more"><a href="biography.html#{anchor}">経歴で詳しく →</a></p>
<p class="credit">{credit(f)}</p></div>
</li>''')
    me = sum(1 for a in ALBUM if a[4])
    body = f'''
<header class="page-head">
<p class="page-kicker"><b>11</b>Album</p>
<h1 class="page-title">写真で見る歩み</h1>
<p class="page-lead">ベネズエラのバレンシアで生まれ、16歳でプロの世界へ。マイナーの町を渡り歩き、メジャー、WBC、そしてワールドシリーズへ。センザテーラ投手の人生を、写真でたどるアルバムです。</p>
</header>

<p class="note">写真は、だれでも使えるライセンスで公開されているもの（Wikimedia Commons）だけを使っています。そのため本人が写っている写真は{me}枚で、ほかはその時期にゆかりのある町や球場の写真です。撮影者とライセンスは各写真の下に記載しています。出来事の出典は<a href="biography.html">経歴</a>のページにあります。</p>

<ol class="album">
{chr(10).join(cards)}
</ol>
'''
    h, ver = head('album.html', '写真で見る歩み（アルバム）｜センザテーラ応援サイト（非公式）', 'アントニオ・センザテーラ投手の歩みを、生まれ故郷バレンシアからワールドシリーズ制覇まで写真でたどるアルバム（非公式ファンサイト）。', 'album')
    open(ROOT + 'album.html', 'w', encoding='utf-8').write(h + body + '\n</main>\n<script src="assets/app.js?v=%s"></script>\n</body></html>\n' % ver)


# ======================================================================= 登場曲
REFS_MUSIC = {
    'pr2017': ('https://www.purplerow.com/2017/4/27/15429166/colorado-rockies-walk-up-music-rankings-ox-tracks', 'Purple Row（2017年4月27日）'),
    'pr2021': ('https://www.purplerow.com/2021/4/12/22377745/colorado-rockies-walk-up-songs-music-blackmon-gray-tapia-cron-story-mcmahon-nunez-senzatela', 'Purple Row（2021年4月12日）'),
    'kbco2026': ('https://kbco.iheart.com/content/2026-04-03-here-are-the-rockies-walk-up-songs-for-2026-jordans-is-pink-pony-club/', 'KBCO（2026年4月3日、WalkUpDBのデータを引用）'),
    'walkuppro': ('https://walkuppro.com/teams/brewers/', 'WalkUpPro「Milwaukee Brewers」（2026年12月に確認）'),
    'yt_pegaito': ('https://www.youtube.com/watch?v=7ddBc_Jxbw0', 'YouTube：Elvis Crespo 公式チャンネル「Pegaito Suavecito (Video Oficial)」'),
    'yt_estavida': ('https://www.youtube.com/watch?v=BudVsICXxF8', 'YouTube：Jorge Celedón 公式チャンネル「Esta Vida (Video Oficial)」'),
}
# (曲ID, 曲名, 読み, アーティスト, 使った年と出典, 曲の紹介, YouTube の動画ID, 動画の題名, 動画の出典キー)
SONGS = [
    ('pegaito', 'Pegaito Suavecito', 'ペガイート・スアベシート', 'エルビス・クレスポ',
     [('2017年', 'ロッキーズ', 'pr2017')],
     'メジャー1年目の2017年、地元ファンサイトPurple Rowがロッキーズの登場曲を順位づけした記事で、センザテーラ投手の曲として紹介されています。',
     '7ddBc_Jxbw0', 'Elvis Crespo, Fito Blanko | Pegaito Suavecito (Video Oficial)', 'yt_pegaito'),
    ('estavida', 'Esta Vida', 'エスタ・ビダ', 'ホルヘ・セレドン、ジミー・サンブラーノ',
     [('2021年', 'ロッキーズ', 'pr2021'), ('2026年', 'ロッキーズ', 'kbco2026'), ('2026年', 'ブルワーズ', 'walkuppro')],
     '曲名は「この人生」という意味。Purple Rowは「とても楽しく明るい曲。自分たちの幸運をかみしめたくなる」と紹介しました。2021年から少なくとも2026年まで使い続けている、いわば「定番」の登場曲で、ブルワーズに移籍してからも同じ曲です。',
     'BudVsICXxF8', 'Esta Vida - Jorge Celedón l Video Oficial', 'yt_estavida'),
]


def music():
    r = Refs(REFS_MUSIC)
    rows = []
    for sid, title, kana, artist, uses, *_ in SONGS:
        for year, team, ref in uses:
            rows.append((year, team, f'<a href="#{sid}">{title}</a>', artist.split('（')[0], r(ref)))
    tbody = ''.join(f'<tr><td>{y}</td><td>{t}</td><td class="left">{s}</td><td class="left">{a}</td><td>{x}</td></tr>' for y, t, s, a, x in rows)
    cards = []
    for sid, title, kana, artist, uses, text, vid, vtitle, vref in SONGS:
        years = '・'.join(f'{y}（{t}）' for y, t, _ in uses)
        cards.append(f'''<article class="video-card song-card" id="{sid}">
<div class="video-frame"><a class="video-thumb" href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener noreferrer" aria-label="{vtitle}（YouTube で開く）"><img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" width="480" height="360" loading="lazy" decoding="async"><span class="icon" aria-hidden="true">▶</span></a></div>
<div class="video-body">
<p class="song-years">{years}</p>
<h3 lang="es">{title}</h3>
<p class="song-kana">{kana}／{artist}</p>
<p>{text}</p>
<p class="note">原曲：アーティスト公式チャンネルの動画「<span lang="es">{vtitle}</span>」{r(vref)}</p>
<div class="links"><a href="https://www.youtube.com/watch?v={vid}">YouTube で見る ↗</a><button type="button" class="video-play" data-id="{vid}" data-title="{vtitle}">ここで再生</button></div>
</div>
</article>''')
    body = f'''
<header class="page-head">
<p class="page-kicker"><b>12</b>Walk-up Songs</p>
<h1 class="page-title">歴代の登場曲</h1>
<p class="page-lead">マウンドに向かうとき、球場に流れる曲。センザテーラ投手が選んできたのは、スペイン語の明るいラテン音楽でした。報道などで確認できた登場曲と、その原曲を紹介します。</p>
</header>

<p class="note">登場曲は、地元メディアや登場曲のデータベースが伝えたものだけを載せています。<strong>2018〜2020年、2022〜2025年は確認できる資料が見つからなかったため空欄</strong>にしています。原曲の動画はアーティストの公式チャンネルのもので、「ここで再生」を押したときだけ読み込みます。</p>

<h2 class="section" id="list">年ごとの登場曲</h2>
<div class="table-scroll">
<table class="song-table">
<thead><tr><th>年</th><th>球団</th><th class="left">曲</th><th class="left">アーティスト</th><th>出典</th></tr></thead>
<tbody>{tbody}</tbody>
</table>
</div>

<h2 class="section" id="songs">原曲を聴く</h2>
<div class="video-grid song-grid">
{chr(10).join(cards)}
</div>
'''
    h, ver = head('music.html', '歴代の登場曲｜センザテーラ応援サイト（非公式）', 'アントニオ・センザテーラ投手の歴代の登場曲（Pegaito Suavecito、Esta Vida）と、その原曲の公式動画を紹介（非公式ファンサイト）。', 'music')
    open(ROOT + 'music.html', 'w', encoding='utf-8').write(h + body + foot(ver, r))


# ======================================================================= 道具
REFS_GEAR = {
    'wpw2017': ('https://www.whatproswear.com/baseball/news/antonio-senzatela-not-what-he-wears-but-why/', 'What Pros Wear（2017年5月20日）'),
    'bgm2026': ('https://www.baseballgearmagazine.com/players/antonio-senzatela/', 'Baseball Gear Magazine（2026年7月3日）'),
}
# (年, 場面, [(種類, 道具, 説明)], 出典キー, 補足)
GEAR = [
    ('2017年', '5月14日・母の日のドジャース戦', [
        ('グラブ', 'ウィルソン A2K D33', '黒とチャコールの2017年の試合用グラブ。母の日に合わせてピンクの刺しゅう入り'),
        ('スパイク', 'ナイキ アルファ・ハラチ 2KFilth Mid', 'ピンクと白の母の日仕様'),
        ('ソックス', 'スタンス 母の日モデル', 'タイダイ柄のロングソックス'),
     ], 'wpw2017',
     'What Pros Wearによると、この日はスパイク・帽子の裏・グラブに、前年に亡くなったお母さまへの「I LOVE YOU MOM」という言葉を書き入れ、お母さまの金のロザリオを後ろのポケットに入れてマウンドに上がりました。試合は5回4失点ながら、9対6で勝利投手になっています。'),
    ('2026年', '4月8日の時点', [
        ('グラブ', '44 Pro（フォーティーフォー・プロ）', ''),
        ('スパイク', 'ナイキ アルファ・ハラチ・エリート 4 Low', ''),
     ], 'bgm2026',
     'Baseball Gear Magazineによる情報です。同誌は、写真（インスタグラムの投稿）をもとに道具を調べたとしています。'),
]


def gear():
    r = Refs(REFS_GEAR)
    blocks = []
    for year, scene, items, ref, note in GEAR:
        lis = ''.join(f'<div><dt>{k}</dt><dd><b>{n}</b><span>{d}</span></dd></div>' for k, n, d in items)
        blocks.append(f'''<section class="gear-year">
<p class="gear-when"><b>{year}</b>{scene}</p>
<dl class="gear-list">{lis}</dl>
<p class="prose">{note}{r(ref)}</p>
</section>''')
    body = f'''
<header class="page-head">
<p class="page-kicker"><b>13</b>Gear</p>
<h1 class="page-title">使ってきた道具</h1>
<p class="page-lead">グラブ、スパイク、ソックス。試合で身につけてきた道具には、その時々の思いが込められていました。道具の専門メディアが伝えた情報から紹介します。</p>
</header>

<p class="note">道具の情報は、出典が確認できたものだけを載せています。その試合・その時期に使っていたものとして報じられた道具で、ずっと同じものを使っているとは限りません。メーカーのロゴや商品写真は載せていません。家族の名前など私生活に関わることは省いています。</p>

<h2 class="section" id="gear">年ごとの道具</h2>
<div class="gear">
{chr(10).join(blocks)}
</div>
<p class="note">ほかの年の道具は、確認できる資料が見つかりしだい追加します。母への思いについては<a href="personality.html#mother">人柄</a>のページもご覧ください。</p>
'''
    h, ver = head('gear.html', '使ってきた道具｜センザテーラ応援サイト（非公式）', 'アントニオ・センザテーラ投手が試合で使ってきたグラブやスパイク（2017年の母の日仕様、2026年の道具）を紹介（非公式ファンサイト）。', 'gear')
    open(ROOT + 'gear.html', 'w', encoding='utf-8').write(h + body + foot(ver, r))


album()
music()
gear()
print('ok')
