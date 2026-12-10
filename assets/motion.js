/*
 * 投球モーションの模式アニメーション
 * data/motion.js の実測値（肩とボールのリリース位置）に合わせて、
 * 捕手側から見た投球動作を SVG で動かします。
 * 腕以外の体の動きはイメージ（模式）です。
 */
(function () {
  "use strict";
  var D = (window.SITE_DATA || {}).motion;
  var root = document.getElementById("motion-box");
  if (!D || !root) return;

  var NS = "http://www.w3.org/2000/svg";
  var W = 440, H = 380, X0 = 262, G = 352, K = 44; // 原点（x=0）と地面、1フィート=44px
  function px(p) { return [X0 + p[0] * K, G - p[1] * K]; }
  function lerp(a, b, t) { return a + (b - a) * t; }
  function lp(p, q, t) { return [lerp(p[0], q[0], t), lerp(p[1], q[1], t)]; }
  function ease(t) { return t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2; }
  function clamp(t) { return Math.max(0, Math.min(1, t)); }
  function seg(t, a, b) { return clamp((t - a) / (b - a)); }
  function el(name, attrs, parent) {
    var e = document.createElementNS(NS, name);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    (parent || svg).appendChild(e);
    return e;
  }
  function fmtCm(ft) { return Math.round(ft * 30.48) + "cm"; }

  var byYear = {};
  D.forEach(function (d) { byYear[d.year] = d; });
  var years = [2021, 2025, 2026].filter(function (y) { return byYear[y]; });
  var current = years[years.length - 1];

  // ---------- SVG の骨組み ----------
  var stage = root.querySelector(".motion-stage");
  var svg = document.createElementNS(NS, "svg");
  svg.setAttribute("viewBox", "0 0 " + W + " " + H);
  svg.setAttribute("class", "motion-svg");
  svg.setAttribute("role", "img");
  stage.appendChild(svg);
  var title = el("title", {});

  // 目盛り（高さ）
  var grid = el("g", { "class": "m-grid" });
  for (var z = 1; z <= 7; z++) {
    if (z === 7) continue;
    var y = G - z * K;
    el("line", { x1: 30, x2: W - 10, y1: y, y2: y }, grid);
    var t = el("text", { x: 26, y: y + 4, "text-anchor": "end" }, grid);
    t.textContent = Math.round(z * 30.48) + "";
  }
  var unit = el("text", { x: 26, y: G - 6.5 * K + 4, "text-anchor": "end", "class": "m-unit" }, grid);
  unit.textContent = "cm";
  // 地面とマウンド
  el("path", { d: "M30 " + G + " Q" + X0 + " " + (G - 10) + " " + (W - 10) + " " + G, "class": "m-mound" });
  el("line", { x1: X0 - 0.75 * K, x2: X0 + 0.75 * K, y1: G - 3, y2: G - 3, "class": "m-rubber" });

  // 他の年の腕の線（薄く）
  var ghosts = el("g", { "class": "m-ghosts" });
  // 腕の角度の補助線と弧
  var guide = el("g", { "class": "m-guide" });
  var gLine = el("line", {}, guide);
  var gHz = el("line", {}, guide);
  var gArc = el("path", {}, guide);
  var gTxt = el("text", { "class": "m-angle" }, guide);

  // 体（身長185cmの体格比に合わせた骨格）
  var body = el("g", { "class": "m-body" });
  function part(cls) { return el("path", { "class": cls }, body); }
  var legB = { thigh: part("m-pants"), shin: part("m-pants"), sock: part("m-sock"), foot: part("m-shoe") };
  var legF = { thigh: part("m-pants"), shin: part("m-pants"), sock: part("m-sock"), foot: part("m-shoe") };
  var pelvis = part("m-pants");
  var torso = part("m-jersey");
  var belt = part("m-belt");
  var armG = { upper: part("m-jersey"), fore: part("m-skin"), glove: part("m-glove") };
  var neck = part("m-skin");
  var head = el("ellipse", { "class": "m-head" }, body);
  var cap = part("m-cap");
  var brim = part("m-cap");
  var armT = { upper: part("m-sleeve"), fore: part("m-arm"), hand: part("m-hand") };
  var trail = el("path", { "class": "m-trail" });
  var ball = el("circle", { r: 5, "class": "m-ball" });
  var flash = el("circle", { r: 10, "class": "m-flash" });
  var label = el("g", { "class": "m-label" });
  var lbl1 = el("text", {}, label);
  var lbl2 = el("text", {}, label);

  // ---------- ポーズ ----------
  function poses(d) {
    var S = [d.shoulderX, d.shoulderZ], B = [d.ballX, d.ballZ];
    var rel = {
      S: S,
      Gs: [S[0] + 1.3, S[1] - 0.32],
      P: [S[0] + 0.85, S[1] - 1.75],
      kneeF: [S[0] + 1.75, 1.4], footF: [S[0] + 1.75, 0.05],
      kneeB: [S[0] + 0.2, 1.4], footB: [S[0] + 0.1, 0.5]
    };
    var set = {
      S: [-0.65, 4.95], Gs: [0.65, 4.95], P: [0, 3.1],
      kneeF: [0.42, 1.6], footF: [0.35, 0.05], kneeB: [-0.3, 1.6], footB: [-0.35, 0.05]
    };
    var lift = {
      S: [-0.63, 5.0], Gs: [0.65, 4.95], P: [0.05, 3.15],
      kneeF: [0.6, 3.0], footF: [0.45, 1.55], kneeB: [-0.3, 1.6], footB: [-0.35, 0.05]
    };
    var follow = {
      S: [S[0] + 0.55, S[1] - 0.75], Gs: [S[0] + 1.75, S[1] - 0.85], P: [S[0] + 1.15, S[1] - 2.0],
      kneeF: [S[0] + 1.65, 1.35], footF: [S[0] + 1.5, 0.05], kneeB: [S[0] + 0.55, 1.4], footB: [S[0] + 0.2, 0.7]
    };
    return { set: set, lift: lift, rel: rel, follow: follow, B: B };
  }
  function blend(a, b, t) {
    var o = {};
    for (var k in a) o[k] = lp(a[k], b[k], t);
    return o;
  }

  // 0〜1 の時間で姿勢を返す
  function frame(d, t) {
    var p = poses(d), body, hand, elbow;
    if (t < 0.22) body = blend(p.set, p.lift, ease(seg(t, 0, 0.22)));
    else if (t < 0.56) body = blend(p.lift, p.rel, ease(seg(t, 0.22, 0.56)));
    else body = blend(p.rel, p.follow, ease(seg(t, 0.56, 0.78)));
    var S = body.S, ang = d.angle * Math.PI / 180;
    var L = Math.hypot(p.B[0] - d.shoulderX, p.B[1] - d.shoulderZ);
    var mid = lp(body.S, body.Gs, 0.5);
    if (t < 0.22) {
      // セット：胸の前でグラブと合わせる
      hand = [mid[0] - 0.05, mid[1] - 0.75];
      elbow = [S[0] - 0.25, S[1] - 0.85];
    } else if (t < 0.46) {
      // テイクバック：下から後ろへ回して、ひじを上げる
      var u = ease(seg(t, 0.22, 0.46));
      var a0 = -100 * Math.PI / 180, a1 = (d.angle + 62) * Math.PI / 180;
      var a = lerp(a0, a1, u);
      var r = lerp(0.9, 0.95, u);
      hand = [S[0] - Math.cos(a) * r, S[1] + Math.sin(a) * r];
      elbow = [S[0] - Math.cos(ang) * 0.95, S[1] + Math.sin(ang) * 0.95 * u];
    } else if (t < 0.56) {
      // 加速からリリースへ
      var v = ease(seg(t, 0.46, 0.56));
      var a2 = lerp((d.angle + 62), d.angle, v) * Math.PI / 180;
      var r2 = lerp(0.95, L, v);
      hand = [S[0] - Math.cos(a2) * r2, S[1] + Math.sin(a2) * r2];
      elbow = [S[0] - Math.cos(ang) * L * 0.5, S[1] + Math.sin(ang) * L * 0.5 + 0.08 * (1 - v)];
    } else {
      // フォロースルー：体の前を通ってグラブ側のひざへ
      var w = ease(seg(t, 0.56, 0.8));
      var rh = [S[0] - Math.cos(ang) * L, S[1] + Math.sin(ang) * L];
      var end = [body.P[0] + 0.9, 1.75];
      var ctl = [S[0] + 0.3, S[1] + 0.9];
      hand = [
        (1 - w) * (1 - w) * rh[0] + 2 * (1 - w) * w * ctl[0] + w * w * end[0],
        (1 - w) * (1 - w) * rh[1] + 2 * (1 - w) * w * ctl[1] + w * w * end[1]
      ];
      elbow = lp(lp(S, rh, 0.5), [S[0] + 0.55, S[1] - 0.55], w);
    }
    return { b: body, hand: hand, elbow: elbow, p: p };
  }

  function pts(list) { return list.map(function (q) { return px(q).join(","); }).join(" "); }

  var trailPts = [];
  // ---------- 骨格の計算 ----------
  var LEN = { upper: 1.13, fore: 1.24, thigh: 1.49, shin: 1.42 }; // フィート
  function sub(a, b) { return [a[0] - b[0], a[1] - b[1]]; }
  function add(a, b) { return [a[0] + b[0], a[1] + b[1]]; }
  function mul(a, k) { return [a[0] * k, a[1] * k]; }
  function len(a) { return Math.hypot(a[0], a[1]); }
  // 2本の骨の逆運動学：根元 a から先端 c に届く関節位置（hint に近い側）
  function ik(a, c, l1, l2, hint) {
    var v = sub(c, a), d = len(v), u = mul(v, 1 / (d || 1));
    if (d >= l1 + l2 - 1e-3) { c = add(a, mul(u, l1 + l2 - 1e-3)); d = l1 + l2 - 1e-3; }
    if (d < Math.abs(l1 - l2) + 1e-3) d = Math.abs(l1 - l2) + 1e-3;
    var cosA = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), A = Math.acos(Math.max(-1, Math.min(1, cosA)));
    var c1 = [u[0] * Math.cos(A) - u[1] * Math.sin(A), u[0] * Math.sin(A) + u[1] * Math.cos(A)];
    var c2 = [u[0] * Math.cos(-A) - u[1] * Math.sin(-A), u[0] * Math.sin(-A) + u[1] * Math.cos(-A)];
    var j1 = add(a, mul(c1, l1)), j2 = add(a, mul(c2, l1));
    var j = len(sub(j1, hint)) <= len(sub(j2, hint)) ? j1 : j2;
    return { joint: j };
  }
  // 太さが変わる骨（両端が丸い）
  function limb(p, q, w1, w2) {
    var P = px(p), Q = px(q), dx = Q[0] - P[0], dy = Q[1] - P[1], n = Math.hypot(dx, dy) || 1;
    var nx = -dy / n, ny = dx / n, r1 = w1 * K / 2, r2 = w2 * K / 2;
    var a1 = [P[0] + nx * r1, P[1] + ny * r1], a2 = [Q[0] + nx * r2, Q[1] + ny * r2];
    var b2 = [Q[0] - nx * r2, Q[1] - ny * r2], b1 = [P[0] - nx * r1, P[1] - ny * r1];
    return "M" + a1 + " L" + a2 + " A" + r2 + " " + r2 + " 0 0 0 " + b2 + " L" + b1 + " A" + r1 + " " + r1 + " 0 0 0 " + a1 + " Z";
  }
  function poly(list) { return "M" + list.map(function (q) { return px(q).join(","); }).join(" L") + " Z"; }
  function smooth(list) {
    // 点列を丸めた閉じた輪郭に
    var P = list.map(px), n = P.length, d = "";
    for (var i = 0; i < n; i++) {
      var a = P[i], b = P[(i + 1) % n], m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
      d += (i === 0 ? "M" + m : " Q" + b + " " + [(b[0] + P[(i + 2) % n][0]) / 2, (b[1] + P[(i + 2) % n][1]) / 2]);
    }
    return d + " Z";
  }
  function drawLeg(L, hip, ankle, hint, side) {
    // 正面から見た脚は手前・奥に向くので、ひざの横ずれは小さく（奥行きは縮んで見える）
    var v = sub(ankle, hip), dist = len(v), Lsum = LEN.thigh + LEN.shin;
    var ank = dist > Lsum ? add(hip, mul(v, Lsum / dist)) : ankle;
    var m = lp(hip, ank, 0.5), nv = [-v[1] / (dist || 1), v[0] / (dist || 1)];
    var bend = Math.min(0.28, Math.sqrt(Math.max(0, Lsum * Lsum / 4 - dist * dist / 4)) * 0.3);
    var k1 = add(m, mul(nv, bend)), k2 = add(m, mul(nv, -bend));
    var knee = len(sub(k1, hint)) <= len(sub(k2, hint)) ? k1 : k2;
    L.thigh.setAttribute("d", limb(hip, knee, 0.62, 0.42));
    L.shin.setAttribute("d", limb(knee, lp(knee, ank, 0.55), 0.42, 0.34));
    L.sock.setAttribute("d", limb(lp(knee, ank, 0.55), ank, 0.32, 0.24));
    // 捕手側から見た足（つま先は手前を向くので短い台形に見える）
    var toe = [ank[0] + side * 0.12, Math.max(0.02, ank[1] - 0.22)];
    L.foot.setAttribute("d", poly([[ank[0] - 0.17, ank[1] + 0.02], [ank[0] + 0.17, ank[1] + 0.02], [toe[0] + 0.2, toe[1]], [toe[0] - 0.2, toe[1]]]));
  }
  function drawArm(A, sh, hand, hint, isThrow) {
    // グラブ側の腕は手前に曲げているので、正面からは短く見える
    var l1 = isThrow ? LEN.upper : 0.95, l2 = isThrow ? LEN.fore : 0.75;
    var r = ik(sh, hand, l1, l2, hint), elb = r.joint;
    var tip = add(elb, mul(sub(hand, elb), Math.min(1, l2 / (len(sub(hand, elb)) || 1))));
    A.upper.setAttribute("d", limb(sh, elb, 0.42, 0.32));
    if (isThrow) {
      A.fore.setAttribute("d", limb(elb, lp(elb, tip, 0.86), 0.3, 0.22));
      var h = px(lp(elb, tip, 0.93));
      A.hand.setAttribute("d", "M" + (h[0] - 0.13 * K) + " " + h[1] + " a" + 0.13 * K + " " + 0.13 * K + " 0 1 0 " + 0.26 * K + " 0 a" + 0.13 * K + " " + 0.13 * K + " 0 1 0 " + (-0.26 * K) + " 0");
    } else {
      A.fore.setAttribute("d", limb(elb, lp(elb, tip, 0.85), 0.3, 0.22));
      var g = px(lp(elb, tip, 0.95)), rx = 0.3 * K, ry = 0.36 * K;
      A.glove.setAttribute("d", "M" + (g[0] - rx) + " " + g[1] + " a" + rx + " " + ry + " 0 1 0 " + 2 * rx + " 0 a" + rx + " " + ry + " 0 1 0 " + (-2 * rx) + " 0");
    }
    return tip;
  }

  var trailPts = [];
  function draw(t) {
    var d = byYear[current], f = frame(d, t), b = f.b;
    var S = b.S, Gs = b.Gs;
    var u = sub(Gs, S), ul = len(u); u = mul(u, 1 / ul);
    var nrm = [-u[1], u[0]]; if (nrm[1] < 0) nrm = mul(nrm, -1);       // 肩の線に垂直で上向き
    var mid = lp(S, Gs, 0.5);
    var hipT = [b.P[0] - 0.38, b.P[1]], hipG = [b.P[0] + 0.38, b.P[1]];
    var spine = sub(mid, b.P), sl = len(spine), sv = mul(spine, 1 / sl), sn = [sv[1], -sv[0]];
    var waist = add(b.P, mul(spine, 0.3));

    // 脚（投球側＝後ろ足、グラブ側＝踏み出した足）
    var ankB = [b.footB[0], b.footB[1] + 0.25], ankF = [b.footF[0], b.footF[1] + 0.25];
    drawLeg(legB, hipT, ankB, b.kneeB, -1);
    drawLeg(legF, hipG, ankF, b.kneeF, 1);

    // 骨盤（パンツ）と胴体（ユニフォーム）
    pelvis.setAttribute("d", smooth([
      add(waist, mul(sn, -0.52)), add(waist, mul(sn, 0.52)),
      add(hipG, mul(sn, 0.2)), add(hipG, mul(sv, -0.25)), add(hipT, mul(sv, -0.25)), add(hipT, mul(sn, -0.2))
    ]));
    torso.setAttribute("d", smooth([
      add(S, add(mul(nrm, 0.16), mul(u, -0.12))), add(mid, mul(nrm, 0.24)), add(Gs, add(mul(nrm, 0.16), mul(u, 0.12))),
      add(Gs, add(mul(nrm, -0.55), mul(u, 0.02))),
      add(waist, mul(sn, 0.5)), add(waist, mul(sn, -0.5)),
      add(S, add(mul(nrm, -0.55), mul(u, -0.02)))
    ]));
    belt.setAttribute("d", limb(add(waist, mul(sn, -0.5)), add(waist, mul(sn, 0.5)), 0.12, 0.12));

    // 首と頭
    var nb = add(mid, mul(nrm, 0.1)), nt = add(mid, mul(nrm, 0.36));
    neck.setAttribute("d", limb(nb, nt, 0.3, 0.26));
    var hc = add(mid, mul(nrm, 0.72)), hp = px(hc), rot = -Math.atan2(u[1], u[0]) * 180 / Math.PI;
    head.setAttribute("cx", hp[0]); head.setAttribute("cy", hp[1]);
    head.setAttribute("rx", 0.29 * K); head.setAttribute("ry", 0.37 * K);
    head.setAttribute("transform", "rotate(" + rot + " " + hp[0] + " " + hp[1] + ")");
    var rx = 0.31 * K, ry = 0.3 * K;
    cap.setAttribute("d", "M" + (hp[0] - rx) + " " + (hp[1] - 0.04 * K) + " A" + rx + " " + ry + " 0 0 1 " + (hp[0] + rx) + " " + (hp[1] - 0.04 * K) + " Z");
    cap.setAttribute("transform", "rotate(" + rot + " " + hp[0] + " " + hp[1] + ")");
    brim.setAttribute("d", "M" + (hp[0] - 0.34 * K) + " " + (hp[1] - 0.02 * K) + " a" + 0.34 * K + " " + 0.07 * K + " 0 1 0 " + 0.68 * K + " 0 a" + 0.34 * K + " " + 0.07 * K + " 0 1 0 " + (-0.68 * K) + " 0");
    brim.setAttribute("transform", "rotate(" + rot + " " + hp[0] + " " + hp[1] + ")");

    // 腕
    drawArm(armG, Gs, [Gs[0] - 0.3, Gs[1] - 0.75], [Gs[0] + 0.25, Gs[1] - 1.2], false);
    var tip = drawArm(armT, S, f.hand, f.elbow, true);
    f.hand = tip;

    // 手の軌跡
    if (t < 0.22) trailPts = [];
    if (t >= 0.22 && t <= 0.8) trailPts.push(px(f.hand));
    trail.setAttribute("d", trailPts.length > 1 ? "M" + trailPts.join(" L") : "");

    // ボール
    var rel = px(f.p.B);
    if (t < 0.56) {
      var hp2 = px(f.hand);
      ball.setAttribute("cx", hp2[0]); ball.setAttribute("cy", hp2[1]); ball.setAttribute("r", 5);
      ball.style.opacity = 1;
    } else {
      var k = seg(t, 0.56, 0.72);
      ball.setAttribute("cx", lerp(rel[0], X0 - 0.3 * K, k));
      ball.setAttribute("cy", lerp(rel[1], G - 2.6 * K, k));
      ball.setAttribute("r", lerp(5, 22, k * k));
      ball.style.opacity = 1 - seg(t, 0.68, 0.74);
    }
    var fl = t >= 0.55 && t < 0.66 ? 1 - seg(t, 0.55, 0.66) : 0;
    flash.setAttribute("cx", rel[0]); flash.setAttribute("cy", rel[1]);
    flash.setAttribute("r", 8 + 18 * (1 - fl));
    flash.style.opacity = fl;

    // 角度の補助線はリリース前後に表示
    var gOn = t > 0.5 ? 1 : 0.25;
    guide.style.opacity = gOn;
    label.style.opacity = 1;
  }

  function drawStatic() {
    var d = byYear[current];
    var S = px([d.shoulderX, d.shoulderZ]), B = px([d.ballX, d.ballZ]);
    gLine.setAttribute("x1", S[0]); gLine.setAttribute("y1", S[1]);
    gLine.setAttribute("x2", B[0] - (S[0] - B[0]) * 0.18); gLine.setAttribute("y2", B[1] - (S[1] - B[1]) * 0.18);
    gHz.setAttribute("x1", S[0]); gHz.setAttribute("y1", S[1]);
    gHz.setAttribute("x2", S[0] - 2.1 * K); gHz.setAttribute("y2", S[1]);
    var R = 1.1 * K, a = d.angle * Math.PI / 180;
    gArc.setAttribute("d", "M" + (S[0] - R) + " " + S[1] + " A" + R + " " + R + " 0 0 1 " + (S[0] - R * Math.cos(a)) + " " + (S[1] - R * Math.sin(a)));
    gTxt.setAttribute("x", S[0] - R - 8); gTxt.setAttribute("y", S[1] - 12);
    gTxt.setAttribute("text-anchor", "end");
    gTxt.textContent = d.angle.toFixed(1) + "°";
    lbl1.setAttribute("x", 40); lbl1.setAttribute("y", 22); lbl1.setAttribute("text-anchor", "start");
    lbl1.textContent = current + "年のリリース：高さ" + fmtCm(d.ballZ);
    lbl2.setAttribute("x", 40); lbl2.setAttribute("y", 40); lbl2.setAttribute("text-anchor", "start");
    lbl2.textContent = "体の中心から利き腕側へ" + fmtCm(-d.ballX);

    // 他の年の腕の線
    ghosts.innerHTML = "";
    years.forEach(function (y) {
      if (y === current) return;
      var o = byYear[y], s = px([o.shoulderX, o.shoulderZ]), bb = px([o.ballX, o.ballZ]);
      el("line", { x1: s[0], y1: s[1], x2: bb[0], y2: bb[1] }, ghosts);
      el("circle", { cx: bb[0], cy: bb[1], r: 4 }, ghosts);
      el("title", {}, ghosts).textContent = y + "年：" + o.angle.toFixed(1) + "°";
    });
    title.textContent = current + "年のリリース：腕の角度" + d.angle.toFixed(1) + "°、ボールの高さ" + fmtCm(d.ballZ) +
      "、体の中心から利き腕側へ" + fmtCm(-d.ballX) + "。捕手側から見た模式アニメーション。";

    // 数値パネル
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
  var playing = !reduce, speed = 1, t0 = null, tNow = 0.56 * 0.85, CYCLE = 2600;
  function render() { draw(Math.min(tNow / 0.85, 1)); }
  var btnPlay = root.querySelector(".motion-play");
  var btnSlow = root.querySelector(".motion-slow");
  var yearBox = root.querySelector(".motion-years");

  years.forEach(function (y) {
    var b = document.createElement("button");
    b.type = "button"; b.textContent = y + "年"; b.setAttribute("data-year", y);
    b.setAttribute("aria-pressed", y === current ? "true" : "false");
    b.addEventListener("click", function () {
      current = y; trailPts = [];
      Array.prototype.forEach.call(yearBox.children, function (c) {
        c.setAttribute("aria-pressed", c === b ? "true" : "false");
      });
      drawStatic(); render();
    });
    yearBox.appendChild(b);
  });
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
    var tt = base + (ts - t0) / CYCLE * speed;
    tNow = tt % 1.0;
    // 最後の 20% は静止（余韻）
    render();
    requestAnimationFrame(loop);
  }
  // 画面外では止める
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting && playing) { playing = false; root.dataset.paused = "1"; syncButtons(); }
        else if (e.isIntersecting && root.dataset.paused === "1" && !reduce) { root.dataset.paused = ""; playing = true; t0 = null; syncButtons(); requestAnimationFrame(loop); }
      });
    }).observe(root);
  }
  drawStatic();
  if (playing) tNow = 0;
  render();
  syncButtons();
  if (playing) requestAnimationFrame(loop);
})();
