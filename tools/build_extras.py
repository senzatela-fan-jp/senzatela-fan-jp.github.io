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
# 「映像」は MLB.com の公式動画へのリンクです（画像は埋め込まず、リンクだけ）。
REFS_ALBUM = {
    'pw2017': ('https://www.mlb.com/news/breakdown-of-rockies-players-weekend-nicknames-c250358110', 'MLB.com（2017年8月24日）'),
    'wpw2017': ('https://www.whatproswear.com/baseball/news/antonio-senzatela-not-what-he-wears-but-why/', 'What Pros Wear（2017年5月20日）'),
    'v2019md': ('https://www.mlb.com/video/senzatela-on-mother-s-day', 'MLB.com 動画「SD@COL: Senzatela on what Mother’s Day means to him」（2019年5月12日）'),
    'gl2026ws': ('https://www.mlb.com/player/antonio-senzatela-622608', 'MLB.com 選手ページ（2026年ワールドシリーズの試合記録）'),
}

# 冒頭に並べる本人の写真（Wikimedia Commons にある本人の写真はこの3枚がすべて）
PORTRAITS = [
    ('Antonio Senzatela Colorado Rockies (33945081480) (cropped).jpg', '2017年4月27日', 'メジャー1年目。クアーズ・フィールドでのナショナルズ戦の日'),
    ('Antonio Senzatela (47114817704) (cropped).jpg', '2019年5月', 'ロッキーズの先発ローテーションに定着した年'),
    ('Antonio Senzatela (VH13Qw8V43U).png', '2026年10月', 'ワールドシリーズを終えたロッカールームで取材に答える'),
]

# 章：(アンカー, 章の名前, 年, 章の前書き, [出来事])
# 出来事：(年月日, 見出し, 本文, Commons のファイル名 または None, 写真の説明, 経歴へのリンク, 出典キー, 映像 (MLB.com の動画のスラッグ, 動画の題名) または None)
CHAPTERS = [
    ('valencia', 'バレンシアの少年', '1995〜2011',
     'ベネズエラ北部の町で育った少年が、トライアウトのキャンプでスカウトの目に留まり、16歳でプロ契約を結ぶまで。',
     [
        ('1995年1月21日', 'バレンシアに生まれる',
         'ベネズエラ北部カラボボ州の都市バレンシアで生まれました。フェリックス・ヘルナンデス投手やサルバドール・ペレス捕手の出身地でもあります。少年時代にいちばん好きだった投手は同郷のヘルナンデス投手で、2017年5月に初めて本人と対面したときは「夢のようだった」と喜びました。ロッキーズの仲間は「キング・フェリックス」にちなんで、彼を「リトル・プリンス」と呼んだそうです。',
         'CatedraldeValencia.JPG', '故郷バレンシアの大聖堂', 'biography.html#venezuela', (), None),
        ('15歳', 'トライアウトのキャンプで',
         'デンバー・ポスト紙によると、ロッキーズの国際スカウト部門を長く率いたロランド・フェルナンデス氏が初めて彼を見たのは、トライアウトのキャンプでした。当時の彼は、バレンシアで三塁を守る痩せた15歳の少年。すでにほかのプロ球団も関心を示していました。',
         None, '', 'biography.html#venezuela', (), None),
        ('2011年7月8日', '16歳でロッキーズと契約',
         '国際フリーエージェントとしてロッキーズと契約しました。ここから15年間、同じ球団の組織で過ごすことになります。デンバー・ポスト紙は、フェルナンデス氏の育成網から出た中南米出身の選手として、ウバルド・ヒメネス、ホルリス・チャシン、カルロス・エステベスらと並べて彼の名前を挙げています。',
         None, '', 'biography.html#venezuela', (), None),
     ]),
    ('minors', 'マイナーの町を渡る', '2012〜2016',
     'ドミニカのサマーリーグから、アメリカ東部、西海岸、北東部へ。4年間の通算防御率は2点台でした。',
     [
        ('2012年', 'ドミニカでデビュー',
         'プロ1年目はドミニカン・サマーリーグのロッキーズで投げました。62回2/3を投げて防御率0.72という成績です。',
         None, '', 'biography.html#minors', (), None),
        ('2013年', 'アメリカへ渡る',
         'ドミニカからアメリカへ。ワシントン州のショートシーズンA級、トライシティ・ダストデビルズで8試合に先発し、防御率3.83を記録しました。',
         None, '', 'biography.html#minors', (), None),
        ('2014年', 'アッシュビルで15勝',
         '19歳で、ノースカロライナ州のA級アッシュビル・ツーリスツへ。26試合に先発して144回2/3を投げ、15勝2敗の成績を残しました。7月にはリーグの月間最優秀投手に選ばれています。',
         'McCormick Field entrance.JPG', 'アッシュビル・ツーリスツの本拠地、マコーミック・フィールドの入口', 'biography.html#minors', (), None),
        ('2015年', 'モデストでリーグ最優秀投手',
         '20歳で、カリフォルニア州のハイA級モデスト・ナッツへ。防御率2.51はリーグ1位で、154回を投げて143奪三振。カリフォルニアリーグ最優秀投手と、球団のマイナー年間最優秀選手（ダグ・ミリオン賞）に選ばれました。当時の投手コーチは、物静かで勝負を好む彼を「サイレント・アサシン」と呼んでいます。11月20日には、ルール5ドラフトで他球団に取られないよう、トレバー・ストーリーらとともに40人枠に入りました。',
         'Modesto Arch.JPG', 'モデストの町のシンボル、モデスト・アーチ', 'biography.html#minors', (), None),
        ('2015年冬', '故郷のマガジャネスで',
         'シーズン後、地元バレンシアを本拠地とするベネズエラ冬季リーグのナベガンテス・デル・マガジャネスで投げました。宿敵レオネス・デル・カラカスとの伝統の一戦に初めて先発し、5回を1失点、無四球に抑えています。',
         'Estadio Jose Bernardo Perez 2007.jpg', 'マガジャネスの本拠地、ホセ・ベルナルド・ペレス球場（2007年）', 'biography.html#minors', (), None),
        ('2016年', '肩の故障と、母との別れ',
         'ダブルA級ハートフォード・ヤードゴーツで右肩の故障を繰り返し、先発は7試合だけでした。この年の夏、お母さまががんで亡くなります。登板が少なかったのは、お母さまのそばで過ごす時間をとったためでもありました。結局、3Aを経験しないまま、2Aから直接メジャーへ上がることになります。',
         None, '', 'biography.html#minors', (), None),
     ]),
    ('rockies', 'ロッキーズの先発', '2017〜2021',
     '母の形見のロザリオを身につけてデビュー。打たせて取る先発として、ロッキーズのローテーションを支えた5年間です。',
     [
        ('2017年4月6日', 'ミルウォーキーでメジャーデビュー',
         'デビュー戦はミルウォーキーでのブルワーズ戦。亡き母を想って金色のロザリオを身につけていました。9年後に自分が移籍する球団が、最初の対戦相手でした。',
         'Miller Park in Milwaukee, Wisconsin.jpg', 'デビュー戦の球場、ミラー・パーク（現アメリカンファミリー・フィールド）', 'biography.html#majors', (), None),
        ('2017年4月', 'ナ・リーグ月間最優秀新人',
         '4月は5試合に先発して3勝1敗、防御率2.81。ナ・リーグの月間最優秀新人に選ばれました。同じ月のア・リーグの受賞者はアーロン・ジャッジです。冒頭の1枚目の写真は、この月の4月27日に撮られたものです。',
         None, '', 'biography.html#majors', (), None),
        ('2017年5月14日', '母の日のマウンド',
         '球団は先発の順番を入れ替えて、母の日に彼を登板させました。スパイク・帽子の裏・グラブに「I LOVE YOU MOM」と書き入れ、お母さまの金のロザリオを後ろのポケットに入れて投げ、ドジャースに9対6で勝って勝利投手になっています。',
         None, '', 'gear.html#y2017', ('wpw2017',), None),
        ('2017年8月', '背中に「SENZ」',
         '選手が好きなニックネームを背中に入れるプレイヤーズ・ウィークエンド。背中は「SENZ」、記念のパッチには「Dios y Mi Familia（神と家族）」と入れました。',
         None, '', 'gear.html#players-weekend', ('pw2017',), None),
        ('2018年10月4日', '初めてのポストシーズン',
         'ワイルドカードゲームを勝ち抜いたロッキーズは、ブルワーズとの地区シリーズ第1戦（ミラー・パーク）の先発を彼に任せました。5回を投げて被安打3。試合は延長10回の末にブルワーズが勝っています。',
         None, '', 'biography.html#majors', (), None),
        ('2019年5月12日', '母の日に語ったこと',
         'MLB.comはこの日、「母の日が自分にとってどんな意味を持つか」を語る彼の映像を公開しました。紹介文によると、中継の解説者は、彼が毎試合お母さまをたたえていることを伝えています。この年、ローテーションに定着して25試合に先発しました。',
         None, '', 'gear.html#y2019', ('v2019md',), ('senzatela-on-mother-s-day', 'SD@COL: Senzatela on what Mother’s Day means to him')),
        ('2020年9月15日', 'キャリア初の完投勝利',
         '春季キャンプ前に体重を約7kg落として迎えた、60試合の短縮シーズン。アスレチックス戦で109球を投げ、6安打1失点で初めての完投勝利を挙げました。8回に様子を見に来た監督に「大丈夫、最後まで投げさせて」と願い出たといいます。この年は防御率3.44で、先発としてキャリア最高のシーズンでした。',
         'Coors Field July 2015.jpg', 'ロッキーズの本拠地、クアーズ・フィールド', 'biography.html#majors', (), ('antonio-senzatela-s-complete-game', 'Antonio Senzatela fans three in complete-game win')),
        ('2021年10月', '5年契約',
         '先発28試合、156回2/3、105奪三振はいずれもキャリア最多。シーズン終盤、ロッキーズと2022〜26年の5年総額5050万ドルの延長契約を結びました。',
         None, '', 'biography.html#majors', (), None),
     ]),
    ('injuries', 'けがと再起', '2022〜2025',
     '膝と肘、2つの大けが。先発として苦しんだ末にリリーフへ回り、フォームを作り直して球速を取り戻すまで。',
     [
        ('2022年4月23日', 'カブレラの3000本目の相手に',
         'デトロイトで、同じベネズエラ出身のミゲル・カブレラに通算3000本目の安打（右前打）を許しました。歴史的な一打の相手として、記録に名前が残ることになりました。',
         None, '', 'biography.html#majors', (), ('cabrera-reaches-3-000th-hit', 'Miguel Cabrera notches his 3,000th hit')),
        ('2022年8月18日', '膝の前十字靱帯を断裂',
         'カージナルス戦で負傷し、膝の前十字靱帯の断裂でシーズンを終えました。',
         None, '', 'biography.html#injuries', (), None),
        ('2023年7月', 'トミー・ジョン手術',
         '膝から戻った2023年は5月5日と10日に先発しただけで、肘の内側側副靱帯を痛めてトミー・ジョン手術を受けました。',
         None, '', 'biography.html#injuries', (), None),
        ('2024年9月16日', '約16か月ぶりのメジャー',
         'マイナーで5試合のリハビリ登板をこなし、ダイヤモンドバックス戦で約16か月ぶりにメジャーで先発しました。3回あまりを2失点に抑え、チームは3対2で勝っています。',
         None, '', 'biography.html#injuries', (), ('antonio-senzatela-fans-two-batters', 'Antonio Senzatela fans two over three innings')),
        ('2025年8月28日', 'リリーフへ',
         '先発での防御率は7.42、15敗はメジャー最多。苦しいシーズンの終盤にリリーフへ回ると、9月7日のパドレス戦でキャリア最速の99.7マイルを記録し、リリーフ7試合で防御率2.86を残しました。',
         None, '', 'biography.html#reliever', (), None),
        ('2025〜26年オフ', 'フォームを作り直す',
         'アリゾナ州のトレーニング施設で、下半身を使う投球フォームを作り直しました。4シームの平均球速は約97マイルになり、キャリア平均より2マイル以上速くなりました。',
         None, '', 'biography.html#reliever', (), None),
     ]),
    ('2026', '二つの優勝', '2026',
     'WBCで世界一、15年いた球団からの移籍、そしてワールドシリーズ制覇。同じ年にWBCとワールドシリーズの両方を制したのは、2017年以来のことでした。',
     [
        ('2026年3月', 'WBCで世界一',
         'ベネズエラ代表として出場し、本大会では3月11日のドミニカ共和国戦に登板しました。3月17日の決勝ではアメリカに3対2で勝ち、ベネズエラが初めて優勝。国歌を聞きながら家族や知り合い、少年野球の仲間のことを思い出し、「泣きたくなった」と話しています。',
         'LOAN DEPOT PARK.jpg', 'WBC決勝の球場、マイアミのローンデポ・パーク', 'biography.html#wbc', (), None),
        ('2026年4月7日', 'メジャー10年目の初セーブ',
         'リリーフとして迎えたシーズン。アストロズ戦で2回2/3を完全に抑え、メジャー10年目で初めてのセーブを挙げました。3・4月の9登板で防御率0.46という滑り出しでした。',
         None, '', 'biography.html#reliever', (), ('antonio-senzatela-in-play-out-s-to-christian-walker-x2667', 'Antonio Senzatela seals the Rockies’ 5-1 win')),
        ('2026年8月3日', 'ブルワーズへ',
         'トレードで、15年在籍したロッキーズからブルワーズへ。チームメートや球場の職員に別れのあいさつをして回り、マイナー時代から12年間一緒だったカイル・フリーランド投手は彼を「兄弟の一人」と呼びました。翌日のブルワーズ初登板は試合開始の約30分前に球場に着いたばかりでしたが、無失点。「投げるのが大好きなんだ」と笑いました。',
         'Cincinnati Reds vs. Milwaukee Brewers September 2025 01 (American Family Field).jpg', '新しい本拠地、アメリカンファミリー・フィールド', 'biography.html#brewers', (), None),
        ('2026年10月', 'ワールドシリーズ制覇',
         'ポストシーズンは4試合で計4回1/3を投げて自責点0。レイズとのワールドシリーズでは第3戦で2回を無失点に抑え、第4戦にも登板しました。ブルワーズは4勝1敗で球団初の世界一に。優勝が決まったグラウンドで「夢がかなった」と話しました。冒頭の3枚目の写真は、このときのロッカールームで撮られたものです。',
         None, '', 'biography.html#worldseries', ('gl2026ws',), ('jonny-deluca-strikes-out-swinging-nrvvma', 'Antonio Senzatela strikes out Jonny DeLuca')),
        ('2026年秋', '優勝パレードのあとで',
         '優勝パレードのあと、チョウリオ選手、プラット選手とともにNBAバックスの試合に招かれ、地元ファンから大きな拍手を受けました。',
         'Milwaukee July 2022 022 (Fiserv Forum).jpg', 'バックスの本拠地、ファイサーブ・フォーラム', 'biography.html#worldseries', (), None),
        ('2026年11月25日', 'ブルワーズと再契約',
         '1年475万ドルで再契約。2027年もミルウォーキーでプレーします。',
         None, '', 'biography.html#worldseries', (), None),
     ]),
]


def album():
    r = Refs(REFS_ALBUM)
    port = []
    for i, (f, when, cap) in enumerate(PORTRAITS, 1):
        c = CP[f]
        port.append(f'<figure class="portrait"><img src="{src(f)}" alt="センザテーラ投手（{when}）" width="{c["w"]}" height="{c["h"]}" loading="{"eager" if i == 1 else "lazy"}" decoding="async" referrerpolicy="no-referrer">'
                    f'<figcaption><b>{when}</b>{cap}<span class="credit">{credit(f)}</span></figcaption></figure>')
    toc = ''.join(f'<li><a href="#ch-{a}"><b>{y}</b>{n}</a></li>' for a, n, y, _, _ in CHAPTERS)
    chapters = []
    nphoto = 0
    for anchor, name, years, intro, events in CHAPTERS:
        rows = []
        for when, title, text, f, cap, link, refs, video in events:
            more = '経歴で詳しく読む' if link.startswith('biography') else '道具のページで読む'
            tail = r(*refs) if refs else ''
            vid = ''
            if video:
                slug, vt = video
                vid = f'<a class="album-video" href="https://www.mlb.com/video/{slug}" target="_blank" rel="noopener noreferrer">映像：MLB.com「<span lang="en">{vt}</span>」</a>'
            fig = ''
            if f:
                nphoto += 1
                c = CP[f]
                fig = (f'<figure class="album-fig"><img src="{src(f)}" alt="{cap}" width="{c["w"]}" height="{c["h"]}" loading="lazy" decoding="async" referrerpolicy="no-referrer">'
                       f'<figcaption>{cap}<span class="credit">{credit(f)}</span></figcaption></figure>')
            cls = 'album-ev has-fig' if f else 'album-ev'
            rows.append(f'<li class="{cls}">\n<p class="album-when">{when}</p>\n<div class="album-body"><h4>{title}</h4><p>{text}{tail}</p>\n'
                        f'<p class="album-links">{vid}<a href="{link}">{more}</a></p></div>\n{fig}\n</li>')
        chapters.append(f'''<section class="album-ch" id="ch-{anchor}">
<h2 class="album-ch-head"><span class="album-ch-years">{years}</span>{name}</h2>
<p class="album-ch-intro">{intro}</p>
<ol class="album-tl">
{chr(10).join(rows)}
</ol>
</section>''')
    body = f'''
<header class="page-head">
<h1 class="page-title">写真で見る歩み</h1>
<p class="page-lead">ベネズエラのバレンシアで生まれ、16歳でプロの世界へ。ドミニカ、アメリカのマイナーの町を渡り歩き、メジャー、大けが、WBC、そしてワールドシリーズへ。センザテーラ投手の歩みを、5つの章でたどります。</p>
</header>

<div class="portraits">
{chr(10).join(port)}
</div>
<p class="note">写真は、だれでも使えるライセンスで公開されているもの（Wikimedia Commons）だけを使っています。Commons にある本人の写真は、上の{len(PORTRAITS)}枚がすべてです（2026年12月に確認）。年表の{nphoto}枚は、その時期にゆかりのある町や球場の写真です。試合の場面は、MLB.com の公式映像へのリンクで紹介しています（MLB の映像や画像はこのサイトに載せていません）。出来事の出典は<a href="biography.html">経歴</a>のページと、このページの末尾にあります。</p>

<nav class="album-toc" aria-label="章の一覧"><ol>{toc}</ol></nav>

{chr(10).join(chapters)}
'''
    h, ver = head('album.html', '写真で見る歩み（アルバム）｜センザテーラ応援サイト（非公式）', 'アントニオ・センザテーラ投手の歩みを、生まれ故郷バレンシアからワールドシリーズ制覇・再契約まで、5つの章の写真と年表、MLB.comの公式映像でたどるアルバム（非公式ファンサイト）。', 'album')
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
    ('y2019', '2019年5月12日', '母の日のピンク', [
        ('帽子', 'つばがピンクの帽子', '母の日の特別仕様'),
        ('アームスリーブ', 'ピンク', ''),
        ('グラブ', '茶色のグラブ', 'メーカーのロゴは画像では読み取れません'),
     ],
     [('MLB.comがこの日公開した映像「母の日が自分にとってどんな意味を持つか」の画像では、ピンクのつばの帽子とピンクのアームスリーブ姿で、茶色のグラブを抱えて外野のフェンス際を歩く姿が写っています。', ('v2019',)),
      ('映像の紹介文によると、中継の解説者は、彼が毎試合お母さまをたたえていることを伝えています。', ('v2019',))]),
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
<tr><td>2017年5月</td><td class="left">ウィルソン A2K D33</td><td class="left">ナイキ アルファ・ハラチ 2KFilth Mid</td><td>{r('wpw2017')}</td></tr>
<tr><td>2019年5月</td><td class="left">茶色のグラブ（ロゴは読み取れず）</td><td class="left song-none-cell">画像に写っていない</td><td>{r('v2019')}</td></tr>
<tr><td>2020年8月</td><td class="left">黒のグラブ、黄色のロゴ</td><td class="left song-none-cell">画像に写っていない</td><td>{r('v2020')}</td></tr>
<tr><td>2021年4月</td><td class="left">ウィルソン（青）</td><td class="left song-none-cell">画像に写っていない</td><td>{r('v2021')}</td></tr>
<tr><td>2022年5月</td><td class="left">黒のグラブ、紫のひも、黄色のロゴ</td><td class="left song-none-cell">画像に写っていない</td><td>{r('v2022')}</td></tr>
<tr><td>2024年9月</td><td class="left">ウィルソン（黒と紫）</td><td class="left song-none-cell">画像に写っていない</td><td>{r('v2024')}</td></tr>
<tr><td>2025年4月</td><td class="left">ウィルソン（黒）</td><td class="left song-none-cell">画像に写っていない</td><td>{r('v2025')}</td></tr>
<tr><td>2026年4月</td><td class="left">44 Pro</td><td class="left">ナイキ アルファ・ハラチ・エリート 4 Low</td><td>{r('bgm2026')}</td></tr>
</tbody>
</table>
</div>
<p class="note">グラブは2017年から2025年までウィルソン、2026年は44 Proに変わっています。2019〜2025年は、MLB.comの試合映像の画像で確かめたもので、スパイクは画像に写っていません。スパイクは、確認できた2つの時期ともナイキのアルファ・ハラチのシリーズです。</p>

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
