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
# 出来事の出典は基本的に経歴ページ（biography.html）にあります。経歴にない話だけ、ここに出典を付けます。
REFS_ALBUM = {
    'pw2017': ('https://www.mlb.com/news/breakdown-of-rockies-players-weekend-nicknames-c250358110', 'MLB.com（2017年8月24日）'),
    'wpw2017': ('https://www.whatproswear.com/baseball/news/antonio-senzatela-not-what-he-wears-but-why/', 'What Pros Wear（2017年5月20日）'),
}
# (年月, 見出し, 説明, Commons のファイル名 または None, 本人の写真か, リンク先, 出典キー)
# 写真がない出来事は、写真なしの短い行として年表に入れます。
ALBUM = [
    ('1995年1月', 'バレンシアに生まれる', 'ベネズエラ・カラボボ州の州都バレンシアで生まれました。少年時代のあこがれは、同じバレンシア出身のフェリックス・ヘルナンデス投手でした。写真は故郷の中心に建つ大聖堂です。',
     'CatedraldeValencia.JPG', False, 'biography.html#venezuela', ()),
    ('2011年7月8日', '16歳でロッキーズと契約', '15歳のころは三塁を守る痩せた少年でした。トライアウトのキャンプでロッキーズのスカウトの目に留まり、16歳でコロラド・ロッキーズと契約します。写真は生まれ故郷バレンシアの中心、ボリバル広場です。',
     'Plaza Bolívar de Valencia.jpg', False, 'biography.html#venezuela', ()),
    ('2012年', 'ドミニカでプロ生活が始まる', 'プロ1年目はドミニカン・サマーリーグのロッキーズでデビュー。62回2/3を投げて防御率0.72でした。写真はドミニカ共和国ボカチカの浜辺です。',
     'DOM Boca Chica, Playa Boca Chica 0007.jpg', False, 'biography.html#minors', ()),
    ('2013年', 'アメリカへ渡る', 'ドミニカからアメリカへ。ショートシーズンA級のトライシティ・ダストデビルズで8試合に先発し、防御率3.83を記録しました。',
     None, False, 'biography.html#minors', ()),
    ('2014年', 'アッシュビルで15勝', 'A級アッシュビル・ツーリスツで15勝2敗。7月にはリーグの月間最優秀投手に選ばれました。写真は本拠地マコーミック・フィールドの入口です。',
     'McCormick Field entrance.JPG', False, 'biography.html#minors', ()),
    ('2015年', 'モデストでリーグ最優秀投手', 'ハイA級モデスト・ナッツで防御率2.51のリーグ1位。カリフォルニアリーグ最優秀投手に選ばれました。写真は町のシンボル、モデスト・アーチです。',
     'Modesto Arch.JPG', False, 'biography.html#minors', ()),
    ('2015年冬', '故郷のマガジャネスで投げる', 'シーズン後、地元バレンシアを本拠地とするベネズエラ冬季リーグのナベガンテス・デル・マガジャネスで投げ、1勝0敗、防御率2.82を記録しました。写真は本拠地のホセ・ベルナルド・ペレス球場（2007年撮影）です。',
     'Estadio Jose Bernardo Perez 2007.jpg', False, 'biography.html#minors', ()),
    ('2016年', '肩の故障と、母との別れ', 'ダブルA級ハートフォード・ヤードゴーツで右肩の故障を繰り返し、先発は7試合にとどまりました。この年の夏、お母さまががんで亡くなっています。',
     None, False, 'biography.html#minors', ()),
    ('2017年4月6日', 'ミルウォーキーでメジャーデビュー', 'ミルウォーキーでのブルワーズ戦でメジャーデビュー。5回無失点、6奪三振でした。9年後、この球場が自分の本拠地になります。写真は当時のミラー・パーク（現アメリカンファミリー・フィールド）です。',
     'Miller Park in Milwaukee, Wisconsin.jpg', False, 'biography.html#majors', ()),
    ('2017年4月27日', 'メジャー1年目、クアーズ・フィールドで', 'デンバーでのナショナルズ戦の日のセンザテーラ投手。この月、ナ・リーグの月間最優秀新人に選ばれました。',
     'Antonio Senzatela Colorado Rockies (33945081480) (cropped).jpg', True, 'biography.html#majors', ()),
    ('2017年5月14日', '母の日のマウンド', 'What Pros Wearによると、球団は先発の順番を入れ替えて、母の日に彼を登板させました。スパイク・帽子の裏・グラブに「I LOVE YOU MOM」と書き入れ、お母さまの金のロザリオを後ろのポケットに入れて投げ、ドジャースに9対6で勝って勝利投手になっています。',
     None, False, 'gear.html#y2017', ('wpw2017',)),
    ('2017年8月', '背中に「SENZ」', '選手が好きなニックネームを背中に入れるプレイヤーズ・ウィークエンド。MLB.comによると、背中は「SENZ」、記念のパッチには「Dios y Mi Familia（神と家族）」と入れました。',
     None, False, 'gear.html#players-weekend', ('pw2017',)),
    ('2019年5月', 'ロッキーズの先発として', '2019年は11勝を挙げた年です。写真は2019年5月に撮影されたもの（撮影日は写真データによる）。',
     'Antonio Senzatela (47114817704) (cropped).jpg', True, 'biography.html#majors', ()),
    ('2020年9月15日', 'キャリア初の完投勝利', 'クアーズ・フィールドでのアスレチックス戦で、109球6安打1失点。8回に様子を見に来た監督に「大丈夫、最後まで投げさせて」と願い出て、キャリア初の完投勝利を挙げました。この年は防御率3.44で、先発としてキャリア最高のシーズンです。写真はクアーズ・フィールドです。',
     'Coors Field July 2015.jpg', False, 'biography.html#majors', ()),
    ('2021年10月', 'ロッキーズと5年契約', '2022〜26年の5年総額5050万ドルで延長契約を結びました。写真はクアーズ・フィールドの入口（2022年撮影）です。',
     'Coors Field exterior 2022.jpg', False, 'biography.html#majors', ()),
    ('2022〜2023年', '大けがが続く', '2022年8月に膝の前十字靱帯を断裂。翌2023年にはトミー・ジョン手術を受けました。',
     None, False, 'biography.html#injuries', ()),
    ('2025年8月', 'リリーフへ', '先発として苦しんだ2025年の終盤、リリーフに転向しました。翌2026年は球速が平均約97マイルまで上がります。',
     None, False, 'biography.html#reliever', ()),
    ('2026年3月', 'WBCで世界一', 'ベネズエラ代表としてWBCに出場。マイアミのローンデポ・パークで行われた決勝で、ベネズエラがアメリカを破って初優勝しました。',
     'LOAN DEPOT PARK.jpg', False, 'biography.html#wbc', ()),
    ('2026年8月', 'ブルワーズへ', '8月3日のトレードで、15年在籍したロッキーズからブルワーズへ。チームは球団初のシーズン100勝を挙げました。写真はアメリカンファミリー・フィールドです。',
     'Cincinnati Reds vs. Milwaukee Brewers September 2025 01 (American Family Field).jpg', False, 'biography.html#brewers', ()),
    ('2026年10月', 'ワールドシリーズ制覇', 'ポストシーズンは4登板で自責点0。球団初の世界一を経験しました。写真はワールドシリーズを終えたロッカールームで取材に答えるセンザテーラ投手です。',
     'Antonio Senzatela (VH13Qw8V43U).png', True, 'biography.html#worldseries', ()),
    ('2026年秋', '優勝パレードのあとで', '優勝パレードのあと、チョウリオ選手、プラット選手とともにNBAバックスの試合に招かれ、地元ファンから大きな拍手を受けました。写真は会場のファイサーブ・フォーラムです。',
     'Milwaukee July 2022 022 (Fiserv Forum).jpg', False, 'biography.html#worldseries', ()),
    ('2026年11月25日', 'ブルワーズと再契約', '1年475万ドルで再契約し、2027年もミルウォーキーでプレーします。',
     None, False, 'biography.html#worldseries', ()),
]


def album():
    r = Refs(REFS_ALBUM)
    cards = []
    for when, title, text, f, me, link, refs in ALBUM:
        more = '経歴で詳しく読む' if link.startswith('biography') else '道具のページで読む'
        tail = r(*refs) if refs else ''
        if f is None:
            cards.append(f'<li class="album-item album-line">\n<p class="album-when">{when}</p>\n'
                         f'<div class="album-text"><h3>{title}</h3><p>{text}{tail}</p>\n'
                         f'<p class="album-more"><a href="{link}">{more}</a></p></div>\n</li>')
            continue
        c = CP[f]
        cls = 'album-item album-me' if me else 'album-item'
        cards.append(f'<li class="{cls}">\n'
                     f'<figure><img src="{src(f)}" alt="{title}" width="{c["w"]}" height="{c["h"]}" loading="lazy" decoding="async" referrerpolicy="no-referrer"></figure>\n'
                     f'<div class="album-text"><p class="album-when">{when}</p><h3>{title}</h3><p>{text}{tail}</p>\n'
                     f'<p class="album-more"><a href="{link}">{more}</a></p>\n'
                     f'<p class="credit">{credit(f)}</p></div>\n</li>')
    me = sum(1 for a in ALBUM if a[4])
    others = sum(1 for a in ALBUM if a[3] and not a[4])
    body = f'''
<header class="page-head">
<h1 class="page-title">写真で見る歩み</h1>
<p class="page-lead">ベネズエラのバレンシアで生まれ、16歳でプロの世界へ。ドミニカ、アメリカのマイナーの町を渡り歩き、メジャー、大けが、WBC、そしてワールドシリーズへ。センザテーラ投手の歩みを、写真と年表でたどります。</p>
</header>

<p class="note">写真は、だれでも使えるライセンスで公開されているもの（Wikimedia Commons）だけを使っています。Wikimedia Commons にある本人の写真はこのページの{me}枚がすべてで（2026年12月に確認）、ほかの{others}枚はその時期にゆかりのある町や球場の写真です。写真のない出来事は、短い行で年表に入れています。撮影者とライセンスは各写真の下に、出来事の出典は<a href="biography.html">経歴</a>のページ（一部はこのページの末尾）にあります。</p>

<ol class="album">
{chr(10).join(cards)}
</ol>
'''
    h, ver = head('album.html', '写真で見る歩み（アルバム）｜センザテーラ応援サイト（非公式）', 'アントニオ・センザテーラ投手の歩みを、生まれ故郷バレンシアからワールドシリーズ制覇・再契約まで、写真と年表でたどるアルバム（非公式ファンサイト）。', 'album')
    open(ROOT + 'album.html', 'w', encoding='utf-8').write(h + body + foot(ver, r))


# ======================================================================= 登場曲
REFS_MUSIC = {
    'pr2017': ('https://www.purplerow.com/2017/4/27/15429166/colorado-rockies-walk-up-music-rankings-ox-tracks', 'Purple Row（2017年4月27日）'),
    'pr2021': ('https://www.purplerow.com/2021/4/12/22377745/colorado-rockies-walk-up-songs-music-blackmon-gray-tapia-cron-story-mcmahon-nunez-senzatela', 'Purple Row（2021年4月12日）'),
    'lib2018': ('https://arapahoelibraries.bibliocommons.com/list/share/667967369/1278095534', 'アラパホ図書館（コロラド州）の職員作成リスト「2018 Colorado Rockies Walk-Up Songs」（MLB.comの登場曲ページをもとに作成）'),
    'pr2025': ('https://www.purplerow.com/2025/6/13/24445657/the-2025-colorado-rockies-walk-up-songs-kris-bryant-ezequiel-tovar-ryan-mcmahon', 'Purple Row（2025年6月13日）'),
    'kbco2026': ('https://kbco.iheart.com/content/2026-04-03-here-are-the-rockies-walk-up-songs-for-2026-jordans-is-pink-pony-club/', 'KBCO（2026年4月3日、WalkUpDBのデータを引用）'),
    'walkuppro': ('https://walkuppro.com/teams/brewers/', 'WalkUpPro「Milwaukee Brewers」（2026年12月に確認）'),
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
    ('2019年', 'ロッキーズ', None, (), '曲名を伝える記事・名簿なし（この年は25試合に先発）'),
    ('2020年', 'ロッキーズ', None, (), '曲名を伝える記事・名簿なし（新型コロナの影響で無観客・60試合の短縮シーズン）'),
    ('2021年', 'ロッキーズ', 'estavida', ('pr2021',), ''),
    ('2022年', 'ロッキーズ', None, (), '曲名を伝える記事・名簿なし（8月に膝の前十字靱帯を断裂）'),
    ('2023年', 'ロッキーズ', None, (), '曲名を伝える記事・名簿なし（5月に復帰後、肘のけがでトミー・ジョン手術）'),
    ('2024年', 'ロッキーズ', None, (), '曲名を伝える記事・名簿なし（メジャーでの登板は9月の3試合）'),
    ('2025年', 'ロッキーズ', None, ('pr2025',), 'Purple Rowの一覧では「曲が分からない選手」として名前が挙がっています'),
    ('2026年', 'ロッキーズ', 'estavida', ('kbco2026',), ''),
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
    ('estavida', 'Esta Vida', 'エスタ・ビダ', 'ホルヘ・セレドン、ジミー・サンブラーノ',
     [('使った年', '2018年、2021年、2026年（ロッキーズ・ブルワーズ）', ()),
      ('ジャンル', 'バジェナート（コロンビアの音楽）', ('wp_vallenato',)),
      ('曲名の意味', '「この人生」', ('pr2021',))],
     [('メジャー2年目の2018年には、もうこの曲に替えていました。コロラド州のアラパホ図書館が、MLB.comの登場曲ページをもとに作った2018年のロッキーズの登場曲リストに「Antonio Senzatela: Esta Vida」と載っています。', ('lib2018',)),
      ('2021年もこの曲でした。Purple Rowは「とても楽しく明るい曲。『Esta Vida』は英語で『この人生』という意味で、自分たちの幸運をかみしめたくなる」と紹介しています。', ('pr2021',)),
      ('2026年も、ロッキーズの登場曲として地元ラジオ局KBCOの一覧に載り、8月にブルワーズへ移ってからも、登場曲のデータベースに同じ曲が載っています。記録が残っている2018年、2021年、2026年は、いずれもこの曲です。', ('kbco2026', 'walkuppro', 'walkupdb')),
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
            rows.append(f'<tr><td>{year}</td><td>{team}</td><td class="left"><a href="#{sid}" lang="es">{t}</a></td><td class="left">{a}</td><td>{r(*refs)}</td></tr>')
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
<p class="page-lead">マウンドに向かうとき、球場に流れる曲。センザテーラ投手が選んできたのは、メレンゲの歌手が加わったヒット曲と、コロンビアのバジェナート。どちらもスペイン語の明るいラテン音楽です。報道や登場曲のデータベースで確認できた曲と、その原曲、曲の背景を紹介します。</p>
</header>

<p class="note">登場曲は、地元メディアや登場曲のデータベースが伝えたものだけを載せています。曲名を伝える記事や名簿が残っていない年は、推測で埋めずに「記事・名簿なし」とし、その年の状況を添えています。原曲の動画はアーティストの公式チャンネルのもので、「ここで再生」を押したときだけ読み込みます。</p>

<h2 class="section" id="list">年ごとの登場曲</h2>
<div class="table-scroll">
<table class="song-table">
<thead><tr><th>年</th><th>球団</th><th class="left">曲</th><th class="left">アーティスト</th><th>出典</th></tr></thead>
<tbody>{''.join(rows)}</tbody>
</table>
</div>
<p class="note">メジャー1年目の2017年は「Pegaito Suavecito」、2年目の2018年からは「Esta Vida」。記録のある2018年・2021年・2026年はすべて「Esta Vida」で、2026年はロッキーズでもブルワーズでも同じ曲でした。</p>

<h2 class="section" id="songs">曲の紹介と原曲</h2>
{chr(10).join(songs)}
'''
    h, ver = head('music.html', '歴代の登場曲｜センザテーラ応援サイト（非公式）', 'アントニオ・センザテーラ投手の歴代の登場曲（2017年のPegaito Suavecito、2018年からのEsta Vida）を年ごとに整理し、曲の背景と原曲の公式動画を紹介（非公式ファンサイト）。', 'music')
    open(ROOT + 'music.html', 'w', encoding='utf-8').write(h + body + foot(ver, r))


# ======================================================================= 道具
REFS_GEAR = {
    'wpw2017': ('https://www.whatproswear.com/baseball/news/antonio-senzatela-not-what-he-wears-but-why/', 'What Pros Wear（2017年5月20日）'),
    'pw2017': ('https://www.mlb.com/news/breakdown-of-rockies-players-weekend-nicknames-c250358110', 'MLB.com（2017年8月24日）'),
    'pw2018': ('https://www.mlb.com/news/2018-mlb-players-weekend-nicknames-c289419008', 'MLB.com（2018年8月8日）'),
    'au2024': ('https://www.milbauctions.com/49-antonio-senzatela-rockies-size-2xl-game-used--autographed/isynmv1/aucd/5323220', 'MiLB公式オークション「#49 Antonio Senzatela (Rockies) Game Used & Autographed Spokane Indians Cafecitos Jersey」'),
    'au2026': ('https://rockies.auctions.mlb.com/antonio-senzatela-game-used-stars-and-stripes-jersey/isynmv1/aucd/6336527', 'ロッキーズ公式オークション「Antonio Senzatela Game Used Stars and Stripes Jersey Worn for America 250 7/4/2026」'),
    'gl2024': ('https://www.mlb.com/player/antonio-senzatela-622608', 'MLB.com 選手ページ（2024年の試合記録）'),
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
    ('players-weekend', '2017・2018年', 'プレイヤーズ・ウィークエンドのユニフォーム', [
        ('2017年の背中', 'SENZ', ''),
        ('2017年のパッチ', 'Dios y Mi Familia', 'スペイン語で「神と家族」'),
        ('2018年の背中', 'SENZE', ''),
     ],
     [('プレイヤーズ・ウィークエンドは、選手が名前の代わりに好きなニックネームを背中に入れて戦う週末です。MLB.comによると、2017年の背中は「SENZ」。記念のパッチには「Dios y Mi Familia（神と家族）」と入れました。', ('pw2017',)),
      ('同じ記事で彼は、野球選手ではなかった両親が自分の野球好きを応援してくれたこと、大工だった祖父が毎日のように球場の裏へ連れて行って投げてくれ、「いつも自信を持て」と言ってくれたことを話しています。', ('pw2017',)),
      ('2018年のプレイヤーズ・ウィークエンドでは、背中のニックネームは「SENZE」でした。', ('pw2018',))]),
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
<p class="page-lead">グラブ、スパイク、ソックス、そしてユニフォームの背中の文字。試合で身につけてきたものには、その時々の思いが込められていました。道具の専門メディアやMLB公式サイトが伝えた情報から紹介します。</p>
</header>

<p class="note">道具の情報は、出典が確認できたものだけを載せています。その試合・その時期に使っていたものとして報じられた道具で、ずっと同じものを使っているとは限りません。メーカーのロゴや商品写真は載せていません。家族の名前など私生活に関わることは省いています。</p>

<h2 class="section" id="summary">グラブとスパイクの移り変わり</h2>
<div class="table-scroll">
<table class="song-table gear-table">
<thead><tr><th>時期</th><th class="left">グラブ</th><th class="left">スパイク</th><th>出典</th></tr></thead>
<tbody>
<tr><td>2017年5月</td><td class="left">ウィルソン A2K D33</td><td class="left">ナイキ アルファ・ハラチ 2KFilth Mid</td><td>{r('wpw2017')}</td></tr>
<tr class="song-none"><td>2018〜2025年</td><td class="left" colspan="2">グラブ・スパイクの銘柄を伝える記事なし（この間の特別ユニフォームは下の「場面ごとの道具」に）</td><td>—</td></tr>
<tr><td>2026年4月</td><td class="left">44 Pro</td><td class="left">ナイキ アルファ・ハラチ・エリート 4 Low</td><td>{r('bgm2026')}</td></tr>
</tbody>
</table>
</div>
<p class="note">グラブは2017年のウィルソンから、2026年は44 Proに変わっています。スパイクは、確認できた2つの時期ともナイキのアルファ・ハラチのシリーズです。</p>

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
