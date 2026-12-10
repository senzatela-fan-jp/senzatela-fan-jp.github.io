# 未翻訳の文をページ別に表示する（翻訳作業用）: python3 tools/i18n/show.py en stats.html
import sys
lang, pages = sys.argv[1], sys.argv[2].split(",")
s = open("tools/i18n/todo-%s.txt" % lang, encoding="utf-8").read()
for blk in s.split("=== ")[1:]:
    l = blk.split("\n")
    if l[1][2:] in pages:
        print("=== " + l[0] + "\n" + "\n".join(l[2:]).strip())
