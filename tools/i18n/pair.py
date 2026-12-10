# 原文と訳を並べて表示する（確認用）: python3 tools/i18n/pair.py en personality.html
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import build_i18n as b
from bs4 import BeautifulSoup
lang, page = sys.argv[1], sys.argv[2]
tr = b.load_tr(lang)
soup = BeautifulSoup(open(page, encoding="utf-8").read(), "html.parser")
segs, attrs = b.segments(soup)
for k in [s[1] for s in segs] + [a[2] for a in attrs]:
    print("JA:", k); print("%s:" % lang.upper(), b.get_tr(lang, tr, k)); print()
