/*
 * 投球モーションの模式アニメーション（pitching-science.html）用データ
 * ------------------------------------------------------------
 * 出典：Baseball Savant「Pitcher Arm Angles」リーダーボード（CSV）
 *   https://baseballsavant.mlb.com/leaderboard/pitcher-arm-angles
 * 単位はフィート。捕手から見た座標で、x は左右の位置（マイナス＝利き腕側。右投手なので三塁側）、
 * z は地面からの高さ。値はその年の全投球（ポストシーズン含む）の平均です。
 *   angle      : アームアングル（°）
 *   ballX/ballZ: リリースの瞬間のボールの位置
 *   shoulderX/shoulderZ: リリースの瞬間の投球側の肩の位置
 *   extension  : エクステンション（プレートからどれだけ前で離したか、フィート）
 *   ffVelo     : 4シームの平均球速（mph）
 *   rest       : true の年は、けがで投げていない期間が長い年（登板がごく少ない）。図の年の切り替えには出しません。
 * 新しい年を足すときは、同じ形で1行追加してください。
 */
window.SITE_DATA = window.SITE_DATA || {};
window.SITE_DATA.motionSource = "Baseball Savant（Pitcher Arm Angles）";
window.SITE_DATA.motionChecked = "2026-12-10";
window.SITE_DATA.motion = [
  {
    "year": 2020,
    "pitches": 640,
    "angle": 41.0,
    "ballX": -1.868,
    "ballZ": 5.93,
    "shoulderX": -0.096,
    "shoulderZ": 4.387,
    "extension": 6.18,
    "ffVelo": 94.3
  },
  {
    "year": 2021,
    "pitches": 2400,
    "angle": 44.5,
    "ballX": -1.86,
    "ballZ": 5.992,
    "shoulderX": -0.229,
    "shoulderZ": 4.387,
    "extension": 6.13,
    "ffVelo": 94.6
  },
  {
    "year": 2022,
    "pitches": 1521,
    "angle": 45.4,
    "ballX": -1.748,
    "ballZ": 6.115,
    "shoulderX": -0.136,
    "shoulderZ": 4.48,
    "extension": 6.01,
    "ffVelo": 94.3
  },
  {
    "year": 2023,
    "rest": true,
    "pitches": 120,
    "angle": 41.4,
    "ballX": -1.992,
    "ballZ": 6.009,
    "shoulderX": -0.222,
    "shoulderZ": 4.445,
    "extension": 6.1,
    "ffVelo": 94.0
  },
  {
    "year": 2024,
    "rest": true,
    "pitches": 218,
    "angle": 46.3,
    "ballX": -1.777,
    "ballZ": 6.164,
    "shoulderX": -0.151,
    "shoulderZ": 4.462,
    "extension": 6.0,
    "ffVelo": 94.7
  },
  {
    "year": 2025,
    "pitches": 2283,
    "angle": 42.9,
    "ballX": -1.953,
    "ballZ": 6.106,
    "shoulderX": -0.234,
    "shoulderZ": 4.509,
    "extension": 6.03,
    "ffVelo": 95.0
  },
  {
    "year": 2026,
    "pitches": 1234,
    "angle": 39.4,
    "ballX": -2.171,
    "ballZ": 5.875,
    "shoulderX": -0.352,
    "shoulderZ": 4.38,
    "extension": 6.23,
    "ffVelo": 97.3
  }
];
