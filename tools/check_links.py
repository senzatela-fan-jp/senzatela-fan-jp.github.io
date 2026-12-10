# サイト内の外部リンクがまだ開けるかを確かめます。
#   python3 tools/check_links.py
# 404（ページがない）や 410（削除）、つながらないURLがあれば一覧を表示して終了コード1で終わります。
# 403・429・503 などはロボット対策で弾かれただけのことが多いので「要目視」として表示するだけにします。
import concurrent.futures, glob, html, os, re, sys, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
files = glob.glob(os.path.join(ROOT, "*.html")) + glob.glob(os.path.join(ROOT, "data", "*.js"))
urls = {}
for f in files:
    for u in re.findall(r'https?://[^\s"\'<>]+', open(f, encoding="utf-8").read()):
        u = html.unescape(u).rstrip(".,;")
        while u.endswith(")") and u.count(")") > u.count("("):  # 文中の閉じかっこは除く
            u = u[:-1]
        if not u.isascii():  # 説明用の例（【ここ】など）は除く
            continue
        if any(h in u for h in ("fonts.googleapis.com", "fonts.gstatic.com", "w3.org", "senzatela-fan-jp.github.io", "creativecommons.org")):
            continue
        urls.setdefault(u, set()).add(os.path.basename(f))

UA = "Mozilla/5.0 (compatible; fan-site-link-check)"
# 自動アクセスには404を返すが、ブラウザでは開ける（検索エンジンにも載っている）サイト。リンク切れ扱いにせず「要目視」にします。
BOT_BLOCKED = ("pressreader.com",)


def check(u):
    for method in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(u, method=method, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=25) as r:
                return u, r.status
        except urllib.error.HTTPError as e:
            if method == "HEAD" and e.code in (400, 403, 405, 429, 500, 501, 503):
                continue
            return u, e.code
        except Exception as e:
            if method == "HEAD":
                continue
            return u, type(e).__name__
    return u, "?"


bad, warn = [], []
with concurrent.futures.ThreadPoolExecutor(8) as ex:
    for u, code in ex.map(check, sorted(urls)):
        if any(h in u for h in BOT_BLOCKED) and code != 200:
            warn.append((u, code))
        elif code in (404, 410) or isinstance(code, str):
            bad.append((u, code))
        elif isinstance(code, int) and code >= 400:
            warn.append((u, code))
print("確認したURL:", len(urls))
for title, lst in (("要目視（ロボット対策の可能性）", warn), ("リンク切れ", bad)):
    if lst:
        print("\n## " + title)
        for u, c in lst:
            print("- [%s] %s  （%s）" % (c, u, "、".join(sorted(urls[u]))))
sys.exit(1 if bad else 0)
