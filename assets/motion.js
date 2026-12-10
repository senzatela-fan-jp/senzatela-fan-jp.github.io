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
  var LEN = { upper: 1.13, fore: 1.24, gfore: 1.0, thigh: 1.49, shin: 1.42 };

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
  function keyframes(d) {
    var ext = d.extension, B = [d.ballX, ext, d.ballZ];
    var S = [d.shoulderX, ext - 0.35, d.shoulderZ];
    var Gs = add(S, [1.25, 0.25, -0.3]);
    var P = add(S, [0.8, -0.55, -1.75]);
    var set = {
      S: [0, -0.62, 4.95], G: [0, 0.62, 4.95], P: [0, 0.1, 3.15],
      kT: [-0.1, -0.35, 1.6], aT: [0, -0.3, 0.28], kG: [-0.1, 0.6, 1.6], aG: [0, 0.85, 0.28],
      eT: [-0.45, -0.55, 4.05], hT: [-0.65, 0.0, 4.35], eG: [-0.45, 0.55, 4.05], hG: [-0.7, 0.1, 4.3]
    };
    var lift = {
      S: [0, -0.62, 5.0], G: [0, 0.6, 4.95], P: [0, 0.0, 3.2],
      kT: [-0.1, -0.3, 1.62], aT: [0, -0.3, 0.28], kG: [-1.0, 0.35, 3.0], aG: [-0.45, 0.4, 1.7],
      eT: [-0.45, -0.55, 4.1], hT: [-0.65, 0.0, 4.4], eG: [-0.45, 0.5, 4.1], hG: [-0.7, 0.1, 4.35]
    };
    var cock = {
      S: [-0.3, 1.55, 4.55], G: [0.35, 2.85, 4.45], P: [0.05, 2.3, 2.8],
      kT: [-0.4, 1.15, 1.25], aT: [-0.2, 0.3, 0.45], kG: [0.35, 3.9, 1.5], aG: [0.3, 4.6, 0.28],
      eT: [-1.35, 1.2, 4.7], hT: [-1.55, 0.95, 5.55], eG: [0.75, 3.75, 4.35], hG: [0.6, 4.25, 3.9]
    };
    var rel = {
      S: S, G: Gs, P: P,
      kT: add(P, [-0.45, -1.15, -1.35]), aT: add(P, [-0.6, -2.3, -2.05]),
      kG: add(P, [0.95, 0.45, -1.25]), aG: [S[0] + 1.75, ext - 1.2, 0.28],
      eT: add(lp(S, B, 0.48), [0.05, -0.12, -0.1]), hT: B,
      eG: add(Gs, [0.35, -0.25, -0.95]), hG: add(Gs, [-0.35, 0.35, -0.8])
    };
    var follow = {
      S: add(S, [0.6, 0.35, -0.8]), G: add(Gs, [0.45, -0.55, -0.6]), P: add(P, [0.3, 0.1, -0.2]),
      kT: add(P, [-0.05, -0.65, -0.95]), aT: add(P, [0.05, -1.7, -1.1]),
      kG: rel.kG, aG: rel.aG,
      eT: add(S, [1.2, 1.0, -1.4]), hT: [S[0] + 2.1, ext - 0.6, 1.7],
      eG: add(Gs, [0.6, -0.9, -0.75]), hG: add(Gs, [0.3, -0.4, -1.0])
    };
    return { set: set, lift: lift, cock: cock, rel: rel, follow: follow, B: B };
  }
  function blend(a, b, t) { var o = {}; for (var k in a) o[k] = lp(a[k], b[k], t); return o; }

  function pose(d, t) {
    var f = keyframes(d), p;
    if (t < 0.2) p = blend(f.set, f.lift, ease(seg(t, 0, 0.2)));
    else if (t < 0.44) p = blend(f.lift, f.cock, ease(seg(t, 0.2, 0.44)));
    else if (t < 0.56) p = blend(f.cock, f.rel, ease(seg(t, 0.44, 0.56)));
    else p = blend(f.rel, f.follow, ease(seg(t, 0.56, 0.8)));
    // 体の向き：肩の線（投球側→グラブ側）を左に90°回した向きが胸の正面
    var u = norm(sub(p.G, p.S));
    var fwd = norm([-u[1], u[0], 0]);
    var hipT = add(p.P, mul(u, -0.38)), hipG = add(p.P, mul(u, 0.38));
    var lT = ik(hipT, p.aT, LEN.thigh, LEN.shin, p.kT);
    var lG = ik(hipG, p.aG, LEN.thigh, LEN.shin, p.kG);
    var aT = ik(p.S, p.hT, LEN.upper, LEN.fore, p.eT);
    var aG = ik(p.G, p.hG, LEN.upper, LEN.gfore, p.eG);
    return {
      S: p.S, G: p.G, P: p.P, u: u, fwd: fwd, hipT: hipT, hipG: hipG,
      kneeT: lT.joint, ankT: lT.end, kneeG: lG.joint, ankG: lG.end,
      elbT: aT.joint, handT: aT.end, elbG: aG.joint, handG: aG.end, B: f.B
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
    return { d: smoothClosed(hull(pts)), z: proj(center)[2] };
  }

  // ---------- 1コマ描画 ----------
  var trail3 = [], parts = [];
  function item(cls, d, z) { parts.push({ cls: cls, d: d, z: z }); }
  function limb3(cls, a, b, w1, w2, bias) {
    var A = proj(a), B = proj(b);
    item(cls, capsule(A, B, w1, w2), (A[2] + B[2]) / 2 + (bias || 0));
  }

  function drawGround() {
    gGround.innerHTML = "";
    var pts = [];
    for (var i = 0; i < 64; i++) {
      var th = i / 64 * Math.PI * 2;
      pts.push(proj([Math.cos(th) * 9, 1.5 + Math.sin(th) * 9, 0]));
    }
    el("path", { d: "M" + pts.map(function (p) { return p[0] + "," + p[1]; }).join(" L") + " Z", "class": "m-mound" }, gGround);
    var r = [[-1, -0.5, 0], [1, -0.5, 0], [1, 0, 0], [-1, 0, 0]].map(proj);
    el("path", { d: "M" + r.map(function (p) { return p[0] + "," + p[1]; }).join(" L") + " Z", "class": "m-rubber" }, gGround);
    var h1 = proj([0, 8.0, 0]), h2 = proj([0, 10.0, 0]);
    el("line", { x1: h1[0], y1: h1[1], x2: h2[0], y2: h2[1], "class": "m-home" }, gGround);
    var ah = proj([0, 10.8, 0]);
    if (Math.abs(view.a - 180) > 35) el("text", { x: ah[0], y: ah[1] + 4, "text-anchor": "middle", "class": "m-home-t" }, gGround).textContent = "本塁へ";
  }

  function draw(t) {
    var d = byYear[current], b = pose(d, t);
    parts = [];
    var u = b.u, f = b.fwd;
    var mid = lp(b.S, b.G, 0.5);
    var spine = norm(sub(mid, b.P));
    var side = norm(cross(f, spine));          // 胴体の左右の軸
    var waist = lp(b.P, mid, 0.3);

    // 脚
    [[b.hipT, b.kneeT, b.ankT], [b.hipG, b.kneeG, b.ankG]].forEach(function (L) {
      limb3("m-pants", L[0], L[1], 0.6, 0.42);
      limb3("m-pants", L[1], lp(L[1], L[2], 0.55), 0.42, 0.34);
      limb3("m-sock", lp(L[1], L[2], 0.55), L[2], 0.32, 0.25);
      var toe = add(add(L[2], mul(f, 0.75)), [0, 0, -0.2]);
      limb3("m-shoe", add(L[2], [0, 0, -0.12]), toe, 0.3, 0.24);
    });
    // 骨盤・胴体
    var pv = blob(add(b.P, mul(spine, 0.1)), side, f, spine, 0.6, 0.42, 0.42);
    item("m-pants", pv.d, pv.z);
    var ch = blob(lp(waist, mid, 0.55), side, f, spine, 0.78, 0.45, 0.95);
    item("m-jersey", ch.d, ch.z);
    limb3("m-belt", add(add(waist, mul(side, -0.5)), mul(f, 0.1)), add(add(waist, mul(side, 0.5)), mul(f, 0.1)), 0.12, 0.12, 0.02);
    // 首・頭・帽子
    limb3("m-skin", add(mid, mul(spine, 0.1)), add(mid, mul(spine, 0.4)), 0.32, 0.28);
    var hc = add(add(mid, mul(spine, 0.75)), mul(f, 0.05));
    var hd = blob(hc, side, f, spine, 0.3, 0.32, 0.38);
    item("m-head", hd.d, hd.z);
    var cp = blob(add(hc, mul(spine, 0.17)), side, f, spine, 0.32, 0.34, 0.22);
    item("m-cap", cp.d, cp.z + 0.01);
    limb3("m-cap", add(add(hc, mul(spine, 0.12)), mul(f, 0.25)), add(add(hc, mul(spine, 0.1)), mul(f, 0.55)), 0.3, 0.26, 0.02);
    // グラブ側の腕
    limb3("m-jersey", b.G, b.elbG, 0.42, 0.32);
    limb3("m-skin", b.elbG, lp(b.elbG, b.handG, 0.8), 0.3, 0.22);
    var gp = proj(b.handG);
    item("m-glove", circleD(gp, 0.33 * K), gp[2]);
    // 投球側の腕
    limb3("m-sleeve", b.S, b.elbT, 0.42, 0.32);
    limb3("m-arm", b.elbT, lp(b.elbT, b.handT, 0.9), 0.3, 0.22);
    var hp = proj(lp(b.elbT, b.handT, 0.94));
    item("m-hand", circleD(hp, 0.13 * K), hp[2] + 0.01);

    parts.sort(function (a, c) { return a.z - c.z; });
    gBody.innerHTML = parts.map(function (p) { return '<path class="' + p.cls + '" d="' + p.d + '"/>'; }).join("");

    // 手の軌跡（3Dで記録して毎回投影）
    if (t < 0.2) trail3 = [];
    if (t >= 0.2 && t <= 0.8) trail3.push(b.handT);
    trail.setAttribute("d", trail3.length > 1 ? "M" + trail3.map(function (p) { var q = proj(p); return q[0] + "," + q[1]; }).join(" L") : "");

    // ボール
    if (t < 0.56) {
      var bp = proj(b.handT);
      ball.setAttribute("cx", bp[0]); ball.setAttribute("cy", bp[1]); ball.style.opacity = 1;
    } else {
      var k = seg(t, 0.56, 0.72), q = proj(add(b.B, [0, 9 * k, -1.2 * k]));
      ball.setAttribute("cx", q[0]); ball.setAttribute("cy", q[1]);
      ball.style.opacity = 1 - seg(t, 0.66, 0.74);
    }
    var rp = proj(b.B), fl = t >= 0.55 && t < 0.66 ? 1 - seg(t, 0.55, 0.66) : 0;
    flash.setAttribute("cx", rp[0]); flash.setAttribute("cy", rp[1]);
    flash.setAttribute("r", 8 + 18 * (1 - fl)); flash.style.opacity = fl;
  }

  function viewName(a) {
    a = ((a % 360) + 360) % 360;
    if (a < 23 || a >= 338) return "捕手側から";
    if (a < 68) return "捕手と三塁の間から";
    if (a < 113) return "三塁側から";
    if (a < 158) return "三塁側の後ろから";
    if (a < 203) return "背中側（センター側）から";
    if (a < 248) return "一塁側の後ろから";
    if (a < 293) return "一塁側から";
    return "捕手と一塁の間から";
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
      el("title", {}, gGhost).textContent = y + "年：" + o.angle.toFixed(1) + "°";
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
    lbl1.textContent = current + "年のリリース：高さ" + fmtCm(d.ballZ);
    lbl2.textContent = "利き腕側へ" + fmtCm(-d.ballX) + "・投手板から" + fmtCm(d.extension) + "前";
    lblView.textContent = viewName(view.a);
    title.textContent = current + "年のリリース：腕の角度" + d.angle.toFixed(1) + "°、ボールの高さ" + fmtCm(d.ballZ) +
      "、体の中心から利き腕側へ" + fmtCm(-d.ballX) + "。" + viewName(view.a) + "見た模式アニメーション。";

    var dl = root.querySelector(".motion-values");
    if (dl) {
      dl.innerHTML =
        "<div><dt>腕の角度</dt><dd>" + d.angle.toFixed(1) + "°</dd></div>" +
        "<div><dt>リリースの高さ</dt><dd>" + fmtCm(d.ballZ) + "</dd></div>" +
        "<div><dt>利き腕側への幅</dt><dd>" + fmtCm(-d.ballX) + "</dd></div>" +
        "<div><dt>肩の高さ</dt><dd>" + fmtCm(d.shoulderZ) + "</dd></div>" +
        "<div><dt>エクステンション</dt><dd>" + fmtCm(d.extension) + "</dd></div>" +
        "<div><dt>4シーム平均</dt><dd>" + d.ffVelo.toFixed(1) + "mph</dd></div>";
    }
  }

  // ---------- 操作 ----------
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var playing = !reduce, speed = 1, t0 = null, CYCLE = 2600;
  var tNow = 0.56 * 0.85;
  function render() { draw(Math.min(tNow / 0.85, 1)); }
  var btnPlay = root.querySelector(".motion-play");
  var btnSlow = root.querySelector(".motion-slow");
  var yearBox = root.querySelector(".motion-years");
  var range = root.querySelector(".motion-angle");
  var presets = root.querySelector(".motion-views");

  years.forEach(function (y) {
    var b = document.createElement("button");
    b.type = "button"; b.textContent = y + "年"; b.setAttribute("data-year", y);
    b.setAttribute("aria-pressed", y === current ? "true" : "false");
    b.addEventListener("click", function () {
      current = y; trail3 = [];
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
  if (presets) [[0, "捕手側"], [90, "三塁側"], [180, "背中側"], [270, "一塁側"]].forEach(function (v) {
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
    btnPlay.textContent = playing ? "一時停止" : "再生";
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
  setView(0);
  if (playing) tNow = 0;
  render();
  syncButtons();
  if (playing) requestAnimationFrame(loop);
})();
