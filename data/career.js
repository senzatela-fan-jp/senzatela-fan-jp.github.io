/*
 * メジャー全シーズンの年度別成績・先発/救援別・球種別データ（グラフ用）
 * tools/build_career.py が自動で作るファイルです（直接編集しないでください）。
 */
window.SITE_DATA = window.SITE_DATA || {};
window.SITE_DATA.career = {
 "seasons": [
  {
   "year": 2017,
   "team": "COL",
   "G": 36,
   "GS": 20,
   "W": 10,
   "L": 5,
   "SV": 0,
   "IP": "134.2",
   "ER": 70,
   "SO": 102,
   "BB": 47,
   "BF": 564,
   "HR": 18,
   "H": 128,
   "ERA": "4.68",
   "K9": "6.82",
   "BB9": "3.14"
  },
  {
   "year": 2018,
   "team": "COL",
   "G": 23,
   "GS": 13,
   "W": 6,
   "L": 6,
   "SV": 0,
   "IP": "90.1",
   "ER": 44,
   "SO": 69,
   "BB": 30,
   "BF": 390,
   "HR": 10,
   "H": 94,
   "ERA": "4.38",
   "K9": "6.87",
   "BB9": "2.99"
  },
  {
   "year": 2019,
   "team": "COL",
   "G": 25,
   "GS": 25,
   "W": 11,
   "L": 11,
   "SV": 0,
   "IP": "124.2",
   "ER": 93,
   "SO": 76,
   "BB": 57,
   "BF": 582,
   "HR": 19,
   "H": 161,
   "ERA": "6.71",
   "K9": "5.49",
   "BB9": "4.11"
  },
  {
   "year": 2020,
   "team": "COL",
   "G": 12,
   "GS": 12,
   "W": 5,
   "L": 3,
   "SV": 0,
   "IP": "73.1",
   "ER": 28,
   "SO": 41,
   "BB": 18,
   "BF": 303,
   "HR": 9,
   "H": 71,
   "ERA": "3.44",
   "K9": "5.03",
   "BB9": "2.21"
  },
  {
   "year": 2021,
   "team": "COL",
   "G": 28,
   "GS": 28,
   "W": 4,
   "L": 10,
   "SV": 0,
   "IP": "156.2",
   "ER": 77,
   "SO": 105,
   "BB": 32,
   "BF": 670,
   "HR": 12,
   "H": 178,
   "ERA": "4.42",
   "K9": "6.03",
   "BB9": "1.84"
  },
  {
   "year": 2022,
   "team": "COL",
   "G": 19,
   "GS": 19,
   "W": 3,
   "L": 7,
   "SV": 0,
   "IP": "92.1",
   "ER": 52,
   "SO": 54,
   "BB": 23,
   "BF": 413,
   "HR": 9,
   "H": 133,
   "ERA": "5.07",
   "K9": "5.26",
   "BB9": "2.24"
  },
  {
   "year": 2023,
   "team": "COL",
   "G": 2,
   "GS": 2,
   "W": 0,
   "L": 1,
   "SV": 0,
   "IP": "7.2",
   "ER": 4,
   "SO": 4,
   "BB": 2,
   "BF": 30,
   "HR": 3,
   "H": 7,
   "ERA": "4.70",
   "K9": "4.70",
   "BB9": "2.35"
  },
  {
   "year": 2024,
   "team": "COL",
   "G": 3,
   "GS": 3,
   "W": 0,
   "L": 1,
   "SV": 0,
   "IP": "12.1",
   "ER": 9,
   "SO": 7,
   "BB": 8,
   "BF": 54,
   "HR": 3,
   "H": 15,
   "ERA": "6.57",
   "K9": "5.11",
   "BB9": "5.84"
  },
  {
   "year": 2025,
   "team": "COL",
   "G": 30,
   "GS": 23,
   "W": 4,
   "L": 15,
   "SV": 0,
   "IP": "130.0",
   "ER": 96,
   "SO": 73,
   "BB": 47,
   "BF": 618,
   "HR": 22,
   "H": 192,
   "ERA": "6.65",
   "K9": "5.05",
   "BB9": "3.25"
  },
  {
   "year": 2026,
   "team": "COL+MIL",
   "G": 57,
   "GS": 0,
   "W": 11,
   "L": 5,
   "SV": 4,
   "IP": "73.1",
   "ER": 33,
   "SO": 60,
   "BB": 26,
   "BF": 311,
   "HR": 6,
   "H": 73,
   "ERA": "4.05",
   "K9": "7.36",
   "BB9": "3.19"
  }
 ],
 "roles": [
  {
   "role": "先発",
   "from": 2017,
   "to": 2025,
   "G": 145,
   "IP": "759.0",
   "ERA": 5.29,
   "WHIP": 1.53,
   "Kpct": 14.3,
   "BBpct": 7.2,
   "HR9": 1.19
  },
  {
   "role": "救援",
   "from": 2017,
   "to": 2018,
   "G": 26,
   "IP": "41.0",
   "ERA": 4.39,
   "WHIP": 1.22,
   "Kpct": 21.4,
   "BBpct": 8.1,
   "HR9": 0.44
  },
  {
   "role": "救援",
   "from": 2025,
   "to": 2026,
   "G": 64,
   "IP": "95.1",
   "ERA": 3.78,
   "WHIP": 1.38,
   "Kpct": 18.0,
   "BBpct": 8.5,
   "HR9": 0.85
  }
 ],
 "arsenal": {
  "2017": [
   {
    "code": "FF",
    "pitch": "4シーム",
    "usage": 72.1,
    "velo": 94.3
   },
   {
    "code": "SL",
    "pitch": "スライダー",
    "usage": 22.1,
    "velo": 82.8
   },
   {
    "code": "CH",
    "pitch": "チェンジアップ",
    "usage": 2.7,
    "velo": 85.1
   },
   {
    "code": "CU",
    "pitch": "カーブ",
    "usage": 3.1,
    "velo": 77.6
   }
  ],
  "2018": [
   {
    "code": "FF",
    "pitch": "4シーム",
    "usage": 64.1,
    "velo": 93.6
   },
   {
    "code": "SL",
    "pitch": "スライダー",
    "usage": 18.1,
    "velo": 83.0
   },
   {
    "code": "CH",
    "pitch": "チェンジアップ",
    "usage": 8.7,
    "velo": 86.6
   },
   {
    "code": "CU",
    "pitch": "カーブ",
    "usage": 9.1,
    "velo": 78.2
   }
  ],
  "2019": [
   {
    "code": "FF",
    "pitch": "4シーム",
    "usage": 61.9,
    "velo": 93.7
   },
   {
    "code": "SL",
    "pitch": "スライダー",
    "usage": 19.5,
    "velo": 84.4
   },
   {
    "code": "CH",
    "pitch": "チェンジアップ",
    "usage": 8.0,
    "velo": 87.0
   },
   {
    "code": "CU",
    "pitch": "カーブ",
    "usage": 10.6,
    "velo": 78.8
   }
  ],
  "2020": [
   {
    "code": "FF",
    "pitch": "4シーム",
    "usage": 55.9,
    "velo": 94.3
   },
   {
    "code": "SL",
    "pitch": "スライダー",
    "usage": 24.8,
    "velo": 86.4
   },
   {
    "code": "CH",
    "pitch": "チェンジアップ",
    "usage": 10.4,
    "velo": 86.4
   },
   {
    "code": "CU",
    "pitch": "カーブ",
    "usage": 8.9,
    "velo": 79.2
   }
  ],
  "2021": [
   {
    "code": "FF",
    "pitch": "4シーム",
    "usage": 54.6,
    "velo": 94.6
   },
   {
    "code": "SI",
    "pitch": "シンカー",
    "usage": 1.6,
    "velo": 94.3
   },
   {
    "code": "SL",
    "pitch": "スライダー",
    "usage": 31.9,
    "velo": 86.1
   },
   {
    "code": "CH",
    "pitch": "チェンジアップ",
    "usage": 6.2,
    "velo": 86.0
   },
   {
    "code": "CU",
    "pitch": "カーブ",
    "usage": 5.8,
    "velo": 77.8
   }
  ],
  "2022": [
   {
    "code": "FF",
    "pitch": "4シーム",
    "usage": 53.3,
    "velo": 94.3
   },
   {
    "code": "SI",
    "pitch": "シンカー",
    "usage": 5.8,
    "velo": 92.6
   },
   {
    "code": "SL",
    "pitch": "スライダー",
    "usage": 27.1,
    "velo": 86.2
   },
   {
    "code": "CH",
    "pitch": "チェンジアップ",
    "usage": 7.4,
    "velo": 86.9
   },
   {
    "code": "CU",
    "pitch": "カーブ",
    "usage": 6.5,
    "velo": 78.2
   }
  ],
  "2023": [
   {
    "code": "FF",
    "pitch": "4シーム",
    "usage": 55.0,
    "velo": 94.0
   },
   {
    "code": "SL",
    "pitch": "スライダー",
    "usage": 27.5,
    "velo": 85.7
   },
   {
    "code": "CH",
    "pitch": "チェンジアップ",
    "usage": 15.8,
    "velo": 87.1
   },
   {
    "code": "CU",
    "pitch": "カーブ",
    "usage": 1.7,
    "velo": 78.9
   }
  ],
  "2024": [
   {
    "code": "FF",
    "pitch": "4シーム",
    "usage": 57.3,
    "velo": 94.7
   },
   {
    "code": "SI",
    "pitch": "シンカー",
    "usage": 1.4,
    "velo": 95.4
   },
   {
    "code": "SL",
    "pitch": "スライダー",
    "usage": 22.5,
    "velo": 86.6
   },
   {
    "code": "CH",
    "pitch": "チェンジアップ",
    "usage": 11.9,
    "velo": 87.1
   },
   {
    "code": "CU",
    "pitch": "カーブ",
    "usage": 6.9,
    "velo": 79.7
   }
  ],
  "2025": [
   {
    "code": "FF",
    "pitch": "4シーム",
    "usage": 56.9,
    "velo": 95.0
   },
   {
    "code": "SI",
    "pitch": "シンカー",
    "usage": 0.5,
    "velo": 92.2
   },
   {
    "code": "FC",
    "pitch": "カッター",
    "usage": 1.8,
    "velo": 91.2
   },
   {
    "code": "SL",
    "pitch": "スライダー",
    "usage": 18.0,
    "velo": 86.8
   },
   {
    "code": "CH",
    "pitch": "チェンジアップ",
    "usage": 7.9,
    "velo": 87.6
   },
   {
    "code": "CU",
    "pitch": "カーブ",
    "usage": 14.8,
    "velo": 80.4
   }
  ],
  "2026": [
   {
    "code": "FF",
    "pitch": "4シーム",
    "usage": 30.6,
    "velo": 97.3
   },
   {
    "code": "SI",
    "pitch": "シンカー",
    "usage": 21.0,
    "velo": 96.8
   },
   {
    "code": "FC",
    "pitch": "カッター",
    "usage": 33.6,
    "velo": 92.3
   },
   {
    "code": "SL",
    "pitch": "スライダー",
    "usage": 1.8,
    "velo": 86.3
   },
   {
    "code": "CH",
    "pitch": "チェンジアップ",
    "usage": 4.5,
    "velo": 90.8
   },
   {
    "code": "CU",
    "pitch": "カーブ",
    "usage": 8.5,
    "velo": 83.5
   }
  ]
 },
 "asOf": "2026-12-30",
 "arsenalAsOf": "2026-12-28",
 "sources": {
  "stats": {
   "label": "MLB Stats API（年度別・先発救援別、レギュラーシーズン）",
   "url": "https://statsapi.mlb.com/api/v1/people/622608/stats?stats=yearByYear&group=pitching&gameType=R"
  },
  "arsenal": {
   "label": "Baseball Savant Pitch Arsenals",
   "url": "https://baseballsavant.mlb.com/leaderboard/pitch-arsenals?year=2026&min=1&type=n_&hand="
  }
 }
};
