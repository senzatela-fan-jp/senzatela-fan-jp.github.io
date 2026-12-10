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
    'milb': ('https://statsapi.mlb.com/api/v1/people/622608/stats?stats=yearByYear&group=pitching&sportId=11,12,13,14,15,16,17', 'MLB Stats API（マイナー・ウィンターリーグ年度別成績）'),
    'fc0708': ('https://full-count.jp/2026/07/08/post1987071/', 'Full-Count（2026年7月8日）'),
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
<p class="page-kicker"><b>03</b>Character</p>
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
open(ROOT + 'personality.html', 'w', encoding='utf-8').write(h + P + r.html() + '\n</main>\n<script src="assets/app.js?v=%s"></script>\n</body></html>\n' % ver)

# ======================================================================= ゆかりの地
r = Refs()
F = lambda k: figs[k]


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
          f'<p>1995年1月21日に生まれた故郷です。ベネズエラ北部の工業都市で、フェリックス・ヘルナンデス投手やサルバドール・ペレス捕手の出身地でもあります。{r(4)}15歳のころは、ここで三塁を守る痩せた少年でした。{r(5)}</p>'
          f'<p>地元の球団はウィンターリーグのナベガンテス・デル・マガジャネス。2015〜16年に一度だけ在籍し、5試合で1勝0敗、防御率2.82を記録しました。{r("milb", 102)}本人は今も「死ぬまでマガジャネスの男」と話しています。{r(13)}</p>',
          F('Parque_Urb_Prebo_Valencia')),
    place('dominican', '2012〜13', 'ドミニカ共和国', 'ドミニカン・サマーリーグ',
          f'<p>16歳で契約したあと、プロ生活が始まった場所です。中南米の若手選手が最初に経験するルーキー級のリーグで、2012年は62回2/3を投げて防御率0.72でした。{r(9, "milb")}</p>'),
    place('pasco', '2013', 'パスコ', 'アメリカ・ワシントン州',
          f'<p>初めてアメリカで投げた町です。ショートシーズンA級のトライシティ・ダストデビルズで8試合に先発しました。{r(9, "milb")}</p>'),
    place('asheville', '2014', 'アッシュビル', 'アメリカ・ノースカロライナ州',
          f'<p>A級アッシュビル・ツーリスツで15勝2敗。7月にはリーグの月間最優秀投手に選ばれ、チームはこの年リーグ優勝しました。{r(9, 1)}</p>',
          F('McCormick_Field_entrance.')),
    place('modesto', '2015', 'モデスト', 'アメリカ・カリフォルニア州',
          f'<p>ブレイクの年。ハイA級モデスト・ナッツで防御率2.51のリーグ1位、カリフォルニアリーグ最優秀投手に選ばれました。「サイレント・アサシン」と呼ばれたのもこの町です。{r(10, 11)}</p>'),
    place('hartford', '2016', 'ハートフォード', 'アメリカ・コネチカット州',
          f'<p>ダブルA級ハートフォード・ヤードゴーツに所属。肩の故障と母の看病で登板は7試合にとどまりましたが、翌年は3Aを飛ばしてメジャーに上がりました。{r(7, 2)}</p>'),
    place('milwaukee', '2017・2026', 'ミルウォーキー', 'アメリカ・ウィスコンシン州',
          f'<p>不思議な縁のある町です。<strong>メジャーデビューは2017年4月6日、このミルウォーキーでのブルワーズ戦</strong>でした。{r("statsapi")}それから9年後の2026年8月、トレードでブルワーズの一員になり、10月には球団初のワールドシリーズ制覇を経験しました。{r(3, 104)}</p>',
          F('Miller_Park_in_Milwaukee,')),
    place('denver', '2017〜2026', 'デンバー', 'アメリカ・コロラド州',
          f'<p>16歳から育ててくれたロッキーズの本拠地、クアーズ・フィールドがある町。打者有利で知られるこの球場で、10年間投げ続けました。本人は「ここの人々が大好き」と話しています。{r(87)}トレードが決まった日には、球場の職員にまで別れのあいさつをして回ったそうです。{r(42)}</p>',
          F('Coors_Field_July_2015.jpg')),
    place('albuquerque', '2017〜23', 'アルバカーキ', 'アメリカ・ニューメキシコ州',
          f'<p>ロッキーズ傘下の3A、アルバカーキ・アイソトープスの本拠地。メジャー昇格後、調整やけがからのリハビリで何度も投げた場所です。{r("milb")}</p>'),
    place('detroit', '2022', 'デトロイト', 'アメリカ・ミシガン州',
          f'<p>2022年4月23日、コメリカ・パークでの試合で、同じベネズエラ出身のミゲル・カブレラ選手に通算3000本目の安打を許しました。歴史的な一打の相手として名前が残っています。{r(30, 31)}</p>',
          F('Detroit_Tigers_opening_ga')),
    place('miami', '2026年3月', 'マイアミ', 'アメリカ・フロリダ州',
          f'<p>WBC2026でベネズエラ代表として投げた町。3月11日のドミニカ共和国戦にローンデポ・パークで登板し、3月17日の決勝では、ベネズエラがアメリカを破って初優勝しました。{r("wbc", 54)}</p>',
          F('LOAN_DEPOT_PARK.jpg')),
    place('stpete', '2026年10月', 'セントピーターズバーグ', 'アメリカ・フロリダ州',
          f'<p>ワールドシリーズの第3・4戦に登板し、第5戦でブルワーズが優勝を決めた町です。CNNスペイン語版によると、優勝が決まったのは10月28日でした。{r(104)}</p>'),
]

PL = f'''
<header class="page-head">
<p class="page-kicker"><b>04</b>Places</p>
<h1 class="page-title">故郷とゆかりの地</h1>
<p class="page-lead">ベネズエラのバレンシアで生まれ、ドミニカ共和国でプロ生活を始め、アメリカの小さな町を渡り歩いてメジャーへ。センザテーラ投手の歩みを、土地ごとにたどります。</p>
</header>

<ol class="route" aria-label="ゆかりの地（年代順）">
{''.join('<li><a href="#%s"><b>%s</b>%s</a></li>' % (pid, nm, yr) for pid, nm, yr in [("valencia","バレンシア","1995"),("dominican","ドミニカ共和国","2012"),("pasco","パスコ","2013"),("asheville","アッシュビル","2014"),("modesto","モデスト","2015"),("hartford","ハートフォード","2016"),("milwaukee","ミルウォーキー","2017・2026"),("denver","デンバー","2017〜"),("albuquerque","アルバカーキ","2017〜"),("detroit","デトロイト","2022"),("miami","マイアミ","2026"),("stpete","セントピーターズバーグ","2026")])}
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
