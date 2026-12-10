/*
 * 共通レイアウト（ヘッダー・フッター）と各ページの表示処理。
 * データは data/*.js に入っているので、ふだんの更新でこのファイルを触る必要はありません。
 */
(function () {
  "use strict";

  var D = window.SITE_DATA || {};
  var page = document.body.getAttribute("data-page");

  var NAV = [
    { id: "home", href: "index.html", label: "トップ" },
    { id: "bio", href: "biography.html", label: "経歴" },
    { id: "character", href: "personality.html", label: "人柄" },
    { id: "places", href: "places.html", label: "ゆかりの地" },
    { id: "pitching", href: "pitching.html", label: "投球スタイル" },
    { id: "science", href: "pitching-science.html", label: "投球の科学" },
    { id: "stats", href: "stats.html", label: "年度別成績" },
    { id: "games", href: "games.html", label: "登板記録" },
    { id: "news", href: "news.html", label: "ニュース" },
    { id: "videos", href: "videos.html", label: "動画" }
  ];

  var DISCLAIMER = "非公式ファンサイト（球団・MLB・選手本人とは無関係）";

  // ---------- 小さなヘルパー ----------
  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;").replace(/'/g, "&#39;");
  }
  function val(v) { return v == null || v === "" ? "—" : esc(v); }
  function ext(url, label) {
    return '<a href="' + esc(url) + '" target="_blank" rel="noopener noreferrer">' + esc(label) + "</a>";
  }
  function $(id) { return document.getElementById(id); }
  function sourceList(sources, title) {
    if (!sources || !sources.length) return "";
    return '<div class="source">' + esc(title || "出典") + "：<ul>" +
      sources.map(function (s) { return "<li>" + ext(s.url, s.label) + "</li>"; }).join("") +
      "</ul></div>";
  }
  function formatDate(d) {
    // "2026-08-05" → "2026年8月5日" / "2026-08" → "2026年8月" / "2026" → "2026年"
    var p = String(d).split("-");
    var out = p[0] + "年";
    if (p[1]) out += Number(p[1]) + "月";
    if (p[2]) out += Number(p[2]) + "日";
    return out;
  }
  function byDateDesc(a, b) { return String(b.date).localeCompare(String(a.date)); }
  function newsCard(n) {
    return '<li class="news-item lang-' + esc(n.lang) + '">' +
      '<div class="news-meta"><span class="badge lang">' + ({ ja: "日本語", en: "英語", es: "スペイン語" }[n.lang] || n.lang) + "</span>" +
        "<time>" + formatDate(n.date) + "</time>" +
        '<span class="news-source">' + esc(n.source) + "</span></div>" +
      '<h3><a class="news-link" href="' + esc(n.url) + '" target="_blank" rel="noopener">' + esc(n.title) + "</a></h3>" +
      "<p>" + esc(n.summary) + "</p>" +
      '<span class="news-go" aria-hidden="true">記事を読む ↗</span></li>';
  }

  // ---------- 共通レイアウト ----------
  function renderLayout() {
    var header = document.createElement("header");
    header.className = "site-header";
    header.innerHTML =
      '<div class="wrap">' +
        '<div class="site-title">' +
          '<a class="brand" href="index.html" aria-label="センザテーラ応援サイト（非公式ファンサイト）トップページへ">' +
            '<span class="brand-name">センザテーラ応援サイト</span>' +
            '<span class="brand-tag">Unofficial fan site</span>' +
          "</a></div>" +
        '<nav aria-label="メインメニュー"><ul class="nav">' +
          NAV.map(function (n) {
            return '<li><a href="' + n.href + '"' + (n.id === page ? ' aria-current="page"' : "") + ">" + n.label + "</a></li>";
          }).join("") +
        "</ul></nav>" +
      "</div>";

    var footer = document.createElement("footer");
    footer.className = "site-footer";
    footer.innerHTML =
      '<div class="wrap">' +
        '<nav aria-label="フッターメニュー"><ul class="footer-nav">' +
          NAV.map(function (n) { return '<li><a href="' + n.href + '">' + n.label + "</a></li>"; }).join("") +
        "</ul></nav>" +
        "<p>球団名・選手名は説明のために使用しています。球団ロゴは掲載していません。" +
        "成績・記事・動画・写真の権利はそれぞれの出典元・撮影者に帰属します。</p>" +
        "<p>成績は各ページに記載した出典をもとに手作業でまとめています。最新・正確な数字は" +
        ext("https://www.mlb.com/player/antonio-senzatela-622608", "MLB.com の選手ページ") + "でご確認ください。</p>" +
        '<p class="disclaimer">' + DISCLAIMER + "</p>" +
      "</div>";

    document.body.insertBefore(header, document.body.firstChild);
    document.body.appendChild(footer);

    // キーボード操作向け：本文へスキップ
    var main = document.querySelector("main");
    if (main) {
      if (!main.id) main.id = "main";
      main.setAttribute("tabindex", "-1");
      var skip = document.createElement("a");
      skip.className = "skip-link";
      skip.href = "#" + main.id;
      skip.textContent = "本文へスキップ";
      document.body.insertBefore(skip, header);
    }

    // スマホ：メニューが横に続くことを端のぼかしで示し、今いるページを見える位置へ
    var navEl = header.querySelector(".nav"), navBox = header.querySelector("nav");
    function edges() {
      var max = navEl.scrollWidth - navEl.clientWidth;
      navBox.classList.toggle("more-left", navEl.scrollLeft > 4);
      navBox.classList.toggle("more-right", navEl.scrollLeft < max - 4);
    }
    var cur = navEl.querySelector('[aria-current="page"]');
    if (cur && navEl.scrollWidth > navEl.clientWidth) {
      navEl.scrollLeft = Math.max(0, cur.parentNode.offsetLeft - (navEl.clientWidth - cur.offsetWidth) / 2);
    }
    navEl.addEventListener("scroll", edges, { passive: true });
    window.addEventListener("resize", edges);
    edges();
  }

  // ---------- トップ ----------
  function renderHome() {
    var p = D.profile, s = D.season;
    if (!p || !s) return;

    var t = s.total;
    var ph = p.photo;
    var photo = ph ?
      '<figure class="player-photo">' +
        '<img src="' + esc(ph.src) + '" alt="' + esc(ph.alt) + '" width="400" height="500" decoding="async">' +
        "<figcaption>" + esc(ph.caption) +
          '<span class="credit">Photo: ' + ext(ph.sourceUrl, ph.author) + " / " + ext(ph.licenseUrl, ph.license) +
          "（" + ext(ph.sourceUrl, "Wikimedia Commons") + "）</span>" +
        "</figcaption></figure>"
      : "";
    var bar = [
      ["防御率", "ERA", t.ERA], ["登板", "G", t.G], ["勝敗", "W-L", t.W + "-" + t.L],
      ["セーブ", "SV", t.SV], ["奪三振", "SO", t.SO]
    ];

    $("hero").innerHTML =
      '<div class="wrap player-hero-inner">' +
        '<div class="player-id">' +
          '<p class="player-team"><b>#49</b> ' + esc(p.team) + "</p>" +
          '<h1 class="player-name"><span class="en">' + esc(p.nameEn) + '</span><span class="ja">' + esc(p.nameJa) + "</span></h1>" +
          '<p class="player-meta">' + esc(p.position) + "</p>" +
        "</div>" + photo +
      "</div>" +
      '<div class="statbar"><div class="wrap">' +
        '<p class="statbar-title">' + esc(s.year) + " シーズン成績</p>" +
        '<dl class="statbar-list">' + bar.map(function (x) {
          return '<div class="stat"><dt>' + esc(x[0]) + '<span>' + esc(x[1]) + "</span></dt><dd>" + val(x[2]) + "</dd></div>";
        }).join("") + "</dl>" +
      "</div></div>" +
      (s.highlight ? '<div class="statbar-note"><div class="wrap"><p>' + esc(s.highlight) +
        ' <a href="games.html#postseason">ポストシーズンの記録 →</a></p></div></div>' : "");

    // 選手名鑑風の顔写真（トリミングの位置・拡大率は style.css の .headshot-frame img で調整）
    var hs = p.headshot, headshot = "";
    if (hs) {
      headshot =
        '<figure class="headshot">' +
          '<div class="headshot-frame"><img src="' + esc(hs.src) + '" alt="' + esc(hs.alt) + '" decoding="async"></div>' +
          '<figcaption><span class="credit">Photo: ' + ext(hs.sourceUrl, hs.author) + " / " + ext(hs.licenseUrl, hs.license) +
            "（トリミングして使用）（" + ext(hs.sourceUrl, "Wikimedia Commons") + "）</span></figcaption>" +
        "</figure>";
    }

    var latest = $("latest-news");
    if (latest && D.news) {
      latest.innerHTML = '<ul class="news-list">' + D.news.slice().sort(byDateDesc).slice(0, 3).map(newsCard).join("") + "</ul>";
    }

    $("profile").innerHTML =
      '<div class="profile-top">' + headshot +
      '<dl class="profile-list">' +
        (p.details || []).map(function (d) {
          return "<dt>" + esc(d[0]) + "</dt><dd>" + esc(d[1]) + (d[2] ? '<span class="dd-note">' + esc(d[2]) + "</span>" : "") + "</dd>";
        }).join("") +
      "</dl></div>" +
      '<div class="profile-intro">' + (p.intro || []).map(function (t) { return "<p>" + esc(t) + "</p>"; }).join("") + "</div>" +
      '<p class="profile-more"><a href="biography.html">詳しい経歴はこちら →</a>' +
        '<span class="note">プロフィールの出典は経歴ページの「出典」にまとめています。</span></p>';

    $("season-title").textContent = s.year + "年シーズン成績";

    // ポストシーズン（data/games.js の postseason を合計）
    var post = null, ps = (D.postseason || []).filter(function (g) { return String(g.date).slice(0, 4) === String(s.year); });
    if (ps.length) {
      var outs = 0, er = 0, so = 0, bb = 0, hr = 0, h = 0;
      ps.forEach(function (g) {
        var ip = String(g.IP).split(".");
        outs += Number(ip[0]) * 3 + Number(ip[1] || 0);
        er += g.ER || 0; so += g.SO || 0; bb += g.BB || 0; hr += g.HR || 0; h += g.H || 0;
      });
      var cnt = function (re) { return ps.filter(function (g) { return re.test(g.decision || ""); }).length; };
      post = {
        label: "ポストシーズン", G: ps.length, GS: 0, W: cnt(/^勝/), L: cnt(/^敗/), SV: cnt(/^セーブ\(/),
        IP: Math.floor(outs / 3) + "." + (outs % 3), SO: so, BB: bb, HR: hr,
        ERA: outs ? (er * 27 / outs).toFixed(2) : null, WHIP: outs ? ((h + bb) * 3 / outs).toFixed(3) : null
      };
    }

    var cols = ["G", "GS", "W", "L", "SV", "IP", "SO", "BB", "HR", "ERA", "WHIP"];
    var head = ["", "登板", "先発", "勝", "敗", "S", "投球回", "奪三振", "四球", "被本", "防御率", "WHIP"];
    function row(r, cls) {
      return "<tr" + (cls ? ' class="' + cls + '"' : "") + "><td>" + esc(r.label) + "</td>" +
        cols.map(function (c) { return "<td>" + val(r[c]) + "</td>"; }).join("") + "</tr>";
    }
    $("season-table").innerHTML =
      '<table class="stats-table"><thead><tr>' + head.map(function (h) { return '<th scope="col">' + h + "</th>"; }).join("") + "</tr></thead><tbody>" +
      s.splits.map(function (r) { return row(r); }).join("") + row(t, "total") +
      (post ? row(post, "post") : "") +
      "</tbody></table>";

    var notes = s.splits.filter(function (r) { return r.note; })
      .map(function (r) { return "<li>" + esc(r.label) + "：" + esc(r.note) + "</li>"; }).join("");
    $("season-notes").innerHTML =
      '<p class="note">' + esc(s.note) + "（" + formatDate(s.asOf) + " 確認）「—」は出典で確認できなかった項目です。</p>" +
      (notes ? '<ul class="note">' + notes + "</ul>" : "") +
      sourceList(s.sources);
  }

  // ---------- 登板記録 ----------
  function renderGames() {
    var games = (D.games || []).slice().sort(byDateDesc);
    var cols = ["IP", "H", "R", "ER", "HR", "BB", "SO", "pitches", "ERA"];
    var head = ["日付", "相手", "結果", "勝敗等", "投球回", "被安打", "失点", "自責点", "被本塁打", "与四球", "奪三振", "球数", "防御率"];

    function shortDate(d) {
      var p = String(d).split("-");
      return Number(p[1]) + "/" + Number(p[2]);
    }
    function resultCell(r) {
      var cls = /^○/.test(r) ? "res-w" : /^●/.test(r) ? "res-l" : "";
      return '<span class="' + cls + '">' + esc(r) + "</span>";
    }
    function decisionBadge(d) {
      if (!d) return "—";
      var cls = /^勝/.test(d) ? "w" : /^敗/.test(d) ? "l" : /^セーブ\(/.test(d) ? "sv" : /^ホールド/.test(d) ? "hld" : "";
      return '<span class="badge ' + cls + '">' + esc(d) + "</span>";
    }

    $("games-count").textContent = games.length;
    $("games-table").innerHTML = games.length
      ? '<table class="stats-table games-table sticky1"><thead><tr>' + head.map(function (h) { return '<th scope="col">' + h + "</th>"; }).join("") + "</tr></thead><tbody>" +
        games.map(function (g) {
          return "<tr>" +
            '<th scope="row">' + shortDate(g.date) + "</th>" +
            "<td>" + (g.home === false ? "@" : "") + esc(g.opponent) + "</td>" +
            "<td>" + resultCell(g.result) + "</td>" +
            "<td>" + decisionBadge(g.decision) + "</td>" +
            cols.map(function (c) { return "<td>" + val(g[c]) + "</td>"; }).join("") +
            "</tr>";
        }).join("") + "</tbody></table>"
      : '<p style="padding:16px">まだ登板記録がありません。</p>';

    // 注目の登板・ポストシーズン：1試合ずつ「日付｜内容｜数字」の行で見せる
    var TEAM = { SD: "パドレス", TB: "レイズ", MIA: "マーリンズ", HOU: "アストロズ", LAD: "ドジャース",
      NYM: "メッツ", ARI: "ダイヤモンドバックス", PIT: "パイレーツ", STL: "カージナルス", PHI: "フィリーズ",
      BAL: "オリオールズ", CIN: "レッズ", CHC: "カブス" };
    function jaDate(d) {
      var p = String(d).split("-");
      return p.length === 3 ? Number(p[1]) + "月" + Number(p[2]) + "日" : esc(d);
    }
    function gameItem(g, round) {
      var line = [["投球回", val(g.IP)], ["被安打", val(g.H)], ["失点", val(g.R)]];
      if ("ER" in g) line.push(["自責", val(g.ER)]);
      if ("BB" in g) line.push(["四球", val(g.BB)]);
      line.push(["三振", val(g.SO)]);
      if ("pitches" in g) line.push(["球数", val(g.pitches)]);
      return '<li class="game">' +
        '<p class="game-when"><span class="game-date">' + jaDate(g.date) + "</span>" +
          (round ? '<span class="game-round">' + esc(round) + "</span>" : "") + "</p>" +
        '<div class="game-main"><p class="game-head">対' + esc(TEAM[g.opponent] || g.opponent) +
          '<small class="game-venue">（' + (g.home === false ? "敵地" : "本拠地") + "）</small>" +
          (g.result ? resultCell(g.result) : "") +
          (g.decision ? '<span class="rec">' + esc(g.decision) + "</span>" : "") + "</p>" +
          (g.memo ? '<p class="game-memo">' + esc(g.memo) + "</p>" : "") + "</div>" +
        '<dl class="game-line" style="--n:' + line.length + '">' + line.map(function (x) {
          return "<div><dt>" + x[0] + "</dt><dd>" + x[1] + "</dd></div>";
        }).join("") + "</dl></li>";
    }

    var notable = D.notableGames || [];
    if ($("notable-list")) $("notable-list").innerHTML = notable.map(function (g) { return gameItem(g); }).join("");

    var post = (D.postseason || []).slice().sort(function (a, b) { return String(a.date).localeCompare(String(b.date)); });
    if ($("postseason-list")) {
      $("postseason-list").innerHTML = post.map(function (g) { return gameItem(g, g.round); }).join("");
      // 合計（各試合の数字から計算）
      function outs(ip) { var p = String(ip).split("."); return Number(p[0]) * 3 + Number(p[1] || 0); }
      var o = 0, sum = { H: 0, R: 0, ER: 0, BB: 0, SO: 0, pitches: 0 };
      post.forEach(function (g) { o += outs(g.IP); for (var k in sum) sum[k] += Number(g[k] || 0); });
      var tot = [["登板", post.length], ["投球回", Math.floor(o / 3) + (o % 3 ? "." + (o % 3) : ".0")], ["被安打", sum.H],
        ["失点", sum.R], ["自責点", sum.ER], ["与四球", sum.BB], ["奪三振", sum.SO], ["球数", sum.pitches]];
      var sm = D.postseasonSummary;
      $("postseason-summary").innerHTML =
        '<dl class="totals">' + tot.map(function (x) { return "<div><dt>" + x[0] + "</dt><dd>" + x[1] + "</dd></div>"; }).join("") + "</dl>" +
        (sm ? '<p class="prose">' + esc(sm.text) + "</p>" : "");
    }

    var src = D.gameLogSource;
    $("gamelog-links").innerHTML = src ? "出典：" + ext(src.url, src.label) + "（全登板の記録もこちら）" : "";

    // 出典はページ末にまとめる（同じURLは1回だけ）
    var seen = {};
    function group(title, list) {
      var items = (list || []).filter(function (x) { if (!x || seen[x.url]) return false; seen[x.url] = 1; return true; });
      return items.length ? "<h3>" + esc(title) + "</h3><ul>" + items.map(function (x) { return "<li>" + ext(x.url, x.label) + "</li>"; }).join("") + "</ul>" : "";
    }
    function flat(arr) { var out = []; arr.forEach(function (g) { out = out.concat(g.sources || []); }); return out; }
    if ($("games-sources")) {
      $("games-sources").innerHTML =
        group("直近10試合・全登板の記録", [src].concat(D.gameLogLinks || [])) +
        group("注目の登板", flat(notable)) +
        group("ポストシーズン", ((D.postseasonSummary || {}).sources || []).concat(flat(post)));
    }
  }

  // ---------- ニュース ----------
  function renderNews() {
    var items = (D.news || []).slice().sort(byDateDesc);
    var current = "all";

    function draw() {
      var list = items.filter(function (n) { return current === "all" || n.lang === current; });
      var html = "", lastMonth = null;
      list.forEach(function (n) {
        var m = String(n.date).slice(0, 7);
        if (m !== lastMonth) {
          if (lastMonth !== null) html += "</ul>";
          html += '<h2 class="news-month">' + formatDate(m) + '</h2><ul class="news-list">';
          lastMonth = m;
        }
        html += newsCard(n);
      });
      if (lastMonth !== null) html += "</ul>";
      $("news-list").innerHTML = html || '<p class="note">記事はありません。</p>';
    }

    var buttons = document.querySelectorAll("#news-filters button");
    Array.prototype.forEach.call(buttons, function (b) {
      b.addEventListener("click", function () {
        current = b.getAttribute("data-lang");
        Array.prototype.forEach.call(buttons, function (x) { x.setAttribute("aria-pressed", String(x === b)); });
        draw();
      });
    });
    draw();
  }

  // ---------- 動画 ----------
  function renderVideos() {
    function officialCard(v) {
      var isYt = !!v.youtube;
      var url = isYt ? "https://www.youtube.com/watch?v=" + encodeURIComponent(v.youtube)
                     : "https://www.mlb.com/video/" + encodeURIComponent(v.slug);
      var thumb = isYt ? "https://i.ytimg.com/vi/" + encodeURIComponent(v.youtube) + "/hqdefault.jpg" : v.thumb;
      var where = isYt ? "YouTube（MLB公式チャンネル）" : "MLB.com";
      return '<article class="video-card official-card">' +
        '<div class="video-frame">' +
          '<a class="video-thumb" href="' + esc(url) + '" target="_blank" rel="noopener noreferrer" aria-label="' + esc(v.title) + "（" + where + ' で開く）">' +
            '<img src="' + esc(thumb) + '" alt="" width="640" height="360" loading="lazy" decoding="async" referrerpolicy="no-referrer">' +
            '<span class="icon" aria-hidden="true">▶</span>' +
            (v.duration ? '<span class="video-dur">' + esc(v.duration) + "</span>" : "") +
          "</a></div>" +
        '<div class="video-body">' +
          '<p class="video-date">' + formatDate(v.date) + '<span class="video-src">' + (isYt ? "YouTube · MLB" : "MLB.com") + "</span></p>" +
          "<h3>" + esc(v.title) + "</h3>" +
          '<p class="note" lang="en">（' + esc(v.original) + "）</p>" +
          "<p>" + esc(v.comment) + "</p>" +
          '<div class="links">' + ext(url, where + " で見る ↗") +
            (isYt ? '<button type="button" class="video-play" data-id="' + esc(v.youtube) + '" data-title="' + esc(v.title) + '">ここで再生</button>' : "") +
          "</div>" +
        "</div></article>";
    }
    if ($("official-verified")) $("official-verified").textContent = formatDate(D.officialVideosVerified);
    if ($("official-grid")) $("official-grid").innerHTML = (D.officialVideos || []).map(officialCard).join("");
    if ($("team-grid")) $("team-grid").innerHTML = (D.officialTeamMoments || []).map(officialCard).join("");
    Array.prototype.forEach.call(document.querySelectorAll("#official-grid img, #team-grid img"), function (img) {
      img.addEventListener("error", function () { img.remove(); });
    });

    $("channels").innerHTML = (D.videoChannels || []).map(function (c) {
      var initial = '<span class="channel-initial" aria-hidden="true">' + esc(c.initial || String(c.name).charAt(0)) + "</span>";
      var icon = c.icon
        ? '<img class="channel-icon" src="' + esc(c.icon) + '" alt="" width="48" height="48" loading="lazy" referrerpolicy="no-referrer">'
        : "";
      return '<div class="card channel-card"><span class="channel-avatar">' + initial + icon + "</span>" +
        '<div class="channel-text"><strong>' + ext(c.url, c.name) + "</strong>" +
        '<p style="margin:4px 0 0">' + esc(c.description) + "</p></div></div>";
    }).join("");
    // アイコンが読み込めなかったら頭文字の丸アイコンだけを残す
    Array.prototype.forEach.call(document.querySelectorAll("#channels .channel-icon"), function (img) {
      img.addEventListener("error", function () { img.remove(); });
    });

    $("video-grid").innerHTML = (D.videos || []).map(function (v) {
      var watch = "https://www.youtube.com/watch?v=" + encodeURIComponent(v.id);
      return '<article class="video-card">' +
        '<div class="video-frame">' +
          '<a class="video-thumb" href="' + esc(watch) + '" target="_blank" rel="noopener noreferrer" aria-label="' + esc(v.title) + '（YouTube で開く）">' +
            '<img src="https://i.ytimg.com/vi/' + encodeURIComponent(v.id) + '/hqdefault.jpg" alt="" width="480" height="360" loading="lazy" decoding="async">' +
            '<span class="icon" aria-hidden="true">▶</span>' +
          "</a></div>" +
        '<div class="video-body">' +
          "<h3>" + esc(v.title) + "</h3>" +
          '<p class="note">チャンネル：' + (v.channel ? (v.channelUrl ? ext(v.channelUrl, v.channel) : esc(v.channel)) : "YouTube の動画ページでご確認ください") + "</p>" +
          "<p>" + esc(v.comment) + "</p>" +
          '<div class="links">' + ext(watch, "YouTube で見る ↗") +
            '<button type="button" class="video-play" data-id="' + esc(v.id) + '" data-title="' + esc(v.title) + '">ここで再生</button>' +
            '<span class="note">' + formatDate(v.verified) + " 実在確認</span></div>" +
        "</div></article>";
    }).join("");

    // 再生ボタンを押したときだけ埋め込みプレーヤーを読み込む
    document.querySelector("main").addEventListener("click", function (e) {
      var btn = e.target.closest(".video-play");
      if (!btn) return;
      var iframe = document.createElement("iframe");
      iframe.src = "https://www.youtube-nocookie.com/embed/" + encodeURIComponent(btn.getAttribute("data-id")) + "?autoplay=1";
      iframe.title = btn.getAttribute("data-title");
      iframe.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";
      iframe.referrerPolicy = "strict-origin-when-cross-origin";
      iframe.allowFullscreen = true;
      var frame = btn.closest(".video-card").querySelector(".video-frame");
      frame.innerHTML = "";
      frame.appendChild(iframe);
      btn.remove();
    });
  }

  // 本文中の外部リンクは新しいタブで開く
  function externalLinksInNewTab() {
    Array.prototype.forEach.call(document.querySelectorAll('main a[href^="http"]'), function (a) {
      a.target = "_blank";
      a.rel = "noopener noreferrer";
    });
  }

  // グラフの点：タップ／クリック／カーソル／キーボードで数字を表示（スマホでも読めるように）
  function chartTips() {
    var hits = document.querySelectorAll(".chart .pt-hit");
    if (!hits.length) return;
    var tip = document.createElement("div");
    tip.className = "chart-tip";
    tip.setAttribute("role", "status");
    tip.hidden = true;
    document.body.appendChild(tip);
    var cur = null;
    function show(g) {
      cur = g;
      Array.prototype.forEach.call(hits, function (h) { h.classList.toggle("on", h === g); });
      tip.textContent = g.getAttribute("data-tip");
      tip.hidden = false;
      var r = g.querySelector(".hit").getBoundingClientRect();
      var w = tip.offsetWidth, h = tip.offsetHeight, vw = document.documentElement.clientWidth;
      var x = r.left + r.width / 2 - w / 2;
      x = Math.max(8, Math.min(vw - w - 8, x));
      var y = r.top - h - 6;
      if (y < 60) y = r.bottom + 6;
      tip.style.left = (x + window.scrollX) + "px";
      tip.style.top = (y + window.scrollY) + "px";
    }
    function hide() {
      cur = null;
      tip.hidden = true;
      Array.prototype.forEach.call(hits, function (h) { h.classList.remove("on"); });
    }
    Array.prototype.forEach.call(hits, function (g) {
      var t = g.querySelector("title");
      if (!t) return;
      g.setAttribute("data-tip", t.textContent);
      g.setAttribute("aria-label", t.textContent);
      g.setAttribute("tabindex", "0");
      g.setAttribute("role", "button");
      t.parentNode.removeChild(t);
      g.addEventListener("pointerenter", function (e) { if (e.pointerType === "mouse") show(g); });
      g.addEventListener("pointerleave", function (e) { if (e.pointerType === "mouse" && cur === g) hide(); });
      g.addEventListener("click", function (e) { e.stopPropagation(); show(g); });
      g.addEventListener("focus", function () { show(g); });
      g.addEventListener("blur", function () { if (cur === g) hide(); });
    });
    document.addEventListener("click", function () { if (cur) hide(); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && cur) hide(); });
    window.addEventListener("resize", function () { if (cur) show(cur); });
    // 折れ線グラフには数字の一覧（開閉式）を添える
    Array.prototype.forEach.call(document.querySelectorAll(".chart-fig"), function (fig) {
      if (!fig.querySelector(".chart .line")) return;
      var rows = "";
      Array.prototype.forEach.call(fig.querySelectorAll(".pt-hit[data-tip]"), function (g) {
        var t = g.getAttribute("data-tip"), i = t.indexOf("：");
        if (i > 0) rows += "<tr><th>" + esc(t.slice(0, i)) + "</th><td>" + esc(t.slice(i + 1)) + "</td></tr>";
      });
      if (!rows) return;
      var d = document.createElement("details");
      d.className = "chart-data";
      d.innerHTML = "<summary>数字の一覧</summary><table><tbody>" + rows + "</tbody></table>";
      fig.appendChild(d);
    });
  }

  // 目次：「年代　見出し」を年代チップ＋見出しに分けてカード表示
  function enhanceToc() {
    Array.prototype.forEach.call(document.querySelectorAll(".toc a"), function (a) {
      var t = a.textContent, i = t.indexOf("　");
      if (i > 0) a.innerHTML = '<span class="toc-year">' + esc(t.slice(0, i)) + '</span><span class="toc-text">' + esc(t.slice(i + 1)) + "</span>";
      else a.innerHTML = '<span class="toc-text">' + esc(t) + "</span>";
    });
  }

  // ページ上部へ戻るボタン
  function backToTop() {
    var b = document.createElement("a");
    b.href = "#top";
    b.className = "to-top";
    b.setAttribute("aria-label", "ページの先頭へ戻る");
    b.textContent = "↑";
    b.addEventListener("click", function (e) { e.preventDefault(); window.scrollTo({ top: 0, behavior: "smooth" }); });
    document.body.appendChild(b);
    function onScroll() { b.classList.toggle("show", window.scrollY > 800); }
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  renderLayout();
  enhanceToc();
  chartTips();
  backToTop();
  if (["bio", "character", "places", "pitching", "science", "stats", "games"].indexOf(page) >= 0) externalLinksInNewTab();
  if (page === "home") renderHome();
  if (page === "games") renderGames();
  if (page === "news") renderNews();
  if (page === "videos") renderVideos();
})();
