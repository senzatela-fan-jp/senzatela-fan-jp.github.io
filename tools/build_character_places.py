import json, re
ROOT = __import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))) + '/'
S = ROOT + 'tools/source/'
figs = json.load(open(S + 'figs.json', encoding='utf-8'))
bio = open(ROOT + 'biography.html', encoding='utf-8').read()


def bio_ref(n):
    m = re.search(r'<li id="ref-%d">.*?<a href="([^"]*)">(.*?)</a>' % n, bio)
    return m.group(1), re.sub(r'<[^>]+>', '', m.group(2))


class Refs:
    def __init__(self):
        self.items = []

    def __call__(self, *keys):
        out = ''
        for k in keys:
            if k not in [i[0] for i in self.items]:
                url, label = bio_ref(k) if isinstance(k, int) else EXTRA[k]
                self.items.append((k, url, label))
            n = [i[0] for i in self.items].index(k) + 1
            out += '<sup class="ref"><a href="#ref-%d">※%d</a></sup>' % (n, n)
        return out

    def html(self):
        li = []
        for i, (k, url, label) in enumerate(self.items, 1):
            disp = re.sub(r'^https?://(www\.)?', '', url).replace('&', '&amp;')
            li.append('<li id="ref-%d"><span class="ref-num">※%d</span><span class="ref-body"><a href="%s">%s</a><span class="ref-url">%s</span></span></li>' % (i, i, url.replace('&', '&amp;'), label, disp))
        return '<section class="refs" id="refs" aria-label="出典">\n<h2 class="section">出典</h2>\n<ol class="ref-list">\n' + '\n'.join(li) + '\n</ol>\n</section>'


EXTRA = {
    'giro': ('https://www.mlb.com/es/news/antonio-senzatela-goza-su-giro-de-180-grados-habra-un-cambio-a-la-vista', 'MLB.com スペイン語版（2026年5月24日）'),
    'chourio': ('https://www.mlb.com/news/antonio-senzatela-joins-teammates-from-team-venezuela-on-brewers', 'MLB.com（2026年8月18日）'),
    'statsapi': ('https://statsapi.mlb.com/api/v1/people/622608/stats?stats=gameLog&group=pitching&season=2017', 'MLB Stats API（2017年の登板記録）'),
    'milb': ('https://statsapi.mlb.com/api/v1/people/622608/stats?stats=yearByYear&group=pitching&leagueListId=milb_all', 'MLB Stats API（マイナー・ウィンターリーグ年度別成績）'),
    'fc0708': ('https://full-count.jp/2026/07/08/post1987071/', 'Full-Count（2026年7月8日）'),
    'britannica_valencia': ('https://www.britannica.com/EBchecked/topic/621984/Valencia', 'ブリタニカ百科事典「Valencia」'),
    'rox_academy': ('https://www.mlb.com/news/rockies-ground-breaking-at-academy-in-dominican-republic/c-28830670', 'MLB.com（2012年4月16日）'),
    'asheville_park': ('https://www.mlb.com/milb/news/asheville-tourists-renovations-baseball-traveler', 'MLB.com（アッシュビルの球場の改修）'),
    'modesto_arch': ('https://en.wikipedia.org/wiki/Modesto_Arch', 'Wikipedia「Modesto Arch」'),
    'modesto': ('https://en.wikipedia.org/wiki/Modesto,_California', 'Wikipedia「Modesto, California」'),
    'coors': ('https://en.wikipedia.org/wiki/Coors_Field', 'Wikipedia「Coors Field」'),
    'humidor': ('https://www.mlb.com/news/rockies-humidor-stories', 'MLB.com（クアーズ・フィールドのヒュミドール）'),
    'brewers_name': ('https://www.mlb.com/news/milwaukee-brewers-team-name-origin', 'MLB.com（ブルワーズの名前の由来）'),
    'loandepot': ('https://en.wikipedia.org/wiki/LoanDepot_Park', 'Wikipedia「LoanDepot Park」'),
    'loandepot_ob': ('https://www.mlb.com/marlins/ballpark/orange-bowl', 'マーリンズ球団サイト（オレンジボウル跡地の歴史）'),
    'wbc': ('https://statsapi.mlb.com/api/v1/people/622608/stats?stats=gameLog&group=pitching&season=2026&sportId=51&gameType=E,F,D,L,W', 'MLB Stats API（WBC 2026の登板記録）'),
}


def head(fname, title, desc, page='bio'):
    tpl = open(ROOT + 'games.html', encoding='utf-8').read()
    h = tpl[:tpl.index('<header class="page-head">')]
    h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title, h)
    h = re.sub(r'(<meta (?:name|property)="(?:og:)?title" content=")[^"]*', lambda m: m.group(1) + title, h)
    h = re.sub(r'(<meta (?:name|property)="(?:og:)?description" content=")[^"]*', lambda m: m.group(1) + desc, h)
    return h.replace('games.html', fname).replace('data-page="games"', 'data-page="%s"' % page), re.search(r'\?v=([0-9a-z]+)', tpl).group(1)


def q(text, who, ref, orig=None):
    o = '<span class="quote-orig">%s</span>' % orig if orig else ''
    return '<blockquote class="quote"><p>%s</p>%s<footer>%s%s</footer></blockquote>' % (text, o, who, ref)


# ======================================================================= 人柄
r = Refs()
P = f'''
<header class="page-head">
<p class="page-kicker"><b>08</b>Character</p>
<h1 class="page-title">人柄と素顔</h1>
<p class="page-lead">口数は多くないけれど、マウンドでは負けず嫌い。母を思い、神に感謝し、仲間に「兄弟」と呼ばれる。本人の言葉と、周りの人たちの証言から、センザテーラ投手の人柄を紹介します。</p>
</header>

<p class="note">このページは報道された発言をもとにしています。家族の名前や私生活には触れていません。各発言の出典は※印のリンク先をご覧ください。経歴の詳しい流れは<a href="biography.html">経歴</a>のページにあります。</p>

<ul class="traits">
<li><b>物静かな闘志</b><span>「サイレント・アサシン」と呼ばれた負けず嫌い</span></li>
<li><b>母への思い</b><span>2016年に亡くした母を、今も毎日思う</span></li>
<li><b>信仰</b><span>ロザリオを身につけ、神とチームに感謝する</span></li>
<li><b>変わることを恐れない</b><span>減量、フォーム改造、リリーフ転向</span></li>
<li><b>仲間に愛される</b><span>同僚から「兄弟の一人」</span></li>
<li><b>故郷への誇り</b><span>「死ぬまでマガジャネスの男」</span></li>
</ul>

<h2 class="section" id="names">呼び名</h2>
<dl class="nicknames">
<div><dt>リトル・プリンス</dt><dd>少年時代のあこがれは、同じバレンシア出身のフェリックス・ヘルナンデス投手（愛称「キング・フェリックス」）。MLB.comによると、ロッキーズのチームメートはそれにちなんで彼を「リトル・プリンス（小さな王子）」と呼んだそうです。2017年5月に本人と初めて会ったときは「夢のようだった」と喜びました。{r(6)}</dd></div>
<div><dt>センゼ</dt><dd>Purple Rowによると、マイナー時代のチームメートからの呼び名です。{r(9)}</dd></div>
<div><dt>サイレント・アサシン</dt><dd>Baseball Americaによると、2015年のモデスト時代の投手コーチがつけた呼び名で、「物静かな暗殺者」の意味。おとなしく見えて勝負を好む性格を表しています。{r(11)}</dd></div>
</dl>

<h2 class="section" id="fight">物静かな闘志</h2>
<p class="prose">普段は穏やかでも、マウンドでは引きません。MLB.comによると、2020年9月15日のアスレチックス戦で8回にバド・ブラック監督が様子を見に来たとき、彼は続投を願い出て、そのままキャリア初の完投勝利を挙げました。{r(27)}</p>
{q("大丈夫、最後まで投げさせて", "2020年、初完投の試合で監督に", r(27))}
<p class="prose">2026年8月、ブルワーズに移籍した翌日のデビュー戦では、飛行機を降りて準備したらすぐに名前を呼ばれたと笑っていました。{r(43)}</p>
{q("投げるのが大好きなんだ", "2026年8月、ブルワーズでのデビュー後に", r(43))}

<h2 class="section" id="mother">母への思い</h2>
<div class="reel" data-reel="qwxH9SrcjL0"></div>
<p class="prose">本人が公の場でいちばん多く語ってきたのは、2016年夏にがんで亡くなったお母さまのことです。マイナー時代のその年、彼は肩の故障もあって、お母さまのそばで過ごす時間をとっていました。{r(16, 17)}</p>
{q("いつも互いに『愛している』と言い合っていた", "2017年、メジャーデビューの日に。身につけていたロザリオについて", r(19))}
<p class="prose">Fox News（MLB.comを引用）によると、メジャー初勝利のウイニングボールは、ベネズエラに持ち帰ってお母さまのお墓に供えるつもりだと話していました。2017年の母の日には、球団が先発の順番を入れ替えて彼を登板させています。{r(17, 16, 18)}</p>
{q("毎日、母のことを思い出している", "2017年の母の日の登板前に", r(16))}

<h2 class="section" id="faith">信仰</h2>
<p class="prose">デビュー戦ではロザリオを身につけていました。DNVRによると、2019年の母の日に好投したあとには、ここで投げる機会を与えてくれた神とチームに感謝していると語っています。{r(19, 56)}</p>
<p class="prose">2026年2月、WBCのベネズエラ代表入りについては、こう話しました。{r(35)}</p>
{q("生まれた国であり、祈りをささげる国です", "2026年2月、WBC代表入りについて", r(35), "Es el país en el que nací, es el país por el que rezo")}

<h2 class="section" id="change">変わることを恐れない</h2>
<p class="prose">キャリアの節目で、彼は何度も自分を作り替えてきました。2020年の春季キャンプ前には約7キロの減量に取り組み、その年は先発としてキャリア最高の防御率3.44を記録しています。{r(24, 25)}</p>
{q("アスリートとして体を扱う必要がある", "2020年、減量について", r(24))}
<p class="prose">膝とひじの手術が続いた時期も、数字だけを見て満足することはありませんでした。MLB.comスペイン語版によると、リハビリ登板で96〜98マイルが出ていたときも、こう感じていたそうです。{r(103)}</p>
{q("球速は上がったけれど、体の感じは良くない", "2025年2月、リハビリ期を振り返って", r(103), "La velocidad ha aumentado, pero no me siento bien")}
<p class="prose">先発で15敗した2025年のあと、彼はオフにフォームと球種を大きく変え、リリーフとして生まれ変わりました。{r("giro")}</p>
{q("今年はたくさんの変化がありました。きっかけは、去年のひどいシーズンです。オフにはたくさんのことを変えなければ、と目標を立てました", "2026年5月", r("giro"), "Llegaron muchos cambios este año. El origen fue el año desastroso que tuve el año pasado")}
<p class="prose">それでも、苦しかった2025年を悪いことばかりとは捉えていません。「4年ぶりに完全に健康な1年だった」と振り返っています。ロッキーズのシェイファー監督も「彼の仕事への向き合い方を誇りに思う」と話しています。{r(35, 32)}</p>

<h2 class="section" id="friends">仲間との絆</h2>
<p class="prose">16歳で彼を見いだしたロッキーズのスカウト、ロランド・フェルナンデス氏について、彼は「15歳のときにキャンプで会ったころと何も変わらない人」と話し、自分の成長はフェルナンデス氏と育成スタッフのおかげだと感謝しています。{r(5)}</p>
<p class="prose">2026年8月にトレードが決まった日、彼はチームメートやクアーズ・フィールドの職員に別れのあいさつをして回っていたそうです。本人は「とても感情的になった」と話しています。{r(42, 97)}</p>
{q("兄弟の一人。僕たちはこの世界で一緒に成長してきた", "カイル・フリーランド投手（マイナー時代から12年間の同僚）", r(42, 97))}
<p class="prose">移籍先のブルワーズには、WBCで一緒に優勝したベネズエラの仲間が待っていました。トレードを知ったとき、同郷のネストル・コレドール・コーチには「おっ、勝てるチームに行くんだ」と話しています。{r(105)}</p>
{q("本当に素晴らしい人。投球でもクラブハウスでも、このチームにぴったりだと分かっていた", "ジャクソン・チョウリオ選手（ブルワーズ）", r("chourio"), "He's a tremendous person")}

<h2 class="section" id="home">故郷と母国への誇り</h2>
<p class="prose">地元バレンシアのウィンターリーグ球団、ナベガンテス・デル・マガジャネスでは2015〜16年に一度だけ投げました。宿敵カラカスとの一戦は、今も特別な思い出です。{r(102)}</p>
{q("カラカス対マガジャネス戦で投げるのは夢でした。観客が叫ぶあの雰囲気の中にいられたのは信じられない。忘れられません", "2015年12月", r(102), "Lanzar un Caracas-Magallanes es un sueño")}
{q("死ぬまでマガジャネスの男です", "2025年3月、「また地元で投げたい」と語ったインタビューで", r(13), "Soy magallanero hasta la muerte")}
<p class="prose">2026年3月、ベネズエラがWBCで初優勝したときは、国歌を聞きながら家族や知り合い、少年野球で一緒にプレーした子どもたちのことを思い出し、「泣きたくなった」と話しています。同じ年にワールドシリーズも制し、「夢がかなった」と喜びました。{r(54, 55, 100)}</p>

<h2 class="section" id="japan">日本のファンへ</h2>
<p class="prose">日本では、2025年の4勝15敗をきっかけにSNSで名前が話題になりました。Full-Countによると、本人はそのことを知っていて、こう話しています。教えてくれたのは、2026年にロッキーズで同僚になった菅野智之投手でした。{r(86)}</p>
{q("ああ、知ってるよ！ 日本の皆さんが私を好きでいてくれることに心から感謝しています", "2026年5月、Full-Countの取材に", r(86))}
<p class="prose">5歳上の菅野投手のハードワークを「毎日見習っている」と尊敬し、日本のファンに直接会ってお礼を伝えたい、「いつか絶対に日本で」プレーしたいという夢も語っています。大谷翔平選手や佐々木朗希投手の名前を挙げて日本の野球のレベルの高さをたたえ、オリックスでプレーする助っ人との交流にも触れていました。{r(88)}</p>
<p class="prose">同じ時期のインタビューでは、16歳から育ててくれたロッキーズについて「ここの人々が大好き」と話し、2021年の5年延長契約にも迷いはなかったと振り返っています。一方で、今後もロッキーズに残りたいかという問いには、どのユニフォームであってもメジャーで長くプレーし続けたい、と冷静に答えました。その約1か月後に、ブルワーズへのトレードが決まりました。{r('fc0708')}</p>
'''
h, ver = head('personality.html', '人柄と素顔｜センザテーラ応援サイト（非公式）', 'アントニオ・センザテーラ投手の人柄：呼び名、母への思い、信仰、仲間との絆、故郷への誇り、日本のファンへの言葉（非公式ファンサイト）。', 'character')
open(ROOT + 'personality.html', 'w', encoding='utf-8').write(h + P + r.html() + '\n</main>\n<script src="data/videos.js?v=%s"></script>\n<script src="assets/app.js?v=%s"></script>\n</body></html>\n' % (ver, ver))

# ======================================================================= ゆかりの地
r = Refs()
F = lambda k: figs[k]


def PH(src, alt, cap, author, author_url, file_url, lic, lic_url=None):
    """ゆかりの地の写真（Wikimedia Commons の画像を直接表示。土地ごとに別の写真で、経歴ページとは使い回さない）"""
    who = f'<a href="{author_url}">{author}</a> / ' if author_url else (f'{author} / ' if author else '')
    licence = f'<a href="{lic_url}">{lic}</a>' if lic_url else lic
    return (f'<figure class="photo photo-wide">\n<img src="{src}" alt="{alt}" width="1280" height="853" loading="lazy" decoding="async" referrerpolicy="no-referrer">\n'
            f'<figcaption><span class="cap">{cap}</span><span class="credit">Photo: {who}{licence}（<a href="{file_url}">Wikimedia Commons</a>）</span></figcaption>\n</figure>')


CBYSA4 = ('CC BY-SA 4.0', 'https://creativecommons.org/licenses/by-sa/4.0/')
CBY4 = ('CC BY 4.0', 'https://creativecommons.org/licenses/by/4.0/')
CBY2 = ('CC BY 2.0', 'https://creativecommons.org/licenses/by/2.0/')
C = 'https://commons.wikimedia.org/wiki/File:'
T = 'https://upload.wikimedia.org/wikipedia/commons/thumb/'
PHOTOS = {
    'valencia': PH(T + '0/00/CatedraldeValencia.JPG/1280px-CatedraldeValencia.JPG', 'バレンシア大聖堂',
                   'バレンシア大聖堂：生まれ故郷バレンシアの中心部に建つ大聖堂', 'Diegoept', '', C + 'CatedraldeValencia.JPG', *CBYSA4),
    'dominican': PH(T + 'a/ae/DOM_Boca_Chica%2C_Playa_Boca_Chica_0007.jpg/1280px-DOM_Boca_Chica%2C_Playa_Boca_Chica_0007.jpg', 'ボカチカの浜辺',
                    'ボカチカの浜辺（ドミニカ共和国）：ロッキーズが中南米の拠点となるアカデミーを置いた町', '-wuppertaler', '', C + 'DOM_Boca_Chica,_Playa_Boca_Chica_0007.jpg', *CBY4),
    'asheville': PH(T + 'd/dd/Asheville_Skyline_from_Beaucatcher_Mountain%2C_August_2023_-_1.jpg/1280px-Asheville_Skyline_from_Beaucatcher_Mountain%2C_August_2023_-_1.jpg', '山の上から見たアッシュビルの街並み',
                    'ボーキャッチャー山から見たアッシュビルの街：ブルーリッジ山脈に囲まれた町', 'Bill McMannis', '', C + 'Asheville_Skyline_from_Beaucatcher_Mountain,_August_2023_-_1.jpg', *CBY2),
    'modesto': PH(T + '0/01/Modesto_Arch.JPG/1280px-Modesto_Arch.JPG', 'モデストのアーチ',
                  'モデストのアーチ：1912年に建てられ、町の標語「水・富・満足・健康」が掲げられています', 'Carl Skaggs', '', C + 'Modesto_Arch.JPG', 'パブリックドメイン'),
    'denver': PH(T + 'b/bb/Denver_Skyline_%2815242286069%29.jpg/1280px-Denver_Skyline_%2815242286069%29.jpg', '郊外から見たデンバーの高層ビル群',
                 'デンバーの街並み：郊外の野生生物保護区から見た高層ビル群', 'USFWS Mountain-Prairie', '', C + 'Denver_Skyline_(15242286069).jpg', *CBY2),
    'milwaukee': PH(T + 'd/dd/Milwaukee_August_2024_2_%28skyline_and_Milwaukee_Art_Museum%29.jpg/1280px-Milwaukee_August_2024_2_%28skyline_and_Milwaukee_Art_Museum%29.jpg', 'ミシガン湖畔のミルウォーキー美術館と街並み',
                    'ミシガン湖畔のミルウォーキー美術館と中心街', 'Michael Barera', '', C + 'Milwaukee_August_2024_2_(skyline_and_Milwaukee_Art_Museum).jpg', *CBYSA4),
    'miami': PH(T + 'b/b4/Calle_Ocho%2C_Little_Havana%2C_Miami%2C_Florida_2021_-_Gallo_de_Calle_Ocho.jpg/960px-Calle_Ocho%2C_Little_Havana%2C_Miami%2C_Florida_2021_-_Gallo_de_Calle_Ocho.jpg', 'リトル・ハバナのカジェ・オチョにあるニワトリの像',
                'リトル・ハバナのカジェ・オチョ（8番通り）：ローンデポ・パークのある地区の目抜き通り', 'Sharon Hahn Darlin', '', C + 'Calle_Ocho,_Little_Havana,_Miami,_Florida_2021_-_Gallo_de_Calle_Ocho.jpg', *CBY2),
}


def place(pid, years, name, sub, body, fig=''):
    return f'''<article class="place" id="{pid}">
<p class="place-years">{years}</p>
<div class="place-body">
<h3>{name}<span>{sub}</span></h3>
{body}
{fig}
</div>
</article>'''


places = [
    place('valencia', '1995〜', 'バレンシア', 'ベネズエラ・カラボボ州',
          f'<p class="place-feature"><b>どんな町？</b>カラボボ州の州都で、ベネズエラ第3の都市。ブリタニカ百科事典によると、国内の二大工業地帯の一つです。町の南では1821年に「カラボボの戦い」があり、ベネズエラのスペインからの独立を決めた場所として記念碑が建っています。{r("britannica_valencia")}</p>'
          f'<p>1995年1月21日に生まれた故郷です。フェリックス・ヘルナンデス投手やサルバドール・ペレス捕手の出身地でもあります。{r(4)}15歳のころは、ここで三塁を守る痩せた少年でした。{r(5)}</p>'
          f'<p>地元の球団はウィンターリーグのナベガンテス・デル・マガジャネス。2015〜16年に一度だけ在籍し、5試合で1勝0敗、防御率2.82を記録しました。{r("milb", 102)}本人は今も「死ぬまでマガジャネスの男」と話しています。{r(13)}</p>',
          PHOTOS['valencia']),
    place('dominican', '2012〜13', 'ドミニカ共和国', 'ドミニカン・サマーリーグ',
          f'<p class="place-feature"><b>どんな所？</b>カリブ海に面した野球大国で、多くの大リーグ球団が育成のためのアカデミーを置いています。MLB.comによると、ロッキーズは2012年4月、ボカチカの町で、中南米の活動の拠点となるアカデミーの建設を始めました。ドミニカン・サマーリーグのチームもここを本拠にしています。{r("rox_academy")}</p>'
          f'<p>16歳で契約したあと、プロ生活が始まった場所です。中南米の若手選手が最初に経験するルーキー級のリーグで、2012年は62回2/3を投げて防御率0.72でした。{r(9, "milb")}</p>',
          PHOTOS['dominican']),
    place('asheville', '2014', 'アッシュビル', 'アメリカ・ノースカロライナ州',
          f'<p class="place-feature"><b>どんな町？</b>坂の多い町です。MLB.comによると、本拠地のマコーミック・フィールドは1924年4月3日に開場した、マイナーリーグで3番目に古い球場で、丘に囲まれた住宅街の中にあります。2026年の改修で「ホームトラスト・パーク」と名前が変わりました。{r("asheville_park")}</p>'
          f'<p>A級アッシュビル・ツーリスツで15勝2敗。7月にはリーグの月間最優秀投手に選ばれ、チームはこの年リーグ優勝しました。{r(9, 1)}</p>',
          PHOTOS['asheville']),
    place('modesto', '2015', 'モデスト', 'アメリカ・カリフォルニア州',
          f'<p class="place-feature"><b>どんな町？</b>カリフォルニア州の内陸、農業がさかんなセントラル・バレーの町。中心街には1912年に建てられたアーチがあり、町の標語「水・富・満足・健康（Water Wealth Contentment Health）」が掲げられています。映画監督ジョージ・ルーカスが10代を過ごした町で、映画『アメリカン・グラフィティ』はここでの青春がもとになっています。{r("modesto_arch", "modesto")}</p>'
          f'<p>ブレイクの年。ハイA級モデスト・ナッツで防御率2.51のリーグ1位、カリフォルニアリーグ最優秀投手に選ばれました。「サイレント・アサシン」と呼ばれたのもこの町です。{r(10, 11)}</p>',
          PHOTOS['modesto']),
    place('denver', '2017〜2026', 'デンバー', 'アメリカ・コロラド州',
          f'<p class="place-feature"><b>どんな町？</b>標高約1マイル（約1600メートル）の高地にある町です。クアーズ・フィールドの座席はほとんどが緑色ですが、上段の20列目だけは海抜1マイルの高さを示す紫色です。{r("coors")}空気が薄く乾燥しているため打球がよく飛び、ボールが乾いて弾みやすくなるのを防ごうと、MLB.comによると球場では2002年から、温度と湿度を一定に保つ保管庫（ヒュミドール）でボールを管理しています。{r("humidor")}</p>'
          f'<p>16歳から育ててくれたロッキーズの本拠地。打者有利で知られるこの球場で、10年間投げ続けました。本人は「ここの人々が大好き」と話しています。{r(87)}トレードが決まった日には、球場の職員にまで別れのあいさつをして回ったそうです。{r(42)}</p>',
          PHOTOS['denver']),
    place('milwaukee', '2017・2026', 'ミルウォーキー', 'アメリカ・ウィスコンシン州',
          f'<p class="place-feature"><b>どんな町？</b>ミシガン湖のほとりにある、ビール造りの町です。MLB.comによると、1800年代半ばにドイツからの移民が多く移り住み、パブスト、ミラー、シュリッツ、ブラッツといった醸造会社が次々に生まれて、アメリカのビール造りの中心地になりました。球団名の「ブルワーズ（醸造する人たち）」も、この歴史に由来します。{r("brewers_name")}</p>'
          f'<p>不思議な縁のある町です。<strong>メジャーデビューは2017年4月6日、このミルウォーキーでのブルワーズ戦</strong>でした。{r("statsapi")}それから9年後の2026年8月、トレードでブルワーズの一員になり、10月には球団初のワールドシリーズ制覇を経験しました。{r(3, 104)}</p>',
          PHOTOS['milwaukee']),
    place('miami', '2026年3月', 'マイアミ', 'アメリカ・フロリダ州',
          f'<p class="place-feature"><b>どんな町？</b>フロリダ半島の南東にある大都市です。ローンデポ・パークは中心街から西へ約3キロのリトル・ハバナ地区にあり、かつての競技場オレンジボウルの跡地に建てられました。開閉式の屋根があります。{r("loandepot", "loandepot_ob")}</p>'
          f'<p>WBC2026でベネズエラ代表として投げた町。3月11日のドミニカ共和国戦にローンデポ・パークで登板し、3月17日の決勝では、ベネズエラがアメリカを破って初優勝しました。{r("wbc", 54)}</p>',
          PHOTOS['miami']),
]

PL = f'''
<header class="page-head">
<p class="page-kicker"><b>09</b>Places</p>
<h1 class="page-title">故郷とゆかりの地</h1>
<p class="page-lead">ベネズエラのバレンシアで生まれ、ドミニカ共和国でプロ生活を始め、アメリカの小さな町を渡り歩いてメジャーへ。センザテーラ投手の歩みに深く関わる土地を、その町の特徴とあわせて紹介します。</p>
</header>

<ol class="route" aria-label="ゆかりの地（年代順）">
{''.join('<li><a href="#%s"><b>%s</b>%s</a></li>' % (pid, nm, yr) for pid, nm, yr in [("valencia","バレンシア","1995"),("dominican","ドミニカ共和国","2012"),("asheville","アッシュビル","2014"),("modesto","モデスト","2015"),("denver","デンバー","2017〜"),("milwaukee","ミルウォーキー","2017・2026"),("miami","マイアミ","2026")])}
</ol>

<h2 class="section" id="places">土地ごとの物語</h2>
<div class="places">
{chr(10).join(places)}
</div>
<p class="note">写真はWikimedia Commonsのもので、撮影者とライセンスは各写真の下に記載しています。自宅など私生活に関わる場所は載せていません。</p>
'''
h, ver = head('places.html', '故郷とゆかりの地｜センザテーラ応援サイト（非公式）', 'アントニオ・センザテーラ投手の故郷バレンシアと、マイナー時代からメジャー、WBC、ワールドシリーズまでのゆかりの地を紹介（非公式ファンサイト）。', 'places')
open(ROOT + 'places.html', 'w', encoding='utf-8').write(h + PL + r.html() + '\n</main>\n<script src="assets/app.js?v=%s"></script>\n</body></html>\n' % ver)
print('ok')
