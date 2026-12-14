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
    'wp_valencia': ('https://en.wikipedia.org/wiki/Valencia,_Venezuela', 'Wikipedia英語版「Valencia, Venezuela」'),
    'wp_valencia_es': ('https://es.wikipedia.org/wiki/Valencia_(Venezuela)', 'Wikipedia スペイン語版「Valencia (Venezuela)」'),
    'wp_ven_food': ('https://en.wikipedia.org/wiki/Venezuelan_cuisine', 'Wikipedia英語版「Venezuelan cuisine」'),
    'wp_bocachica': ('https://en.wikipedia.org/wiki/Boca_Chica', 'Wikipedia英語版「Boca Chica」'),
    'wp_dr_food': ('https://en.wikipedia.org/wiki/Dominican_Republic_cuisine', 'Wikipedia英語版「Dominican Republic cuisine」'),
    'wp_asheville': ('https://en.wikipedia.org/wiki/Asheville,_North_Carolina', 'Wikipedia英語版「Asheville, North Carolina」'),
    'wp_denver': ('https://en.wikipedia.org/wiki/Denver', 'Wikipedia英語版「Denver」'),
    'wp_milwaukee': ('https://en.wikipedia.org/wiki/Milwaukee', 'Wikipedia英語版「Milwaukee」'),
    'wp_mke_culture': ('https://en.wikipedia.org/wiki/Culture_of_Milwaukee', 'Wikipedia英語版「Culture of Milwaukee」'),
    'wp_miami': ('https://en.wikipedia.org/wiki/Miami', 'Wikipedia英語版「Miami」'),
    'marquez_mlb': ('https://www.mlb.com/es/news/cuales-alturas-podria-alcanzar-marquez', 'MLB.com スペイン語版（2020年7月8日）'),
    'twip': ('https://www.purplerow.com/this-week-in-purple/80576/this-week-in-purple-two-pitchers-two-stories-one-vision', 'Purple Row（2026年2月21日）'),
    'wp_curd': ('https://en.wikipedia.org/wiki/Cheese_curd', 'Wikipedia英語版「Cheese curd」'),
    'wp_custard': ('https://en.wikipedia.org/wiki/Frozen_custard', 'Wikipedia英語版「Frozen custard」'),
    'wp_bb': ('https://en.wikipedia.org/wiki/Butter_burger', 'Wikipedia英語版「Butter burger」'),
    'wp_fishfry': ('https://en.wikipedia.org/wiki/Fish_fry', 'Wikipedia英語版「Fish fry」'),
    'wp_cubansw': ('https://en.wikipedia.org/wiki/Cuban_sandwich', 'Wikipedia英語版「Cuban sandwich」'),
    'wp_medianoche': ('https://en.wikipedia.org/wiki/Medianoche', 'Wikipedia英語版「Medianoche」'),
    'wp_cafecubano': ('https://en.wikipedia.org/wiki/Cuban_espresso', 'Wikipedia英語版「Cuban espresso」'),
    'wp_croqueta': ('https://en.wikipedia.org/wiki/Croquette', 'Wikipedia英語版「Croquette」'),
    'wp_rmo': ('https://en.wikipedia.org/wiki/Rocky_Mountain_oysters', 'Wikipedia英語版「Rocky Mountain oysters」'),
    'wp_denversw': ('https://en.wikipedia.org/wiki/Denver_sandwich', 'Wikipedia英語版「Denver sandwich」'),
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
{figs['Antonio_Senzatela_Colorad'].replace('photo photo-portrait', 'photo photo-portrait prose-photo').replace('メジャー1年目のセンザテーラ投手', 'メジャー1年目のセンザテーラ投手。この日の試合後、母への思いを語りました')}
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

<h3 class="sub-title" id="close-friends">仲のいい選手たち</h3>
<div class="friends">
<article class="friend">
<p class="friend-role">ロッキーズ時代の先輩・同郷の親友</p>
<h4>ヘルマン・マルケス投手</h4>
<p>同じベネズエラ出身の右腕。MLB.comスペイン語版によると、マルケス投手はチームで「同郷の後輩センザテーラ投手のよき指南役」として知られていました。2019年の終盤、軽いキャッチボールの中でセンザテーラ投手が投げたカーブを見て、「試合で使うべきだ」と勧めたのもマルケス投手です。このカーブは緩急をつける武器になりました。当時のバド・ブラック監督も「センザテーラとは、ここ数年で大きな絆を築いた」と話しています。{r("marquez_mlb")}</p>
<p>Purple Rowによると、2026年にマルケス投手がパドレスへ移ってからも二人は親しい友人で、そろってWBCのベネズエラ代表に選ばれました。{r("twip")}</p>
{q("今も連絡を取り合っていて、よく話しているし、今も友達です。彼が代表にいてくれて本当にうれしい。また一緒に話して、一緒にプレーできるから", "2026年2月、マルケス投手とのWBC代表入りについて", r("twip"), "We're still in touch. We're still talking, we're still friends")}
</article>
<article class="friend">
<p class="friend-role">マイナー時代から12年間の同僚</p>
<h4>カイル・フリーランド投手</h4>
<p>ロッキーズのマイナー時代から一緒に育った投手。2026年8月のトレードのあと、センザテーラ投手のことをこう話しました。{r(42, 97)}</p>
{q("兄弟の一人。僕たちはこの世界で一緒に成長してきた", "カイル・フリーランド投手", r(42, 97))}
</article>
<article class="friend">
<p class="friend-role">ブルワーズで再会したWBC優勝の仲間</p>
<h4>チョウリオ選手、コントレラス捕手、ゼルパ投手、コレドール・コーチ</h4>
<p>移籍先のブルワーズには、2026年3月のWBCで一緒に優勝したベネズエラの仲間が待っていました。トレードを知ったとき、同郷のネストル・コレドール・コーチには「おっ、勝てるチームに行くんだ」と話しています。{r(105)}外野手のジャクソン・チョウリオ選手は、新しい仲間をこう歓迎しました。</p>
{q("本当に素晴らしい人。投球でもクラブハウスでも、このチームにぴったりだと分かっていた", "ジャクソン・チョウリオ選手（ブルワーズ）", r("chourio"), "He's a tremendous person")}
</article>
</div>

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


def place(pid, years, name, sub, lead, facts, topics, tie, fig=''):
    """1つの土地のブロック。
    lead   : 冒頭の一文（どんな土地か）
    facts  : [(見出し, 内容), ...]  基本データの帯（数字は出典にある値だけ）
    topics : [(見出し, 英字ラベル, 本文HTML), ...]  気候・食べもの・文化と歴史・見どころ など
    tie    : センザテーラ投手との縁（段落HTML）"""
    dl = ''.join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k, v in facts)
    topics = [t for t in topics if 'pitems' not in t[2]] + [t for t in topics if 'pitems' in t[2]]  # 文章の欄を先に2列で、写真つきの欄はあとに全幅で
    tp = '\n'.join(f'<section class="place-topic{" place-topic-wide" if "pitems" in body else ""}"><h4><span>{en}</span>{h}</h4>\n{body}\n</section>' for h, en, body in topics)
    return f'''<article class="place" id="{pid}">
<p class="place-years">{years}</p>
<div class="place-body">
<h3>{name}<span>{sub}</span></h3>
<p class="place-feature">{lead}</p>
<dl class="place-facts">{dl}</dl>
{fig}
<div class="place-topics">
{tp}
</div>
<div class="place-tie">
<h4>センザテーラ投手との縁</h4>
{tie}
</div>
</div>
</article>'''


def ul(*items):
    return '<ul>' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>'


# 食べもの・見どころの写真。tools/source/commons_photos.json（Wikimedia Commons のファイル名 → 画像URL・撮影者・ライセンス）から作る。
# 写真を差し替えるときは、JSON にファイルを追加して、下の it() の第3引数のファイル名を変えるだけ。
CP = json.load(open(S + 'commons_photos.json', encoding='utf-8'))


def photo_credit(fname):
    c = CP[fname]
    who = (f'<a href="{c["author_url"]}">{c["author"]}</a>' if c['author_url'] else c['author']) if c['author'] else ''
    lic = 'パブリックドメイン' if c['license'].lower() in ('public domain', 'pd') else c['license']
    lic = f'<a href="{c["license_url"]}">{lic}</a>' if c['license_url'] else lic
    return f'Photo: {who + " / " if who else ""}{lic}（<a href="{c["page"]}">Wikimedia Commons</a>）'


def it(name, text, fname, alt=None):
    """写真つきの1項目。name=名前、text=説明（出典の※を含む）、fname=Commons のファイル名"""
    c = CP[fname]
    alt = alt or re.sub(r'<[^>]+>', '', name)
    return (f'<li class="pitem"><figure><img src="{c["thumb"]}" alt="{alt}" width="{c["w"]}" height="{c["h"]}" loading="lazy" decoding="async" referrerpolicy="no-referrer">'
            f'</figure><b>{name}</b><p>{text}</p><p class="credit">{photo_credit(fname)}</p></li>')


def items(*lis):
    return '<ul class="pitems">' + ''.join(lis) + '</ul>'


places = [
    place('valencia', '1995〜', 'バレンシア', 'ベネズエラ・カラボボ州',
          f'カラボボ州の州都で、ベネズエラで3番目に大きな都市。多くの工場や企業が集まり、「ベネズエラの工業首都」と呼ばれています。{r("wp_valencia_es")}',
          [('人口', '<b>148万4430</b>人<br>（2011年国勢調査）'), ('場所', '首都カラカスの西 約172km'), ('気候', 'サバナ気候（熱帯）'), ('創設', '<b>1555</b>年')],
          [('気候', 'Climate',
            f'<p>Wikipedia英語版によると、熱帯のサバナ気候です。5〜11月がはっきりした雨季で、12〜4月は雨の少ない乾季。一年を通して暖かい土地です。{r("wp_valencia")}スペイン語版では年平均気温を24℃としています。{r("wp_valencia_es")}</p>'),
           ('食べもの', 'Food',
            '<p>ベネズエラの代表的な料理です（Wikipedia英語版「Venezuelan cuisine」によると）。</p>'
            + items(it('アレパ', 'トウモロコシ粉で作る厚い円盤を焼くか揚げたもの。大きなものは具をはさんで一日中軽食として食べられ、一番人気はハムとチーズ。小さなものは毎食の付け合わせに', 'Arepitas Food Macro.jpg'),
                    it('パベジョン・クリオージョ', '国民食とされる一皿。白いご飯、ほぐした牛肉の煮込み、揚げた熟したバナナ、黒豆の煮込みを盛り合わせます', 'Pabellón Criollo Venezolano.jpg'),
                    it('アジャカ', 'クリスマスの料理。牛・豚・鶏肉にケッパー、レーズン、オリーブを合わせ、トウモロコシの生地で包みます（写真はハム入りのパンと一緒に）', 'Hallacas con pan de jamon, plato Venezuelano.jpg'),
                    it('カチャパ', 'トウモロコシのパンケーキ。フレッシュチーズなどをはさみます（写真は焼いているところ）', 'Cooking a cachapa.jpg'),
                    it('テケーニョ', f'白いチーズをパン生地で巻いて揚げたスティック{r("wp_ven_food")}', 'Tequeños vénézuéliens à Arepado (Lyon), avril 2019 (2).jpg'))),
           ('文化と歴史', 'History',
            f'<p>1555年に創設された古い町で、地元の人は「カラカスより8年早い」と誇りにしています。1821年6月24日には町の近くで「カラボボの戦い」があり、ベネズエラのスペインからの独立を決定づけました。{r("wp_valencia")}</p>'
            f'<p>いちばん人気のスポーツは野球。地元のプロ球団ナベガンテス・デル・マガジャネスは、もとは首都カラカスで生まれたチームです。{r("wp_valencia_es")}</p>'),
           ('見どころ', 'Sights',
            items(it('ボリバル広場', f'独立の英雄シモン・ボリバルの像をいただく記念柱が立つ中心の広場{r("wp_valencia")}', 'Plaza Bolívar de Valencia.jpg', 'ボリバル広場の記念柱'),
                  it('バレンシア湖', f'町の東の郊外にある、ベネズエラで2番目に大きな湖（写真は対岸のギグエから）{r("wp_valencia")}', 'Vista del lago de Valencia desde Güigüe.jpg'),
                  it('カラボボの戦場跡', f'町から約20km。独立戦争の決戦の地で、写真は記念のアーチ{r("wp_valencia_es")}', 'Arco de Carabobo.JPG', 'カラボボの記念アーチ'),
                  it('市立劇場', f'共和国時代を代表する建物の一つで、647席{r("wp_valencia_es")}', 'Teatro municipal de Valencia.jpg')))],
          f'<p>1995年1月21日に生まれた故郷です。フェリックス・ヘルナンデス投手やサルバドール・ペレス捕手の出身地でもあります。{r(4)}15歳のころは、ここで三塁を守る痩せた少年でした。{r(5)}</p>'
          f'<p>ウィンターリーグでは地元のマガジャネスに2015〜16年に一度だけ在籍し、5試合で1勝0敗、防御率2.82を記録しました。{r("milb", 102)}本人は今も「死ぬまでマガジャネスの男」と話しています。{r(13)}</p>',
          PHOTOS['valencia']),
    place('dominican', '2012〜13', 'ドミニカ共和国', 'ボカチカ',
          f'首都サントドミンゴの東約30kmにある、カリブ海の浜辺で知られる町です。多くの大リーグ球団が、若い選手を育てるアカデミーをドミニカ共和国に置いています。{r("wp_bocachica", "rox_academy")}',
          [('人口', '<b>16万7040</b>人<br>（2022年国勢調査・ボカチカ市）'), ('場所', 'サントドミンゴの東 約30km'), ('始まり', '<b>1779</b>年'), ('名物', '同じ名前の浜辺')],
          [('食べもの', 'Food',
            '<p>ドミニカ共和国の家庭の味です（Wikipedia英語版「Dominican Republic cuisine」によると）。</p>'
            + items(it('マング', '青いバナナをゆでてつぶしたもの。揚げたチーズやサラミ、目玉焼き、酢と油で炒めた赤玉ねぎを添えます。西アフリカの「フフ」にさかのぼる料理です（写真は大豆ミートを添えたもの）', 'Mangú with Veggie Meat.JPG'),
                    it('サンコーチョ', '7種類の肉を煮込んだスープで、国民的なスープとされます（写真は豚の背骨肉で作ったもの）', 'Sancocho de espinazo de cerdo.jpg'),
                    it('トストーネス', '青いバナナを揚げたもの。揚げ魚の付け合わせにも', 'Tostones.JPG'),
                    it('飲みもの', f'ラム酒、ビール（とくに「プレジデンテ」）、コーヒーなどが人気。写真は国じゅうで見かけるプレジデンテの広告{r("wp_dr_food")}', 'Presidente-Bier.jpg', 'プレジデンテ・ビールの広告'))
            + '<p>このほか、昔ながらの昼ごはん「ラ・バンデラ」には、肉の煮込み（カルネ・ギサダ）が欠かせません。</p>'),
           ('町の歴史', 'History',
            f'<p>1779年に「サン・ホセ・デ・ロス・リャノス」の名で始まった集落です。1900年代はじめに砂糖のプランテーションが開かれ、1926年に首都と結ぶ道路ができました。1940年代に海辺のホテルが建てられて保養地として栄え、1961年以降は誰でも訪れる人気の浜辺になりました。{r("wp_bocachica")}</p>'),
           ('野球の島', 'Baseball',
            f'<p>MLB.comによると、ロッキーズは2012年4月、ボカチカで中南米の活動の拠点となるアカデミーの建設を始めました。ドミニカン・サマーリーグのチームもここを本拠にしています。{r("rox_academy")}</p>')],
          f'<p>16歳で契約したあと、プロ生活が始まった場所です。中南米の若手選手が最初に経験するルーキー級のリーグで、2012年は62回2/3を投げて防御率0.72でした。{r(9, "milb")}</p>',
          PHOTOS['dominican']),
    place('asheville', '2014', 'アッシュビル', 'アメリカ・ノースカロライナ州',
          f'ブルーリッジ山脈の中、フレンチブロード川とスワナノア川が出合う所にある町です。ノースカロライナ州西部でいちばん人口の多い都市です。{r("wp_asheville")}',
          [('人口', '<b>9万4589</b>人<br>（2020年国勢調査）'), ('場所', 'ブルーリッジ山脈の中'), ('気候', '温暖湿潤気候（夏は涼しめ）'), ('市制', '<b>1797</b>年')],
          [('気候', 'Climate',
            f'<p>標高が高いため、同じ南東部のほかの地域より涼しい気候です。7月の平均気温は23.2℃で、32℃を超える日は年に平均9.4日ほど。1月の平均気温は2.8℃です。年間の降水量は約1260mmで、夏がやや多めです。{r("wp_asheville")}</p>'),
           ('文化', 'Culture',
            f'<p>町の工業地帯だった川沿いの「リバー・アーツ地区」には、1980年代から芸術家のアトリエが集まりました。アパラチア地方の伝統工芸を紹介するフォークアート・センターもあります。作家トマス・ウルフの生まれ故郷で、長編『天使よ故郷を見よ』の舞台になりました。ライブ音楽は観光の大きな柱です。{r("wp_asheville")}</p>'),
           ('町の歴史', 'History',
            f'<p>1797年に、州知事サミュエル・アッシュにちなんで「アッシュビル」と名づけられました。1880年10月に初めて鉄道が通りました。{r("wp_asheville")}</p>'),
           ('見どころ', 'Sights',
            items(it('ビルトモア・エステート', f'アメリカ最大の個人所有の邸宅{r("wp_asheville")}', 'Biltmore Estate, 2012.jpg'),
                  it('ブルーリッジ・パークウェイ', f'「アメリカで一番好きなドライブ道」と呼ばれる景観道路。写真は沿道のピスガ山{r("wp_asheville")}', 'Mount Pisgah, Blue Ridge Parkway, Mount Pisgah, NC - 53045268080.jpg', 'ブルーリッジ・パークウェイ沿いのピスガ山'),
                  it('グローブパーク・イン', f'アーツ・アンド・クラフツ運動を代表する建築のホテル{r("wp_asheville")}', 'The Omni Grove Park Inn, 2013.jpg'),
                  it('マコーミック・フィールド', f'1924年開場の、マイナーリーグで3番目に古い球場。2026年に「ホームトラスト・パーク」と改名{r("asheville_park")}', 'McCormick Field Asheville, NC.jpg')))],
          f'<p>A級アッシュビル・ツーリスツで15勝2敗。7月にはリーグの月間最優秀投手に選ばれ、チームはこの年リーグ優勝しました。{r(9, 1)}</p>',
          PHOTOS['asheville']),
    place('modesto', '2015', 'モデスト', 'アメリカ・カリフォルニア州',
          f'カリフォルニア州の内陸、豊かな農地が広がるセントラル・バレーの町で、スタニスラス郡の郡庁所在地です。州都サクラメントの南約109kmにあります。{r("modesto")}',
          [('人口', '<b>21万8069</b>人<br>（2022年推計）'), ('場所', 'サクラメントの南 約109km'), ('気候', '地中海性気候（夏は暑く乾燥）'), ('創設', '<b>1870</b>年')],
          [('気候', 'Climate',
            f'<p>夏は暑く乾燥し、冬は涼しくおだやかで、雨はほどほど。7月は日中35℃、夜は17℃ほどで、38℃を超える日が続くこともあります。{r("modesto")}</p>'),
           ('食と産業', 'Food',
            f'<p>周りには、アメリカで作られるいくつかの作物の大半を生み出す農地が広がっています。山のふもとのダムから引いた水で、野菜や果物、ナッツの木が育てられてきました。アメリカ最大の家族経営のワイナリー、ギャロ社の本拠地でもあります。{r("modesto")}</p>'),
           ('文化と歴史', 'History',
            f'<p>1870年、サクラメントとロサンゼルスを結ぶ鉄道の駅として生まれました。町の名はスペイン語で「控えめな」という意味です。ジョージ・ルーカス監督はこの町で生まれ育ち、1962年のモデストの若者を描いた映画『アメリカン・グラフィティ』を作りました。{r("modesto")}</p>'),
           ('見どころ', 'Sights',
            items(it('モデスト・アーチ', f'町の標語「水・富・満足・健康」を掲げた中心街のアーチ{r("modesto_arch")}', 'Modesto Arch.JPG'),
                  it('アメリカン・グラフィティ・フェスティバル', f'毎年6月に開かれる催し。映画に出てくる「クルージング」の舞台、10番・11番通りは「歴史的クルーズ・ルート」になっています{r("modesto")}', 'American Graffiti Festival Modesto, CA.jpg', 'フェスティバルに並ぶクラシックカー'),
                  it('マクヘンリー邸', f'修復された歴史的な邸宅{r("modesto")}', 'Mc Henry Mansion 01.JPG')))],
          f'<p>ブレイクの年。ハイA級モデスト・ナッツで防御率2.51のリーグ1位、カリフォルニアリーグ最優秀投手に選ばれました。「サイレント・アサシン」と呼ばれたのもこの町です。{r(10, 11)}</p>',
          ''),  # アーチの写真は見どころの欄で使うので、ここでは載せない
    place('denver', '2017〜2026', 'デンバー', 'アメリカ・コロラド州',
          f'コロラド州の州都で、ロッキー山脈のふもと、グレートプレーンズの西の端にある町です。公式の標高がちょうど1マイル（1609m）であることから「マイル・ハイ・シティ」と呼ばれます。{r("wp_denver")}',
          [('人口', '<b>71万5522</b>人<br>（2020年国勢調査）'), ('標高', '<b>1609</b>m（1マイル）'), ('気候', '半乾燥気候（湿度が低い）'), ('創設', '<b>1858</b>年')],
          [('気候', 'Climate',
            f'<p>湿度が低く、日照時間は年に約3100時間。四季がはっきりしていて、雨は4〜8月に多く降ります。7月の平均最高気温は32.2℃、12月は6.7℃。冬は雪と寒さの日と、暖かい風が吹くおだやかな日が入れ替わります。山のふもとにあるため、天気が急に変わることもあります。{r("wp_denver")}</p>'),
           ('食べもの', 'Food',
            f'<p>ロッキー・マウンテン・オイスター、ニジマス、デンバー・サンドイッチなどが知られています。地ビールの醸造所も多く、店内で造るレストランや、クアーズ社など見学できる大手の醸造所もあります。{r("wp_denver")}</p>'
            + items(it('ロッキー・マウンテン・オイスター', f'名前は「カキ」でも、実は牛の睾丸に粉をまぶして揚げた料理。前菜として出されることが多い一品です{r("wp_rmo")}', 'Rocky mountain oysters.jpg'),
                    it('デンバー・サンドイッチ', f'ハム・玉ねぎ・ピーマン入りの卵焼き（デンバー・オムレツ）をパンにはさんだもの{r("wp_denversw")}', 'Denver sandwich.jpg'))),
           ('文化と歴史', 'History',
            f'<p>1858年、ゴールドラッシュのさなかに、チェリー・クリークとサウスプラット川の合流点で生まれました。町の名は当時のカンザス準州知事ジェームズ・デンバーにちなみます。今は半径900kmの中で最大の都市圏で、美術館や舞台芸術の施設が集まる文化の中心です。{r("wp_denver")}</p>'),
           ('見どころ', 'Sights',
            items(it('レッドロックス野外劇場', f'赤い岩に囲まれた景色と音楽の歴史で知られる山の公園{r("wp_denver")}', 'Red Rocks Amphitheatre in February.JPG'),
                  it('ユニオン駅とロードー', f'ロードー（ロウワー・ダウンタウン）は、ユニオン駅を中心とした歴史ある人気の地区{r("wp_denver")}', 'Denver union station.jpg', 'デンバーのユニオン駅'),
                  it('デンバー美術館・自然科学博物館', f'写真は美術館{r("wp_denver")}', 'Denver Art Museum.JPG', 'デンバー美術館'),
                  it('クアーズ・フィールド', f'1995年開場{r("wp_denver")}。上段20列目だけ紫色の座席が海抜1マイルの高さを示します{r("coors")}', 'Coors field aerial 1.JPG', '上空から見たクアーズ・フィールド')))],
          f'<p>16歳から育ててくれたロッキーズの本拠地。空気が薄く打球がよく飛ぶため、MLB.comによると球場では2002年から、温度と湿度を一定に保つ保管庫（ヒュミドール）でボールを管理しています。{r("humidor")}この打者有利の球場で10年間投げ続けました。本人は「ここの人々が大好き」と話しています。{r(87)}トレードが決まった日には、球場の職員にまで別れのあいさつをして回ったそうです。{r(42)}</p>',
          PHOTOS['denver']),
    place('milwaukee', '2017・2026', 'ミルウォーキー', 'アメリカ・ウィスコンシン州',
          f'ミシガン湖の西岸、3つの川が合流する所にある町です。19世紀後半から20世紀はじめにかけて、ドイツ系アメリカ人の文化の中心として栄えました。{r("wp_milwaukee")}',
          [('人口', '<b>57万7222</b>人<br>（2020年国勢調査）'), ('場所', 'ミシガン湖の西岸'), ('気候', '大陸性気候（冬は雪が多い）'), ('市制', '<b>1846</b>年')],
          [('気候', 'Climate',
            f'<p>五大湖のそばで天気が変わりやすく、冬は寒くて雪が多く、夏は暑く湿気があります。いちばん暖かい7月の平均気温は22.9℃、いちばん寒い1月は-4.4℃です。{r("wp_milwaukee")}</p>'),
           ('食べもの', 'Food',
            items(it('チーズカード', f'牛乳が固まってできる、チーズのもとの小さなかたまり。そのまま軽食にするほか、ウィスコンシンでは衣をつけて揚げても食べます{r("wp_curd")}', 'Cheese Curds with scale measurement.png'),
                  it('フローズン・カスタード', f'卵黄を加えて作るアイスクリームの一種。ふつうのアイスより濃く、どっしりした口当たりです{r("wp_custard")}', 'Frozen Custard.jpg'),
                  it('バターバーガー', f'パティやバンズにバターをのせたハンバーガー。ウィスコンシン生まれといわれます{r("wp_bb")}', 'Butter burger.jpg'),
                  it('フィッシュフライ', f'魚のフライを囲む食事の集まり。金曜日の夜によく開かれます{r("wp_fishfry")}', 'Fried Fish and French Fries.jpg'))
            + f'<p>このほか、ソーセージやミルウォーキー風ピザも名物。日曜日はハム・アンド・ロール、大みそかはニシンの酢漬けという習慣もあります。{r("wp_milwaukee")}</p>'),
           ('文化と歴史', 'History',
            f'<p>1840〜50年代にドイツからの移民が多く移り住み、町が大きくなりました。ミラー、パブスト、シュリッツといった醸造会社でビールの町として全国に知られ、今もミラーのビールが造られています。{r("wp_milwaukee")}MLB.comによると、球団名の「ブルワーズ（醸造する人たち）」もこの歴史に由来します。{r("brewers_name")}毎年7月のドイツ・フェスト、10月のオクトーバーフェストのほか、ポーランド系の祭りもあります。{r("wp_mke_culture")}</p>'),
           ('見どころ', 'Sights',
            items(it('ミルウォーキー美術館', f'建築家サンティアゴ・カラトラバが手がけた湖畔の新館が目印{r("wp_milwaukee")}', 'Milwaukee Art Museum Quadracci Pavilion 2016.jpg'),
                  it('サマーフェスト', f'湖畔で毎年開かれる、世界最大級の音楽フェスティバル{r("wp_milwaukee")}', 'Summerfest 2025 24.jpg'),
                  it('ハーレーダビッドソン博物館', f'本社のある町に2008年に開館{r("wp_milwaukee")}', 'Harley-Davidson Museum 0057.jpg'),
                  it('ミルウォーキー・パブリック・マーケット', f'サードワード地区の屋内市場{r("wp_milwaukee")}', 'Milwaukee September 2023 022 (Milwaukee Public Market).jpg')))],
          f'<p>不思議な縁のある町です。<strong>メジャーデビューは2017年4月6日、このミルウォーキーでのブルワーズ戦</strong>でした。{r("statsapi")}それから9年後の2026年8月、トレードでブルワーズの一員になり、10月には球団初のワールドシリーズ制覇を経験しました。{r(3, 104)}</p>',
          PHOTOS['milwaukee']),
    place('miami', '2026年3月', 'マイアミ', 'アメリカ・フロリダ州',
          f'フロリダ半島の南東、ビスケーン湾に面した大都市です。西はエバーグレーズの湿原に接しています。中南米とのつながりが深く、スペイン語のメディアではアメリカで最も重要な町とされています。{r("wp_miami")}',
          [('人口', '<b>44万2241</b>人<br>（2020年国勢調査）'), ('場所', 'ビスケーン湾の岸'), ('気候', '熱帯モンスーン気候'), ('市制', '<b>1896</b>年')],
          [('気候', 'Climate',
            f'<p>沖合を流れる暖流メキシコ湾流のおかげで、一年中暖かい気候です。5〜10月は暑くて雨の多い季節で、毎日のように夕立があります。11〜4月は暖かく乾いた季節です。{r("wp_miami")}</p>'),
           ('食べもの', 'Food',
            f'<p>中南米やカリブ海の料理の影響が強く、アメリカ料理と合わさって「フロリビアン料理」と呼ばれる独自のスタイルが生まれました。次のような料理が町の名物です。{r("wp_miami")}</p>'
            + items(it('キューバン・サンドイッチ', f'ハム、ローストポーク、スイスチーズ、ピクルス、マスタードをキューバのパンにはさんだもの。フロリダのキューバ系移民の町で生まれ、マイアミにも広まりました{r("wp_cubansw")}', 'Tampa Cuban sandwich.jpg'),
                    it('メディアノーチェ', f'「真夜中」という意味の、キューバ生まれのサンドイッチ。キューバン・サンドイッチに近い具を、卵入りの甘いパンにはさみます{r("wp_medianoche")}', 'Sandwich de Medianoche.jpg'),
                    it('キューバ式エスプレッソ', f'砂糖を加えて甘くした、キューバ生まれのエスプレッソ。マイアミのキューバ系の人々の暮らしに欠かせない一杯です{r("wp_cafecubano")}', 'Cuban coffee- 2013-04-05 14-30.jpg'),
                    it('クロケタ', f'具をとろみのある生地でまとめ、衣をつけて揚げたコロッケ。スペイン料理でおなじみです{r("wp_croqueta")}', 'Croquetas Caseras (7068664101).jpg'))),
           ('文化と歴史', 'History',
            f'<p>1896年7月28日に市になったときの人口は300人ほど。アメリカの大都市で唯一、女性が創設した町とされます。1959年のキューバ革命のあと、多くのキューバの人々が移り住みました。{r("wp_miami")}</p>'),
           ('見どころ', 'Sights',
            items(it('リトル・ハバナ', f'キューバ系の人々の町。カジェ・オチョ・フェスティバルは1978年から続く全米最大のラテン音楽祭で、老舗レストラン「ベルサイユ」も有名。写真はドミノを楽しむ人が集まる公園{r("wp_miami")}', 'Little Havana Dominos Park.JPG', 'リトル・ハバナのドミノ公園'),
                  it('サウスビーチとアールデコ地区', f'マイアミビーチにある、歴史的な建物と浜辺の人気スポット。写真はオーシャン・ドライブ{r("wp_miami")}', 'Ocean drive day 2009j.JPG', 'サウスビーチのオーシャン・ドライブ'),
                  it('エバーグレーズ', f'フロリダ南部の大部分を占める熱帯の湿原{r("wp_miami")}', 'Sunset over the River of Grass, NPSphoto, G.Gardner (9255157507).jpg', 'エバーグレーズの夕暮れ'),
                  it('ローンデポ・パーク', f'リトル・ハバナにある開閉式屋根の球場。競技場オレンジボウルの跡地に建てられました{r("loandepot", "loandepot_ob")}', 'LOAN DEPOT PARK.jpg')))],
          f'<p>WBC2026でベネズエラ代表として投げた町。3月11日のドミニカ共和国戦にローンデポ・パークで登板し、3月17日の決勝では、ベネズエラがアメリカを破って初優勝しました。{r("wbc", 54)}</p>',
          PHOTOS['miami']),
]

PL = f'''
<header class="page-head">
<p class="page-kicker"><b>09</b>Places</p>
<h1 class="page-title">故郷とゆかりの地</h1>
<p class="page-lead">ベネズエラのバレンシアで生まれ、ドミニカ共和国でプロ生活を始め、アメリカの小さな町を渡り歩いてメジャーへ。センザテーラ投手の歩みに深く関わる7つの土地を、気候・食べもの・歴史・見どころとあわせて紹介します。旅の下調べにもどうぞ。</p>
</header>

<ol class="route" aria-label="ゆかりの地（年代順）">
{''.join('<li><a href="#%s"><b>%s</b>%s</a></li>' % (pid, nm, yr) for pid, nm, yr in [("valencia","バレンシア","1995"),("dominican","ドミニカ共和国","2012"),("asheville","アッシュビル","2014"),("modesto","モデスト","2015"),("denver","デンバー","2017〜"),("milwaukee","ミルウォーキー","2017・2026"),("miami","マイアミ","2026")])}
</ol>

<h2 class="section" id="places">土地ごとの物語</h2>
<div class="places">
{chr(10).join(places)}
</div>
<p class="note">町の人口・気候などのデータは、各項目の出典（おもにWikipedia）に載っている値です。調べた時期によって変わることがあります。写真はWikimedia Commonsのもので、撮影者とライセンスは各写真の下に記載しています。自宅など私生活に関わる場所は載せていません。</p>
'''
h, ver = head('places.html', '故郷とゆかりの地｜センザテーラ応援サイト（非公式）', 'アントニオ・センザテーラ投手の故郷バレンシアと、マイナー時代からメジャー、WBC、ワールドシリーズまでのゆかりの地を紹介（非公式ファンサイト）。', 'places')
open(ROOT + 'places.html', 'w', encoding='utf-8').write(h + PL + r.html() + '\n</main>\n<script src="assets/app.js?v=%s"></script>\n</body></html>\n' % ver)
print('ok')
