/*
 * 投球モーションの模式アニメーション（360度回転）
 * data/motion.js の実測値（肩とボールのリリース位置、エクステンション）に合わせて、
 * 3Dの骨格モデルを動かし、好きな向きから見られるようにします。
 * 腕以外の体の動きはイメージ（模式）です。
 *
 * 座標（フィート）：x＝左右（捕手から見て右がプラス。右投手の利き腕側はマイナス）、
 *                   y＝本塁方向（投手板の前の縁が0）、z＝高さ
 */
(function () {
  "use strict";
  var D = (window.SITE_DATA || {}).motion;
  var root = document.getElementById("motion-box");
  if (!D || !root) return;

  // 表示する言葉（日本語ページはそのまま、英語・スペイン語ページは下の表で置き換え）
  var LANG = (document.documentElement.getAttribute("lang") || "ja").slice(0, 2);
  var MT = {
    en: {
      "本塁": "Home", "二塁側": "2B side", "一塁側": "1B side", "三塁側": "3B side",
      "捕手側から": "From the catcher", "捕手と三塁の間から": "Between catcher and 3B", "三塁側から": "From the 3B side",
      "三塁側の後ろから": "From behind, 3B side", "背中側（センター側）から": "From behind (center field)",
      "一塁側の後ろから": "From behind, 1B side", "一塁側から": "From the 1B side", "捕手と一塁の間から": "Between catcher and 1B",
      "{y}年：{a}°": "{y}: {a}°", "{y}年のリリース：高さ{h}": "{y} release: height {h}",
      "利き腕側へ{x}・投手板から{e}前": "{x} to the arm side · {e} in front of the rubber",
      "{y}年のリリース：腕の角度{a}°、ボールの高さ{h}、体の中心から利き腕側へ{x}。{v}見た模式アニメーション。":
        "{y} release: arm angle {a}°, ball height {h}, {x} to the arm side of the body's center. Schematic animation, viewed {v}.",
      "腕の角度": "Arm angle", "リリースの高さ": "Release height", "利き腕側への幅": "Arm-side distance", "肩の高さ": "Shoulder height",
      "エクステンション": "Extension", "4シーム平均": "Avg. 4-seam", "{y}年": "{y}",
      "捕手側": "Catcher", "背中側": "Behind", "一時停止": "Pause", "再生": "Play"
    },
    es: {
      "本塁": "Home", "二塁側": "Lado de 2B", "一塁側": "Lado de 1B", "三塁側": "Lado de 3B",
      "捕手側から": "Desde el receptor", "捕手と三塁の間から": "Entre receptor y 3B", "三塁側から": "Desde el lado de 3B",
      "三塁側の後ろから": "Desde atrás, lado de 3B", "背中側（センター側）から": "Desde atrás (jardín central)",
      "一塁側の後ろから": "Desde atrás, lado de 1B", "一塁側から": "Desde el lado de 1B", "捕手と一塁の間から": "Entre receptor y 1B",
      "{y}年：{a}°": "{y}: {a}°", "{y}年のリリース：高さ{h}": "Soltura {y}: altura {h}",
      "利き腕側へ{x}・投手板から{e}前": "{x} hacia el lado del brazo · {e} delante de la goma",
      "{y}年のリリース：腕の角度{a}°、ボールの高さ{h}、体の中心から利き腕側へ{x}。{v}見た模式アニメーション。":
        "Soltura {y}: ángulo del brazo {a}°, altura de la pelota {h}, {x} hacia el lado del brazo desde el centro del cuerpo. Animación esquemática, vista {v}.",
      "腕の角度": "Ángulo del brazo", "リリースの高さ": "Altura de soltura", "利き腕側への幅": "Distancia al lado del brazo", "肩の高さ": "Altura del hombro",
      "エクステンション": "Extensión", "4シーム平均": "Recta de 4 costuras (prom.)", "{y}年": "{y}",
      "捕手側": "Receptor", "背中側": "Atrás", "一時停止": "Pausa", "再生": "Reproducir"
    }
  }[LANG] || {};
  function M(k, v) {
    var s = Object.prototype.hasOwnProperty.call(MT, k) ? MT[k] : k;
    for (var n in v || {}) s = s.split("{" + n + "}").join(v[n]);
    return s;
  }

  var NS = "http://www.w3.org/2000/svg";
  var W = 520, H = 420, K = 40, GY = 372;     // 1フィート=40px、地面の基準線
  var C0 = [-0.2, 3.6, 0];                    // 回転の中心
  var view = { a: 0, e: 10 };                 // a: 方位（0=捕手側）、e: 見下ろす角度

  // ---------- 小さなベクトル計算 ----------
  function add(a, b) { return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]; }
  function sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
  function mul(a, k) { return [a[0] * k, a[1] * k, a[2] * k]; }
  function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
  function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }
  function len(a) { return Math.sqrt(dot(a, a)); }
  function norm(a) { var l = len(a) || 1; return mul(a, 1 / l); }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function lp(p, q, t) { return [lerp(p[0], q[0], t), lerp(p[1], q[1], t), lerp(p[2], q[2], t)]; }
  function ease(t) { return t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2; }
  function clamp(t) { return Math.max(0, Math.min(1, t)); }
  function seg(t, a, b) { return clamp((t - a) / (b - a)); }
  function fmtCm(ft) { return Math.round(ft * 30.48) + "cm"; }

  // ---------- 投影 ----------
  function proj(p) {
    var a = view.a * Math.PI / 180, e = view.e * Math.PI / 180;
    var q = sub(p, C0);
    var r = [Math.cos(a), Math.sin(a), 0], d = [-Math.sin(a), Math.cos(a), 0];
    var depth = dot(q, d);
    return [W / 2 + dot(q, r) * K, GY - (q[2] * Math.cos(e) - depth * Math.sin(e)) * K, depth];
  }

  var byYear = {};
  D.forEach(function (d) { byYear[d.year] = d; });
  var years = [2021, 2025, 2026].filter(function (y) { return byYear[y]; });
  var current = years[years.length - 1];

  // ---------- SVG ----------
  var stage = root.querySelector(".motion-stage");
  var svg = document.createElementNS(NS, "svg");
  svg.setAttribute("viewBox", "0 0 " + W + " " + H);
  svg.setAttribute("class", "motion-svg");
  svg.setAttribute("role", "img");
  stage.appendChild(svg);
  function el(name, attrs, parent) {
    var e = document.createElementNS(NS, name);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    (parent || svg).appendChild(e);
    return e;
  }
  var title = el("title", {});
  var gGround = el("g", { "class": "m-ground" });
  var shadow = el("path", { "class": "m-shadow" });
  var gGhost = el("g", { "class": "m-ghosts" });
  var gGuide = el("g", { "class": "m-guide" });
  var gBody = el("g", { "class": "m-body" });
  var trail = el("path", { "class": "m-trail" });
  var ball = el("circle", { r: 5, "class": "m-ball" });
  var flash = el("circle", { r: 10, "class": "m-flash" });
  var label = el("g", { "class": "m-label" });
  var lbl1 = el("text", { x: 16, y: 24 }, label);
  var lbl2 = el("text", { x: 16, y: 42 }, label);
  var lblView = el("text", { x: W - 16, y: 24, "text-anchor": "end", "class": "m-view" }, label);

  // ---------- 骨格の長さ（身長185cmの体格比） ----------
  var LEN = { upper: 1.13, fore: 1.32, gfore: 1.0, thigh: 1.49, shin: 1.42 };

  // 3Dの2本骨IK：根元 a から c へ、hint のある側に関節を曲げる
  function ik(a, c, l1, l2, hint) {
    var v = sub(c, a), d = len(v), u = mul(v, 1 / (d || 1));
    var maxd = l1 + l2 - 1e-3;
    if (d > maxd) { d = maxd; c = add(a, mul(u, d)); }
    var x = (l1 * l1 - l2 * l2 + d * d) / (2 * d);
    var h = Math.sqrt(Math.max(0, l1 * l1 - x * x));
    var w = sub(hint, a); w = sub(w, mul(u, dot(w, u)));
    if (len(w) < 1e-6) w = [0, 0, -1];
    w = norm(w);
    return { joint: add(add(a, mul(u, x)), mul(w, h)), end: c };
  }

  // ---------- キーフレーム（模式） ----------
  // 投球の流れ：セット → 脚上げ → 前へ移動 → 着地（腰が先に開き、肩はまだ閉じる）
  // → 腕がしなる（最大外旋）→ リリース（実測値）→ 減速 → 後ろ脚が前へ → 守備の構え
  // 各フィールドは3D座標。キーフレームの間はなめらかな曲線（エルミート補間）でつなぎ、途中で止まらないようにします。
  var FIELDS = ["P", "hu", "S", "G", "aT", "aG", "kT", "kG", "fT", "fG"];
  // 腕は関節の角度で動かす（手の位置を直接動かすと、肩や肘が人間には無理な向きに回ることがあるため）
  // [肩の挙上（0＝腕を下ろす・90＝真横・180＝真上）, 前後の振り（＋＝体の前・−＝背中側）, 肩の回旋（＋＝外旋：前腕が上・後ろへ倒れる）, 肘の曲げ（0＝まっすぐ）]
  // 投球動作の研究（Fleisig ほか）で示される典型的な角度をもとにした模式です。
  var ARMS = ["AT", "AG"];
  var TR = 0.64;                      // リリースの時刻（1周を1とした割合）
  var REL_BEND = 18;                  // リリースの瞬間に残すひじの曲がり（°）
  // 各局面の時刻。脚上げ・踏み込みはゆっくり、着地→最大外旋→リリース→減速は一気に進む
  // （実際の投球では着地からリリースまでが一瞬で終わるため。見やすさのため実際の比率より少し長めにしている）
  var TK = { set: 0.08, lift0: 0.17, peak: 0.31, drift: 0.44, swing: 0.52, plant: 0.585, mer: 0.623,
    rel: TR, pro: 0.652, decel: 0.676, swing2: 0.745, finish: 0.83 };
  function mixKF(a, b, k) { var o = {}; FIELDS.forEach(function (f) { o[f] = lp(a[f], b[f], k); }); return o; }
  function shoulders(M, u) { u = mul(norm(u), 0.62); return { S: sub(M, u), G: add(M, u) }; }

  function buildKF(d) {
    var ext = d.extension, B = [d.ballX, ext, d.ballZ];
    var set = {
      P: [0, 0.85, 3.1], hu: [0, 1, 0], S: [0, 0.23, 4.95], G: [0, 1.47, 4.95],
      aT: [0.05, 0.2, 0.28], aG: [0, 1.55, 0.28], kT: [-1, 0.2, 1.6], kG: [-1, 1.6, 1.6],
      fT: [-1, 0, 0], fG: [-1, 0.15, 0],
      hT: [-0.72, 0.82, 4.12], eT: [-0.3, 0.2, 3.5], hG: [-0.8, 0.95, 4.18], eG: [-0.3, 1.5, 3.5]
    };
    var lift0 = {
      P: [0.02, 0.82, 3.12], hu: [-0.08, 1, 0], S: [0.02, 0.2, 4.97], G: [-0.03, 1.44, 4.97],
      aT: set.aT, aG: [-0.4, 1.1, 1.05], kT: set.kT, kG: [-1.4, 0.9, 3.2],
      fT: set.fT, fG: [-0.8, 0.15, -0.5],
      hT: [-0.74, 0.8, 4.3], eT: [-0.3, 0.2, 3.65], hG: [-0.82, 0.93, 4.35], eG: [-0.3, 1.5, 3.65]
    };
    var m = shoulders([0.06, 0.78, 4.97], [-0.2, 1, 0]);
    var peak = {
      P: [0.06, 0.72, 3.15], hu: [-0.25, 1, 0], S: m.S, G: m.G,
      aT: set.aT, aG: [-0.75, 0.55, 2.3], kT: set.kT, kG: [-1.2, 0.25, 4.3],
      fT: set.fT, fG: [-0.55, 0.15, -0.8],
      hT: [-0.72, 0.72, 4.4], eT: [-0.25, 0.15, 3.75], hG: [-0.8, 0.86, 4.45], eG: [-0.25, 1.4, 3.75]
    };
    m = shoulders([0.0, 1.6, 4.72], [-0.05, 1, 0.08]);
    var drift = {
      P: [0.05, 1.7, 2.95], hu: [-0.1, 1, 0], S: m.S, G: m.G,
      aT: set.aT, aG: [-0.3, 3.3, 0.8], kT: [-1, 0.9, 1.5], kG: [-0.7, 3.0, 2.5],
      fT: set.fT, fG: [-0.45, 0.65, -0.6],
      hT: add(m.S, [-0.45, -0.7, -1.95]), eT: add(m.S, [-0.75, -0.45, -0.9]),
      hG: add(m.G, [-0.25, 1.25, 0.05]), eG: add(m.G, [-0.5, 0.6, -0.15])
    };
    m = shoulders([-0.05, 2.75, 4.25], [0.12, 1, 0.12]);
    var plant = {
      P: [0.1, 3.1, 2.45], hu: [0.6, 0.8, 0], S: m.S, G: m.G,
      aT: [-0.2, 1.0, 0.45], aG: [0.15, 5.2, 0.28], kT: [-0.9, 2.0, 0.9], kG: [-0.2, 5.0, 2.1],
      fT: [-0.9, 0.25, -0.4], fG: [-0.3, 1, 0],
      hT: add(m.S, [-0.4, -1.0, 1.25]), eT: add(m.S, [-0.3, -1.1, -0.05]),
      hG: add(m.G, [-0.25, 1.35, -0.3]), eG: add(m.G, [0.0, 0.8, 0.35])
    };
    var swing = mixKF(drift, plant, 0.55);
    // 腕はほぼ伸びたまま下から後ろへ振り上げる
    swing.hT = add(swing.S, [-0.75, -1.85, -0.55]); swing.eT = add(swing.S, [-0.6, -0.9, -0.75]);
    m = shoulders([0.06, 4.95, 4.4], [1, 0.25, -0.35]);   // 胸はほぼ本塁を向き、グラブ側の肩が下がり始める
    var elb = add(m.S, [-0.75, -0.7, 0.3]);
    var mer = {
      P: [0.25, 3.85, 2.62], hu: [0.9, 0.45, 0], S: m.S, G: m.G,
      aT: [-0.25, 1.9, 0.55], aG: plant.aG, kT: [-0.6, 2.9, 0.7], kG: [0.0, 5.6, 2.1],
      fT: [-0.5, 0.5, -0.7], fG: plant.fG,
      hT: add(elb, [0.1, -0.9, 0.75]), eT: elb,
      hG: add(m.G, [0.1, 0.85, -0.65]), eG: add(m.G, [0.45, 0.35, -0.3])
    };
    // 肩の奥行きは実測ではないので、肩から手までの距離がひじを REL_BEND° 曲げた腕の長さになる位置に置く
    // （肩の左右・高さとボールの位置は実測のまま）
    var cb = Math.cos(REL_BEND * Math.PI / 180);
    var reach2 = LEN.upper * LEN.upper + LEN.fore * LEN.fore + 2 * LEN.upper * LEN.fore * cb;
    var flat2 = Math.pow(d.ballX - d.shoulderX, 2) + Math.pow(d.ballZ - d.shoulderZ, 2);
    var S = [d.shoulderX, ext - Math.sqrt(Math.max(reach2 - flat2, 0.04)), d.shoulderZ];
    var G = add(S, mul(norm([1.2, 0.25, -0.62]), 1.24));
    // 胴体は肩の線と直角になるよう、グラブ側へ傾ける
    // （横から見て前へ約35°、捕手側から見てグラブ側へ約27°）
    var P = sub(lp(S, G, 0.5), mul(norm([0.62, 0.84, 1.2]), 1.88));

    var rel = {
      P: P, hu: [0.95, 0.3, 0], S: S, G: G,
      aT: [-0.3, 2.75, 0.62], aG: plant.aG, kT: [-0.5, 3.9, 0.6], kG: add(P, [0.0, 1.6, -0.9]),
      fT: [-0.2, 0.55, -0.8], fG: plant.fG,
      hT: B, eT: add(lp(S, B, 0.48), [0.05, -0.12, -0.1]),
      hG: add(G, [-0.35, 0.35, -0.8]), eG: add(G, [0.35, -0.25, -0.95])
    };
    var Sd = add(S, [0.45, 0.4, -0.55]), Gd = add(Sd, mul(norm([0.9, -0.35, -0.2]), 1.24));
    var decel = {
      P: add(P, [0.2, 0.3, -0.12]), hu: [1, 0.05, 0], S: Sd, G: Gd,
      aT: [-0.3, 3.6, 0.95], aG: plant.aG, kT: [-0.4, 4.6, 1.0], kG: rel.kG,
      fT: [0, 0.6, -0.8], fG: plant.fG,
      // 振り抜き：腕は伸びたまま体の前を横切り、グラブ側の腰の前へ（ひじは外向き）
      hT: add(Sd, [1.25, 1.0, -1.65]), eT: add(Sd, [0.35, 0.95, -0.35]),
      hG: add(Gd, [0.1, -0.45, -0.8]), eG: add(Gd, [0.5, -0.4, -0.6])
    };
    m = shoulders([-0.12, 5.5, 4.0], [1, -0.1, 0]);
    var finish = {
      P: [-0.15, 5.05, 2.55], hu: [1, -0.05, 0], S: m.S, G: m.G,
      aT: [-0.75, 4.95, 0.28], aG: plant.aG, kT: [-0.65, 6.2, 1.6], kG: [0.4, 6.2, 1.6],
      fT: [-0.2, 1, 0], fG: plant.fG,
      // 守備の構え：両手は体の前、腰の高さ。ひじは下向きに軽く曲げる
      hT: add(m.S, [0.4, 0.95, -1.05]), eT: add(m.S, [-0.05, 0.3, -1.0]),
      hG: add(m.G, [-0.3, 1.0, -0.9]), eG: add(m.G, [0.1, 0.35, -1.0])
    };
    // リリース直後：腕は前へ伸びながら下へ、体の前を横切り始める
    var pro = mixKF(rel, decel, 0.45);
    pro.hT = add(pro.S, [0.4, 1.7, -1.3]); pro.eT = add(pro.S, [-0.4, 0.95, -0.1]);
    var swing2 = mixKF(decel, finish, 0.5);
    swing2.aT = [-0.55, 4.55, 1.15]; swing2.kT = [-0.6, 5.6, 2.3]; swing2.fT = [-0.1, 1, -0.4];
    // 振り抜いた手はグラブ側のひざの外まで下がってから、構えに戻る
    swing2.hT = add(swing2.S, [1.45, 0.55, -1.85]); swing2.eT = add(swing2.S, [0.5, 0.75, -0.6]);
    var KFS = { set: set, lift0: lift0, peak: peak, drift: drift, swing: swing, plant: plant, mer: mer,
      rel: rel, pro: pro, decel: decel, swing2: swing2, finish: finish };
    var ORDER = [[0, "set"], [TK.set, "set"], [TK.lift0, "lift0"], [TK.peak, "peak"], [TK.drift, "drift"],
      [TK.swing, "swing"], [TK.plant, "plant"], [TK.mer, "mer"], [TR, "rel"], [TK.pro, "pro"], [TK.decel, "decel"],
      [TK.swing2, "swing2"], [TK.finish, "finish"], [0.9, "finish"]];
    // 腕の角度（投げる腕 AT・グラブ側 AG）
    var A = {
      set:    [[36, 0, -51, 128], [22, 62, -48, 108]],   // 胸の前で両手を合わせる
      lift0:  [[36, 0, -51, 129], [22, 62, -48, 110]],
      peak:   [[37, 0, -51, 130], [24, 60, -48, 112]],
      drift:  [[40, 0, -70, 25], [55, 20, -20, 55]],    // 手がグラブから離れ、下から後ろへ
      swing:  [[70, -45, -10, 70], [80, 12, -15, 40]],    // 腕を振り上げる／グラブ側の腕は本塁へ
      plant:  [[90, -22, 90, 95], [85, 18, -25, 50]],     // 着地：肘は肩の高さ、前腕は上へ
      mer:    [[88, 5, 180, 95], [65, 55, -40, 105]],     // 最大外旋：前腕が後ろへ倒れる
      rel:    [[95, 12, 85, 25], [55, 70, -40, 115]],     // リリース：肘はほぼ伸びる
      pro:    [[96, 35, -20, 3], [50, 75, -40, 115]],
      decel:  [[80, 72, 5, 28], [45, 80, -40, 110]],      // 振り抜き：腕は体の前を横切る
      swing2: [[58, 98, -25, 35], [40, 75, -40, 100]],
      finish: [[30, 62, -45, 80], [30, 58, -40, 85]]      // 守備の構え
    };
    // リリースの腕の角度は、その年の実測（肩とボールの位置）にいちばん近くなる組み合わせを探して決める
    (function () {
      var up = norm(sub(lp(rel.S, rel.G, 0.5), rel.P));
      var lat = norm(sub(sub(rel.S, rel.G), mul(up, dot(sub(rel.S, rel.G), up)))), front = cross(lat, up);
      var best = null;
      function tryA(a) {
        // 実測とのずれ＋典型的な角度（肩の挙上100°前後・肘はほぼ伸びる）からの離れ具合
        var e = len(sub(armFK(rel.S, lat, front, up, a, true, LEN.upper, LEN.fore).hand, B)) +
          0.0025 * (Math.abs(a[0] - 100) + 0.5 * Math.abs(a[1] - 10) + 0.3 * Math.abs(a[2] - 90) + 0.5 * Math.abs(a[3] - 22));
        if (!best || e < best[0]) best = [e, a];
      }
      var al, be, ga, th;
      for (al = 50; al <= 130; al += 5) for (be = -10; be <= 40; be += 5) for (ga = 40; ga <= 130; ga += 10) for (th = 15; th <= 35; th += 10) tryA([al, be, ga, th]);
      var c = best[1];
      for (al = c[0] - 4; al <= c[0] + 4; al += 1) for (be = c[1] - 4; be <= c[1] + 4; be += 1) for (ga = c[2] - 8; ga <= c[2] + 8; ga += 2) for (th = c[3] - 6; th <= c[3] + 6; th += 2) tryA([al, be, ga, th]);
      // 仕上げ：角度を少しずつ動かして、手を実測位置にぴったり合わせる
      var cur = best[1].slice(), fk = function (q) { return len(sub(armFK(rel.S, lat, front, up, q, true, LEN.upper, LEN.fore).hand, B)); };
      var ec = fk(cur);
      for (var stp = 1; stp > 0.004; stp /= 2) {
        for (var moved = true, n = 0; moved && n < 200; n++) {
          moved = false;
          for (var j = 0; j < 4; j++) for (var sg = -1; sg <= 1; sg += 2) {
            var q = cur.slice(); q[j] += sg * stp; var e = fk(q);
            if (e < ec - 1e-9) { cur = q; ec = e; moved = true; }
          }
        }
      }
      A.rel[0] = cur;
    })();
    var list = ORDER.map(function (k) {
      var o = {}, src = KFS[k[1]];
      FIELDS.forEach(function (f) { o[f] = src[f]; });
      var a = A[k[1]]; o.AT = a[0]; o.AG = a[1];
      return [k[0], o];
    });
    // 接線（速度）
    var tan = list.map(function (k, i) {
      var o = {};
      FIELDS.concat(ARMS).forEach(function (f) {
        var n = k[1][f].length, z = []; for (var j = 0; j < n; j++) z.push(0);
        if (i === 0 || i === list.length - 1) { o[f] = z; return; }
        var a = list[i - 1], c = list[i + 1];
        // 成分ごとに：前後で向きが変わる（そこが山や谷）か、片側で止まっているなら 0。
        // それ以外は前後の傾きの平均を、行き過ぎ（オーバーシュート）が出ない大きさまでに抑える
        o[f] = k[1][f].map(function (v, j) {
          var d0 = (v - a[1][f][j]) / (k[0] - a[0]), d1 = (c[1][f][j] - v) / (c[0] - k[0]);
          if (d0 * d1 <= 0) return 0;
          var m = (c[1][f][j] - a[1][f][j]) / (c[0] - a[0]), lim = 3 * Math.min(Math.abs(d0), Math.abs(d1));
          return Math.max(-lim, Math.min(lim, m));
        });
      });
      return o;
    });
    // 肩の内旋（腕を内側へひねる動き）はリリースまで加速を続ける
    // （そのままだと最大外旋とリリースの中ほどで速さが頭打ちになる）
    list.forEach(function (k, i) {
      if (k[0] !== TR) return;
      [2].forEach(function (j) { tan[i].AT[j] = 1.6 * (k[1].AT[j] - list[i - 1][1].AT[j]) / (k[0] - list[i - 1][0]); });
    });
    var KF = { list: list, tan: tan, B: B, D: [0, 0, 0] };
    // リリースの瞬間に手が実測のボール位置に来るよう、ずれ（D）をリリース前後だけ足す
    kfCache[d.year] = KF;
    KF.D = sub(B, pose(d, TR, true).handT);
    return KF;
  }
  var kfCache = {};
  function kfFor(d) { return kfCache[d.year] || (kfCache[d.year] = buildKF(d)); }

  function herm(p0, p1, m0, m1, dt, s) {
    var s2 = s * s, s3 = s2 * s;
    var h00 = 2 * s3 - 3 * s2 + 1, h10 = s3 - 2 * s2 + s, h01 = -2 * s3 + 3 * s2, h11 = s3 - s2;
    return p0.map(function (v, i) { return h00 * v + h10 * dt * m0[i] + h01 * p1[i] + h11 * dt * m1[i]; });
  }
  // ベクトル v を、a を b に重ねる最小の回転で回す
  function rotMin(a, b, v) {
    var ax = cross(a, b), sn = len(ax), cs = dot(a, b);
    if (sn < 1e-6) return cs > 0 ? v : mul(v, -1);
    var k = mul(ax, 1 / sn);
    return add(add(mul(v, cs), mul(cross(k, v), sn)), mul(k, dot(k, v) * (1 - cs)));
  }
  // 関節の角度から肘と手の位置を求める（順運動学）。right: 投げる腕なら true
  function armFK(Sh, lat, front, up, ang, right, l1, l2) {
    var r = Math.PI / 180, al = ang[0] * r, be = ang[1] * r, ga = ang[2] * r, th = ang[3] * r;
    var ua = norm(add(mul(add(mul(lat, Math.cos(be)), mul(front, Math.sin(be))), Math.sin(al)), mul(up, -Math.cos(al))));
    var r0 = norm(sub(rotMin(lat, ua, front), mul(ua, dot(rotMin(lat, ua, front), ua))));
    var r1 = right ? cross(r0, ua) : cross(ua, r0);
    var rg = add(mul(r0, Math.cos(ga)), mul(r1, Math.sin(ga)));
    var fd = add(mul(ua, Math.cos(th)), mul(rg, Math.sin(th)));
    var e = add(Sh, mul(ua, l1));
    return { elb: e, hand: add(e, mul(fd, l2)), ua: ua, rg: rg };
  }

  function pose(d, t, raw) {
    var K2 = kfFor(d), L = K2.list, p = {};
    var tt = Math.min(t, L[L.length - 1][0]), i = 0;
    while (i < L.length - 2 && tt > L[i + 1][0]) i++;
    var t0 = L[i][0], t1 = L[i + 1][0], dt = t1 - t0, s = dt > 0 ? clamp((tt - t0) / dt) : 0;
    FIELDS.concat(ARMS).forEach(function (f) { p[f] = herm(L[i][1][f], L[i + 1][1][f], K2.tan[i][f], K2.tan[i + 1][f], dt, s); });
    // 肩幅と腰の向きを保つ
    var M = lp(p.S, p.G, 0.5), u = norm(sub(p.G, p.S));
    var S = sub(M, mul(u, 0.62)), G = add(M, mul(u, 0.62));
    if (Math.abs(t - TR) < 1e-4) { S = p.S; G = p.G; }
    var fwd = norm([-u[1], u[0], 0]);
    var hu = norm([p.hu[0], p.hu[1], 0]);
    var hipT = add(p.P, mul(hu, -0.38)), hipG = add(p.P, mul(hu, 0.38));
    p.aT[2] = Math.max(p.aT[2], 0.26); p.aG[2] = Math.max(p.aG[2], 0.26);
    var lT = ik(hipT, p.aT, LEN.thigh, LEN.shin, p.kT);
    var lG = ik(hipG, p.aG, LEN.thigh, LEN.shin, p.kG);
    // 胴体の向き（右＝投げる腕の側、前＝胸の正面、上＝背骨）
    var up = norm(sub(lp(S, G, 0.5), p.P));
    var lat = norm(sub(sub(S, G), mul(up, dot(sub(S, G), up))));
    var front = cross(lat, up);
    p.AT[3] = Math.max(p.AT[3], 2);   // ひじは伸びきったところで止まる（逆には曲がらない）
    var fT = armFK(S, lat, front, up, p.AT, true, LEN.upper, LEN.fore);
    var fG = armFK(G, mul(lat, -1), front, up, p.AG, false, LEN.upper, LEN.gfore);
    // リリースの前後だけ、手を実測のボール位置へ寄せる（肘の向きは角度から求めた位置を手がかりにする）
    var w = raw ? 0 : Math.pow(Math.cos(Math.PI / 2 * clamp(t < TR ? (TR - t) / 0.075 : (t - TR) / 0.06)), 2);
    var hT = add(fT.hand, mul(K2.D, w));
    if (!raw && Math.abs(t - TR) < 1e-4) hT = K2.B;
    var aT = ik(S, hT, LEN.upper, LEN.fore, fT.elb);
    var aG = { joint: fG.elb, end: fG.hand };
    return {
      S: S, G: G, P: p.P, u: u, fwd: fwd, hu: hu, hipT: hipT, hipG: hipG,
      kneeT: lT.joint, ankT: lT.end, kneeG: lG.joint, ankG: lG.end, fT: norm(p.fT), fG: norm(p.fG),
      elbT: aT.joint, handT: aT.end, elbG: aG.joint, handG: aG.end, B: K2.B, D: K2.D, AT: p.AT, up: up, front: front, rgT: fT.rg, rgG: fG.rg
    };
  }

  // ---------- 描画の部品 ----------
  function circleD(c, r) {
    return "M" + (c[0] - r) + " " + c[1] + " a" + r + " " + r + " 0 1 0 " + 2 * r + " 0 a" + r + " " + r + " 0 1 0 " + (-2 * r) + " 0";
  }
  function capsule(P, Q, w1, w2) {
    var dx = Q[0] - P[0], dy = Q[1] - P[1], n = Math.hypot(dx, dy);
    var r1 = w1 * K / 2, r2 = w2 * K / 2;
    if (n < 0.5) return circleD(P, Math.max(r1, r2));
    var nx = -dy / n, ny = dx / n;
    var a1 = [P[0] + nx * r1, P[1] + ny * r1], a2 = [Q[0] + nx * r2, Q[1] + ny * r2];
    var b2 = [Q[0] - nx * r2, Q[1] - ny * r2], b1 = [P[0] - nx * r1, P[1] - ny * r1];
    return "M" + a1 + " L" + a2 + " A" + r2 + " " + r2 + " 0 0 0 " + b2 + " L" + b1 + " A" + r1 + " " + r1 + " 0 0 0 " + a1 + " Z";
  }
  function hull(pts) {
    pts = pts.slice().sort(function (a, b) { return a[0] - b[0] || a[1] - b[1]; });
    function cr(o, a, b) { return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); }
    var lo = [], hi = [], i, p;
    for (i = 0; i < pts.length; i++) { p = pts[i]; while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], p) <= 0) lo.pop(); lo.push(p); }
    for (i = pts.length - 1; i >= 0; i--) { p = pts[i]; while (hi.length >= 2 && cr(hi[hi.length - 2], hi[hi.length - 1], p) <= 0) hi.pop(); hi.push(p); }
    hi.pop(); lo.pop();
    return lo.concat(hi);
  }
  function smoothClosed(P) {
    var n = P.length, d = "";
    if (n < 3) return "";
    for (var i = 0; i < n; i++) {
      var b = P[(i + 1) % n], c = P[(i + 2) % n];
      var m1 = [(P[i][0] + b[0]) / 2, (P[i][1] + b[1]) / 2], m2 = [(b[0] + c[0]) / 2, (b[1] + c[1]) / 2];
      d += (i === 0 ? "M" + m1[0] + "," + m1[1] : "") + " Q" + b[0] + "," + b[1] + " " + m2[0] + "," + m2[1];
    }
    return d + " Z";
  }
  // 楕円体（中心と3つの軸）を投影した輪郭
  function blob(center, ax, ay, az, ra, rb, rc) {
    var pts = [];
    for (var i = 0; i < 12; i++) for (var j = 1; j < 6; j++) {
      var th = i / 12 * Math.PI * 2, ph = j / 6 * Math.PI;
      pts.push(proj(add(center, add(mul(ax, ra * Math.sin(ph) * Math.cos(th)),
        add(mul(ay, rb * Math.sin(ph) * Math.sin(th)), mul(az, rc * Math.cos(ph)))))));
    }
    pts.push(proj(add(center, mul(az, rc))), proj(add(center, mul(az, -rc))));
    var hp2 = hull(pts);
    return { d: smoothClosed(hp2), z: proj(center)[2], pts: hp2 };
  }

  // ---------- 1コマ描画 ----------
  var parts = [], trailCache = {};
  function camDir() { var a = view.a * Math.PI / 180; return [-Math.sin(a), Math.cos(a), 0]; }
  function item(cls, d, z) { parts.push({ z: z, html: '<path class="' + cls + '" d="' + d + '"/>' }); }
  function limb3(cls, a, b, w1, w2, bias) {
    var A = proj(a), B = proj(b);
    item(cls, capsule(A, B, w1, w2), (A[2] + B[2]) / 2 + (bias || 0));
  }
  function pts2d(list) { return list.map(function (p) { return p[0].toFixed(1) + "," + p[1].toFixed(1); }); }

  function drawGround() {
    gGround.innerHTML = "";
    var pts = [];
    for (var i = 0; i < 64; i++) {
      var th = i / 64 * Math.PI * 2;
      pts.push(proj([Math.cos(th) * 9, 1.5 + Math.sin(th) * 9, 0]));
    }
    el("path", { d: "M" + pts2d(pts).join(" L") + " Z", "class": "m-mound" }, gGround);
    var r = [[-1, -0.5, 0], [1, -0.5, 0], [1, 0, 0], [-1, 0, 0]].map(proj);
    el("path", { d: "M" + pts2d(r).join(" L") + " Z", "class": "m-rubber" }, gGround);
    var h1 = proj([0, 7.0, 0]), h2 = proj([0, 8.6, 0]);
    el("line", { x1: h1[0], y1: h1[1], x2: h2[0], y2: h2[1], "class": "m-home" }, gGround);
    // 球場の方角（地面に書いた文字）
    [[[C0[0], C0[1] + 5.7, 0], "本塁"], [[C0[0], C0[1] - 5.4, 0], "二塁側"],
     [[C0[0] + 5.3, C0[1], 0], "一塁側"], [[C0[0] - 5.3, C0[1], 0], "三塁側"]].forEach(function (g) {
      var q = proj(g[0]);
      if (q[0] < 24 || q[0] > W - 24 || q[1] > H - 4) return;
      el("text", { x: q[0], y: q[1] + 4, "text-anchor": "middle", "class": "m-dir" + (g[1] === "本塁" ? " is-home" : "") }, gGround).textContent = M(g[1]);
    });
  }

  function trailFor(d) {
    if (trailCache[d.year]) return trailCache[d.year];
    var out = [];
    for (var s = 0.40; s <= 0.745; s += 0.002) out.push([s, pose(d, s).handT]);
    return (trailCache[d.year] = out);
  }

  function draw(t) {
    var d = byYear[current];
    // 一周の最後はふっと消えて、セットの姿勢から再登場
    var fade = 1, tp = t;
    if (t > 0.9 && t <= 0.95) fade = 1 - seg(t, 0.9, 0.95);
    else if (t > 0.95) { fade = seg(t, 0.95, 1); tp = 0; }
    var b = pose(d, tp);
    // ほかの年のリリース位置はリリース前後だけはっきり見せる（体から離れて浮いて見えないように）
    gGhost.style.opacity = (0.15 + 0.85 * (1 - seg(Math.abs(tp - TR), 0.03, 0.09))).toFixed(2);
    parts = [];
    var cam = camDir(), f = b.fwd;
    var mid = lp(b.S, b.G, 0.5);
    var spine = norm(sub(mid, b.P));
    var side = norm(cross(f, spine));          // 胸の左方向（グラブ側）
    var pside = norm(sub(b.hu, mul(spine, dot(b.hu, spine))));
    var pf = norm(cross(spine, pside));         // 腰の正面
    var waist = lp(b.P, mid, 0.3);

    // 地面の影
    var sh = [];
    [b.P, b.ankT, b.ankG, add(b.ankT, mul(b.fT, 0.7)), add(b.ankG, mul(b.fG, 0.7))].forEach(function (c) {
      for (var i = 0; i < 10; i++) {
        var th = i / 10 * Math.PI * 2;
        sh.push(proj([c[0] + Math.cos(th) * 0.55, c[1] + Math.sin(th) * 0.4, 0]));
      }
    });
    shadow.setAttribute("d", smoothClosed(hull(sh)));
    shadow.style.opacity = fade;

    // ---- マネキン風の人形。手前ほど明るく、奥ほど暗く塗り、各部に輪郭線を付けて重なりを見分けやすくする ----
    var zc = proj(mid)[2];
    function lit(z) { return clamp((z - zc) / 1.4 * 0.5 + 0.5); }
    var C = {
      gray: function (z, dk) { return [216, 8, 56 + 24 * lit(z) - (dk || 0)]; },
      navy: function (z) { return [217, 48, 27 + 20 * lit(z)]; },
      skin: function (z) { return [26, 22, 60 + 18 * lit(z)]; },
      glove: function (z) { return [24, 30, 30 + 12 * lit(z)]; }
    };
    function hsl(c, dl) { return "hsl(" + c[0] + "," + c[1] + "%," + Math.max(5, c[2] + (dl || 0)).toFixed(1) + "%)"; }
    function shape(d, z, c, bias) {
      parts.push({ z: z + (bias || 0), html: '<path d="' + d + '" fill="' + hsl(c) + '" style="stroke:' + hsl(c, -20) + ';stroke-width:1.1;stroke-linejoin:round"/>' });
    }
    function seg3(a, c, w1, w2, col, bias) {
      var A = proj(a), Cc = proj(c), z = (A[2] + Cc[2]) / 2;
      shape(capsule(A, Cc, w1, w2), z, C[col || "gray"](z), bias);
      return [A, Cc];
    }
    function joint(p3, r, col, bias) {
      var q = proj(p3);
      shape(circleD(q, r * K), q[2], C[col || "gray"](q[2], 6), bias === undefined ? 0.004 : bias);
    }
    function perp(v, n) { var w = sub(v, mul(n, dot(v, n))); return len(w) < 1e-6 ? null : norm(w); }
    // 脚
    [[b.hipT, b.kneeT, b.ankT, b.fT], [b.hipG, b.kneeG, b.ankG, b.fG]].forEach(function (L) {
      seg3(L[0], L[1], 0.54, 0.38);
      seg3(L[1], L[2], 0.37, 0.24);
      joint(L[1], 0.19);
      var heel = add(add(L[2], mul(L[3], -0.16)), [0, 0, -0.14]);
      var toe = add(add(L[2], mul(L[3], 0.72)), [0, 0, -0.2]);
      var A = proj(heel), Cc = proj(toe), z = (A[2] + Cc[2]) / 2;
      shape(capsule(A, Cc, 0.3, 0.2), z, C.gray(z, 26));
    });
    // 骨盤・おなか・胸を別々に置き、腰と肩の向きの違い（ひねり）が見えるようにする
    var pv = blob(add(b.P, mul(spine, 0.1)), pside, pf, spine, 0.56, 0.4, 0.42);
    shape(pv.d, pv.z, C.gray(pv.z, 4));
    var cc = lp(waist, mid, 0.58);
    var ab = blob(lp(b.P, cc, 0.5), lp(pside, side, 0.5), lp(pf, f, 0.5), spine, 0.5, 0.36, 0.42);
    shape(ab.d, ab.z, C.gray(ab.z, 2));
    var ch = blob(cc, side, f, spine, 0.74, 0.44, 0.88);
    shape(ch.d, ch.z, C.gray(ch.z));
    var facing = dot(f, cam);
    // 胸側：ユニフォームの前立て（ボタンの線）。体の正面が見えるときだけ
    if (facing > 0.1) {
      var pl = [add(add(cc, mul(f, 0.43)), mul(spine, 0.62)), add(add(cc, mul(f, 0.45)), mul(spine, 0.1)), add(add(cc, mul(f, 0.4)), mul(spine, -0.55))].map(proj);
      parts.push({ z: ch.z + 0.03, html: '<path class="m-placket" d="M' + pts2d(pl).join(" L") + '" opacity="' + Math.min(1, (facing - 0.1) * 4).toFixed(2) + '"/>' });
    }
    // 背中側：背番号49（背中が見えるときだけ）
    if (facing < -0.12) {
      var bc = add(add(cc, mul(f, -0.45)), mul(spine, 0.1));
      var o = proj(bc), ex = sub(proj(add(bc, mul(side, -1))), o), ey = sub(proj(add(bc, mul(spine, -1))), o);
      parts.push({ z: ch.z + 0.03, html: '<text class="m-num" text-anchor="middle" font-size="0.56" y="0.2" transform="matrix(' +
        [ex[0], ex[1], ey[0], ey[1], o[0], o[1]].map(function (v) { return v.toFixed(2); }).join(" ") + ')" opacity="' +
        Math.min(1, (-facing - 0.12) * 4).toFixed(2) + '">49</text>' });
    }
    // 首・頭・帽子：つばの向きで顔の向きが分かる
    seg3(add(mid, mul(spine, 0.08)), add(mid, mul(spine, 0.42)), 0.27, 0.25);
    var hd = norm(sub([0, 1, -0.06], mul(spine, dot([0, 1, -0.06], spine))));
    var hs = norm(cross(hd, spine));
    var hc = add(mid, mul(spine, 0.74));
    var head = blob(hc, hs, hd, spine, 0.28, 0.31, 0.36);
    shape(head.d, head.z, C.skin(head.z));
    var nose = blob(add(add(hc, mul(hd, 0.3)), mul(spine, -0.06)), hs, hd, spine, 0.06, 0.08, 0.09);
    shape(nose.d, nose.z, C.skin(nose.z), 0.02);
    var cap = blob(add(hc, mul(spine, 0.12)), hs, hd, spine, 0.3, 0.33, 0.27);
    shape(cap.d, head.z, C.navy(cap.z), 0.01);
    var brim = blob(add(add(hc, mul(hd, 0.33)), mul(spine, 0.08)), hs, hd, spine, 0.25, 0.22, 0.035);
    shape(brim.d, brim.z, C.navy(brim.z - 0.4), 0.03);
    // 腕：肩（三角筋）・上腕・肘・前腕・手を順に描く
    function drawArm(Sh, E, H, col, isGlove) {
      var fd = norm(sub(H, E)), ua = norm(sub(E, Sh));
      var wr = lp(E, H, 0.66);
      joint(Sh, 0.22, col, 0.002);
      var up3 = seg3(Sh, E, 0.38, 0.28, col);
      joint(E, 0.15, col);
      var lo3 = seg3(E, wr, 0.28, 0.2, col);
      var segs = [[Sh, E, 0.38, 0.28], [E, wr, 0.28, 0.2]];
      if (isGlove) {
        // グラブ：手のひらほどの大きさの楕円の板
        var a2 = perp([0, 0, 1], fd) || perp([1, 0, 0], fd), a3 = cross(fd, a2);
        var gl = blob(add(wr, mul(fd, 0.3)), fd, a2, a3, 0.42, 0.3, 0.16);
        shape(gl.d, gl.z, C.glove(gl.z), 0.012);
        return { segs: segs, tip: add(wr, mul(fd, 0.3)) };
      }
      // 手：指先までの手のひらと親指
      var tip = add(H, mul(fd, 0.08));
      seg3(wr, tip, 0.22, 0.17, "skin", 0.01);
      var th = perp(mul(ua, -1), fd) || perp([0, 0, 1], fd);
      var tb = add(wr, mul(fd, 0.1));
      seg3(tb, add(tb, add(mul(fd, 0.12), mul(th, 0.15))), 0.09, 0.07, "skin", 0.012);
      segs.push([wr, tip, 0.22, 0.17]);
      return { segs: segs, tip: H };
    }
    drawArm(b.G, b.elbG, b.handG, "gray", true);
    var armT = drawArm(b.S, b.elbT, b.handT, "navy", false);
    var hp = proj(b.handT);

    // 投げる腕が体の後ろに隠れたときは、点線で輪郭を重ねて位置が分かるようにする
    var xr = [];
    function inside(q, poly) {
      var c = false;
      for (var i = 0, j = poly.length - 1; i < poly.length; j = i++) {
        if ((poly[i][1] > q[1]) !== (poly[j][1] > q[1]) && q[0] < (poly[j][0] - poly[i][0]) * (q[1] - poly[i][1]) / (poly[j][1] - poly[i][1]) + poly[i][0]) c = !c;
      }
      return c;
    }
    armT.segs.forEach(function (sgm) {
      var A = proj(sgm[0]), Bq = proj(sgm[1]), z = (A[2] + Bq[2]) / 2;
      if (z > ch.z - 0.05) return;
      var m2 = [(A[0] + Bq[0]) / 2, (A[1] + Bq[1]) / 2];
      if (!(inside(m2, ch.pts) || inside(A, ch.pts) || inside(Bq, ch.pts) || inside(m2, ab.pts))) return;
      xr.push('<path class="m-xray" d="' + capsule(A, Bq, sgm[2], sgm[3]) + '"/>');
    });

    parts.sort(function (a, c) { return a.z - c.z; });
    gBody.innerHTML = parts.map(function (p) { return p.html; }).join("") + xr.join("");
    gBody.style.opacity = fade;

    // 手の通り道
    var tr = t >= 0.4 && t <= 0.95 ? trailFor(d).filter(function (x) { return x[0] <= t; }) : [];
    trail.setAttribute("d", tr.length > 1 ? "M" + pts2d(tr.map(function (x) { return proj(x[1]); })).join(" L") : "");
    trail.style.opacity = fade;

    // ボール
    if (tp < TR) {
      ball.setAttribute("cx", hp[0]); ball.setAttribute("cy", hp[1]);
      ball.style.opacity = tp < TK.drift ? 0 : fade;  // 構えている間はグラブの中
    } else {
      var k = seg(t, TR, TR + 0.1), q = proj(add(b.B, [0, 16 * k, -1.4 * k]));
      ball.setAttribute("cx", q[0]); ball.setAttribute("cy", q[1]);
      ball.style.opacity = 1 - seg(t, TR + 0.07, TR + 0.11);
    }
    var rp = proj(b.B), fl = t >= TR - 0.005 && t < TR + 0.08 ? 1 - seg(t, TR - 0.005, TR + 0.08) : 0;
    flash.setAttribute("cx", rp[0]); flash.setAttribute("cy", rp[1]);
    flash.setAttribute("r", 8 + 18 * (1 - fl)); flash.style.opacity = fl;
  }

  function viewName(a) {
    a = ((a % 360) + 360) % 360;
    if (a < 23 || a >= 338) return M("捕手側から");
    if (a < 68) return M("捕手と三塁の間から");
    if (a < 113) return M("三塁側から");
    if (a < 158) return M("三塁側の後ろから");
    if (a < 203) return M("背中側（センター側）から");
    if (a < 248) return M("一塁側の後ろから");
    if (a < 293) return M("一塁側から");
    return M("捕手と一塁の間から");
  }

  function drawStatic() {
    var d = byYear[current];
    drawGround();
    // ほかの年のリリース時の腕
    gGhost.innerHTML = "";
    years.forEach(function (y) {
      if (y === current) return;
      var o = byYear[y], s = proj([o.shoulderX, o.extension - 0.35, o.shoulderZ]), bb = proj([o.ballX, o.extension, o.ballZ]);
      el("line", { x1: s[0], y1: s[1], x2: bb[0], y2: bb[1] }, gGhost);
      el("circle", { cx: bb[0], cy: bb[1], r: 4 }, gGhost);
      el("title", {}, gGhost).textContent = M("{y}年：{a}°", { y: y, a: o.angle.toFixed(1) });
    });
    // 腕の角度の補助線（捕手側・背中側から見たときだけ表示）
    gGuide.innerHTML = "";
    var a = view.a, front = a < 15 || a > 345, back = Math.abs(a - 180) < 15;
    if (front || back) {
      var S3 = [d.shoulderX, d.extension - 0.35, d.shoulderZ], B3 = [d.ballX, d.extension, d.ballZ];
      var S = proj(S3), B = proj(B3), dir = B[0] < S[0] ? -1 : 1;
      var R = 1.1 * K, ang = d.angle * Math.PI / 180;
      el("line", { x1: S[0], y1: S[1], x2: B[0] + (B[0] - S[0]) * 0.15, y2: B[1] + (B[1] - S[1]) * 0.15 }, gGuide);
      el("line", { x1: S[0], y1: S[1], x2: S[0] + dir * 2.1 * K, y2: S[1] }, gGuide);
      el("path", { d: "M" + (S[0] + dir * R) + " " + S[1] + " A" + R + " " + R + " 0 0 " + (dir < 0 ? 1 : 0) + " " + (S[0] + dir * R * Math.cos(ang)) + " " + (S[1] - R * Math.sin(ang)) }, gGuide);
      el("text", { x: S[0] + dir * (R + 8), y: S[1] - 12, "text-anchor": dir < 0 ? "end" : "start", "class": "m-angle" }, gGuide).textContent = d.angle.toFixed(1) + "°";
    }
    lbl1.textContent = M("{y}年のリリース：高さ{h}", { y: current, h: fmtCm(d.ballZ) });
    lbl2.textContent = M("利き腕側へ{x}・投手板から{e}前", { x: fmtCm(-d.ballX), e: fmtCm(d.extension) });
    lblView.textContent = viewName(view.a);
    title.textContent = M("{y}年のリリース：腕の角度{a}°、ボールの高さ{h}、体の中心から利き腕側へ{x}。{v}見た模式アニメーション。",
      { y: current, a: d.angle.toFixed(1), h: fmtCm(d.ballZ), x: fmtCm(-d.ballX), v: LANG === "ja" ? viewName(view.a) : viewName(view.a).toLowerCase() });

    var dl = root.querySelector(".motion-values");
    if (dl) {
      dl.innerHTML =
        "<div><dt>" + M("腕の角度") + "</dt><dd>" + d.angle.toFixed(1) + "°</dd></div>" +
        "<div><dt>" + M("リリースの高さ") + "</dt><dd>" + fmtCm(d.ballZ) + "</dd></div>" +
        "<div><dt>" + M("利き腕側への幅") + "</dt><dd>" + fmtCm(-d.ballX) + "</dd></div>" +
        "<div><dt>" + M("肩の高さ") + "</dt><dd>" + fmtCm(d.shoulderZ) + "</dd></div>" +
        "<div><dt>" + M("エクステンション") + "</dt><dd>" + fmtCm(d.extension) + "</dd></div>" +
        "<div><dt>" + M("4シーム平均") + "</dt><dd>" + d.ffVelo.toFixed(1) + "mph</dd></div>";
    }
  }

  // ---------- 操作 ----------
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var playing = !reduce, speed = 1, t0 = null, CYCLE = 3400;
  var tNow = TR;
  function render() { draw(tNow); }
  var btnPlay = root.querySelector(".motion-play");
  var btnSlow = root.querySelector(".motion-slow");
  var yearBox = root.querySelector(".motion-years");
  var range = root.querySelector(".motion-angle");
  var presets = root.querySelector(".motion-views");

  years.forEach(function (y) {
    var b = document.createElement("button");
    b.type = "button"; b.textContent = M("{y}年", { y: y }); b.setAttribute("data-year", y);
    b.setAttribute("aria-pressed", y === current ? "true" : "false");
    b.addEventListener("click", function () {
      current = y;
      Array.prototype.forEach.call(yearBox.children, function (c) { c.setAttribute("aria-pressed", c === b ? "true" : "false"); });
      drawStatic(); render();
    });
    yearBox.appendChild(b);
  });
  function setView(a) {
    view.a = ((Math.round(a) % 360) + 360) % 360;
    if (range) range.value = view.a;
    if (presets) Array.prototype.forEach.call(presets.children, function (c) {
      c.setAttribute("aria-pressed", Number(c.getAttribute("data-a")) === view.a ? "true" : "false");
    });
    drawStatic(); render();
  }
  if (presets) [[0, M("捕手側")], [90, M("三塁側")], [180, M("背中側")], [270, M("一塁側")]].forEach(function (v) {
    var b = document.createElement("button");
    b.type = "button"; b.textContent = v[1]; b.setAttribute("data-a", v[0]);
    b.addEventListener("click", function () { setView(v[0]); });
    presets.appendChild(b);
  });
  if (range) range.addEventListener("input", function () { setView(Number(range.value)); });

  // ドラッグ（スワイプ）で回す
  var drag = null;
  svg.addEventListener("pointerdown", function (e) {
    drag = { x: e.clientX, a: view.a };
    try { svg.setPointerCapture(e.pointerId); } catch (err) { /* noop */ }
    svg.classList.add("is-dragging");
  });
  svg.addEventListener("pointermove", function (e) {
    if (!drag) return;
    var scale = 360 / Math.max(240, svg.getBoundingClientRect().width);
    setView(drag.a - (e.clientX - drag.x) * scale);
  });
  function endDrag() { drag = null; svg.classList.remove("is-dragging"); }
  svg.addEventListener("pointerup", endDrag);
  svg.addEventListener("pointercancel", endDrag);

  function syncButtons() {
    btnPlay.textContent = playing ? M("一時停止") : M("再生");
    btnPlay.setAttribute("aria-pressed", playing ? "true" : "false");
    btnSlow.setAttribute("aria-pressed", speed < 1 ? "true" : "false");
  }
  btnPlay.addEventListener("click", function () { playing = !playing; t0 = null; syncButtons(); if (playing) requestAnimationFrame(loop); });
  btnSlow.addEventListener("click", function () { speed = speed < 1 ? 1 : 0.35; t0 = null; syncButtons(); });

  var base = 0;
  function loop(ts) {
    if (!playing) return;
    if (t0 === null) { t0 = ts; base = tNow; }
    tNow = (base + (ts - t0) / CYCLE * speed) % 1.0;
    render();
    requestAnimationFrame(loop);
  }
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting && playing) { playing = false; root.dataset.paused = "1"; syncButtons(); }
        else if (e.isIntersecting && root.dataset.paused === "1" && !reduce) { root.dataset.paused = ""; playing = true; t0 = null; syncButtons(); requestAnimationFrame(loop); }
      });
    }).observe(root);
  }
  root.motionSeek = function (t) { playing = false; syncButtons(); tNow = t; render(); };  // 確認用
  root.motionPose = function (t, y) { return pose(byYear[y || current], t); };  // 確認用
  setView(0);
  if (playing) tNow = 0;
  render();
  syncButtons();
  if (playing) requestAnimationFrame(loop);
})();
