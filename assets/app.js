/*
 * 共通レイアウト（ヘッダー・フッター）と各ページの表示処理。
 * データは data/*.js に入っているので、ふだんの更新でこのファイルを触る必要はありません。
 */
(function () {
  "use strict";

  var D = window.SITE_DATA || {};
  var page = document.body.getAttribute("data-page");

  // ---------- 言語（日本語が元。英語・スペイン語は data/i18n.<言語>.js の辞書で置き換える） ----------
  var LANG = (document.documentElement.getAttribute("lang") || "ja").slice(0, 2);
  var DICT = (window.SITE_I18N || {}).t || {};
  function T(s) {
    if (s == null) return s;
    var k = String(s);
    return Object.prototype.hasOwnProperty.call(DICT, k) ? DICT[k] : k;
  }
  // データ内の画像パス（assets/...）は、en/・es/ のページからは1つ上を指す
  function asset(u) { return LANG !== "ja" && u && !/^(https?:|\/|\.\.\/)/.test(u) ? "../" + u : u; }
  var LOCALE = { ja: "ja-JP", en: "en-US", es: "es-ES" }[LANG] || "ja-JP";

  // desc はトップページの案内カードと同じ説明文（各ページ末尾の「関連ページ」にも使う）
  var NAV = [
    { id: "home", href: "index.html", label: "トップ" },
    { id: "bio", href: "biography.html", label: "経歴", desc: "ベネズエラでの契約から世界一・再契約までの歩み" },
    { id: "stats", href: "stats.html", label: "年度別成績", desc: "メジャー・マイナーの年度ごとの成績と、2017〜2026年のシーズン別ページ" },
    { id: "games", href: "games.html", label: "登板記録", desc: "試合ごとの登板内容とポストシーズン" },
    { id: "pitching", href: "pitching.html", label: "投球スタイル", desc: "打たせて取る先発からリリーフへ、投球内容の変化" },
    { id: "science", href: "pitching-science.html", label: "投球の科学", desc: "腕の角度・進入角・回転効率などのデータ分析と投球映像" },
    { id: "news", href: "news.html", label: "ニュース", desc: "日本語・英語・スペイン語の記事リンク集" },
    { id: "character", href: "personality.html", label: "人柄", desc: "呼び名、母への思い、仲間との絆、日本のファンへの言葉" },
    { id: "places", href: "places.html", label: "ゆかりの地", desc: "バレンシアからミルウォーキーまで、土地ごとの物語" },
    { id: "music", href: "music.html", label: "登場曲", desc: "球場で流れた歴代の登場曲と、その原曲" },
    { id: "gear", href: "gear.html", label: "道具", desc: "グラブやスパイクなど、試合で使ってきた道具" },
    { id: "videos", href: "videos.html", label: "動画", desc: "センザテーラ投手を紹介している日本のYouTuberの動画" }
  ];
  // 各ページの末尾に出す「関連ページ」
  var RELATED = {
    bio: ["character", "places", "stats", "pitching"],
    character: ["bio", "music", "gear"],
    places: ["bio", "character"],
    pitching: ["science", "stats", "games"],
    science: ["pitching", "stats", "games"],
    stats: ["games", "pitching", "bio"],
    games: ["stats", "news", "pitching"],
    news: ["games", "bio", "videos"],
    videos: ["news", "pitching", "character"],
    music: ["character", "gear", "videos"],
    gear: ["music", "character", "pitching"]
  };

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
    return '<div class="source">' + esc(title || T("出典")) + T("：") + "<ul>" +
      sources.map(function (s) { return "<li>" + ext(s.url, T(s.label)) + "</li>"; }).join("") +
      "</ul></div>";
  }
  function formatDate(d) {
    // "2026-08-05" → "2026年8月5日" / "2026-08" → "2026年8月" / "2026" → "2026年"
    var p = String(d).split("-");
    if (LANG !== "ja") {
      if (!p[1]) return p[0];
      var dt = new Date(Date.UTC(+p[0], +p[1] - 1, +(p[2] || 1)));
      var o = p[2] ? { year: "numeric", month: "short", day: "numeric", timeZone: "UTC" } : { year: "numeric", month: "long", timeZone: "UTC" };
      return dt.toLocaleDateString(LOCALE, o);
    }
    var out = p[0] + "年";
    if (p[1]) out += Number(p[1]) + "月";
    if (p[2]) out += Number(p[2]) + "日";
    return out;
  }
  // 試合結果「○10-7(延長10回)」・勝敗「勝(11-5)」などを各言語の表記に
  function trResult(r) {
    if (LANG === "ja" || !r) return r;
    var W = { en: "W", es: "G" }[LANG], L = { en: "L", es: "P" }[LANG];
    return String(r).replace(/^○/, W + " ").replace(/^●/, L + " ")
      .replace(/\(延長(\d+)回\)/, LANG === "en" ? " ($1 inn.)" : " ($1 entr.)");
  }
  function trDecision(d) {
    if (LANG === "ja" || !d) return d;
    var m = String(d).match(/^(勝|敗|セーブ|ホールド|セーブ失敗)(?:\((.+)\))?$/);
    if (!m) return T(d);
    var lab = { en: { "勝": "W", "敗": "L", "セーブ": "SV", "ホールド": "HLD", "セーブ失敗": "BS" },
                es: { "勝": "G", "敗": "P", "セーブ": "SV", "ホールド": "HLD", "セーブ失敗": "SV fallido" } }[LANG][m[1]];
    return lab + (m[2] ? " (" + m[2] + ")" : "");
  }
  function byDateDesc(a, b) { return String(b.date).localeCompare(String(a.date)); }
  function newsCard(n) {
    return '<li class="news-item lang-' + esc(n.lang) + '">' +
      '<div class="news-meta"><span class="badge lang">' + T({ ja: "日本語", en: "英語", es: "スペイン語" }[n.lang] || n.lang) + "</span>" +
        "<time datetime=\"" + esc(n.date) + "\">" + formatDate(n.date) + "</time>" +
        '<span class="news-source">' + esc(T(n.source)) + "</span></div>" +
      '<h3><a class="news-link" href="' + esc(n.url) + '" target="_blank" rel="noopener">' + esc(T(n.title)) + "</a></h3>" +
      "<p>" + esc(T(n.summary)) + "</p>" +
      '<span class="news-go" aria-hidden="true">' + T("記事を読む ↗") + "</span></li>";
  }

  // ---------- 共通レイアウト ----------
  function renderLayout() {
    var header = document.createElement("header");
    header.className = "site-header";
    // 言語の切り替え（同じページの別の言語版へ）
    var file = (location.pathname.split("/").pop() || "index.html");
    if (!/\.html$/.test(file)) file = "index.html";
    var home = LANG === "ja" ? "" : "../";
    var langs = [["ja", "日本語"], ["en", "English"], ["es", "Español"]];
    var switcher = '<ul class="lang-switch" aria-label="Language">' + langs.map(function (l) {
      var href = home + (l[0] === "ja" ? "" : l[0] + "/") + file;
      return "<li>" + (l[0] === LANG ? '<span aria-current="true" lang="' + l[0] + '">' + l[1] + "</span>"
        : '<a href="' + href + '" hreflang="' + l[0] + '" lang="' + l[0] + '">' + l[1] + "</a>") + "</li>";
    }).join("") + "</ul>";
    header.innerHTML =
      '<div class="wrap">' +
        '<div class="site-title">' +
          '<a class="brand" href="index.html" aria-label="' + esc(T("センザテーラ応援サイト（非公式ファンサイト）トップページへ")) + '">' +
            '<span class="brand-name">' + T("センザテーラ応援サイト") + "</span>" +
            '<span class="brand-tag">' + T("非公式ファンサイト") + '</span>' +
          "</a>" + switcher + "</div>" +
        '<nav aria-label="' + esc(T("メインメニュー")) + '"><ul class="nav">' +
          NAV.map(function (n) {
            return '<li><a href="' + n.href + '"' + (n.id === page ? ' aria-current="page"' : "") + ">" + T(n.label) + "</a></li>";
          }).join("") +
        "</ul></nav>" +
      "</div>";

    var footer = document.createElement("footer");
    footer.className = "site-footer";
    footer.innerHTML =
      '<div class="wrap">' +
        '<nav aria-label="' + esc(T("フッターメニュー")) + '"><ul class="footer-nav">' +
          NAV.map(function (n) { return '<li><a href="' + n.href + '">' + T(n.label) + "</a></li>"; }).join("") +
        "</ul></nav>" +
        "<p>" + T("球団名・選手名は説明のために使用しています。球団ロゴは掲載していません。成績・記事・動画・写真の権利はそれぞれの出典元・撮影者に帰属します。") + "</p>" +
        "<p>" + T("成績は各ページに記載した出典をもとに手作業でまとめています。最新・正確な数字は{link}でご確認ください。")
          .replace("{link}", ext("https://www.mlb.com/player/antonio-senzatela-622608", T("MLB.com の選手ページ"))) + "</p>" +
        '<p class="disclaimer">' + T(DISCLAIMER) + "</p>" +
      "</div>";

    document.body.insertBefore(header, document.body.firstChild);
    document.body.appendChild(footer);

    // 関連ページ（出典欄があればその前、なければ本文の最後）
    var mainEl = document.querySelector("main");
    if (mainEl && RELATED[page]) {
      var rel = document.createElement("nav");
      rel.className = "related";
      rel.setAttribute("aria-label", T("関連ページ"));
      rel.innerHTML = '<h2 class="section">' + T("関連ページ") + '</h2><ul class="site-nav-cards">' +
        RELATED[page].map(function (id) {
          var n = NAV.filter(function (x) { return x.id === id; })[0];
          return '<li><a href="' + n.href + '"><strong>' + T(n.label) + "</strong><span>" + T(n.desc) + "</span></a></li>";
        }).join("") + "</ul>";
      var refs = mainEl.querySelector(".refs");
      if (refs) mainEl.insertBefore(rel, refs); else mainEl.appendChild(rel);
    }

    // キーボード操作向け：本文へスキップ
    var main = document.querySelector("main");
    if (main) {
      if (!main.id) main.id = "main";
      main.setAttribute("tabindex", "-1");
      var skip = document.createElement("a");
      skip.className = "skip-link";
      skip.href = "#" + main.id;
      skip.textContent = T("本文へスキップ");
      document.body.insertBefore(skip, header);
    }

    // 狭い画面：メニューは「メニュー」ボタンで開閉する（どのページでも同じ見た目にするため、横スクロールはしない）
    var navBox = header.querySelector("nav"), titleBox = header.querySelector(".site-title");
    if (navBox && titleBox && !header.querySelector(".nav-toggle")) {
      navBox.id = navBox.id || "site-nav";
      var tg = document.createElement("button");
      tg.type = "button"; tg.className = "nav-toggle";
      tg.setAttribute("aria-controls", navBox.id); tg.setAttribute("aria-expanded", "false");
      tg.textContent = T("メニュー");
      titleBox.appendChild(tg);
      var setOpen = function (open) {
        header.classList.toggle("nav-open", open);
        tg.setAttribute("aria-expanded", open ? "true" : "false");
        tg.textContent = open ? T("閉じる") : T("メニュー");
      };
      tg.addEventListener("click", function () { setOpen(!header.classList.contains("nav-open")); });
      document.addEventListener("keydown", function (e) {
        if (e.key === "Escape" && header.classList.contains("nav-open")) { setOpen(false); tg.focus(); }
      });
      document.documentElement.classList.add("js-nav");
    }
  }

  // ---------- トップ ----------
  // メジャーの全登板を、1試合1本の線で並べる（data/career.js の apps。長さ＝投げた回数、赤＝負け投手）
  // 広い画面は1列、スマホは年ごとの行。最後の先発のあと（短い線が続く所）の上に写真を置く
  function appearanceLog() {
    var apps = (D.career || {}).apps, none = { html: "", tail: 0, tailH: 0, over: false };
    if (!apps) return none;
    var years = Object.keys(apps).sort(), all = [];
    years.forEach(function (y) { apps[y].forEach(function (g) { all.push(g); }); });
    if (!all.length) return none;
    var n = all.length, top = 27, last = -1, starts = 0;          // 上端は9回（27アウト）
    all.forEach(function (g, i) { top = Math.max(top, g[0]); if (g[1]) { last = i; starts++; } });
    var tailMax = Math.max.apply(null, all.slice(last + 1).map(function (g) { return g[0]; }).concat([0]));
    function bars(list, from, lost) {
      return list.map(function (g, i) {
        return !!g[2] === lost ? "M" + (from + i + 0.2).toFixed(1) + " " + top + "v-" + Math.max(g[0], 0.4) + "h.6v" + Math.max(g[0], 0.4) + "z" : "";
      }).join("");
    }
    function svg(list, w, label) {
      return '<svg viewBox="0 0 ' + w + " " + top + '" preserveAspectRatio="none"' + (label ? ' role="img" aria-label="' + esc(label) + '"' : ' aria-hidden="true"') + ">" +
        '<path class="g" d="' + bars(list, 0, false) + '"/><path class="l" d="' + bars(list, 0, true) + '"/></svg>';
    }
    var text = T("メジャーで投げた{n}試合（先発{s}、救援{r}）。1本の線が1試合で、長さは投げた回数、赤は負け投手になった試合。")
      .replace("{n}", n).replace("{s}", starts).replace("{r}", n - starts);
    var pos = 0, wide = "", rows = "", most = Math.max.apply(null, years.map(function (y) { return apps[y].length; }));
    years.forEach(function (y) {
      var k = apps[y].length, few = k / n < 0.03, label = T("{y}年：{g}試合").replace("{y}", y).replace("{g}", k);
      wide += '<a href="season-' + y + '.html" class="log-year' + (few ? " is-few" : "") + '" style="left:' + (100 * pos / n).toFixed(3) + "%;width:" + (100 * k / n).toFixed(3) + '%" aria-label="' + esc(label) + '"><span>' + (few ? y.slice(2) : y) + "</span></a>";
      rows += '<li><a href="season-' + y + '.html" aria-label="' + esc(label) + '"><b>' + y + "</b>" + svg(apps[y], most) + "</a></li>";
      pos += k;
    });
    return {
      tail: ((n - last - 1) / n).toFixed(4), tailH: (tailMax / top).toFixed(4),
      over: (n - last - 1) / n >= 0.2 && tailMax / top <= 0.6,
      html: '<div class="log"><div class="log-wide"><div class="log-field">' + svg(all, n, text) +
          [3, 6, 9].map(function (i) { return '<i style="bottom:' + (100 * i * 3 / top).toFixed(2) + '%"><span>' + T("{i}回").replace("{i}", i) + "</span></i>"; }).join("") +
        "</div>" + wide + "</div>" + '<ol class="log-rows">' + rows + "</ol>" +
        '<p class="log-note">' + text + "</p></div>"
    };
  }

  function renderHome() {
    var p = D.profile, s = D.season;
    if (!p || !s) return;

    var t = s.total;
    var log = appearanceLog();
    var ph = p.photo;
    var photo = ph ?
      '<figure class="player-photo">' +
        '<div class="pic"><img src="' + esc(asset(ph.src)) + '" alt="' + esc(T(ph.alt)) + '" width="960" height="1815" decoding="async" fetchpriority="high"></div>' +
        "<figcaption>" + esc(T(ph.caption)) +
          ' <span class="credit">Photo: ' + ext(ph.sourceUrl, ph.author) + " / " + ext(ph.licenseUrl, ph.license) +
          T("（") + ext(ph.sourceUrl, "Wikimedia Commons") + T("）") + "</span>" +
        "</figcaption></figure>"
      : "";
    var big = LANG === "ja" ? [p.nameJa.split(/・/)[1]] : p.nameEn.split(" ");
    $("hero").innerHTML =
      '<div class="wrap player-hero-inner' + (log.over ? " photo-over" : "") + '" style="--tail:' + log.tail + ";--tail-h:" + log.tailH + '"><div class="player-id">' +
        '<h1 class="player-name"><span class="big">' + big.map(function (w) { return "<span>" + esc(w) + "</span>"; }).join(" ") + "</span>" +
          (LANG === "ja" ? '<span class="full">' + esc(p.nameJa) + ' <span class="nb" lang="en">' + esc(p.nameEn) + "</span></span>" : "") + "</h1>" +
        '<p class="player-team"><span class="nb">' + esc(T(p.team)) + '</span> <span class="nb">' + esc(T(p.position)) + '</span> <span class="nb">' + T("背番号49") + "</span></p>" +
        (LANG === "ja" && p.nameVariants ? '<p class="player-alias">別表記：' + p.nameVariants.map(esc).join("、") + "</p>" : "") +
      "</div>" + photo + log.html + "</div>";
    // 今季の成績の前に添える一文（最初の文は renderCareer が data/career.js から入れる）
    $("season-highlight").innerHTML = s.highlight ? esc(T(s.highlight)) + ' <a href="games.html#postseason">' + T("ポストシーズンの記録") + "</a>" : "";

    // 選手名鑑風の顔写真（トリミングの位置・拡大率は style.css の .headshot-frame img で調整）
    var hs = p.headshot, headshot = "";
    if (hs) {
      headshot =
        '<figure class="headshot">' +
          '<div class="headshot-frame"><img src="' + esc(asset(hs.src)) + '" alt="' + esc(T(hs.alt)) + '" decoding="async"></div>' +
          '<figcaption><span class="credit">Photo: ' + ext(hs.sourceUrl, hs.author) + " / " + ext(hs.licenseUrl, hs.license) +
            T("（トリミングして使用）") + T("（") + ext(hs.sourceUrl, "Wikimedia Commons") + T("）") + "</span></figcaption>" +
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
          return "<dt>" + esc(T(d[0])) + "</dt><dd>" + esc(T(d[1])) + (d[2] ? '<span class="dd-note">' + esc(T(d[2])) + "</span>" : "") + "</dd>";
        }).join("") +
      "</dl></div>" +
      '<div class="profile-intro">' + (p.intro || []).map(function (t) { return "<p>" + esc(T(t)) + "</p>"; }).join("") + "</div>" +
      '<p class="profile-more"><a href="biography.html">' + T("経歴を詳しく読む") + "</a>" +
        '<span class="note">' + T("プロフィールの出典は経歴ページの「出典」にまとめています。") + "</span></p>";

    $("season-title").textContent = T("{y}年シーズン成績").replace("{y}", s.year);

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
        label: T("ポストシーズン"), G: ps.length, GS: 0, W: cnt(/^勝/), L: cnt(/^敗/), SV: cnt(/^セーブ\(/),
        IP: Math.floor(outs / 3) + "." + (outs % 3), SO: so, BB: bb, HR: hr,
        ERA: outs ? (er * 27 / outs).toFixed(2) : null, WHIP: outs ? ((h + bb) * 3 / outs).toFixed(3) : null
      };
    }

    var cols = ["G", "GS", "W", "L", "SV", "IP", "SO", "BB", "HR", "ERA", "WHIP"];
    var head = ["", "登板", "先発", "勝", "敗", "S", "投球回", "奪三振", "四球", "被本", "防御率", "WHIP"].map(T);
    function row(r, cls) {
      return "<tr" + (cls ? ' class="' + cls + '"' : "") + "><td>" + esc(T(r.label)) + "</td>" +
        cols.map(function (c) { return "<td>" + val(r[c]) + "</td>"; }).join("") + "</tr>";
    }
    $("season-table").innerHTML =
      '<table class="stats-table"><thead><tr>' + head.map(function (h) { return '<th scope="col">' + h + "</th>"; }).join("") + "</tr></thead><tbody>" +
      s.splits.map(function (r) { return row(r); }).join("") + row(t, "total") +
      (post ? row(post, "post") : "") +
      (s.career ? row(s.career, "total career") : "") +
      "</tbody></table>";

    var notes = s.splits.filter(function (r) { return r.note; })
      .map(function (r) { return "<li>" + esc(T(r.label)) + T("：") + esc(T(r.note)) + "</li>"; }).join("");
    $("season-notes").innerHTML =
      '<p class="note">' + esc(T(s.note)) + T("（{d} 確認）「—」は出典で確認できなかった項目です。").replace("{d}", formatDate(s.asOf)) + "</p>" +
      (notes ? '<ul class="note">' + notes + "</ul>" : "") +
      sourceList(s.sources);
  }

  // ---------- 年度別の推移・先発と救援・球種（data/career.js。トップと年度別成績ページ） ----------
  var PITCH_COLORS = { FF: "#1f4e99", SI: "#d9731a", FC: "#2f8f6a", SL: "#8a5cc7", CH: "#c2416b", CU: "#3d8fc4" };
  function outsOf(ip) { var p = String(ip).split("."); return Number(p[0]) * 3 + Number(p[1] || 0); }
  function num(v, d) { return Number(v).toFixed(d); }
  function careerSource(src, date) {
    return '<p class="chart-source">' + T("出典：") + ext(src.url, T(src.label)) + T("（取得日 {d}）").replace("{d}", formatDate(date)) + "</p>";
  }

  // 年度別の折れ線（1つの指標だけ。投球回20回未満の年は白抜き）
  function trendSvg(rows, key, label, dec, ymax) {
    var W = 320, H = 170, L = 30, R = 44, Tp = 12, B = 24;
    var n = rows.length;
    function x(i) { return L + (n > 1 ? i * (W - L - R) / (n - 1) : 0); }
    function y(v) { return Tp + (1 - v / ymax) * (H - Tp - B); }
    var s = '<svg class="chart trend-chart" viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="' +
      esc(T("{m}の年度別推移").replace("{m}", label) + "：" + rows.map(function (r) { return r.year + " " + num(r[key], dec); }).join("、")) + '">';
    for (var k = 0; k <= 4; k++) {
      var v = ymax * k / 4;
      s += '<line class="grid" x1="' + L + '" x2="' + (W - R) + '" y1="' + y(v).toFixed(1) + '" y2="' + y(v).toFixed(1) + '"/>' +
        '<text class="tick" x="' + (L - 6) + '" y="' + (y(v) + 4).toFixed(1) + '" text-anchor="end">' + (+v.toFixed(1)) + "</text>";
    }
    rows.forEach(function (r, i) {
      if (i === 0 || i === n - 1 || i % 3 === 0)
        s += '<text class="tick" x="' + x(i).toFixed(1) + '" y="' + (H - 6) + '" text-anchor="middle">&#39;' + String(r.year).slice(2) + "</text>";
    });
    s += '<polyline class="line" points="' + rows.map(function (r, i) { return x(i).toFixed(1) + "," + y(Number(r[key])).toFixed(1); }).join(" ") + '"/>';
    rows.forEach(function (r, i) {
      var small = outsOf(r.IP) < 60;
      var tip = T("{y}年：{m} {v}（投球回 {ip}）").replace("{y}", r.year).replace("{m}", label).replace("{v}", num(r[key], dec)).replace("{ip}", r.IP);
      s += '<g class="pt-hit"><circle class="dot' + (small ? " dot-small" : "") + '" cx="' + x(i).toFixed(1) + '" cy="' + y(Number(r[key])).toFixed(1) + '" r="4.5"/>' +
        '<circle class="hit" cx="' + x(i).toFixed(1) + '" cy="' + y(Number(r[key])).toFixed(1) + '" r="13"><title>' + esc(tip) + "</title></circle></g>";
    });
    var last = rows[n - 1];
    s += '<text class="dlabel" x="' + (x(n - 1) + 9).toFixed(1) + '" y="' + (y(Number(last[key])) + 4).toFixed(1) + '">' + num(last[key], dec) + "</text>";
    return s + "</svg>";
  }

  // 4シームの平均球速（記録のある年だけ）
  function fourSeam(arsenal) {
    return Object.keys(arsenal).sort().map(function (yy) {
      var p = arsenal[yy].filter(function (q) { return q.code === "FF"; })[0];
      return p && p.velo != null ? { year: yy, v: p.velo } : null;
    }).filter(Boolean);
  }
  function veloSvg(ff, W, H) {
    var big = W > 600, L = big ? 44 : 30, R = big ? 64 : 40, Tp = 14, B = big ? 34 : 24, lo = 90, hi = 100, n = ff.length;
    function x(i) { return L + i * (W - L - R) / Math.max(1, n - 1); }
    function y(v) { return Tp + (1 - (v - lo) / (hi - lo)) * (H - Tp - B); }
    var s = '<svg class="chart trend-chart' + (big ? " wide-chart" : "") + '" viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="' +
      esc(T("4シームの平均球速の年度別推移")) + '">';
    for (var v = lo; v <= hi; v += big ? 5 : 2.5) s += '<line class="grid" x1="' + L + '" x2="' + (W - R) + '" y1="' + y(v).toFixed(1) + '" y2="' + y(v).toFixed(1) + '"/><text class="tick" x="' + (L - 8) + '" y="' + (y(v) + 4).toFixed(1) + '" text-anchor="end">' + v + "</text>";
    ff.forEach(function (p, i) {
      if (i === 0 || i === n - 1 || i % 3 === 0) s += '<text class="tick" x="' + x(i).toFixed(1) + '" y="' + (H - 6) + '" text-anchor="middle">' + (big ? p.year : "&#39;" + String(p.year).slice(2)) + "</text>";
    });
    s += '<polyline class="line" points="' + ff.map(function (p, i) { return x(i).toFixed(1) + "," + y(p.v).toFixed(1); }).join(" ") + '"/>';
    ff.forEach(function (p, i) {
      s += '<g class="pt-hit"><circle class="dot" cx="' + x(i).toFixed(1) + '" cy="' + y(p.v).toFixed(1) + '" r="' + (big ? 6 : 4.5) + '"/><circle class="hit" cx="' + x(i).toFixed(1) + '" cy="' + y(p.v).toFixed(1) + '" r="' + (big ? 24 : 13) + '"><title>' +
        esc(T("{y}年：4シーム平均 {v}マイル").replace("{y}", p.year).replace("{v}", num(p.v, 1))) + "</title></circle></g>";
    });
    if (n) s += '<text class="dlabel" x="' + (x(n - 1) + 11).toFixed(1) + '" y="' + (y(ff[n - 1].v) + 5).toFixed(1) + '">' + num(ff[n - 1].v, 1) + "</text>";
    return s + "</svg>";
  }

  function renderCareer() {
    var C = D.career;
    if (!C || !C.seasons || !C.seasons.length) return;
    var rows = C.seasons, last = rows[rows.length - 1];

    // トップの一文（今季の奪三振率が、投球回20回以上のシーズンで何番目か）
    var sent = $("career-sentence");
    if (sent) {
      var full = rows.filter(function (r) { return outsOf(r.IP) >= 60; });
      var rank = full.slice().sort(function (a, b) { return b.K9 - a.K9; }).indexOf(last) + 1;
      var first = (last.GS === 0 ? T("{y}年は全{g}試合をリリーフで投げ、9イニングあたりの奪三振は{k}。") : T("{y}年は{g}試合（先発{gs}）に登板し、9イニングあたりの奪三振は{k}。"))
        .replace("{y}", last.year).replace("{g}", last.G).replace("{gs}", last.GS).replace("{k}", num(last.K9, 2));
      sent.textContent = first + (LANG === "ja" ? "" : " ") + (rank === 1 && outsOf(last.IP) >= 60 ? T("投球回20回以上のシーズンでは最も高い数字です。") : "");
    }

    // トップ：4シームの平均球速
    var hv = $("home-velo");
    if (hv && C.arsenal) {
      var fv = fourSeam(C.arsenal);
      if (fv.length > 1) {
        var f0 = fv[0], f1 = fv[fv.length - 1];
        hv.innerHTML = '<p class="home-text">' + T("4シームの平均球速は、{a}年が{va}マイル、{b}年が{vb}マイルです。")
            .replace("{a}", f0.year).replace("{va}", num(f0.v, 1)).replace("{b}", f1.year).replace("{vb}", num(f1.v, 1)) + "</p>" +
          '<div class="wide">' + veloSvg(fv, 1000, 300) + '</div><div class="narrow">' + veloSvg(fv, 320, 190) + "</div>" +
          '<p class="chart-note">' + T("縦軸は90〜100マイルです。") + ' <a href="stats.html#arsenal">' + T("球種の割合も見る") + "</a></p>" +
          careerSource(C.sources.arsenal, C.arsenalAsOf || C.asOf);
      }
    }

    var box = $("career-trend");
    if (box) {
      var specs = [
        ["ERA", T("防御率"), T("9イニングあたりの自責点。低いほど良い"), 8],
        ["K9", T("奪三振率（K/9）"), T("9イニングあたりの奪三振。高いほど良い"), 8],
        ["BB9", T("与四球率（BB/9）"), T("9イニングあたりの与四球。低いほど良い"), 6]
      ];
      box.innerHTML = '<div class="trend-grid">' + specs.map(function (sp) {
        var mx = Math.max(sp[3], Math.ceil(Math.max.apply(null, rows.map(function (r) { return Number(r[sp[0]]); }))));
        return '<figure class="trend-card"><figcaption><strong>' + sp[1] + "</strong><span>" + sp[2] + "</span></figcaption>" +
          trendSvg(rows, sp[0], sp[1], 2, mx) + "</figure>";
      }).join("") + "</div>" +
        '<p class="chart-note">' + T("白抜きの点は投球回が20回未満の年です（ほかの年ほど当てになりません）。点を押すと数字が出ます。") + "</p>" +
        careerSource(C.sources.stats, C.asOf);
    }

    var rb = $("career-roles");
    if (rb && C.roles) {
      var metrics = [
        ["ERA", T("防御率"), T("低いほど良い"), function (v) { return num(v, 2); }],
        ["Kpct", T("奪三振の割合（K%）"), T("対戦打者のうち三振を奪った割合。高いほど良い"), function (v) { return num(v, 1) + "%"; }],
        ["BBpct", T("与四球の割合（BB%）"), T("対戦打者のうち四球を与えた割合。低いほど良い"), function (v) { return num(v, 1) + "%"; }],
        ["HR9", T("被本塁打（9イニングあたり）"), T("低いほど良い"), function (v) { return num(v, 2); }]
      ];
      function roleName(g) { return (g.role === "先発" ? T("先発（{a}〜{b}）") : T("救援（{a}〜{b}）")).replace("{a}", g.from).replace("{b}", g.to); }
      rb.innerHTML = '<div class="role-grid">' + metrics.map(function (m) {
        var mx = Math.max.apply(null, C.roles.map(function (g) { return g[m[0]]; })) * 1.08;
        return '<div class="role-card"><h3 class="role-title">' + m[1] + "<span>" + m[2] + "</span></h3>" +
          C.roles.map(function (g) {
            return '<div class="role-row' + (g.role === "先発" ? " is-sp" : "") + '"><span class="role-name">' + esc(roleName(g)) + '<small>' + T("投球回 {ip}").replace("{ip}", g.IP) + "</small></span>" +
              '<span class="role-track"><span class="role-fill" style="width:' + (g[m[0]] / mx * 100).toFixed(1) + '%"></span></span>' +
              '<span class="role-value">' + m[3](g[m[0]]) + "</span></div>";
          }).join("") + "</div>";
      }).join("") + "</div>" + careerSource(C.sources.stats, C.asOf);
    }

    var ab = $("career-arsenal");
    if (ab && C.arsenal) {
      var years = Object.keys(C.arsenal).sort();
      var order = ["FF", "SI", "FC", "SL", "CH", "CU"], names = {};
      years.forEach(function (yy) { C.arsenal[yy].forEach(function (p) { names[p.code] = p.pitch; }); });
      var legend = '<ul class="pitch-legend">' + order.filter(function (c) { return names[c]; }).map(function (c) {
        return '<li><i style="background:' + PITCH_COLORS[c] + '"></i>' + esc(T(names[c])) + "</li>";
      }).join("") + "</ul>";
      // 球種の割合（年ごとの100%積み上げ）
      var MW = 640, rowH = 22, gap = 6, LW = 44, MH = years.length * (rowH + gap);
      var mix = '<svg class="chart mix-chart" viewBox="0 0 ' + MW + " " + MH + '" role="img" aria-label="' + esc(T("年度別の球種の割合")) + '">';
      years.forEach(function (yy, r) {
        var list = order.map(function (c) { return C.arsenal[yy].filter(function (p) { return p.code === c; })[0]; }).filter(Boolean);
        var tot = list.reduce(function (a, p) { return a + p.usage; }, 0), acc = 0, y0 = r * (rowH + gap);
        var tip = T("{y}年：").replace("{y}", yy) + list.map(function (p) { return T(p.pitch) + " " + num(p.usage, 1) + "%"; }).join(T("、"));
        mix += '<g class="pt-hit"><text class="tick" x="' + (LW - 8) + '" y="' + (y0 + rowH / 2 + 4) + '" text-anchor="end">' + yy + "</text>";
        list.forEach(function (p) {
          var x0 = LW + acc / tot * (MW - LW), x1 = LW + (acc + p.usage) / tot * (MW - LW);
          mix += '<rect x="' + x0.toFixed(1) + '" y="' + y0 + '" width="' + Math.max(0, x1 - x0 - 2).toFixed(1) + '" height="' + rowH + '" fill="' + PITCH_COLORS[p.code] + '"/>';
          if (x1 - x0 > 30) mix += '<text class="mix-num" x="' + ((x0 + x1) / 2).toFixed(1) + '" y="' + (y0 + rowH / 2 + 4) + '" text-anchor="middle">' + Math.round(p.usage) + "</text>";
          acc += p.usage;
        });
        mix += '<rect class="hit" x="0" y="' + y0 + '" width="' + MW + '" height="' + rowH + '"><title>' + esc(tip) + "</title></rect></g>";
      });
      mix += "</svg>";
      // 4シームの平均球速
      var ff = fourSeam(C.arsenal), velo = veloSvg(ff, 320, 190);
      // 表で見る
      var table = '<details class="chart-table"><summary>' + T("球種別の数字を表で見る") + '</summary><div class="table-scroll"><table class="stats-table"><thead><tr><th scope="col">' + T("年") + "</th>" +
        order.filter(function (c) { return names[c]; }).map(function (c) { return '<th scope="col">' + esc(T(names[c])) + "</th>"; }).join("") + "</tr></thead><tbody>" +
        years.map(function (yy) {
          return "<tr><td>" + yy + "</td>" + order.filter(function (c) { return names[c]; }).map(function (c) {
            var p = C.arsenal[yy].filter(function (q) { return q.code === c; })[0];
            return "<td>" + (p ? num(p.usage, 1) + "%<small>" + (p.velo != null ? num(p.velo, 1) : "—") + "</small>" : "—") + "</td>";
          }).join("") + "</tr>";
        }).join("") + "</tbody></table></div><p class=\"note\">" + T("上の段が割合、下の段が平均球速（マイル）です。") + "</p></details>";
      ab.innerHTML = '<div class="arsenal-grid"><figure class="arsenal-mix"><figcaption><strong>' + T("球種の割合（%）") + "</strong></figcaption>" + legend + mix + "</figure>" +
        '<figure class="arsenal-velo"><figcaption><strong>' + T("4シームの平均球速（マイル）") + "</strong><span>" +
          (ff.length > 1 ? T("{a}年 {va} → {b}年 {vb}").replace("{a}", ff[0].year).replace("{va}", num(ff[0].v, 1)).replace("{b}", ff[ff.length - 1].year).replace("{vb}", num(ff[ff.length - 1].v, 1)) : "") +
        "</span></figcaption>" + velo + '<p class="chart-note">' + T("縦軸は90〜100マイルです。") + "</p></figure></div>" +
        table + careerSource(C.sources.arsenal, C.arsenalAsOf || C.asOf);
    }
  }

  // ---------- 登板記録 ----------
  function renderGames() {
    var games = (D.games || []).slice().sort(byDateDesc);
    var cols = ["IP", "H", "R", "ER", "HR", "BB", "SO", "pitches", "ERA"];
    var head = ["日付", "相手", "結果", "勝敗等", "投球回", "被安打", "失点", "自責点", "被本塁打", "与四球", "奪三振", "球数", "防御率"].map(T);

    function shortDate(d) {
      var p = String(d).split("-");
      return Number(p[1]) + "/" + Number(p[2]);
    }
    function resultCell(r) {
      var cls = /^○/.test(r) ? "res-w" : /^●/.test(r) ? "res-l" : "";
      return '<span class="' + cls + '">' + esc(trResult(r)) + "</span>";
    }
    function decisionBadge(d) {
      if (!d) return "—";
      var cls = /^勝/.test(d) ? "w" : /^敗/.test(d) ? "l" : /^セーブ\(/.test(d) ? "sv" : /^ホールド/.test(d) ? "hld" : "";
      return '<span class="badge ' + cls + '">' + esc(trDecision(d)) + "</span>";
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
      : '<p style="padding:16px">' + T("まだ登板記録がありません。") + "</p>";

    // 注目の登板・ポストシーズン：1試合ずつ「日付｜内容｜数字」の行で見せる
    var TEAM = { SD: "パドレス", TB: "レイズ", MIA: "マーリンズ", HOU: "アストロズ", LAD: "ドジャース",
      NYM: "メッツ", ARI: "ダイヤモンドバックス", PIT: "パイレーツ", STL: "カージナルス", PHI: "フィリーズ",
      BAL: "オリオールズ", CIN: "レッズ", CHC: "カブス" };
    function jaDate(d) {
      var p = String(d).split("-");
      if (LANG !== "ja") return p.length === 3 ? formatDate(d).replace(/,? ?\d{4}$/, "").replace(/ de \d{4}$/, "") : esc(T(d));
      return p.length === 3 ? Number(p[1]) + "月" + Number(p[2]) + "日" : esc(d);
    }
    function gameItem(g, round) {
      var line = [[T("投球回"), val(g.IP)], [T("被安打"), val(g.H)], [T("失点"), val(g.R)]];
      if ("ER" in g) line.push([T("自責"), val(g.ER)]);
      if ("BB" in g) line.push([T("四球"), val(g.BB)]);
      line.push([T("三振"), val(g.SO)]);
      if ("pitches" in g) line.push([T("球数"), val(g.pitches)]);
      return '<li class="game">' +
        '<p class="game-when"><span class="game-date">' + jaDate(g.date) + "</span>" +
          (round ? '<span class="game-round">' + esc(T(round)) + "</span>" : "") + "</p>" +
        '<div class="game-main"><p class="game-head">' + T("対{t}").replace("{t}", esc(T(TEAM[g.opponent] || g.opponent))) +
          '<small class="game-venue">' + T("（") + T(g.home === false ? "敵地" : "本拠地") + T("）") + "</small>" +
          (g.result ? resultCell(g.result) : "") +
          (g.decision ? '<span class="rec">' + esc(trDecision(g.decision)) + "</span>" : "") + "</p>" +
          (g.memo ? '<p class="game-memo">' + esc(T(g.memo)) + "</p>" : "") + "</div>" +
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
      var tot = [[T("登板"), post.length], [T("投球回"), Math.floor(o / 3) + (o % 3 ? "." + (o % 3) : ".0")], [T("被安打"), sum.H],
        [T("失点"), sum.R], [T("自責点"), sum.ER], [T("与四球"), sum.BB], [T("奪三振"), sum.SO], [T("球数"), sum.pitches]];
      var sm = D.postseasonSummary;
      $("postseason-summary").innerHTML =
        '<dl class="totals">' + tot.map(function (x, i) { return "<div" + ([0, 1, 4, 6].indexOf(i) >= 0 ? ' class="key"' : "") + "><dt>" + x[0] + "</dt><dd>" + x[1] + "</dd></div>"; }).join("") + "</dl>" +
        (sm ? '<p class="prose">' + esc(T(sm.text)) + "</p>" : "");
    }

    var src = D.gameLogSource;
    $("gamelog-links").innerHTML = src ? T("出典") + T("：") + ext(src.url, T(src.label)) + T("（全登板の記録もこちら）") : "";

    // 出典はページ末にまとめる（同じURLは1回だけ）
    var seen = {};
    function group(title, list) {
      var items = (list || []).filter(function (x) { if (!x || seen[x.url]) return false; seen[x.url] = 1; return true; });
      return items.length ? "<h3>" + esc(T(title)) + "</h3><ul>" + items.map(function (x) { return "<li>" + ext(x.url, T(x.label)) + "</li>"; }).join("") + "</ul>" : "";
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
      $("news-list").innerHTML = html || '<p class="note">' + T("記事はありません。") + "</p>";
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
      var where = isYt ? T("YouTube（MLB公式チャンネル）") : "MLB.com";
      return '<article class="video-card official-card' + (v.lead ? " is-lead" : "") + '">' +
        '<div class="video-frame">' +
          '<a class="video-thumb" href="' + esc(url) + '" target="_blank" rel="noopener noreferrer" aria-label="' + esc(T(v.title)) + esc(T("（{w} で開く）").replace("{w}", where)) + '">' +
            '<img src="' + esc(thumb) + '" alt="" width="640" height="360" loading="lazy" decoding="async" referrerpolicy="no-referrer">' +
            '<span class="icon" aria-hidden="true">▶</span>' +
            (v.duration ? '<span class="video-dur">' + esc(v.duration) + "</span>" : "") +
          "</a></div>" +
        '<div class="video-body">' +
          '<p class="video-date">' + formatDate(v.date) + '<span class="video-src">' + (isYt ? "YouTube · MLB" : "MLB.com") + "</span></p>" +
          "<h3>" + esc(T(v.title)) + "</h3>" +
          (LANG === "en" && T(v.title) === v.original ? "" : '<p class="note" lang="en">' + T("（") + esc(v.original) + T("）") + "</p>") +
          "<p>" + esc(T(v.comment)) + "</p>" +
          '<div class="links">' + ext(url, T("{w} で見る ↗").replace("{w}", where)) +
            (isYt ? '<button type="button" class="video-play" data-id="' + esc(v.youtube) + '" data-title="' + esc(T(v.title)) + '">' + T("ここで再生") + "</button>" : "") +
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
        '<div class="channel-text"><strong>' + ext(c.url, T(c.name)) + "</strong>" +
        '<p style="margin:4px 0 0">' + esc(T(c.description)) + "</p></div></div>";
    }).join("");
    // アイコンが読み込めなかったら頭文字の丸アイコンだけを残す
    Array.prototype.forEach.call(document.querySelectorAll("#channels .channel-icon"), function (img) {
      img.addEventListener("error", function () { img.remove(); });
    });

    $("video-grid").innerHTML = (D.videos || []).map(function (v) {
      var watch = "https://www.youtube.com/watch?v=" + encodeURIComponent(v.id);
      return '<article class="video-card">' +
        '<div class="video-frame">' +
          '<a class="video-thumb" href="' + esc(watch) + '" target="_blank" rel="noopener noreferrer" aria-label="' + esc(v.title) + esc(T("（YouTube で開く）")) + '">' +
            '<img src="https://i.ytimg.com/vi/' + encodeURIComponent(v.id) + '/hqdefault.jpg" alt="" width="480" height="360" loading="lazy" decoding="async">' +
            '<span class="icon" aria-hidden="true">▶</span>' +
          "</a></div>" +
        '<div class="video-body">' +
          "<h3" + (LANG === "ja" ? "" : ' lang="ja"') + ">" + esc(v.title) + "</h3>" +
          (LANG === "ja" ? "" : '<p class="note">' + esc(T(v.title)) + "</p>") +
          '<p class="note">' + T("チャンネル：") + (v.channel ? (v.channelUrl ? ext(v.channelUrl, T(v.channel)) : esc(T(v.channel))) : T("YouTube の動画ページでご確認ください")) + "</p>" +
          "<p>" + esc(T(v.comment)) + "</p>" +
          '<div class="links">' + ext(watch, T("YouTube で見る ↗")) +
            '<button type="button" class="video-play" data-id="' + esc(v.id) + '" data-title="' + esc(v.title) + '">' + T("ここで再生") + "</button>" +
            '<span class="note">' + T("{d} 実在確認").replace("{d}", formatDate(v.verified)) + "</span></div>" +
        "</div></article>";
    }).join("");

  }

  // 再生ボタン（.video-play）を押したときだけ YouTube の埋め込みプレーヤーを読み込む（動画ページ・登場曲ページ）
  function lazyPlayers() {
    var main = document.querySelector("main");
    if (!main || !main.querySelector(".video-play")) return;
    main.addEventListener("click", function (e) {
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
        var t = g.getAttribute("data-tip"), m = t.match(/^(.+?)(?:：|: )(.+)$/);
        if (m) rows += "<tr><th>" + esc(m[1]) + "</th><td>" + esc(m[2]) + "</td></tr>";
      });
      if (!rows) return;
      var d = document.createElement("details");
      d.className = "chart-data";
      d.innerHTML = "<summary>" + T("数字の一覧") + "</summary><table><tbody>" + rows + "</tbody></table>";
      fig.appendChild(d);
    });
  }


  // ---------- 写真で見る（MLB公式映像のサムネイル） ----------
  // <div class="reel" data-reel="2017"></div> → その年の写真
  // <div class="reel" data-reel="動画ID 動画ID …"></div> → 指定した順に表示
  // 使うのは data/videos.js で still: true の映像だけです。
  function renderReels() {
    var boxes = document.querySelectorAll(".reel[data-reel]");
    if (!boxes.length) return;
    var all = (D.officialVideos || []).concat(D.officialTeamMoments || []).filter(function (v) { return v.still; });
    function key(v) { return v.youtube || v.slug; }
    Array.prototype.forEach.call(boxes, function (box) {
      var spec = box.getAttribute("data-reel").trim(), list;
      if (/^\d{4}$/.test(spec)) list = all.filter(function (v) { return v.date.slice(0, 4) === spec; });
      else list = spec.split(/\s+/).map(function (k) { return all.filter(function (v) { return key(v) === k; })[0]; }).filter(Boolean);
      if (!list.length) { box.remove(); return; }
      box.classList.add("reel-n" + Math.min(list.length, 6));
      box.innerHTML = list.map(function (v, i) {
        var isYt = !!v.youtube;
        var url = isYt ? "https://www.youtube.com/watch?v=" + encodeURIComponent(v.youtube) : "https://www.mlb.com/video/" + encodeURIComponent(v.slug);
        var big = isYt ? "https://i.ytimg.com/vi/" + encodeURIComponent(v.youtube) + "/maxresdefault.jpg" : String(v.thumb).replace("w_640,h_360", "w_1280,h_720");
        var small = isYt ? "https://i.ytimg.com/vi/" + encodeURIComponent(v.youtube) + "/hqdefault.jpg" : v.thumb;
        return '<figure class="reel-item' + (i === 0 ? " reel-lead" : "") + '">' +
          '<a href="' + esc(url) + '" target="_blank" rel="noopener noreferrer">' +
            '<img src="' + esc(big) + '" data-fallback="' + esc(small) + '" alt="' + esc(T(v.title)) + '" width="1280" height="720" loading="lazy" decoding="async" referrerpolicy="no-referrer">' +
            '<span class="reel-play" aria-hidden="true">▶</span></a>' +
          '<figcaption><span class="reel-date">' + formatDate(v.date) + "</span>" + esc(T(v.title)) + "</figcaption></figure>";
      }).join("") +
        '<p class="reel-credit">' + T("写真はMLB公式映像のサムネイルです（権利はMLBに帰属）。クリックすると映像が開きます。") + "</p>";
      Array.prototype.forEach.call(box.querySelectorAll("img"), function (img) {
        img.addEventListener("load", function () {
          // YouTube は高画質版がないとき 120×90 の灰色画像を返すので、標準画質に切り替える
          if (img.naturalWidth <= 120 && img.dataset.fallback && img.src !== img.dataset.fallback) img.src = img.dataset.fallback;
        });
        img.addEventListener("error", function () {
          if (img.dataset.fallback && img.src !== img.dataset.fallback) img.src = img.dataset.fallback;
          else img.closest("figure").remove();
        });
      });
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
    b.setAttribute("aria-label", T("ページの先頭へ戻る"));
    b.textContent = "↑";
    b.addEventListener("click", function (e) { e.preventDefault(); window.scrollTo({ top: 0, behavior: "smooth" }); });
    document.body.appendChild(b);
    function onScroll() { b.classList.toggle("show", window.scrollY > 800); }
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  // JavaScript なしでも読めるように tools/prerender.js が書き込んだ内容（<!--pre-->〜<!--/pre-->）を、
  // ここで取り除いてから描き直す
  function clearPrerendered() {
    var walker = document.createTreeWalker(document.documentElement, NodeFilter.SHOW_COMMENT), marks = [], n;
    while ((n = walker.nextNode())) if (n.nodeValue === "pre") marks.push(n);
    marks.forEach(function (start) {
      var node = start.nextSibling;
      while (node && !(node.nodeType === 8 && node.nodeValue === "/pre")) { var next = node.nextSibling; node.parentNode.removeChild(node); node = next; }
      if (node) node.parentNode.removeChild(node);
      start.parentNode.removeChild(start);
    });
  }

  clearPrerendered();
  renderLayout();
  renderReels();
  enhanceToc();
  backToTop();
  if (["bio", "character", "places", "pitching", "science", "stats", "games", "music", "gear"].indexOf(page) >= 0) externalLinksInNewTab();
  if (page === "home") renderHome();
  if (page === "games") renderGames();
  if (page === "news") renderNews();
  if (page === "videos") renderVideos();
  if (page === "home" || page === "stats") renderCareer();
  chartTips();
  lazyPlayers();
})();
