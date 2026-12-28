#!/usr/bin/env python3
"""
英語版（en/）・スペイン語版（es/）のページを作るスクリプト

  python3 tools/build_i18n.py            … en/ と es/ を作り直す（未翻訳があれば一覧を表示）
  python3 tools/build_i18n.py --todo     … 未翻訳の文だけを tools/i18n/todo-<言語>.txt に書き出す

しくみ
- 日本語のページ（ルートの *.html）が元です。日本語ページを直したら、このスクリプトを実行するだけで
  英語版・スペイン語版も作り直されます。
- ページは「文のかたまり」（段落・見出し・表のセル・図の文字など）に分けて翻訳します。
  翻訳は tools/i18n/<言語>/*.txt に、次の形で入っています。

      === 1a2b3c4d5e            ← 日本語の文から作ったID（文が変わるとIDも変わる）
      Translated text {t1}with tags{/t1} and a reference [^3].

  {t1}〜{/t1} は元の文にあったタグ（太字やリンク）の位置、[^3] は出典番号※3 の位置です。
  そのまま残して、訳文の中の自然な位置に置いてください。
- 翻訳がない文は日本語のまま出力し、最後に件数を表示します（--todo で一覧を作れます）。
- JavaScript で表示する部分（成績表・ニュース・動画など）は data/i18n.<言語>.js の辞書で、
  表示したあとに置き換えます（assets/app.js の localize）。
"""
import hashlib
import json
import os
import re
import sys

from bs4 import BeautifulSoup, NavigableString, Tag, Comment

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import i18n_rules  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://senzatela-fan-jp.github.io/"
LANGS = {"en": {"locale": "en_US", "name": "English"}, "es": {"locale": "es_ES", "name": "Español"}}
JA = re.compile(r"[　-ヿ㐀-鿿＀-￯]")
BLOCK = {"p", "li", "h1", "h2", "h3", "h4", "h5", "h6", "td", "th", "figcaption", "caption", "dt", "dd",
         "summary", "div", "section", "article", "header", "footer", "nav", "ol", "ul", "table", "thead",
         "tbody", "tr", "figure", "blockquote", "details", "main", "aside", "dl", "body", "html", "head",
         "svg", "g", "text", "title", "desc", "label", "button", "select", "option", "noscript", "form"}
SEG_ALWAYS = {"title", "text", "desc", "option", "button", "label", "summary"}
VOID = {"br", "img", "wbr", "hr", "input"}
PRE = re.compile(r"<!--pre-->.*?<!--/pre-->\n?", re.S)
ATTRS = ("alt", "title", "aria-label", "placeholder", "data-tip")


def sid(key):
    return hashlib.sha1(key.encode("utf-8")).hexdigest()[:10]


def has_ja(s):
    return bool(JA.search(s or ""))


def is_ref(el):
    return el.name == "sup" and "ref" in (el.get("class") or [])


def needs_split(el):
    """el の中に、日本語を含むブロック要素があるか"""
    for d in el.find_all(True):
        if (d.name in BLOCK) and has_ja(d.get_text()):
            return True
    return False


class Tags(list):
    """元のタグの一覧。refs には出典番号ごとのリンク先を記録"""
    def __init__(self):
        super().__init__()
        self.refs = {}


def tokenize(el):
    """要素の中身を、タグを {tN} に置き換えた文字列にする。tags には元のタグを記録"""
    tags = Tags()

    def walk(node):
        out = []
        for c in node.children:
            if isinstance(c, Comment):
                continue
            if isinstance(c, NavigableString):
                out.append(str(c).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
            elif is_ref(c):
                num = re.sub(r"\D", "", c.get_text())
                a = c if c.name == "a" else c.find("a")
                if a is not None and a.get("href"):
                    tags.refs[num] = a["href"]   # 出典リンクの飛び先（別ページの出典を指すこともある）
                out.append("[^%s]" % num)
            else:
                tags.append(c)
                n = len(tags)
                if c.name in VOID:
                    out.append("{t%d/}" % n)
                else:
                    out.append("{t%d}" % n + walk(c) + "{/t%d}" % n)
        return "".join(out)

    s = walk(el)
    return s, tags


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def open_tag(t):
    attrs = "".join(' %s="%s"' % (k, (" ".join(v) if isinstance(v, list) else v).replace('"', "&quot;"))
                    for k, v in t.attrs.items())
    return "<%s%s>" % (t.name, attrs)


def detok(s, tags, lang):
    def rep(m):
        n = int(m.group(2))
        if n < 1 or n > len(tags):
            return ""
        t = tags[n - 1]
        if m.group(3):
            return open_tag(t)
        return ("</%s>" % t.name) if m.group(1) else open_tag(t)
    s = re.sub(r"\{(/?)t(\d+)(/?)\}", rep, s)
    refs = getattr(tags, "refs", {})
    s = re.sub(r"\[\^(\d+)\]", lambda m: '<sup class="ref"><a href="%s">[%s]</a></sup>' % (refs.get(m.group(1), "#ref-" + m.group(1)), m.group(1)), s)
    return s


# ---------------------------------------------------------------- 翻訳ファイル
def load_tr(lang):
    d = {}
    base = os.path.join(ROOT, "tools", "i18n", lang)
    if not os.path.isdir(base):
        return d
    for fn in sorted(os.listdir(base)):
        if not fn.endswith(".txt"):
            continue
        cur, buf = None, []
        for line in open(os.path.join(base, fn), encoding="utf-8").read().split("\n"):
            m = re.match(r"^=== ([0-9a-f]{10})\s*$", line)
            if m:
                if cur:
                    d[cur] = "\n".join(buf).strip("\n")
                cur, buf = m.group(1), []
            elif cur is not None and not line.startswith("# "):  # 「# 見出し」の行は訳文に入れない
                buf.append(line)
        if cur:
            d[cur] = "\n".join(buf).strip("\n")
    return d


# ---------------------------------------------------------------- ページ
def get_tr(lang, tr, key):
    """手訳 → 規則 の順に訳を探す"""
    t = tr.get(sid(key))
    if t is None:
        t = i18n_rules.rule(lang, key, lambda x: tr.get(sid(norm(x))))
    return t


def pages():
    return sorted(f for f in os.listdir(ROOT) if f.endswith(".html"))


def segments(soup):
    """(要素, キー, tags) と (要素, 属性, キー) を集める"""
    segs, attrs = [], []

    def visit(el):
        for c in el.children:
            if not isinstance(c, Tag) or c.name in ("script", "style"):
                continue
            for a in ATTRS:
                if c.has_attr(a) and has_ja(c[a]):
                    attrs.append((c, a, norm(c[a])))
            if c.name == "meta" and c.has_attr("content") and has_ja(c["content"]):
                attrs.append((c, "content", norm(c["content"])))
            if not has_ja(c.get_text()):
                visit(c)
                continue
            if (c.name in BLOCK or c.name in SEG_ALWAYS) and not needs_split(c) and c.name not in ("svg", "g"):
                key, tags = tokenize(c)
                segs.append((c, norm(key), tags))
                # 子のタグの属性（alt など）も拾う
                for d in c.find_all(True):
                    for a in ATTRS:
                        if d.has_attr(a) and has_ja(d[a]):
                            attrs.append((d, a, norm(d[a])))
            elif not c.find(True) and c.name not in ("svg", "g", "html", "head", "body", "title"):
                # 分割された親の中の、文字だけの要素（目次の見出し、「一覧へ →」のリンクなど）
                key, tags = tokenize(c)
                segs.append((c, norm(key), tags))
            else:
                visit(c)
    visit(soup)
    return segs, attrs


def rel_fix(html, lang, page):
    """en/ 以下に置くので、アセット・データへの相対パスを1つ上に"""
    html = re.sub(r'(href|src)="(assets/|data/|favicon|apple-touch-icon)', r'\1="../\2', html)
    return html


def build(lang, tr, missing):
    outdir = os.path.join(ROOT, lang)
    os.makedirs(outdir, exist_ok=True)
    for page in pages():
        src = open(os.path.join(ROOT, page), encoding="utf-8").read()
        # tools/prerender.js が書き込んだ「JavaScript なしでも読める版」は翻訳の対象外（あとで各言語で作り直す）
        src = PRE.sub("", src)
        soup = BeautifulSoup(re.sub(r"<wbr\s*/?>", "", src), "html.parser")  # 日本語の折り返し位置の印は訳に関係しない
        segs, attrs = segments(soup)
        for el, key, tags in segs:
            t = get_tr(lang, tr, key)
            if t is None:
                missing.setdefault(sid(key), (key, page))
                continue
            el.clear()
            frag = BeautifulSoup(detok(t, tags, lang), "html.parser")
            for c in list(frag.contents):
                el.append(c)
        for el, a, key in attrs:
            t = get_tr(lang, tr, key)
            if t is None:
                missing.setdefault(sid(key), (key, page))
                continue
            el[a] = re.sub(r"\{/?t\d+/?\}", "", t)
        html_el = soup.find("html")
        html_el["lang"] = lang
        head = soup.find("head")
        url = SITE + lang + "/" + ("" if page == "index.html" else page)
        for m in head.find_all("meta"):
            if m.get("property") == "og:locale":
                m["content"] = LANGS[lang]["locale"]
            if m.get("property") == "og:url":
                m["content"] = url
        can = head.find("link", rel="canonical")
        if can:
            can["href"] = url
        out = str(soup)
        out = rel_fix(out, lang, page)
        # 出典記号 ※N → [N]
        out = re.sub(r"※(\d+)", r"[\1]", out)
        # 言語別の辞書（JSで描く部分の翻訳）を app.js の前に読み込む
        out = re.sub(r'(<script src="\.\./assets/app\.js\?v=([0-9a-z]+)"></script>)',
                     r'<script src="../data/i18n.%s.js?v=\2"></script>\n\1' % lang, out)
        if page == "404.html":
            out = out.replace('<base href="/">', '<base href="/%s/">' % lang).replace('href="../', 'href="/')
            out = out.replace('src="../', 'src="/')
        open(os.path.join(outdir, page), "w", encoding="utf-8").write(out)


def add_alternates():
    """日本語・英語・スペイン語の各ページの <head> に hreflang を入れる（何度実行しても同じ結果）"""
    for page in pages():
        tail = "" if page == "index.html" else page
        alt = ['<link rel="alternate" hreflang="ja" href="%s%s">' % (SITE, tail),
               '<link rel="alternate" hreflang="en" href="%sen/%s">' % (SITE, tail),
               '<link rel="alternate" hreflang="es" href="%ses/%s">' % (SITE, tail),
               '<link rel="alternate" hreflang="x-default" href="%sen/%s">' % (SITE, tail)]  # どの言語にも当てはまらない人には英語版
        block = "\n".join(alt)
        for path in [os.path.join(ROOT, page)] + [os.path.join(ROOT, l, page) for l in LANGS]:
            if not os.path.exists(path) or page == "404.html":
                continue
            s = open(path, encoding="utf-8").read()
            # 属性の並び順が違う書き方（翻訳版は BeautifulSoup が書き出す）にも対応する
            s = re.sub(r'\n<link [^>]*hreflang="[^"]+"[^>]*>', "", s)
            s = re.sub(r'(<link [^>]*rel="canonical"[^>]*>)', lambda m: m.group(1) + "\n" + block, s, count=1)
            open(path, "w", encoding="utf-8").write(s)


# ---------------------------------------------------------------- JS で表示する文（辞書）
def js_strings():
    """assets/app.js と data/*.js の文字列リテラルのうち、日本語を含むもの"""
    out = []
    files = [os.path.join(ROOT, "assets", "app.js")] + sorted(
        os.path.join(ROOT, "data", f) for f in os.listdir(os.path.join(ROOT, "data"))
        if f.endswith(".js") and not f.startswith("i18n.") and f != "motion.js")
    for fn in files:
        src = open(fn, encoding="utf-8").read()
        src = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
        src = re.sub(r"(?m)^\s*//.*$", "", src)
        src = re.sub(r"(?m)([;,{(\[]\s*)//[^\n\"]*$", r"\1", src)
        for m in re.finditer(r'"((?:[^"\\\n]|\\.)*)"', src):
            raw = m.group(1)
            # 「日」「　」は日本語表示のときだけ使う（訳さない）
            if not has_ja(raw) or raw in ("日", "　"):
                continue
            try:
                v = json.loads('"' + raw + '"')
            except Exception:
                v = raw
            if v not in out:
                out.append(v)
    return out


def build_dict(lang, tr, missing):
    d = {}
    for v in js_strings():
        t = get_tr(lang, tr, v)
        if t is None:
            missing.setdefault(sid(v), (v, "(JS)"))
        else:
            d[v] = t
    path = os.path.join(ROOT, "data", "i18n.%s.js" % lang)
    body = json.dumps(d, ensure_ascii=False, indent=0, sort_keys=True)
    open(path, "w", encoding="utf-8").write(
        "/* tools/build_i18n.py が自動で作るファイルです（直接編集しないでください）。\n"
        " * 翻訳の元は tools/i18n/%s/*.txt です。 */\n"
        "window.SITE_I18N = { lang: \"%s\", t: %s };\n" % (lang, lang, body))


def main():
    todo = "--todo" in sys.argv
    for lang in LANGS:
        tr = load_tr(lang)
        missing = {}
        build(lang, tr, missing)
        build_dict(lang, tr, missing)
        if todo:
            with open(os.path.join(ROOT, "tools", "i18n", "todo-%s.txt" % lang), "w", encoding="utf-8") as f:
                for k, (key, page) in missing.items():
                    f.write("=== %s\n# %s\n%s\n\n" % (k, page, key))
        print("%s: 翻訳 %d 件、未翻訳 %d 件" % (lang, len(tr), len(missing)))
    add_alternates()


if __name__ == "__main__":
    main()
