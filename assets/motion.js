/*
 * 投球モーションのアニメーション（360度回転）
 * 体の動き：data/motion-capture.js（Driveline Baseball「The OpenBiomechanics Project」で計測された
 *   別の右投手の1球。CC BY-NC-SA 4.0）をそのまま再生します。
 * リリースの瞬間の肩とボールの位置、エクステンションは data/motion.js（本人の実測値）に合わせます。
 *
 * 座標（フィート）：x＝左右（捕手から見て右がプラス。右投手の利き腕側はマイナス）、
 *                   y＝本塁方向（投手板の前の縁が0）、z＝高さ
 */
(function () {
  "use strict";
  var D = (window.SITE_DATA || {}).motion;
  var MC = (window.SITE_DATA || {}).motionCapture;
  var root = document.getElementById("motion-box");
  if (!D || !MC || !root) return;
  var SCRIPT_URL = document.currentScript ? document.currentScript.src : "";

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
      "{y}年のリリース：腕の角度{a}°、ボールの高さ{h}、体の中心から利き腕側へ{x}。{v}見た投球動作のアニメーション（体の動きは別の投手の計測データ）。":
        "{y} release: arm angle {a}°, ball height {h}, {x} to the arm side of the body's center. Pitching-motion animation viewed {v} (body movement from another pitcher's motion-capture data).",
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
      "{y}年のリリース：腕の角度{a}°、ボールの高さ{h}、体の中心から利き腕側へ{x}。{v}見た投球動作のアニメーション（体の動きは別の投手の計測データ）。":
        "Soltura {y}: ángulo del brazo {a}°, altura de la pelota {h}, {x} hacia el lado del brazo desde el centro del cuerpo. Animación de la mecánica, vista {v} (movimiento del cuerpo tomado de datos de captura de movimiento de otro lanzador).",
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
  // けがで長く休んでいた年（data/motion.js で rest: true）は除く
  var years = D.filter(function (d) { return !d.rest; }).map(function (d) { return d.year; }).sort();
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

  // ---------- 実測の体の動き（モーションキャプチャ） ----------
  // data/motion-capture.js：別の右投手（身長185cm）の1球を計測した関節の位置。
  // ここではその動きをそのまま再生し、リリースの瞬間の肩とボールだけを本人の実測値（data/motion.js）に合わせる。
  var JN = MC.joints, MTT = MC.t, NF = MTT.length, EV = MC.events;
  var FR = MC.frames.map(function (f) {
    var o = {};
    JN.forEach(function (n, j) { o[n] = [f[3 * j], f[3 * j + 1], f[3 * j + 2]]; });
    return o;
  });
  var MOUND = 10 / 12;   // マウンドの高さ（10インチ）。計測は投手板の高さが0

  // 地面（マウンド）の高さ：投手板の6インチ前から本塁側へ1フィートにつき1インチ下がり、縁（半径9フィート）で0になる
  function groundZ(x, y) {
    var r = Math.hypot(x, y - 1.5);
    var edge = MOUND * clamp((9 - r) / 3);
    var front = y <= 0.5 ? MOUND : MOUND - (y - 0.5) / 12;
    return Math.max(0, Math.min(edge, front));
  }
  function perp(v, n) { var w = sub(v, mul(n, dot(v, n))); return len(w) < 1e-6 ? null : norm(w); }

  // 足先の向き：ひざが出ている方向（水平）を時間方向になめらかにしたもの（計測データに足先の点がないため）。
  // 踏み出した足は着地のあと動かない
  ["T", "G"].forEach(function (s) {
    var raw = FR.map(function (o) {
      var v = sub(o["knee" + s], lp(o["hip" + s], o["ank" + s], 0.5));
      return [v[0], v[1], 0];
    });
    FR.forEach(function (o, i) {
      var acc = [0, 0, 0];
      for (var j = 0; j < NF; j++) {
        var q = (MTT[j] - MTT[i]) / 0.05;
        if (Math.abs(q) < 3) acc = add(acc, mul(raw[j], Math.exp(-q * q)));
      }
      o["f" + s] = len(acc) > 1e-6 ? norm(acc) : [0, 1, 0];
    });
  });
  (function () {
    var lock = null;
    FR.forEach(function (o, i) {
      if (MTT[i] >= EV.footPlant + 0.03) { if (!lock) lock = o.fG; o.fG = lock; }
    });
  })();

  function findI(m) {
    var lo = 0, hi = NF - 1;
    if (m >= MTT[hi]) return hi - 1;
    while (hi - lo > 1) { var md = (lo + hi) >> 1; if (MTT[md] <= m) lo = md; else hi = md; }
    return lo;
  }
  function tang(i, n) {
    var a = Math.max(0, i - 1), b = Math.min(NF - 1, i + 1);
    return mul(sub(FR[b][n], FR[a][n]), 1 / (MTT[b] - MTT[a]));
  }
  // 計測のコマの間はなめらかな曲線（エルミート補間）でつなぐ
  function sampleRaw(m) {
    m = Math.max(MTT[0], Math.min(MTT[NF - 1], m));
    var i = findI(m), dt = MTT[i + 1] - MTT[i], s = (m - MTT[i]) / dt, o = {};
    var s2 = s * s, s3 = s2 * s, h00 = 2 * s3 - 3 * s2 + 1, h10 = s3 - 2 * s2 + s, h01 = -2 * s3 + 3 * s2, h11 = s3 - s2;
    JN.forEach(function (n) {
      var p0 = FR[i][n], p1 = FR[i + 1][n], m0 = tang(i, n), m1 = tang(i + 1, n);
      o[n] = [0, 1, 2].map(function (k) { return h00 * p0[k] + h10 * dt * m0[k] + h01 * p1[k] + h11 * dt * m1[k]; });
    });
    o.fT = norm(lp(FR[i].fT, FR[i + 1].fT, s));
    o.fG = norm(lp(FR[i].fG, FR[i + 1].fG, s));
    return o;
  }

  // ---------- 時間の流れ ----------
  // セットで少し止まる → 計測した動きを実際と同じ時間の比率で再生 → 記録の終わりでゆっくり止まる → 消えて最初へ
  var HOLD0 = 0.4, SLOW = 0.12, HOLD1 = 0.35, FADE = 0.3, M0 = MTT[0], M1 = MTT[NF - 1];
  var PLAY = M1 - SLOW - M0;
  var A = HOLD0 + PLAY + 2 * SLOW + HOLD1 + FADE;     // 1周の長さ（実際の時間で何秒分か）
  function mocapTime(t) {
    var a = t * A;
    if (a < HOLD0) return M0;
    a -= HOLD0;
    if (a < PLAY) return M0 + a;
    a -= PLAY;
    if (a < 2 * SLOW) return M1 - SLOW + a - a * a / (4 * SLOW);
    return M1;
  }
  function normT(m) { return (HOLD0 + m - M0) / A; }
  var TR = normT(EV.release);          // リリースの時刻（1周を1とした割合）
  var T_FADE = (A - FADE) / A;

  // ---------- 本人のリリース位置に合わせる ----------
  // 1) 体全体を左右・前後に動かして、リリースの肩を実測の位置へ
  // 2) 肩の高さの差は、腰から上を上下させて合わせる（足は地面に置いたまま、ひざの曲げで吸収）
  // 3) 肩から先の腕を少し回して、ボールを実測のリリース位置へ（着地からリリースへ向けて徐々に効かせ、リリース後に戻す）
  function ballOf(o) { return add(o.handT, mul(norm(sub(o.handT, o.wrT)), 0.2)); }  // 手の中心から指先側へ約6cm
  function rotAxis(v, ax, ang) {
    var c = Math.cos(ang), s = Math.sin(ang);
    return add(add(mul(v, c), mul(cross(ax, v), s)), mul(ax, dot(ax, v) * (1 - c)));
  }
  var fitCache = {};
  function fitFor(d) {
    if (fitCache[d.year]) return fitCache[d.year];
    var r = sampleRaw(EV.release), vm = sub(ballOf(r), r.S), Lm = len(vm);
    var dx = d.ballX - d.shoulderX, dz = d.ballZ - d.shoulderZ, h2 = dx * dx + dz * dz;
    var L = Math.sqrt(Math.max(Lm * Lm, h2 + 0.25));
    var vt = [dx, Math.sqrt(L * L - h2), dz];
    var ax = cross(vm, vt);
    var f = {
      off: [d.shoulderX - r.S[0], d.extension - vt[1] - r.S[1], MOUND],
      dz: d.shoulderZ - (r.S[2] + MOUND),
      ax: len(ax) > 1e-9 ? norm(ax) : [0, 0, 1],
      ang: Math.acos(Math.max(-1, Math.min(1, dot(vm, vt) / (Lm * L)))),
      k: L / Lm,
      S: [d.shoulderX, d.extension - vt[1], d.shoulderZ],
      B: [d.ballX, d.extension, d.ballZ]
    };
    return (fitCache[d.year] = f);
  }
  function smooth(x) { x = clamp(x); return x * x * (3 - 2 * x); }
  function armW(m) {
    var a = EV.footContact, b = EV.mer - 0.01, c = EV.release + 0.005, e = EV.mir + 0.12;
    if (m <= a || m >= e) return 0;
    if (m < b) return smooth((m - a) / (b - a));
    if (m <= c) return 1;
    return 1 - smooth((m - c) / (e - c));
  }
  // 2本骨のIK：根元 a から c へ、hint のある側に関節を曲げる
  function ik(a, c, l1, l2, hint) {
    var v = sub(c, a), dd = len(v), u = mul(v, 1 / (dd || 1));
    var maxd = l1 + l2 - 1e-3;
    if (dd > maxd) { dd = maxd; c = add(a, mul(u, dd)); }
    var x = (l1 * l1 - l2 * l2 + dd * dd) / (2 * dd);
    var h = Math.sqrt(Math.max(0, l1 * l1 - x * x));
    var w = perp(sub(hint, a), u) || [0, 0, -1];
    return add(add(a, mul(u, x)), mul(w, h));
  }
  var UPPER = ["hipT", "hipG", "thP", "thD", "S", "G", "elbT", "wrT", "handT", "elbG", "wrG", "handG"];
  function poseM(d, m) {
    var f = fitFor(d), o = sampleRaw(m), p = {};
    JN.forEach(function (n) { p[n] = add(o[n], f.off); });
    UPPER.forEach(function (n) { p[n][2] += f.dz; });
    ["T", "G"].forEach(function (s) {
      var l1 = len(sub(o["hip" + s], o["knee" + s])), l2 = len(sub(o["knee" + s], o["ank" + s]));
      p["knee" + s] = ik(p["hip" + s], p["ank" + s], l1, l2, add(p["knee" + s], mul(o["f" + s], 0.3)));
    });
    p.B = ballOf(p);
    var w = armW(m);
    if (w > 0) {
      var k = 1 + (f.k - 1) * w;
      ["elbT", "wrT", "handT", "B"].forEach(function (n) { p[n] = add(p.S, mul(rotAxis(sub(p[n], p.S), f.ax, f.ang * w), k)); });
    }
    if (Math.abs(m - EV.release) < 1e-9) p.B = f.B.slice();
    p.fT = o.fT; p.fG = o.fG; p.m = m;
    p.P = lp(p.hipT, p.hipG, 0.5);
    return p;
  }
  function pose(d, t) { return poseM(d, mocapTime(t)); }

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
      d += (i === 0 ? "M" + f1(m1[0]) + "," + f1(m1[1]) : "") + " Q" + f1(b[0]) + "," + f1(b[1]) + " " + f1(m2[0]) + "," + f1(m2[1]);
    }
    return d + " Z";
  }
  function f1(v) { return v.toFixed(1); }
  function f2(p) { return f1(p[0]) + "," + f1(p[1]); }
  // 点の列をなめらかに通る曲線（Catmull-Rom）
  function curveThrough(P) {
    var d = "";
    for (var i = 0; i < P.length - 1; i++) {
      var p0 = P[i - 1] || P[i], p1 = P[i], p2 = P[i + 1], p3 = P[i + 2] || P[i + 1];
      d += " C" + f1(p1[0] + (p2[0] - p0[0]) / 6) + "," + f1(p1[1] + (p2[1] - p0[1]) / 6) + " " +
        f1(p2[0] - (p3[0] - p1[0]) / 6) + "," + f1(p2[1] - (p3[1] - p1[1]) / 6) + " " + f2(p2);
    }
    return d;
  }
  // 太さが場所によって変わる手足（筋肉のふくらみ）。W は根元から先までの太さ（フィート）
  function limbPath(A, B, Wd) {
    var dx = B[0] - A[0], dy = B[1] - A[1], n = Math.hypot(dx, dy);
    var ux = n > 1e-6 ? dx / n : 1, uy = n > 1e-6 ? dy / n : 0, nx = -uy, ny = ux, m = Wd.length - 1, Lp = [], Rp = [];
    for (var i = 0; i <= m; i++) {
      var s = i / m, cx = A[0] + dx * s, cy = A[1] + dy * s, r = Wd[i] * K / 2;
      Lp.push([cx + nx * r, cy + ny * r]); Rp.push([cx - nx * r, cy - ny * r]);
    }
    var r0 = f1(Wd[0] * K / 2), r1 = f1(Wd[m] * K / 2);
    return {
      d: "M" + f2(Lp[0]) + curveThrough(Lp) + " A" + r1 + " " + r1 + " 0 0 0 " + f2(Rp[m]) +
        curveThrough(Rp.slice().reverse()) + " A" + r0 + " " + r0 + " 0 0 0 " + f2(Lp[0]) + " Z",
      n: [nx, ny], c: [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2], r: Math.max.apply(null, Wd) * K / 2
    };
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
  // 楕円の輪（胴体の断面）
  function ring(c, ax, ay, rx, ry) {
    var out = [];
    for (var i = 0; i < 16; i++) {
      var th = i / 16 * Math.PI * 2;
      out.push(add(c, add(mul(ax, rx * Math.cos(th)), mul(ay, ry * Math.sin(th)))));
    }
    return out;
  }
  function bbox(pts) {
    var x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    pts.forEach(function (p) { x0 = Math.min(x0, p[0]); y0 = Math.min(y0, p[1]); x1 = Math.max(x1, p[0]); y1 = Math.max(y1, p[1]); });
    return { c: [(x0 + x1) / 2, (y0 + y1) / 2], r: Math.hypot(x1 - x0, y1 - y0) / 2 };
  }

  // ---------- 1コマ描画 ----------
  var parts = [], trailCache = {}, grads = [];
  function camDir() { var a = view.a * Math.PI / 180; return [-Math.sin(a), Math.cos(a), 0]; }
  function pts2d(list) { return list.map(function (p) { return p[0].toFixed(1) + "," + p[1].toFixed(1); }); }

  function drawGround() {
    gGround.innerHTML = "";
    // マウンド（なだらかな山）：表面の点を投影した外形
    var pts = [], base = [];
    for (var i = 0; i < 48; i++) {
      var th = i / 48 * Math.PI * 2;
      [9, 7, 5, 3].forEach(function (rr) {
        var x = Math.cos(th) * rr, y = 1.5 + Math.sin(th) * rr;
        pts.push(proj([x, y, groundZ(x, y)]));
      });
      base.push(proj([Math.cos(th) * 9, 1.5 + Math.sin(th) * 9, 0]));
    }
    el("path", { d: smoothClosed(hull(pts.concat(base))), "class": "m-mound" }, gGround);
    var r = [[-1, -0.5, MOUND], [1, -0.5, MOUND], [1, 0, MOUND], [-1, 0, MOUND]].map(proj);
    el("path", { d: "M" + pts2d(r).join(" L") + " Z", "class": "m-rubber" }, gGround);
    var h1 = proj([0, 7.0, groundZ(0, 7)]), h2 = proj([0, 8.6, groundZ(0, 8.6)]);
    el("line", { x1: h1[0], y1: h1[1], x2: h2[0], y2: h2[1], "class": "m-home" }, gGround);
    // 球場の方角（地面に書いた文字）
    [[[C0[0], C0[1] + 5.7], "本塁"], [[C0[0], C0[1] - 5.4], "二塁側"],
     [[C0[0] + 5.3, C0[1]], "一塁側"], [[C0[0] - 5.3, C0[1]], "三塁側"]].forEach(function (g) {
      var q = proj([g[0][0], g[0][1], groundZ(g[0][0], g[0][1])]);
      if (q[0] < 24 || q[0] > W - 24 || q[1] > H - 4) return;
      el("text", { x: q[0], y: q[1] + 4, "text-anchor": "middle", "class": "m-dir" + (g[1] === "本塁" ? " is-home" : "") }, gGround).textContent = M(g[1]);
    });
  }

  // ボールの通り道（手がグラブから離れてから、記録の終わりまで）
  function trailFor(d) {
    if (trailCache[d.year]) return trailCache[d.year];
    var out = [];
    for (var i = 0; i < NF; i++) {
      var m = MTT[i];
      if (m < EV.handBreak || m > M1 - SLOW) continue;
      out.push([normT(m), poseM(d, m).B]);
      if (MTT[i] < EV.release && MTT[i + 1] > EV.release) out.push([TR, poseM(d, EV.release).B]);
    }
    return (trailCache[d.year] = out);
  }

  // 色（色相・彩度・明るさ）：ユニフォーム（グレー）、アンダーシャツ・帽子・ソックス（紺）、肌、スパイク、グラブ
  var MAT = {
    jersey: [212, 10, 86], pants: [212, 9, 82], navy: [218, 38, 27], skin: [24, 36, 50],
    shoe: [220, 12, 17], glove: [25, 42, 30]
  };
  var LS = [-0.55, -0.83];   // 光の来る向き（画面の左上）

  function draw(t) {
    var d = byYear[current];
    // 一周の最後はふっと消えて、セットの姿勢から再登場
    var fade = 1, tp = t;
    if (t > T_FADE) {
      var u = (t - T_FADE) / (1 - T_FADE);
      if (u < 0.55) fade = 1 - u / 0.55; else { fade = (u - 0.55) / 0.45; tp = 0; }
    }
    var b = pose(d, tp);
    var sec = (tp - TR) * A;    // リリースからの時間（実際の秒）
    // ほかの年のリリース位置はリリース前後だけはっきり見せる（体から離れて浮いて見えないように）
    gGhost.style.opacity = (0.15 + 0.85 * (1 - seg(Math.abs(sec), 0.06, 0.25))).toFixed(2);
    if (R3) R3.draw(b, fade);
    else {
      parts = []; grads = [];
      var cam = camDir();

      // 胴体の向き：胸（肩の線と胸郭の軸）と腰（左右の股関節）を別々に求める
      var Sm = lp(b.S, b.G, 0.5);
      var spine = norm(sub(b.thP, b.thD));
      var side = perp(sub(b.G, b.S), spine) || [1, 0, 0];      // 胸の左方向（グラブ側）
      var f = cross(spine, side);                               // 胸の正面
      var pup = norm(sub(b.thD, b.P));
      var pside = perp(sub(b.hipG, b.hipT), pup) || side;
      var pf = cross(pup, pside);                               // 腰の正面
      var zc = proj(Sm)[2];
      function lit(z) { return clamp((z - zc) / 1.6 * 0.5 + 0.5); }
      function hsl(c, dl) { return "hsl(" + c[0] + "," + c[1] + "%," + Math.max(4, Math.min(97, c[2] + dl)).toFixed(1) + "%)"; }
      // 光の当たる側を明るく、反対側を暗くするグラデーション（立体感）
      function paint(d2, z, mat, gc, gr, bias, extra) {
        var c = MAT[mat], dl = (lit(z) - 0.5) * 8, id = "mg" + grads.length;
        var x1 = gc[0] + LS[0] * gr, y1 = gc[1] + LS[1] * gr, x2 = gc[0] - LS[0] * gr, y2 = gc[1] - LS[1] * gr;
        grads.push('<linearGradient id="' + id + '" gradientUnits="userSpaceOnUse" x1="' + f1(x1) + '" y1="' + f1(y1) + '" x2="' + f1(x2) + '" y2="' + f1(y2) +
          '"><stop offset="0" stop-color="' + hsl(c, dl + 9) + '"/><stop offset=".45" stop-color="' + hsl(c, dl) + '"/><stop offset="1" stop-color="' + hsl(c, dl - 15) + '"/></linearGradient>');
        parts.push({ z: z + (bias || 0), html: '<path d="' + d2 + '" fill="url(#' + id + ')" style="stroke:' + hsl(c, -Math.min(c[2] - 6, 40) + dl) +
          ';stroke-width:1;stroke-linejoin:round"' + (extra || "") + '/>' });
      }
      // 手足のひとつの部分（a→c）を、太さの変化をつけて描く
      function limb(a, c, Wd, mat, bias) {
        var A2 = proj(a), C2 = proj(c), lpth = limbPath(A2, C2, Wd);
        var z = (A2[2] + C2[2]) / 2;
        var n = lpth.n, sgn = n[0] * LS[0] + n[1] * LS[1] >= 0 ? 1 : -1;
        // 円柱の陰影：光の側の縁から反対側の縁へ
        var gc = lpth.c, gr = lpth.r;
        var c0 = MAT[mat], dl = (lit(z) - 0.5) * 8, id = "mg" + grads.length;
        grads.push('<linearGradient id="' + id + '" gradientUnits="userSpaceOnUse" x1="' + f1(gc[0] + n[0] * gr * sgn) + '" y1="' + f1(gc[1] + n[1] * gr * sgn) +
          '" x2="' + f1(gc[0] - n[0] * gr * sgn) + '" y2="' + f1(gc[1] - n[1] * gr * sgn) +
          '"><stop offset="0" stop-color="' + hsl(c0, dl + 9) + '"/><stop offset=".4" stop-color="' + hsl(c0, dl) + '"/><stop offset="1" stop-color="' + hsl(c0, dl - 15) + '"/></linearGradient>');
        parts.push({ z: z + (bias || 0), html: '<path d="' + lpth.d + '" fill="url(#' + id + ')" style="stroke:' + hsl(c0, -Math.min(c0[2] - 6, 40) + dl) +
          ';stroke-width:1;stroke-linejoin:round"/>' });
        return z;
      }
      function solid(bl, mat, bias) { var bb = bbox(bl.pts); paint(bl.d, bl.z, mat, bb.c, bb.r, bias); }

      // 地面の影
      var sh = [];
      [b.P, b.ankT, b.ankG, add(b.ankT, mul(b.fT, 0.7)), add(b.ankG, mul(b.fG, 0.7))].forEach(function (c) {
        for (var i = 0; i < 10; i++) {
          var th = i / 10 * Math.PI * 2, x = c[0] + Math.cos(th) * 0.55, y = c[1] + Math.sin(th) * 0.4;
          sh.push(proj([x, y, groundZ(x, y)]));
        }
      });
      shadow.setAttribute("d", smoothClosed(hull(sh)));
      shadow.style.opacity = fade;

      // ---- 脚：太もも（ユニフォームのパンツ）・すね（ふくらはぎ、下半分は紺のソックス）・スパイク ----
      function foot(ank, fd) {
        var h = ank[2] - groundZ(ank[0], ank[1]);
        var drop = h < 0.95 ? Math.max(0.17, h - 0.08) : lerp(0.87, 0.35, seg(h, 0.95, 1.4));
        drop = Math.min(drop, 0.7);
        var hor = Math.sqrt(Math.max(0.74 * 0.74 - drop * drop, 0.04));
        var toe = add(add(ank, mul(fd, hor)), [0, 0, -drop]);
        var heel = add(sub(ank, mul(norm(sub(toe, ank)), 0.22)), [0, 0, -0.08]);
        return [heel, toe];
      }
      [["T", b.fT], ["G", b.fG]].forEach(function (L) {
        var hip = b["hip" + L[0]], kn = b["knee" + L[0]], an = b["ank" + L[0]];
        var thighZ = limb(hip, kn, [0.62, 0.62, 0.56, 0.48, 0.4], "pants");
        limb(kn, an, [0.37, 0.41, 0.37, 0.29, 0.23], "navy");
        limb(kn, lp(kn, an, 0.42), [0.44, 0.45, 0.44], "pants", 0.0004);   // パンツのすそ
        var ft = foot(an, L[1]);
        limb(ft[0], ft[1], [0.3, 0.33, 0.3, 0.24], "shoe", 0.0002);
        return thighZ;
      });

      // ---- 胴体：腰（パンツ）と上半身（シャツ）を断面の輪をつないだ形で描く。腰と胸の向きの差（ひねり）がそのまま見える ----
      function mixAx(k) { return [norm(lp(pside, side, k)), norm(lp(pf, f, k))]; }
      var a0 = mixAx(0), a1 = mixAx(0.25), a2 = mixAx(0.6);
      var belt = add(b.P, mul(pup, 0.32));
      var pantsPts = [].concat(
        ring(add(b.P, mul(pup, -0.3)), a0[0], a0[1], 0.5, 0.36),
        ring(b.P, a0[0], a0[1], 0.66, 0.43),
        ring(belt, a1[0], a1[1], 0.57, 0.39)).map(proj);
      var pantsH = hull(pantsPts), pz = proj(b.P)[2];
      var bbP = bbox(pantsH);
      paint(smoothClosed(pantsH), pz, "pants", bbP.c, bbP.r);
      var cc = lp(b.thD, b.thP, 0.35);
      var torsoPts = [].concat(
        ring(belt, a1[0], a1[1], 0.55, 0.38),
        ring(lp(b.P, b.thD, 0.68), a2[0], a2[1], 0.53, 0.37),
        ring(cc, side, f, 0.63, 0.43),
        ring(lp(b.thD, b.thP, 0.8), side, f, 0.66, 0.39),
        ring(add(Sm, mul(spine, 0.17)), side, f, 0.46, 0.28)).map(proj);
      var torsoH = hull(torsoPts), tz = proj(cc)[2];
      var bbT = bbox(torsoH);
      paint(smoothClosed(torsoH), tz, "jersey", bbT.c, bbT.r, 0.0001);
      // ベルト（体の手前側に見える部分だけ）
      var bl = ring(belt, a1[0], a1[1], 0.565, 0.385), bvis = [];
      bl.forEach(function (p, i) {
        var nrm = norm(sub(p, belt));
        if (dot(nrm, cam) > -0.05) bvis.push([i, proj(p)]);
      });
      if (bvis.length > 2) {
        // 輪の切れ目をまたがないように並べ直す
        var st = 0;
        for (var k = 0; k < bvis.length; k++) { if (bvis[(k + bvis.length - 1) % bvis.length][0] !== (bvis[k][0] + 15) % 16) { st = k; break; } }
        var bp = bvis.slice(st).concat(bvis.slice(0, st)).map(function (x) { return x[1]; });
        parts.push({ z: tz + 0.0002, html: '<path class="m-belt" d="M' + pts2d(bp).join(" L") + '"/>' });
      }
      var facing = dot(f, cam);
      // 胸側：ユニフォームの前立て（ボタンの線）。体の正面が見えるときだけ
      if (facing > 0.1) {
        var pl = [add(add(cc, mul(f, 0.42)), mul(spine, 0.5)), add(add(cc, mul(f, 0.44)), mul(spine, 0.05)), add(add(belt, mul(lp(pf, f, 0.5), 0.39)), mul(pup, 0.02))].map(proj);
        parts.push({ z: tz + 0.0003, html: '<path class="m-placket" d="M' + pts2d(pl).join(" L") + '" opacity="' + Math.min(1, (facing - 0.1) * 4).toFixed(2) + '"/>' });
      }
      // 背中側：背番号49（背中が見えるときだけ）
      if (facing < -0.12) {
        var bc = add(add(cc, mul(f, -0.44)), mul(spine, 0.12));
        var o = proj(bc), ex = sub(proj(add(bc, mul(side, -1))), o), ey = sub(proj(add(bc, mul(spine, -1))), o);
        parts.push({ z: tz + 0.0003, html: '<text class="m-num" text-anchor="middle" font-size="0.5" y="0.18" transform="matrix(' +
          [ex[0], ex[1], ey[0], ey[1], o[0], o[1]].map(function (v) { return v.toFixed(2); }).join(" ") + ')" opacity="' +
          Math.min(1, (-facing - 0.12) * 4).toFixed(2) + '">49</text>' });
      }

      // ---- 首・頭・帽子：視線はずっと捕手のミットへ（首が回る範囲で） ----
      var hc0 = add(b.thP, mul(spine, 0.62));
      var hd = perp(sub([0, 60.5, 2.5], hc0), spine) || f;
      var lim = Math.cos(100 * Math.PI / 180);
      if (dot(hd, f) < lim) hd = norm(lp(hd, f, clamp((lim - dot(hd, f)) / (1 - lim) + 0.05)));
      var hs = norm(cross(hd, spine));
      var hc = add(hc0, mul(hd, 0.04));
      limb(add(b.thP, mul(spine, -0.05)), add(hc, mul(spine, -0.2)), [0.36, 0.33, 0.31], "skin", -0.002);
      var head = blob(hc, hs, hd, spine, 0.27, 0.31, 0.37);
      solid(head, "skin");
      var nose = blob(add(add(hc, mul(hd, 0.3)), mul(spine, -0.06)), hs, hd, spine, 0.055, 0.08, 0.09);
      solid({ d: nose.d, z: head.z, pts: nose.pts }, "skin", 0.002);
      var ear = blob(add(hc, mul(hs, 0.26)), hs, hd, spine, 0.04, 0.08, 0.11);
      solid({ d: ear.d, z: head.z, pts: ear.pts }, "skin", dot(hs, cam) > 0 ? 0.001 : -0.001);
      var ear2 = blob(add(hc, mul(hs, -0.26)), hs, hd, spine, 0.04, 0.08, 0.11);
      solid({ d: ear2.d, z: head.z, pts: ear2.pts }, "skin", dot(hs, cam) < 0 ? 0.001 : -0.001);
      var capB = blob(add(hc, mul(spine, 0.13)), hs, hd, spine, 0.3, 0.33, 0.27);
      solid({ d: capB.d, z: head.z, pts: capB.pts }, "navy", 0.003);
      var brim = blob(add(add(hc, mul(hd, 0.34)), mul(spine, 0.09)), hs, hd, spine, 0.24, 0.22, 0.03);
      solid({ d: brim.d, z: head.z, pts: brim.pts }, "navy", dot(hd, cam) > -0.2 ? 0.004 : -0.003);

      // ---- 腕：上腕（半そで＋紺のアンダーシャツ）・前腕・手。投げる手は指まで、グラブ側はグラブ ----
      function drawArm(Sh, E, Wr, Hd, isGlove) {
        var fd = norm(sub(Hd, Wr));
        limb(Sh, E, [0.42, 0.37, 0.34, 0.3, 0.26], "navy");
        limb(add(Sh, mul(norm(sub(Sh, E)), 0.05)), lp(Sh, E, 0.45), [0.48, 0.45, 0.43], "jersey", 0.0004);
        limb(E, Wr, [0.27, 0.3, 0.27, 0.23, 0.19], "navy");
        var segs = [[Sh, E, 0.4, 0.28], [E, Wr, 0.28, 0.2]];
        if (isGlove) {
          var g2 = perp([0, 0, 1], fd) || perp([1, 0, 0], fd), g3 = cross(fd, g2);
          var gl = blob(add(Hd, mul(fd, 0.12)), fd, g2, g3, 0.5, 0.38, 0.16);
          solid(gl, "glove", 0.001);
          return segs;
        }
        var tip = add(Hd, mul(fd, 0.2));
        limb(Wr, tip, [0.19, 0.25, 0.24, 0.18], "skin", 0.0006);
        var ua = norm(sub(E, Sh));
        var th = perp(mul(ua, -1), fd) || perp([0, 0, 1], fd);
        limb(add(Wr, mul(fd, 0.08)), add(add(Wr, mul(fd, 0.2)), mul(th, 0.13)), [0.09, 0.08, 0.07], "skin", 0.0008);
        segs.push([Wr, tip, 0.22, 0.17]);
        return segs;
      }
      drawArm(b.G, b.elbG, b.wrG, b.handG, true);
      var armT = drawArm(b.S, b.elbT, b.wrT, b.handT, false);

      // 投げる腕が体の後ろに隠れたときは、点線で輪郭を重ねて位置が分かるようにする
      var xr = [];
      function inside(q, poly) {
        var c = false;
        for (var i = 0, j = poly.length - 1; i < poly.length; j = i++) {
          if ((poly[i][1] > q[1]) !== (poly[j][1] > q[1]) && q[0] < (poly[j][0] - poly[i][0]) * (q[1] - poly[i][1]) / (poly[j][1] - poly[i][1]) + poly[i][0]) c = !c;
        }
        return c;
      }
      armT.forEach(function (sgm) {
        var A2 = proj(sgm[0]), Bq = proj(sgm[1]), z = (A2[2] + Bq[2]) / 2;
        if (z > tz - 0.05) return;
        var m2 = [(A2[0] + Bq[0]) / 2, (A2[1] + Bq[1]) / 2];
        if (!(inside(m2, torsoH) || inside(A2, torsoH) || inside(Bq, torsoH) || inside(m2, pantsH))) return;
        xr.push('<path class="m-xray" d="' + capsule(A2, Bq, sgm[2], sgm[3]) + '"/>');
      });

      parts.sort(function (a, c) { return a.z - c.z; });
      gBody.innerHTML = "<defs>" + grads.join("") + "</defs>" + parts.map(function (p) { return p.html; }).join("") + xr.join("");
      gBody.style.opacity = fade;
    }

    // ボールの通り道
    var tr = tp >= normT(EV.handBreak) && t <= T_FADE ? trailFor(d).filter(function (x) { return x[0] <= tp; }) : [];
    trail.setAttribute("d", tr.length > 1 ? "M" + pts2d(tr.map(function (x) { return proj(x[1]); })).join(" L") : "");
    trail.style.opacity = fade;

    // ボール（グラブから出るまでは見せない）
    var fit = fitFor(d);
    if (tp < TR) {
      var bp2 = proj(b.B);
      ball.setAttribute("cx", bp2[0]); ball.setAttribute("cy", bp2[1]);
      ball.style.opacity = b.m < EV.handBreak ? 0 : fade;
    } else {
      // 実際の球速（約135フィート/秒）で本塁方向へ
      var q = proj(add(fit.B, [0, 135 * sec, -6 * sec * sec]));
      ball.setAttribute("cx", q[0]); ball.setAttribute("cy", q[1]);
      ball.style.opacity = t > T_FADE ? 0 : 1 - seg(sec, 0.06, 0.1);
    }
    var rp = proj(fit.B), fl = sec >= -0.005 && sec < 0.1 ? 1 - seg(sec, -0.005, 0.1) : 0;
    flash.setAttribute("cx", rp[0]); flash.setAttribute("cy", rp[1]);
    flash.setAttribute("r", 8 + 18 * (1 - fl)); flash.style.opacity = t > T_FADE ? 0 : fl;
  }

  // ---------- 立体の人形（three.js、WebGL） ----------
  // 関節の位置（計測データ）に合わせて、胴体・手足の表面をコマごとに作り直して描く。
  // 地面の文字・ボール・補助線は今までどおりSVGで重ね、投影（見る向き・縮尺）をSVGとぴったり合わせる。
  var R3 = null;
  function setup3D(THREE) {
    var canvas = document.createElement("canvas");
    var renderer = new THREE.WebGLRenderer({ canvas: canvas, antialias: true, alpha: true });
    renderer.setClearColor(0x000000, 0);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    canvas.className = "motion-canvas";
    canvas.setAttribute("aria-hidden", "true");
    var top = document.createElementNS(NS, "svg");
    top.setAttribute("viewBox", "0 0 " + W + " " + H);
    top.setAttribute("class", "motion-svg motion-svg-top");
    top.setAttribute("aria-hidden", "true");
    stage.classList.add("is-3d");
    stage.appendChild(canvas);
    stage.appendChild(top);
    [gGhost, gGuide, trail, ball, flash, label].forEach(function (g) { top.appendChild(g); });
    gBody.innerHTML = ""; shadow.setAttribute("d", "");

    var scene = new THREE.Scene();
    // サイトの座標（x＝一塁側、y＝本塁方向、z＝上）を three.js の座標（Y＝上）へ
    function V(p) { return new THREE.Vector3(p[0], p[2], p[1]); }
    var cam = new THREE.OrthographicCamera(-W / 2 / K, W / 2 / K, GY / K, (GY - H) / K, 0.1, 200);
    scene.add(new THREE.HemisphereLight(0xfbf7ee, 0x8d8577, 1.15));
    var sun = new THREE.DirectionalLight(0xffffff, 1.9);
    sun.position.copy(V([-6, 14, 16]));
    sun.target.position.copy(V(C0));
    sun.castShadow = true;
    sun.shadow.mapSize.set(1024, 1024);
    var sc = sun.shadow.camera; sc.left = -9; sc.right = 9; sc.top = 9; sc.bottom = -9; sc.near = 1; sc.far = 60;
    sun.shadow.bias = -0.0008;
    sun.shadow.radius = 3;
    sun.shadow.camera.layers.enableAll();
    renderer.autoClear = false;
    renderer.shadowMap.autoUpdate = false;
    scene.add(sun, sun.target);
    var fill = new THREE.DirectionalLight(0xffffff, 0.55);   // 見る側から当てる補助の光（背中側から見ても暗くなりすぎないように）
    scene.add(fill, fill.target);
    scene.children.forEach(function (o) { if (o.isLight) o.layers.enableAll(); });

    // 影を受けるマウンドの面（影だけを描く）
    (function () {
      var NR = 16, NA = 48, pos = [], idx = [];
      for (var i = 0; i <= NR; i++) for (var j = 0; j < NA; j++) {
        var r = i / NR * 9, th = j / NA * Math.PI * 2, x = Math.cos(th) * r, y = 1.5 + Math.sin(th) * r;
        pos.push(x, groundZ(x, y), y);
      }
      for (i = 0; i < NR; i++) for (j = 0; j < NA; j++) {
        var a = i * NA + j, b2 = i * NA + (j + 1) % NA, c = a + NA, d2 = b2 + NA;
        idx.push(a, c, b2, b2, c, d2);
      }
      var g = new THREE.BufferGeometry();
      g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
      g.setIndex(idx); g.computeVertexNormals();
      var m = new THREE.Mesh(g, new THREE.ShadowMaterial({ opacity: 0.22 }));
      m.material.side = THREE.DoubleSide;
      m.receiveShadow = true;
      scene.add(m);
    })();

    function mat(hex, rough) {
      return new THREE.MeshStandardMaterial({ color: hex, roughness: rough === undefined ? 0.88 : rough, metalness: 0 });
    }
    var MT3 = {
      jersey: mat(0xe8e9ec), pants: mat(0xdcdee2), navy: mat(0x22304f), skin: mat(0xa27556, 0.7),
      shoe: mat(0x1c1e23, 0.5), glove: mat(0x6e4527, 0.6), placket: mat(0x8e949c)
    };
    var XR = new THREE.MeshBasicMaterial({ color: 0x2d4f86, transparent: true, opacity: 0.32, depthWrite: false, depthFunc: THREE.GreaterDepth });

    // 管（手足）：中心線の点と半径から表面を作る。両端は丸くする
    var CAPR = [Math.PI / 6, Math.PI / 3, Math.PI / 2 * 0.97];
    function Tube(n, segs, material, xray) {
      var nr = n + 2 * CAPR.length, verts = nr * segs + 2;
      var g = new THREE.BufferGeometry(), pos = new Float32Array(verts * 3), idx = [];
      for (var i = 0; i < nr - 1; i++) for (var q = 0; q < segs; q++) {
        var a = i * segs + q, b2 = i * segs + (q + 1) % segs;
        idx.push(a, a + segs, b2, b2, a + segs, b2 + segs);
      }
      var c0 = nr * segs, c1 = c0 + 1;
      for (q = 0; q < segs; q++) {
        idx.push(c0, q, (q + 1) % segs);
        idx.push(c1, (nr - 1) * segs + (q + 1) % segs, (nr - 1) * segs + q);
      }
      g.setIndex(idx);
      g.setAttribute("position", new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage));
      var m = new THREE.Mesh(g, material);
      m.castShadow = true; m.frustumCulled = false;
      scene.add(m);
      if (xray) { m.layers.set(1); var x = new THREE.Mesh(g, XR); x.frustumCulled = false; x.layers.set(2); scene.add(x); }
      return {
        mesh: m,
        set: function (C, R) {
          var T = C.map(function (c, i) { return norm(sub(C[Math.min(i + 1, n - 1)], C[Math.max(i - 1, 0)])); });
          var nv = perp([0, 0, 1], T[0]) || perp([1, 0, 0], T[0]), k = 0;
          function ring(c, t, nn, r) {
            var bb = cross(t, nn);
            for (var q = 0; q < segs; q++) {
              var th = q / segs * Math.PI * 2, v = add(c, add(mul(nn, r * Math.cos(th)), mul(bb, r * Math.sin(th))));
              pos[k++] = v[0]; pos[k++] = v[2]; pos[k++] = v[1];
            }
          }
          var rings = [];
          for (var i = 0; i < n; i++) {
            if (i > 0) nv = perp(nv, T[i]) || nv;
            rings.push(nv);
          }
          for (var j = CAPR.length - 1; j >= 0; j--) ring(sub(C[0], mul(T[0], R[0] * Math.sin(CAPR[j]))), T[0], rings[0], R[0] * Math.cos(CAPR[j]));
          for (i = 0; i < n; i++) ring(C[i], T[i], rings[i], R[i]);
          for (j = 0; j < CAPR.length; j++) ring(add(C[n - 1], mul(T[n - 1], R[n - 1] * Math.sin(CAPR[j]))), T[n - 1], rings[n - 1], R[n - 1] * Math.cos(CAPR[j]));
          var e0 = sub(C[0], mul(T[0], R[0])), e1 = add(C[n - 1], mul(T[n - 1], R[n - 1]));
          pos[k++] = e0[0]; pos[k++] = e0[2]; pos[k++] = e0[1];
          pos[k++] = e1[0]; pos[k++] = e1[2]; pos[k++] = e1[1];
          g.attributes.position.needsUpdate = true;
          g.computeVertexNormals();
        }
      };
    }
    // 関節をつないだ線に沿って、太さの表（根元→先）で管を置く
    function chainTube(steps, material, xray) {
      var t = Tube(steps, 18, material, xray);
      return function (pts, prof) {
        var L = [0];
        for (var i = 1; i < pts.length; i++) L.push(L[i - 1] + len(sub(pts[i], pts[i - 1])));
        var C = [], R = [], tot = L[L.length - 1] || 1;
        for (var s = 0; s < steps; s++) {
          var u = s / (steps - 1), d = u * tot, j = 0;
          while (j < pts.length - 2 && d > L[j + 1]) j++;
          var f = (d - L[j]) / ((L[j + 1] - L[j]) || 1);
          C.push(lp(pts[j], pts[j + 1], f));
          var pu = u * (prof.length - 1), pi = Math.min(prof.length - 2, Math.floor(pu));
          R.push(lerp(prof[pi], prof[pi + 1], pu - pi));
        }
        t.set(C, R);
      };
    }
    // 胴体：断面の楕円をつないだ面
    function Loft(n, segs, material, xray) {
      var verts = n * segs + 2, g = new THREE.BufferGeometry(), pos = new Float32Array(verts * 3), idx = [];
      for (var i = 0; i < n - 1; i++) for (var q = 0; q < segs; q++) {
        var a = i * segs + q, b2 = i * segs + (q + 1) % segs;
        idx.push(a, a + segs, b2, b2, a + segs, b2 + segs);
      }
      var c0 = n * segs, c1 = c0 + 1;
      for (q = 0; q < segs; q++) { idx.push(c0, q, (q + 1) % segs); idx.push(c1, (n - 1) * segs + (q + 1) % segs, (n - 1) * segs + q); }
      g.setIndex(idx);
      g.setAttribute("position", new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage));
      var m = new THREE.Mesh(g, material);
      m.castShadow = true; m.frustumCulled = false;
      scene.add(m);
      return function (S) {   // S: [{c, ax, ay, rx, ry}]（下から上へ）。間はなめらかに補う
        var k = 0, cs = [];
        for (var i = 0; i < n; i++) {
          var u = i / (n - 1) * (S.length - 1), j = Math.min(S.length - 2, Math.floor(u)), f = u - j;
          var p0 = S[Math.max(j - 1, 0)], p1 = S[j], p2 = S[j + 1], p3 = S[Math.min(j + 2, S.length - 1)];
          var f2 = f * f, f3 = f2 * f;
          var cr = function (a, b, c, d) { return 0.5 * (2 * b + (-a + c) * f + (2 * a - 5 * b + 4 * c - d) * f2 + (-a + 3 * b - 3 * c + d) * f3); };
          var c = [0, 1, 2].map(function (q) { return cr(p0.c[q], p1.c[q], p2.c[q], p3.c[q]); });
          var ax = norm(lp(p1.ax, p2.ax, f)), ay = norm(lp(p1.ay, p2.ay, f));
          var rx = Math.max(0.02, cr(p0.rx, p1.rx, p2.rx, p3.rx)), ry = Math.max(0.02, cr(p0.ry, p1.ry, p2.ry, p3.ry));
          cs.push(c);
          for (var q = 0; q < 24; q++) {
            var th = q / 24 * Math.PI * 2, cth = Math.cos(th), sth = Math.sin(th);
            // 角を少し張らせた楕円（人の胴は楕円より四角に近い）
            var ex = Math.sign(cth) * Math.pow(Math.abs(cth), 0.8), ey = Math.sign(sth) * Math.pow(Math.abs(sth), 0.8);
            var v = add(c, add(mul(ax, rx * ex), mul(ay, ry * ey)));
            pos[k++] = v[0]; pos[k++] = v[2]; pos[k++] = v[1];
          }
        }
        var a = cs[0], b2 = cs[n - 1];
        pos[k++] = a[0]; pos[k++] = a[2]; pos[k++] = a[1];
        pos[k++] = b2[0]; pos[k++] = b2[2]; pos[k++] = b2[1];
        g.attributes.position.needsUpdate = true;
        g.computeVertexNormals();
      };
    }
    // 楕円体（頭・帽子・グラブ・スパイクなど）：中心と3つの軸（長さ込み）で置く
    function Ell(material, geo) {
      var m = new THREE.Mesh(geo || new THREE.SphereGeometry(1, 28, 18), material);
      m.castShadow = true; m.matrixAutoUpdate = false; m.frustumCulled = false;
      scene.add(m);
      return function (c, ax, ay, az) {
        var a = V(ax), b2 = V(ay), d = V(az), o = V(c);
        m.matrix.set(a.x, b2.x, d.x, o.x, a.y, b2.y, d.y, o.y, a.z, b2.z, d.z, o.z, 0, 0, 0, 1);
        m.matrixWorldNeedsUpdate = true;
        return m;
      };
    }
    // 背番号（板に文字を描いて背中に貼る）
    var numTex = (function () {
      var cv = document.createElement("canvas"); cv.width = 256; cv.height = 256;
      var x = cv.getContext("2d");
      x.fillStyle = "#2a3550"; x.font = "800 150px system-ui, sans-serif"; x.textAlign = "center"; x.textBaseline = "middle";
      x.fillText("49", 128, 136);
      var t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t;
    })();
    var numPlane = Ell(new THREE.MeshStandardMaterial({ map: numTex, transparent: true, roughness: 0.9, polygonOffset: true, polygonOffsetFactor: -2 }),
      new THREE.PlaneGeometry(1, 1));
    numPlane = (function (f0) { return function (c, ax, ay, az) { var m = f0(c, ax, ay, az); m.castShadow = false; return m; }; })(numPlane);

    var legT = chainTube(16, MT3.pants), legG = chainTube(16, MT3.pants);
    var sockT = chainTube(8, MT3.navy), sockG = chainTube(8, MT3.navy);
    var kneeT = Ell(MT3.pants), kneeG = Ell(MT3.pants);
    var shoeT = Ell(MT3.shoe), shoeG = Ell(MT3.shoe);
    var upT = chainTube(8, MT3.navy), upG = chainTube(8, MT3.navy);
    var foreT = chainTube(10, MT3.navy, true), foreG = chainTube(10, MT3.navy);
    var elbT3 = Ell(MT3.navy), elbG3 = Ell(MT3.navy);
    var slvT = chainTube(6, MT3.jersey), slvG = chainTube(6, MT3.jersey);
    var handT = chainTube(6, MT3.skin, true), thumbT = chainTube(4, MT3.skin, true);
    var glove = Ell(MT3.glove), gloveCuff = chainTube(4, MT3.glove);
    var pants = Loft(14, 24, MT3.pants), torso = Loft(22, 24, MT3.jersey), belt = Loft(4, 24, MT3.navy);
    var neck = chainTube(5, MT3.skin), head = Ell(MT3.skin), nose = Ell(MT3.skin), earL = Ell(MT3.skin), earR = Ell(MT3.skin);
    var capTop = Ell(MT3.navy, new THREE.SphereGeometry(1, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2));
    var brim = Ell(MT3.navy, new THREE.CylinderGeometry(1, 1, 1, 28, 1, false, -Math.PI / 2, Math.PI));
    var placket = chainTube(5, MT3.placket);

    function resize() {
      var w = stage.clientWidth || W;
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      renderer.setSize(w, w * H / W, false);
    }
    resize();
    if ("ResizeObserver" in window) new ResizeObserver(function () { resize(); render(); }).observe(stage);

    function draw3(b, fade) {
      // カメラ：SVGの投影と同じ向き・縮尺（平行投影）
      var a = view.a * Math.PI / 180, e = view.e * Math.PI / 180;
      var dv = [-Math.sin(a), Math.cos(a), 0];
      var w = add(mul(dv, Math.cos(e)), [0, 0, Math.sin(e)]), u = sub([0, 0, Math.cos(e)], mul(dv, Math.sin(e)));
      cam.position.copy(V(add(C0, mul(w, 60))));
      cam.up.copy(V(u));
      cam.lookAt(V(C0));
      cam.updateMatrixWorld();
      fill.position.copy(V(add(C0, add(mul(w, 20), [0, 0, 6]))));
      fill.target.position.copy(V(C0));

      var Sm = lp(b.S, b.G, 0.5), spine = norm(sub(b.thP, b.thD));
      var side = perp(sub(b.G, b.S), spine) || [1, 0, 0], f = cross(spine, side);
      var pup = norm(sub(b.thD, b.P)), pside = perp(sub(b.hipG, b.hipT), pup) || side, pf = cross(pup, pside);
      function mixAx(k) { return [norm(lp(pside, side, k)), norm(lp(pf, f, k))]; }
      var a0 = mixAx(0), a1 = mixAx(0.25), a2 = mixAx(0.6);
      var beltC = add(b.P, mul(pup, 0.32));
      // 腰（パンツ）・ベルト・上半身（シャツ）
      pants([
        { c: add(b.P, mul(pup, -0.36)), ax: a0[0], ay: a0[1], rx: 0.36, ry: 0.28 },
        { c: add(b.P, mul(pup, -0.12)), ax: a0[0], ay: a0[1], rx: 0.6, ry: 0.4 },
        { c: b.P, ax: a0[0], ay: a0[1], rx: 0.64, ry: 0.42 },
        { c: add(beltC, mul(pup, 0.02)), ax: a1[0], ay: a1[1], rx: 0.55, ry: 0.38 }]);
      belt([
        { c: add(beltC, mul(pup, -0.06)), ax: a1[0], ay: a1[1], rx: 0.565, ry: 0.39 },
        { c: add(beltC, mul(pup, 0.06)), ax: a1[0], ay: a1[1], rx: 0.565, ry: 0.39 }]);
      var cc = lp(b.thD, b.thP, 0.35);
      var nb = add(b.thP, mul(spine, 0.06));
      torso([
        { c: add(beltC, mul(pup, 0.04)), ax: a1[0], ay: a1[1], rx: 0.54, ry: 0.37 },
        { c: lp(b.P, b.thD, 0.68), ax: a2[0], ay: a2[1], rx: 0.52, ry: 0.36 },
        { c: cc, ax: side, ay: f, rx: 0.62, ry: 0.42 },
        { c: lp(b.thD, b.thP, 0.78), ax: side, ay: f, rx: 0.66, ry: 0.38 },
        { c: add(Sm, mul(spine, 0.12)), ax: side, ay: f, rx: 0.5, ry: 0.3 },
        { c: nb, ax: side, ay: f, rx: 0.2, ry: 0.18 }]);
      placket([add(add(cc, mul(f, 0.4)), mul(spine, 0.5)), add(add(cc, mul(f, 0.43)), mul(spine, 0.05)), add(add(beltC, mul(lp(pf, f, 0.5), 0.39)), mul(pup, 0.08))],
        [0.018, 0.018, 0.018]);
      var bc = add(add(cc, mul(f, -0.45)), mul(spine, 0.12));
      numPlane(bc, mul(side, -0.46), mul(spine, 0.46), mul(f, -1));
      // 脚：太もも〜すね上半分はパンツ、下は紺のソックス、足先はスパイク
      [["T", b.fT, legT, sockT, kneeT, shoeT], ["G", b.fG, legG, sockG, kneeG, shoeG]].forEach(function (L) {
        var hip = b["hip" + L[0]], kn = b["knee" + L[0]], an = b["ank" + L[0]];
        L[2]([add(hip, mul(pup, 0.08)), kn, lp(kn, an, 0.5)], [0.32, 0.31, 0.28, 0.24, 0.21, 0.2, 0.21, 0.21, 0.2]);
        L[4](kn, [0.2, 0, 0], [0, 0.2, 0], [0, 0, 0.2]);
        L[3]([lp(kn, an, 0.4), an], [0.2, 0.17, 0.13, 0.115]);
        var h = an[2] - groundZ(an[0], an[1]);
        var drop = h < 0.95 ? Math.max(0.17, h - 0.08) : lerp(0.87, 0.35, seg(h, 0.95, 1.4));
        drop = Math.min(drop, 0.7);
        var hor = Math.sqrt(Math.max(0.74 * 0.74 - drop * drop, 0.04));
        var toe = add(add(an, mul(L[1], hor)), [0, 0, -drop]);
        var fa = norm(sub(toe, an)), heel = sub(an, mul(fa, 0.22));
        var fl = perp(cross(fa, [0, 0, 1]), fa) || [1, 0, 0], fu = cross(fl, fa);
        L[5](add(lp(heel, toe, 0.48), mul(fu, -0.08)), mul(fa, 0.5), mul(fl, 0.17), mul(fu, 0.15));
      });
      // 首と頭：顔は捕手のほうへ（首が回る範囲で）
      var hc0 = add(b.thP, mul(spine, 0.62));
      var hd = perp(sub([0, 60.5, 2.5], hc0), spine) || f;
      var lim = Math.cos(100 * Math.PI / 180);
      if (dot(hd, f) < lim) hd = norm(lp(hd, f, clamp((lim - dot(hd, f)) / (1 - lim) + 0.05)));
      var hs = norm(cross(hd, spine)), hc = add(hc0, mul(hd, 0.04));
      neck([add(b.thP, mul(spine, -0.1)), add(hc, mul(spine, -0.18))], [0.19, 0.17, 0.16]);
      head(hc, mul(hs, 0.27), mul(hd, 0.31), mul(spine, 0.37));
      nose(add(add(hc, mul(hd, 0.29)), mul(spine, -0.05)), mul(hs, 0.05), mul(hd, 0.08), mul(spine, 0.08));
      earL(add(hc, mul(hs, 0.26)), mul(hs, 0.04), mul(hd, 0.08), mul(spine, 0.1));
      earR(add(hc, mul(hs, -0.26)), mul(hs, 0.04), mul(hd, 0.08), mul(spine, 0.1));
      capTop(add(hc, mul(spine, 0.05)), mul(hs, 0.3), mul(spine, 0.33), mul(hd, 0.33));
      brim(add(add(hc, mul(hd, 0.24)), mul(spine, 0.07)), mul(hs, 0.26), mul(sub(spine, mul(hd, 0.12)), 0.025), mul(hd, 0.26));
      // 腕
      function arm(Sh, E, Wr, Hd, up, fore, elb, slv, isT) {
        var fd = norm(sub(Hd, Wr));
        up([add(Sh, mul(norm(sub(Sh, E)), 0.04)), E], [0.2, 0.19, 0.17, 0.15, 0.135]);
        elb(E, [0.135, 0, 0], [0, 0.135, 0], [0, 0, 0.135]);
        fore([E, Wr], [0.135, 0.145, 0.14, 0.12, 0.1]);
        slv([sub(Sh, mul(spine, 0.02)), lp(Sh, E, 0.45)], [0.25, 0.235, 0.215]);
        if (isT) {
          handT([Wr, add(Hd, mul(fd, 0.16))], [0.1, 0.12, 0.115, 0.08]);
          var ua = norm(sub(E, Sh)), th = perp(mul(ua, -1), fd) || perp([0, 0, 1], fd);
          thumbT([add(Wr, mul(fd, 0.08)), add(add(Wr, mul(fd, 0.2)), mul(th, 0.12))], [0.045, 0.04, 0.035]);
        } else {
          var g2 = perp([0, 0, 1], fd) || perp([1, 0, 0], fd), g3 = cross(fd, g2);
          glove(add(Hd, mul(fd, 0.14)), mul(fd, 0.5), mul(g2, 0.37), mul(g3, 0.16));
          gloveCuff([sub(Wr, mul(fd, 0.04)), add(Wr, mul(fd, 0.12))], [0.14, 0.15]);
        }
      }
      arm(b.G, b.elbG, b.wrG, b.handG, upG, foreG, elbG3, slvG, false);
      arm(b.S, b.elbT, b.wrT, b.handT, upT, foreT, elbT3, slvT, true);
      canvas.style.opacity = fade;
      // 1) 投げる腕以外 → 2) 体の陰に隠れた投げる腕を半透明で → 3) 投げる腕
      renderer.shadowMap.needsUpdate = true;
      renderer.clear();
      [0, 2, 1].forEach(function (l) { cam.layers.set(l); renderer.render(scene, cam); });
    }
    return { draw: draw3 };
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
      var o = byYear[y], s = proj(fitFor(o).S), bb = proj(fitFor(o).B);
      el("line", { x1: s[0], y1: s[1], x2: bb[0], y2: bb[1] }, gGhost);
      el("circle", { cx: bb[0], cy: bb[1], r: 4 }, gGhost);
      el("title", {}, gGhost).textContent = M("{y}年：{a}°", { y: y, a: o.angle.toFixed(1) });
    });
    // 腕の角度の補助線（捕手側・背中側から見たときだけ表示）
    gGuide.innerHTML = "";
    var a = view.a, front = a < 15 || a > 345, back = Math.abs(a - 180) < 15;
    if (front || back) {
      var S3 = fitFor(d).S, B3 = fitFor(d).B;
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
    title.textContent = M("{y}年のリリース：腕の角度{a}°、ボールの高さ{h}、体の中心から利き腕側へ{x}。{v}見た投球動作のアニメーション（体の動きは別の投手の計測データ）。",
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
  var playing = !reduce, speed = 1, t0 = null, CYCLE = A * 1000 / 0.5;   // 実際の半分の速さ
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
  stage.addEventListener("pointerdown", function (e) {
    drag = { x: e.clientX, a: view.a };
    try { stage.setPointerCapture(e.pointerId); } catch (err) { /* noop */ }
    svg.classList.add("is-dragging");
  });
  stage.addEventListener("pointermove", function (e) {
    if (!drag) return;
    var scale = 360 / Math.max(240, svg.getBoundingClientRect().width);
    setView(drag.a - (e.clientX - drag.x) * scale);
  });
  function endDrag() { drag = null; svg.classList.remove("is-dragging"); }
  stage.addEventListener("pointerup", endDrag);
  stage.addEventListener("pointercancel", endDrag);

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
  root.motionTR = TR;
  setView(0);
  if (playing) tNow = 0;
  render();
  syncButtons();
  if (playing) requestAnimationFrame(loop);

  // WebGL が使えれば立体の人形に切り替える（使えないときはSVGの絵のまま）
  (function () {
    if (!SCRIPT_URL) return;
    try {
      var c = document.createElement("canvas");
      if (!(c.getContext("webgl2") || c.getContext("webgl"))) return;
      var ver = (SCRIPT_URL.match(/[?&]v=([^&]+)/) || [])[1] || "";
      var url = new URL("vendor/three.module.min.js" + (ver ? "?v=" + ver : ""), SCRIPT_URL).href;
      // 古いブラウザで構文エラーにならないよう、import() は文字列から作る
      new Function("u", "return import(u)")(url).then(function (THREE) {
        try { R3 = setup3D(THREE); root.classList.add("is-3d"); drawStatic(); render(); } catch (err) { R3 = null; }
      }, function () { /* SVG のまま */ });
    } catch (err) { /* SVG のまま */ }
  })();
  root.motion3D = function () { return !!R3; };  // 確認用
})();
