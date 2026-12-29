# センザテーラ応援サイト（非公式ファンサイト）

ミルウォーキー・ブルワーズのアントニオ・センザテーラ投手を応援する、日本語の**非公式**ファンサイトです。
**球団・MLB・選手本人とは一切関係ありません。** MLB・球団のロゴやワードマークは使っていません。ヘッダーとフッターに「非公式ファンサイト」と明記しています。

デザインは研究サイトや論文のような、簡素な体裁です。白地に黒い文字で、書体はウィキペディアと同じ指定で、端末に入っている標準のゴシック体（`sans-serif`）です。英語・スペイン語版の題と章見出しだけセリフ体（Georgia など）にします。Webフォントは読み込みません。章には CSS で番号をつけます。青は押せるものとグラフ、赤は負けだけに使います。色・書体・文字の大きさ・余白は `assets/style.css` の先頭の変数にまとめてあります。
写真は Wikimedia Commons の自由ライセンス画像を `assets/img/` に保存して配信しています。各写真の下に撮影者・ライセンス・Commons へのリンクを表示しています。

公開URL（GitHub Pages）: https://senzatela-fan-jp.github.io/

## ページ構成

| ファイル | 内容 | 作り方 |
| --- | --- | --- |
| `index.html` | トップ（名前と写真・今季成績・4シームの平均球速の推移・読みもの・プロフィール） | `data/stats.js` `data/career.js` から表示 |
| `biography.html` | 経歴（年表） | HTMLを直接編集 |
| `personality.html` | 人柄と素顔 | `tools/build_character_places.py` で生成 |
| `places.html` | 故郷とゆかりの地 | `tools/build_character_places.py` で生成 |
| `music.html` | 歴代の登場曲 | `tools/build_extras.py` で生成 |
| `gear.html` | 使ってきた道具 | `tools/build_extras.py` で生成 |
| `pitching.html` | 投球スタイル | HTMLを直接編集 |
| `pitching-science.html` | 投球の科学（Statcastのグラフ・360度の投球モーション） | `tools/build_science.py` で生成 |
| `stats.html` | 年度別成績（推移グラフ・先発と救援・球種と球速・メジャーとマイナーの表） | 表はHTMLを直接編集。グラフは `data/career.js` から表示 |
| `season-2017.html`〜`season-2026.html` | 年度別のページ | `tools/build_seasons.py` で生成 |
| `games.html` | 登板記録（直近10試合・メジャーの全登板の図・ポストシーズン） | `data/games.js` と `data/career.js`（全登板の図は `apps`）から表示 |
| `news.html` | ニュース・記事一覧 | `data/news.js` から表示 |
| `videos.html` | 動画（MLB公式ハイライト・YouTuber） | `data/videos.js` から表示 |
| `404.html` | 存在しないURLを開いたときのページ | HTMLを直接編集 |

ヘッダー・メニュー・フッターは `assets/app.js` が全ページ共通で差し込みます（メニューの項目は `NAV`）。

英語版は `en/`、スペイン語版は `es/` にあります。どちらも日本語のページから `tools/build_i18n.py` で自動で作るので、**直接編集しないでください**（下の「英語版・スペイン語版」を参照）。

## 更新のしかた

ふだんの更新は `data/` フォルダのファイルを書き換えるだけです。
GitHub 上でファイルを開き、鉛筆アイコン（Edit）から直接編集して保存（Commit）すれば、数分でサイトに反映されます。

| 更新したいもの | 編集するファイル |
| --- | --- |
| プロフィール（写真を含む）、今季成績、トップのひとこと（`highlight`） | `data/stats.js` |
| 登板記録・ポストシーズン | `data/games.js` |
| 年度別の推移グラフ・先発と救援の比較・球種と球速（トップと年度別成績ページ） | `data/career.js`（`tools/build_career.py` が作るので手で直さない） |
| ニュース | `data/news.js` |
| 動画 | `data/videos.js` |
| 360度の投球モーションの数値 | `data/motion.js` |

> **ブラウザに古い内容が残るとき**：各HTMLは `assets/app.js?v=20261210h` のように `?v=` 付きで読み込んでいます。
> 全HTMLの `?v=` の値を新しくしてください（例：`sed -i 's/?v=古い値/?v=新しい値/g' *.html`）。そのあと `python3 tools/build_seasons.py` を実行すると年度別ページにも反映されます。

### 成績と直近10登板（自動更新）

シーズン中（3〜10月）は GitHub Actions（`.github/workflows/update-stats.yml`）が毎日 `tools/update_stats.py` を動かし、
MLB Stats API から今季成績（`data/stats.js` の `season`）と直近10登板（`data/games.js` の `games`）を書き換えてコミットします。
数字が変わらない日は何もしません。手動で動かすときは GitHub の **Actions → 成績の自動更新 → Run workflow** から。

手元で確かめるとき：

```sh
python3 tools/update_stats.py --check   # 書き換えずに差分の有無だけ表示
python3 tools/update_stats.py           # 書き換える
```

ポストシーズンの登板（`data/games.js` の `postseason`）は自動更新の対象外です。下の形で手で追加してください。
トップページのポストシーズンの合計は、この一覧から自動で計算されます。

```js
{
  date: "2026-10-03",
  round: "NLDS第1戦",
  opponent: "SD",
  home: true,
  result: "○3-2",
  decision: null,
  IP: "0.2", H: 2, R: 0, ER: 0, HR: 0, BB: 1, SO: 0,
  pitches: 11,
  memo: "ひとこと",
  sources: [{ label: "MLB.com", url: "https://..." }]
},
```

分からない数字は `null` にすると「—」と表示されます。

### 360度の投球モーション（`data/motion.js`）

Baseball Savant の Pitcher Arm Angles リーダーボード（CSV）の年ごとの値を入れます。
`angle`（腕の角度）、`ballX` `ballZ`（ボールのリリース位置、フィート）、`shoulderX` `shoulderZ`（肩の位置）、`extension`、`ffVelo`。
新しい年を足すと、`assets/motion.js` の `years` に入っている年（いまは2021・2025・2026）だけがボタンに出ます。
体の動き（脚・胴体・グラブ側の腕・タイミング）は `assets/motion.js` の `buildKF` にある模式のキーフレームです。

### 出典の付け方

本文に出典リンクを直接置かず、`<sup class="ref"><a href="#ref-番号">※番号</a></sup>` の小さな番号を付け、
ページ末尾の「出典」一覧（`<li id="ref-番号">`）にまとめています。同じ出典には同じ番号を使ってください。

### ニュース・動画を追加する

`data/news.js` / `data/videos.js` の先頭にあるコメントに書き方があります。
動画は**実在を確認できたものだけ**を登録してください（「ここで再生」を押したときだけ YouTube 公式の埋め込みプレーヤーを読み込みます）。

## 作成用スクリプト（`tools/`）

| スクリプト | すること |
| --- | --- |
| `build_seasons.py` | 年度別ページ（`season-*.html`）を経歴・成績ページから作り直す |
| `build_science.py` | 投球の科学ページを作り直す。入力は `tools/source/`（Statcastの1球ごとのCSVを必要な列だけにしたもの、回転軸、映像リスト）。手で作った360度モーションの部分は `tools/source/science_motion_section.html` から差し込みます |
| `build_character_places.py` | 人柄・ゆかりの地ページを作り直す（経歴ページの出典を参照） |
| `build_extras.py` | 登場曲・道具ページを作り直す（写真は `tools/source/commons_photos.json`） |
| `build_i18n.py` | 英語版（`en/`）・スペイン語版（`es/`）と、JSで表示する部分の辞書（`data/i18n.en.js` `data/i18n.es.js`）を作り直す |
| `build_career.py` | `data/career.js` を作り直す。MLB Stats API（年度別成績・先発/救援別）と Baseball Savant（球種の割合と球速）から取得。取れなかった球種データは前回の値を残す。自動更新でも毎回実行 |
| `build_sitemap.py` | `sitemap.xml` を全ページ分（英語版・スペイン語版を含む）作り直す |
| `update_stats.py` | 成績と直近10登板を MLB Stats API から取り込む（自動更新で使用） |
| `check_links.py` | 外部リンクの切れを確かめる（毎週 GitHub Actions で実行。`.github/workflows/link-check.yml`） |

`tools/source/og.html` は、SNSで共有したときの画像（`assets/og.png`、1200×630）の元データです。

## 英語版・スペイン語版

日本語のページが元になっています。日本語のページや `data/*.js` を直したら、次の手順で翻訳版も直します。

1. `python3 tools/build_i18n.py --todo` を実行する。訳がない文は `tools/i18n/todo-en.txt` と `todo-es.txt` に書き出されます（訳がない部分は日本語のまま表示されます）。
2. 書き出された文の訳を `tools/i18n/en/*.txt`・`tools/i18n/es/*.txt` に、同じ形で追記する。

   ```
   === 1a2b3c4d5e
   ここに訳文
   ```

   `=== ` のあとの10文字は日本語の文から自動で決まる番号です。`{t1}…{/t1}` はリンクや太字、`[^3]` は出典の番号なので、訳文にもそのまま残してください。ページごとの未翻訳は `python3 tools/i18n/show.py en pitching.html` で、原文と訳の対照は `python3 tools/i18n/pair.py en pitching.html` で見られます。
3. もう一度 `python3 tools/build_i18n.py --todo` を実行し、「未翻訳 0 件」になれば完了です。

チーム名・日付・試合結果・球種割合などの決まった形の文は `tools/i18n_rules.py` が自動で訳します。成績の自動更新（GitHub Actions）でも `build_i18n.py` が動くので、新しい登板の記録は翻訳版にも反映されます。動かすには `pip install beautifulsoup4` が必要です。

## 手元で確認する

```sh
python3 -m http.server 8000
# ブラウザで http://localhost:8000/ を開く
```

## GitHub Pages での公開

**Settings → Pages** で、Source を「Deploy from a branch」、Branch を `main` / `/ (root)` にしています。
`_config.yml` で `tools/`・`README.md` などを公開対象から外しています（HTMLはそのまま配信されます）。

## 検索エンジン・SNS向け

- `sitemap.xml`：全ページの URL と最終更新日。ページを追加したら `python3 tools/build_sitemap.py` を実行してください。
- `robots.txt`：全ページ巡回可。sitemap.xml の場所を書いています。
- 各ページの `<head>` に canonical、OGP（共有時の画像 `assets/og.png`）、Google Search Console の確認用タグがあります（確認用タグは消さないでください）。

## 注意

- 成績・記事・動画・写真の権利はそれぞれの出典元・撮影者に帰属します。
- 正確な数字は公式の記録をご確認ください。
