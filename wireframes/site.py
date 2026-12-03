"""公開用のサイトだけを書き出して ZIP にする（資料の目次ページ・番号つきの原稿確認ページは入れない）。

使い方:  python3 wireframes/build.py && python3 wireframes/site.py
出力先:  wireframes/site/            … BASE用テンプレートのプレビュー（トップが index.html）
         wireframes/kukusini-site.zip … Netlify Drop にそのまま上げられる
"""
import pathlib
import re
import shutil
import zipfile

HERE = pathlib.Path(__file__).parent
SRC = HERE / "dist" / "theme-preview"
OUT = HERE / "site"
ZIP = HERE / "kukusini-site.zip"


def main():
    if not SRC.exists():
        raise SystemExit("先に python3 wireframes/build.py を実行してください")
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SRC, OUT)
    (OUT / "top.html").rename(OUT / "index.html")
    for p in OUT.glob("*.html"):
        html = p.read_text(encoding="utf-8")
        # トップへのリンクを index.html に
        html = re.sub(r'href="top\.html', 'href="index.html', html)
        # お問い合わせへのリンクを、見本のお問い合わせページに
        html = re.sub(r'href="#">(\s*)お問い合わせ', r'href="contact.html">\1お問い合わせ', html)
        # 「BASE用テンプレートのプレビュー」の帯を外す
        html = re.sub(r'<div style="background:#f3e6da;[^"]*">BASE用テンプレートのプレビュー.*?</div>', "", html, count=1)
        if 'name="robots"' not in html:
            html = html.replace("<head>", '<head>\n<meta name="robots" content="noindex, nofollow">', 1)
        p.write_text(html, encoding="utf-8")
    if ZIP.exists():
        ZIP.unlink()
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(OUT.rglob("*")):
            if f.is_file():
                z.write(f, str(f.relative_to(OUT)))
    print(f"wrote {OUT} と {ZIP}（{ZIP.stat().st_size // 1024} KB）")


if __name__ == "__main__":
    main()
