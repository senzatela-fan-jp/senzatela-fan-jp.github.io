#!/usr/bin/env node
/*
 * JavaScript を切っていても読めるように、JavaScript で表示している部分を HTML に書き込むスクリプト
 *
 *   node tools/prerender.js
 *
 * しくみ
 * - 各ページ（日本語・英語・スペイン語の全ページ）をブラウザ（Playwright の Chromium）で開き、
 *   assets/app.js が表示したヘッダー・メニュー・フッター、トップページのプロフィールや成績表、
 *   ニュース一覧、登板記録、写真欄などの中身を取り出して、HTML ファイルに書き込みます。
 * - 書き込んだ部分は <!--pre--> 〜 <!--/pre--> で囲みます。
 *   ・ブラウザで JavaScript が動くと、app.js がこの部分を消してから最新のデータで描き直します。
 *   ・tools/build_i18n.py は、この部分を翻訳の対象にしません（英語版・スペイン語版でも同じように作り直します）。
 * - data/*.js やページを直したら、いつもの手順（build_seasons → build_science → build_character_places → build_extras
 *   → build_i18n → build_sitemap）のあとに、このスクリプトを最後に実行してください。
 * - 何度実行しても同じ結果になります（前回書き込んだ部分は消してから書き直します）。
 *
 * 必要なもの：Node.js と Playwright（npm i -g playwright など）。
 * Chromium の場所は環境変数 CHROMIUM_PATH で指定できます。
 */
"use strict";
const fs = require("fs");
const path = require("path");
const http = require("http");
const { chromium } = require("playwright");

const ROOT = path.resolve(__dirname, "..");
// JavaScript で中身を表示している箱（id）
const IDS = ["hero", "profile", "season-table", "season-notes", "latest-news", "news-list",
  "games-count", "games-table", "notable-list", "postseason-list", "postseason-summary", "gamelog-links",
  "games-sources", "video-grid", "channels", "official-grid", "official-verified", "team-grid",
  "career-sentence", "season-highlight", "home-intro", "career-trend", "career-roles", "career-arsenal", "season-key", "toc-years"];
const PRE = /<!--pre-->[\s\S]*?<!--\/pre-->\n?/g;
const TYPES = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".png": "image/png",
  ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".svg": "image/svg+xml", ".webp": "image/webp", ".json": "application/json" };

function pages() {
  const out = [];
  for (const dir of ["", "en", "es"]) {
    for (const f of fs.readdirSync(path.join(ROOT, dir))) if (f.endsWith(".html")) out.push(dir ? dir + "/" + f : f);
  }
  return out.sort();
}

function serve() {
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      let p = decodeURIComponent(req.url.split("?")[0]);
      if (p.endsWith("/")) p += "index.html";
      const file = path.join(ROOT, p);
      if (!file.startsWith(ROOT) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) { res.writeHead(404); res.end(); return; }
      res.writeHead(200, { "Content-Type": TYPES[path.extname(file)] || "application/octet-stream" });
      // 前回書き込んだ部分は除いてから渡す（JavaScript だけで描いた状態を取り出すため）
      if (file.endsWith(".html")) res.end(fs.readFileSync(file, "utf8").replace(PRE, ""));
      else fs.createReadStream(file).pipe(res);
    });
    server.listen(0, "127.0.0.1", () => resolve(server));
  });
}

async function main() {
  const server = await serve();
  const base = "http://127.0.0.1:" + server.address().port + "/";
  const exe = process.env.CHROMIUM_PATH || (fs.existsSync("/opt/pw-browsers/chromium") ? "/opt/pw-browsers/chromium" : undefined);
  const browser = await chromium.launch(exe ? { executablePath: exe } : {});
  // 外部の画像・動画は読み込まない（中身の HTML だけが必要なため）。
  // 画像は失敗扱いにすると app.js が写真を消してしまうので、応答しないまま待たせておく
  const ctx = await browser.newContext();
  await ctx.route(/^https?:\/\/(?!127\.0\.0\.1)/, (r) => { if (r.request().resourceType() !== "image") r.abort(); });
  const page = await ctx.newPage();
  const errors = [];
  page.on("pageerror", (e) => errors.push(e.message));
  let count = 0;

  for (const rel of pages()) {
    errors.length = 0;
    await page.goto(base + rel, { waitUntil: "domcontentloaded" });
    await page.waitForTimeout(150);
    const got = await page.evaluate((ids) => {
      function clean(el) {
        const c = el.cloneNode(true);
        c.querySelectorAll(".more-left, .more-right").forEach((n) => n.classList.remove("more-left", "more-right"));
        c.classList.remove("more-left", "more-right");
        return c;
      }
      const header = document.querySelector("body > header.site-header");
      const footer = document.querySelector("body > footer.site-footer");
      const skip = document.querySelector("body > a.skip-link");
      const boxes = {};
      ids.forEach((id) => { const el = document.getElementById(id); if (el && el.innerHTML.trim()) boxes[id] = el.innerHTML; });
      const reels = [];
      document.querySelectorAll(".reel[data-reel]").forEach((el) => reels.push({ key: el.getAttribute("data-reel"), cls: el.className, html: el.innerHTML }));
      return {
        header: (skip ? skip.outerHTML : "") + (header ? clean(header).outerHTML : ""),
        footer: footer ? footer.outerHTML : "",
        boxes, reels,
      };
    }, IDS);
    if (errors.length) console.warn("  ! " + rel + ": " + errors.join(" / "));

    const file = path.join(ROOT, rel);
    let s = fs.readFileSync(file, "utf8").replace(PRE, "");
    const wrap = (h) => "<!--pre-->" + h + "<!--/pre-->";
    if (got.header) s = s.replace(/(<body\b[^>]*>\n?)/, (m) => m + wrap(got.header) + "\n");
    // フッターは app.js（ページ末尾の <script>）より前に置く（後ろだと app.js が消せない）
    if (got.footer) s = /<\/main>/.test(s) ? s.replace(/<\/main>\n?/, (m) => m + wrap(got.footer) + "\n")
      : s.replace(/(<script\b[^>]*\bsrc="[^"]*app\.js[^"]*")/, (m) => wrap(got.footer) + "\n" + m);
    for (const [id, html] of Object.entries(got.boxes)) {
      const re = new RegExp('(<(\\w+)\\b[^>]*\\bid="' + id + '"[^>]*>)(\\s*)(</\\2>)');
      s = s.replace(re, (m, open, tag, sp, close) => open + wrap(html) + close);
    }
    for (const r of got.reels) {
      const key = r.key.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
      const re = new RegExp('<div class="[^"]*\\breel\\b[^"]*"( data-reel="' + key + '")>(\\s*)</div>');
      s = s.replace(re, (m, attr) => '<div class="' + r.cls + '"' + attr + ">" + wrap(r.html) + "</div>");
    }
    fs.writeFileSync(file, s);
    count++;
  }
  await browser.close();
  server.close();
  console.log("prerender: " + count + " ページに書き込みました");
}

main().catch((e) => { console.error(e); process.exit(1); });
