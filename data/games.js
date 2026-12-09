/*
 * 試合ごとの登板記録（2026年レギュラーシーズン最後の10登板）
 * ------------------------------------------------------------
 * 1試合 = 1つの { ... }。配列のどこに足しても、表示は日付の新しい順に並びます。
 *
 *   date     : "YYYY-MM-DD"（現地日付）
 *   opponent : 相手球団の略称（例 "CIN"）
 *   home     : true = ホーム / false = ビジター（表示では「@」が付きます）
 *   result   : チームの勝敗とスコア 例 "○10-7"、"●8-12"、"○4-3(延長10回)"
 *   decision : 勝敗等 例 "勝(11-5)"、"敗(10-5)"、"セーブ(4)"、"ホールド"、"セーブ失敗"（なければ null →「—」）
 *   IP, H, R, ER, HR, BB, SO : 投球回・被安打・失点・自責点・被本塁打・与四球・奪三振
 *   pitches  : 球数
 *   ERA      : その試合終了時点の防御率（シーズン累計）
 */
window.SITE_DATA = window.SITE_DATA || {};

window.SITE_DATA.games = [
  {
    date: "2026-09-04",
    opponent: "CIN",
    home: false,
    result: "○10-7",
    decision: null,
    IP: "1.0", H: 2, R: 1, ER: 1, HR: 0, BB: 0, SO: 0,
    pitches: 15,
    ERA: "3.82"
  },
  {
    date: "2026-09-06",
    opponent: "CIN",
    home: false,
    result: "●8-12",
    decision: "敗(10-5)",
    IP: "0.2", H: 2, R: 3, ER: 3, HR: 0, BB: 2, SO: 1,
    pitches: 28,
    ERA: "4.19"
  },
  {
    date: "2026-09-08",
    opponent: "CHC",
    home: true,
    result: "○4-3(延長10回)",
    decision: null,
    IP: "1.0", H: 0, R: 0, ER: 0, HR: 0, BB: 0, SO: 0,
    pitches: 11,
    ERA: "4.12"
  },
  {
    date: "2026-09-12",
    opponent: "CIN",
    home: true,
    result: "○13-9",
    decision: null,
    IP: "1.0", H: 0, R: 0, ER: 0, HR: 0, BB: 0, SO: 1,
    pitches: 14,
    ERA: "4.06"
  },
  {
    date: "2026-09-13",
    opponent: "CIN",
    home: true,
    result: "●3-4",
    decision: "セーブ失敗",
    IP: "0.1", H: 2, R: 2, ER: 2, HR: 1, BB: 0, SO: 0,
    pitches: 8,
    ERA: "4.30"
  },
  {
    date: "2026-09-16",
    opponent: "PIT",
    home: false,
    result: "○5-4",
    decision: "勝(11-5)",
    IP: "0.2", H: 1, R: 0, ER: 0, HR: 0, BB: 0, SO: 2,
    pitches: 14,
    ERA: "4.26"
  },
  {
    date: "2026-09-18",
    opponent: "BAL",
    home: false,
    result: "○6-5(延長10回)",
    decision: null,
    IP: "1.0", H: 2, R: 0, ER: 0, HR: 0, BB: 0, SO: 0,
    pitches: 24,
    ERA: "4.20"
  },
  {
    date: "2026-09-20",
    opponent: "BAL",
    home: false,
    result: "○3-0",
    decision: null,
    IP: "0.2", H: 1, R: 0, ER: 0, HR: 0, BB: 0, SO: 0,
    pitches: 11,
    ERA: "4.16"
  },
  {
    date: "2026-09-24",
    opponent: "PHI",
    home: false,
    result: "○5-1",
    decision: "セーブ(4)",
    IP: "1.2", H: 0, R: 0, ER: 0, HR: 0, BB: 1, SO: 1,
    pitches: 19,
    ERA: "4.07"
  },
  {
    date: "2026-09-26",
    opponent: "STL",
    home: true,
    result: "○3-2",
    decision: "ホールド",
    IP: "0.1", H: 0, R: 0, ER: 0, HR: 0, BB: 0, SO: 1,
    pitches: 5,
    ERA: "4.05"
  }
];

/*
 * ポストシーズンの登板（2026年）
 * ------------------------------------------------------------
 * レギュラーシーズンと同じ書き方に加えて、
 *   round  : "NLDS第1戦" "ワールドシリーズ第3戦" など
 *   memo   : ひとこと
 *   sources: 出典 [{ label, url }, ...]
 * 各試合の数字は ESPN・FOX Sports のゲームログ（検索結果で確認）によります。
 * 確認できなかった数字は null（→「—」）にしています。
 */
window.SITE_DATA.postseason = [
  {
    date: "2026-10-03",
    round: "NLDS第1戦",
    opponent: "SD",
    home: true,
    result: "○3-2",
    decision: null,
    IP: "0.2", H: 2, R: 0, ER: 0, HR: 0, BB: 1, SO: 0,
    pitches: 11,
    memo: "先発ミジオロウスキーの後を継いだ救援5人で計5回無失点。7回にW.コントレラスの勝ち越し弾が出て勝利。",
    sources: [
      { label: "MLB.com", url: "https://www.mlb.com/news/brewers-win-nlds-game-1-2026" },
      { label: "FOX6", url: "https://fox6now.com/sports/brewers-score-nlds-saturday-100326" },
      { label: "Reviewing the Brew", url: "https://reviewingthebrew.com/winners-and-losers-from-games-1-and-2-of-brewers-padres-nlds-matchup-01m469axm0cj" }
    ]
  },
  {
    date: "2026-10-06",
    round: "NLDS第3戦",
    opponent: "SD",
    home: false,
    result: "●3-4",
    decision: null,
    IP: "1.0", H: 1, R: 1, ER: 0, HR: 0, BB: 0, SO: 1,
    pitches: 14,
    memo: "6回、ボガーツの生還が遊撃手プラットの送球エラーによるもので、自責点のつかない1失点。5回のクローネンワースの勝ち越しソロはロメロの被弾。NLDSは2登板で計1回2/3。リーグ優勝決定シリーズ（NLCS）では登板なし。",
    sources: [
      { label: "Yahoo Sports", url: "https://sports.yahoo.com/articles/brewers-vs-padres-live-updates-230056911.html" },
      { label: "MLB.com", url: "https://www.mlb.com/news/brewers-lose-game-3-of-2026-nlds" },
      { label: "FOX6", url: "https://www.fox6now.com/sports/brewers-padres-score-nlds-tuesday-100626" },
      { label: "Reviewing the Brew", url: "https://reviewingthebrew.com/3-underrated-brewers-who-could-emerge-as-x-factors-of-the-2026-world-series-01m5g3ry9wma" }
    ]
  },
  {
    date: "2026-10-26",
    round: "ワールドシリーズ第3戦",
    opponent: "TB",
    home: false,
    result: "○10-1",
    decision: null,
    IP: "2.0", H: 0, R: 0, ER: 0, HR: 0, BB: 0, SO: 1,
    pitches: 26,
    memo: "2イニングを無安打無失点。チームは3連勝で王手。",
    sources: [
      { label: "Baseball Almanac（ボックススコア）", url: "https://www.baseball-almanac.com/box-scores/boxscore.php?boxid=202610260TBR" },
      { label: "Yahoo Sports", url: "https://sports.yahoo.com/articles/antonio-senzatelas-stunning-turnaround-since-140005639.html" }
    ]
  },
  {
    date: "2026-10-27",
    round: "ワールドシリーズ第4戦",
    opponent: "TB",
    home: false,
    result: "●3-4(延長12回)",
    decision: null,
    IP: "0.2", H: 0, R: 1, ER: 0, HR: 0, BB: 1, SO: 1,
    pitches: 18,
    memo: "11回途中から登板し、ウォールズを三振、ディアスに四球でこの回を締める。12回裏は先頭カミネロが遊撃手の送球エラーで出塁したところで交代。その走者が還り、自責点のつかない1失点に。チームはサヨナラ負け。",
    sources: [
      { label: "Yahoo Sports", url: "https://sports.yahoo.com/articles/brewers-t-close-world-series-044236926.html" },
      { label: "Brewer Fanatic", url: "https://brewerfanatic.com/news-rumors/milwaukee-brewers/this-time-it-was-the-brewers-with-the-rare-miscues-costing-a-chance-to-sweep-the-world-series-r5192/" },
      { label: "MLB.com", url: "https://www.mlb.com/news/rays-win-world-series-game-4-2026" }
    ]
  }
];

// ポストシーズン通算（報道ベース）
window.SITE_DATA.postseasonSummary = {
  text: "4試合で自責点0。リーグ優勝決定シリーズ（NLCS）では登板がありませんでした。ブルワーズは第5戦でレイズを下し、球団史上初のワールドシリーズ制覇（4勝1敗）を果たしました。",
  sources: [
    { label: "ESPN 2026年ゲームログ（ポストシーズンの各試合の数字）", url: "https://www.espn.com/mlb/player/gamelog/_/id/33750/antonio-senzatela" },
    { label: "FOX Sports ゲームログ", url: "https://www.foxsports.com/mlb/antonio-senzatela-player-game-log" },
    { label: "Yahoo Sports（SI）", url: "https://sports.yahoo.com/articles/antonio-senzatelas-stunning-turnaround-since-140005639.html" },
    { label: "MiLB.com", url: "https://www.milb.com/spokane/news/antonio-senzatela-wins-world-series-with-brewers" },
    { label: "Last Word on Sports", url: "https://lastwordonsports.com/baseball/2026/10/30/antonio-senzatela-title/" }
  ]
};

// 出典（このページの数字はすべてここから）
window.SITE_DATA.gameLogSource = {
  label: "Baseball-Reference 2026年ゲームログ",
  url: "https://www.baseball-reference.com/players/gl.fcgi?id=senzaan01&t=p&year=2026"
};

// 全試合の詳しい記録を確認できる外部ページ
window.SITE_DATA.gameLogLinks = [
  { label: "Baseball-Reference 2026年ゲームログ（全登板）", url: "https://www.baseball-reference.com/players/gl.fcgi?id=senzaan01&t=p&year=2026" },
  { label: "MLB.com 選手ページ（Game Log）", url: "https://www.mlb.com/player/antonio-senzatela-622608" },
  { label: "スポーツナビ 選手ページ（日本語）", url: "https://baseball.yahoo.co.jp/mlb/player/2100072/top" }
];

// 2026年の注目の登板（直近10試合より前。報道で確認できた項目のみ。null は未確認）
// date は表示用の文字列（日付が特定できないものもあるため）
window.SITE_DATA.notableGames = [
  {
    "date": "2026-03-29",
    "opponent": "MIA",
    "home": false,
    "result": "●3-4",
    "decision": "ホールド",
    "IP": "2.2",
    "H": 1,
    "R": 0,
    "SO": 3,
    "memo": "今季初登板。敵地マイアミで3イニング近いロングリリーフ。",
    "sources": [
      {
        "label": "MLB.com",
        "url": "https://www.mlb.com/news/antonio-senzatela-rockies-lose-opening-series-vs-marlins"
      },
      {
        "label": "MLB Stats API（試合別投球記録）",
        "url": "https://statsapi.mlb.com/api/v1/people/622608/stats?stats=gameLog&group=pitching&season=2026"
      }
    ],
    "ER": 0,
    "BB": 1,
    "pitches": 43
  },
  {
    "date": "2026-04-07",
    "opponent": "HOU",
    "home": true,
    "result": "○5-1",
    "decision": "セーブ(1)",
    "IP": "2.2",
    "H": 0,
    "R": 0,
    "SO": 3,
    "memo": "打者8人を完全に抑え、メジャー10年目で初セーブ。",
    "sources": [
      {
        "label": "CBS Sports",
        "url": "https://sportsfly.cbsistatic.com/fantasy/baseball/news/rockies-antonio-senzatela-records-first-career-save"
      },
      {
        "label": "MLB Stats API（試合別投球記録）",
        "url": "https://statsapi.mlb.com/api/v1/people/622608/stats?stats=gameLog&group=pitching&season=2026"
      }
    ],
    "ER": 0,
    "BB": 0,
    "pitches": 26
  },
  {
    "date": "2026-04-19",
    "opponent": "LAD",
    "home": true,
    "result": "○9-6",
    "decision": "勝(1-0)",
    "IP": "2.0",
    "H": 3,
    "R": 1,
    "SO": 2,
    "memo": "今季初失点を喫したが初勝利。試合後の時点で14回1/3・防御率0.63。",
    "sources": [
      {
        "label": "FantasyPros",
        "url": "https://www.fantasypros.com/mlb/news/581585/antonio-senzatela-picks-up-win-sunday-despite-allowing-first-run.php"
      },
      {
        "label": "MLB Stats API（試合別投球記録）",
        "url": "https://statsapi.mlb.com/api/v1/people/622608/stats?stats=gameLog&group=pitching&season=2026"
      }
    ],
    "ER": 1,
    "BB": 0,
    "pitches": 31
  },
  {
    "date": "2026-04-24",
    "opponent": "NYM",
    "home": false,
    "result": "○4-3",
    "decision": "セーブ(2)",
    "IP": "1.2",
    "H": 0,
    "R": 0,
    "SO": 1,
    "memo": "最後の5アウト。最後は98マイルで空振り三振。日本時間では25日の試合です。",
    "sources": [
      {
        "label": "MLB.com",
        "url": "https://www.mlb.com/rockies/news/michael-lorenzen-goes-7-innings-in-rockies-win-over-mets"
      },
      {
        "label": "FantasyPros",
        "url": "https://www.fantasypros.com/mlb/news/582452/antonio-senzatela-picks-up-second-save-season.php"
      },
      {
        "label": "MLB Stats API（試合別投球記録）",
        "url": "https://statsapi.mlb.com/api/v1/people/622608/stats?stats=gameLog&group=pitching&season=2026"
      }
    ],
    "ER": 0,
    "BB": 0,
    "pitches": 10
  },
  {
    "date": "2026-05-16",
    "opponent": "ARI",
    "home": true,
    "result": "○4-2",
    "decision": "セーブ(3)",
    "IP": "1.0",
    "H": 1,
    "R": 0,
    "SO": 1,
    "memo": "3度目のセーブ機会もすべて成功。この時点で28回1/3・防御率1.27。",
    "sources": [
      {
        "label": "CBS Sports",
        "url": "https://scoutfly.cbsistatic.com/fantasy/baseball/news/rockies-antonio-senzatela-notches-third-save/"
      },
      {
        "label": "MLB Stats API（試合別投球記録）",
        "url": "https://statsapi.mlb.com/api/v1/people/622608/stats?stats=gameLog&group=pitching&season=2026"
      }
    ],
    "ER": 0,
    "BB": 1,
    "pitches": 27
  },
  {
    "date": "2026-08-04",
    "opponent": "PIT",
    "home": true,
    "result": "○4-2",
    "decision": "ホールド",
    "IP": "1.0",
    "H": 0,
    "R": 0,
    "SO": 0,
    "memo": "ブルワーズ移籍後の初登板。シンカー中心で無失点。",
    "sources": [
      {
        "label": "MLB.com",
        "url": "https://www.mlb.com/brewers/news/dustin-may-joins-brewers-rotation-after-trade-deadline-move"
      },
      {
        "label": "CBS Sports",
        "url": "https://www.cbssports.com/mlb/gametracker/recap/MLB_20260804_PIT@MIL/"
      },
      {
        "label": "MLB Stats API（試合別投球記録）",
        "url": "https://statsapi.mlb.com/api/v1/people/622608/stats?stats=gameLog&group=pitching&season=2026"
      }
    ],
    "ER": 0,
    "BB": 1,
    "pitches": 16
  }
];
