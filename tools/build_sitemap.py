# sitemap.xml（検索エンジン向けのページ一覧）を作り直します。
# 公開しているHTMLページをすべて載せ、更新日は各ファイルの最後のコミット日（未コミットなら今日）にします。
import glob, os, subprocess, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://senzatela-fan-jp.github.io/"
SKIP = {"404.html"}
ORDER = ["index.html", "biography.html", "personality.html", "places.html", "album.html", "music.html", "gear.html", "pitching.html", "pitching-science.html",
         "stats.html", "games.html", "news.html", "videos.html"]


def lastmod(path):
    dirty = subprocess.run(["git", "status", "--porcelain", path], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    if not dirty:
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", path], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        if out:
            return out
    return datetime.date.today().isoformat()


pages = [os.path.basename(p) for p in glob.glob(os.path.join(ROOT, "*.html"))]
pages = [p for p in pages if p not in SKIP]
pages.sort(key=lambda p: (ORDER.index(p) if p in ORDER else len(ORDER), p))
lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
# 英語版（en/）・スペイン語版（es/）も載せる（tools/build_i18n.py が作ったものだけ）
for lang in ("", "en/", "es/"):
    for p in pages:
        f = lang + p
        if not os.path.exists(os.path.join(ROOT, f)):
            continue
        loc = BASE + lang + ("" if p == "index.html" else p)
        lines += ["  <url>", "    <loc>%s</loc>" % loc, "    <lastmod>%s</lastmod>" % lastmod(f), "  </url>"]
lines.append("</urlset>")
open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
print(lines.count("  <url>"), "pages")
