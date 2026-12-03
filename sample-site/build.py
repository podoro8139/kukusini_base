"""サンプルサイト（トップのスライドを愛犬の写真に差し替え）を書き出して ZIP にする。

使い方:  python3 sample-site/build.py
出力先:  sample-site/dist/            … そのまま Netlify などに置ける静的サイト
         sample-site/kukusini-sample-site.zip

BASE 用テンプレート（theme/kukusini-v1.template.html）を見本データで展開し、
トップのメイン画像（スライド）だけを、ご友人からいただいた愛犬の写真（sample-site/assets/）に差し替える。
テンプレート本体は変えない（差し替えはこのスクリプトの中だけ）。
"""
import importlib.util
import json
import pathlib
import re
import shutil
import zipfile

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent
OUT = HERE / "dist"
ZIP = HERE / "kukusini-sample-site.zip"
ASSETS = HERE / "assets"

spec = importlib.util.spec_from_file_location("theme_build", ROOT / "theme" / "build.py")
tb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tb)

# ---------- 差し込むもの ----------

CSS = """<style>
/* ===== サンプルサイト用の追加（トップのスライド） ===== */
.kk-sample-bar { background: #2f4a3a; color: #f3efe6; font: 12.5px/1.6 "Noto Sans JP", sans-serif; text-align: center; padding: 8px 16px; }
.kk-sample-bar a { color: #f3efe6; text-decoration: underline; text-underline-offset: 3px; margin-left: 10px; white-space: nowrap; }
.kk-slider { position: relative; overflow: hidden; }
.kk-slider .kk-slide { position: absolute; inset: 0; opacity: 0; transition: opacity 1.2s ease; }
.kk-slider .kk-slide:first-child { position: relative; }
.kk-slider .kk-slide.is-on { opacity: 1; }
.kk-slider .kk-slide img { width: 100%; aspect-ratio: 16 / 7; object-fit: cover; display: block; }
.kk-dots { position: absolute; left: 0; right: 0; bottom: 14px; display: flex; justify-content: center; gap: 8px; z-index: 2; }
.kk-dots button { width: 8px; height: 8px; padding: 0; border: 0; border-radius: 50%; background: rgba(255, 253, 249, .55); cursor: pointer; }
.kk-dots button.is-on { background: #fffdf9; }
@media (max-width: 800px) {
  .kk-slider .kk-slide img { aspect-ratio: 4 / 3; }
  .kk-dots { bottom: 10px; }
}
@media (prefers-reduced-motion: reduce) { .kk-slider .kk-slide { transition: none; } }
.kk-page-body { max-width: 760px; margin: 0 auto; padding: 0 20px 56px; font-size: 14.5px; }
.kk-page-body table { width: 100%; border-collapse: collapse; }
.kk-page-body th, .kk-page-body td { text-align: left; vertical-align: top; padding: 14px 12px; border-bottom: 1px solid var(--kk-line); }
.kk-page-body th { width: 34%; font-weight: 500; background: var(--kk-green-soft); }
.kk-page-body h3 { font-size: 16px; margin: 28px 0 8px; }
.kk-page-body label { display: block; font-size: 13px; margin: 16px 0 6px; }
.kk-page-body input, .kk-page-body textarea { width: 100%; box-sizing: border-box; padding: 10px 12px; border: 1px solid var(--kk-line); border-radius: 4px; background: #fff; font: inherit; }
.kk-page-body textarea { min-height: 160px; }
.kk-page-body .kk-send { margin-top: 20px; width: 100%; padding: 14px; border: 0; border-radius: 4px; background: var(--kk-green); color: var(--kk-paper); font: inherit; cursor: not-allowed; opacity: .85; }
.kk-pending { color: var(--kk-muted); }
</style>"""

SLIDER = """<div class="kk-hero-img kk-slider" aria-roledescription="carousel" aria-label="トップの写真">
                <div class="kk-slide is-on"><img src="img/lineup.jpg" alt="淡路どりジャーキーのパッケージ" width="1600" height="700"></div>
                <div class="kk-slide"><picture><source media="(max-width: 800px)" srcset="img/dog-poodle-1-sp.jpg"><img src="img/dog-poodle-1.jpg" alt="手からジャーキーを食べるトイプードル" width="1600" height="700" loading="lazy"></picture></div>
                <div class="kk-slide"><picture><source media="(max-width: 800px)" srcset="img/dog-black-1-sp.jpg"><img src="img/dog-black-1.jpg" alt="ジャーキーを見つめる黒い犬" width="1600" height="700" loading="lazy"></picture></div>
                <div class="kk-slide"><img src="img/awaji.jpg" alt="淡路島から見た海と大鳴門橋" width="1600" height="700" loading="lazy"></div>
                <div class="kk-slide"><picture><source media="(max-width: 800px)" srcset="img/dog-poodle-2-sp.jpg"><img src="img/dog-poodle-2.jpg" alt="ジャーキーに鼻を近づけるトイプードル" width="1600" height="700" loading="lazy"></picture></div>
                <div class="kk-slide"><picture><source media="(max-width: 800px)" srcset="img/dog-black-2-sp.jpg"><img src="img/dog-black-2.jpg" alt="差し出されたジャーキーを見る黒い犬" width="1600" height="700" loading="lazy"></picture></div>
                <div class="kk-dots" role="tablist" aria-label="写真の切り替え"></div>
            </div>
            <script>
            (function () {
                var root = document.currentScript.previousElementSibling;
                var slides = root.querySelectorAll('.kk-slide'), dots = root.querySelector('.kk-dots'), cur = 0, timer;
                function go(n) {
                    slides[cur].classList.remove('is-on'); dots.children[cur].classList.remove('is-on');
                    cur = (n + slides.length) % slides.length;
                    slides[cur].classList.add('is-on'); dots.children[cur].classList.add('is-on');
                }
                function start() { clearInterval(timer); timer = setInterval(function () { go(cur + 1); }, 5000); }
                slides.forEach(function (s, i) {
                    var b = document.createElement('button');
                    b.type = 'button'; b.setAttribute('aria-label', (i + 1) + '枚目');
                    if (i === 0) b.className = 'is-on';
                    b.addEventListener('click', function () { go(i); start(); });
                    dots.appendChild(b);
                });
                if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches) start();
            })();
            </script>"""

CONTACT_FORM = """<div class="kk-page-body">
<p class="kk-pending">（ここは BASE が出すお問い合わせフォームです。項目は変えられないため、見た目の確認用の見本を置いています）</p>
<label>お名前</label><input type="text" disabled>
<label>メールアドレス</label><input type="email" disabled>
<label>お問い合わせ内容</label><textarea disabled placeholder="【卸】【取材】の場合は、本文の最初にご記入ください。"></textarea>
<button class="kk-send" type="button" disabled>送信する（サンプル）</button>
</div>"""

LAW = """<section class="kk-sec" style="padding-bottom: 0;"><div class="kk-in"><p class="kk-eyebrow">Legal</p><h2 class="kk-h2">特定商取引法に基づく表記</h2></div></section>
<div class="kk-page-body"><table>
<tr><th>販売業者</th><td class="kk-pending">（記入予定）</td></tr>
<tr><th>運営統括責任者</th><td class="kk-pending">（記入予定）</td></tr>
<tr><th>所在地</th><td class="kk-pending">（請求があった場合に遅滞なく開示します）</td></tr>
<tr><th>お問い合わせ先</th><td><a href="contact.html">お問い合わせフォーム</a>よりご連絡ください</td></tr>
<tr><th>販売価格</th><td>各商品ページに記載</td></tr>
<tr><th>商品代金以外の必要料金</th><td class="kk-pending">送料（記入予定）</td></tr>
<tr><th>お支払い方法</th><td>BASE の各種決済（クレジットカード・コンビニ払い など）</td></tr>
<tr><th>お届け時期</th><td class="kk-pending">（記入予定）</td></tr>
<tr><th>返品・交換</th><td class="kk-pending">（記入予定）</td></tr>
</table><p class="kk-pending" style="margin-top:16px;">※ 本番は BASE の管理画面に入力した内容が自動で表示されます（デザインはほぼ変えられないページです）。</p></div>"""

PRIVACY = """<section class="kk-sec" style="padding-bottom: 0;"><div class="kk-in"><p class="kk-eyebrow">Privacy</p><h2 class="kk-h2">プライバシーポリシー</h2></div></section>
<div class="kk-page-body">
<p>kukusini（以下「当ショップ」）は、お客さまの個人情報を次のとおり取り扱います。</p>
<h3>1. 取得する情報</h3><p>お名前、ご住所、電話番号、メールアドレスなど、ご注文・お問い合わせに必要な情報。</p>
<h3>2. 利用目的</h3><p>商品の発送、ご注文・お問い合わせへの対応、お知らせのご連絡のため。</p>
<h3>3. 第三者への提供</h3><p>法令に基づく場合を除き、ご本人の同意なく第三者に提供しません。</p>
<h3>4. お問い合わせ</h3><p><a href="contact.html">お問い合わせフォーム</a>よりご連絡ください。</p>
<p class="kk-pending" style="margin-top:16px;">※ 文面はサンプルです。本番は BASE の管理画面に入力した内容が表示されます。</p></div>"""

BAR = ('<div class="kk-sample-bar">サンプルサイトです（トップの写真をいただいた写真に差し替えています）'
       '<a href="memo.html">写真のお願い</a><a href="pages.html">ページ一覧</a></div>')


def inject_template(tpl: str) -> str:
    """テンプレートの文字列の、トップのメイン画像をスライドに差し替える。"""
    def once(text, old, new):
        if text.count(old) < 1:
            raise SystemExit(f"差し込み位置が見つかりません: {old[:40]}")
        return text.replace(old, new, 1)

    tpl = once(tpl, "</head>", CSS + "\n</head>")
    # トップのメイン画像（1枚）を、いただいた写真のスライドに差し替える
    tpl = once(tpl, '<div class="kk-hero-img"><img src="__IMG_LINEUP__" alt="淡路どりジャーキーのパッケージ" width="1600" height="800"></div>', SLIDER)
    return tpl


PAGES = {
    "index.html": tb.PAGES["top.html"]["true"],
    "category.html": tb.PAGES["category.html"]["true"],
    "item.html": tb.PAGES["item.html"]["true"],
    "about.html": tb.PAGES["about.html"]["true"],
    "contact.html": {"NotLoadItemsPage", "ContactPage", "NotItemPage"},
    "law.html": {"NotLoadItemsPage", "NotItemPage"},
    "privacy.html": {"NotLoadItemsPage", "NotItemPage"},
}

PAGE_CONTENTS = {"contact.html": CONTACT_FORM, "law.html": LAW, "privacy.html": PRIVACY}


def main():
    conf = json.loads((ROOT / "theme" / "config.json").read_text(encoding="utf-8"))
    # リンクはサンプルサイトの中で完結させる
    conf["categories"] = {k: "category.html" for k in conf["categories"]}
    conf["urls"]["TRIAL"] = "item.html"
    conf["urls"]["BLOG_GUIDE"] = "category.html"
    tpl = inject_template((ROOT / "theme" / "kukusini-v1.template.html").read_text(encoding="utf-8"))
    text = tb.fill(tpl, conf, preview=True)
    text = text.replace("https://basefile.akamaized.net/kukusini-base-shop/65cebb5a4bfc9/reset.css", "reset.css")
    text = text.replace("https://basefile.akamaized.net/kukusini-base-shop/689ca54e884d2/style.css", "style.css")

    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "img").mkdir(parents=True)
    for f in tb.MOCK_IMG.iterdir():
        shutil.copy(f, OUT / "img" / f.name)
    for f in ASSETS.iterdir():
        shutil.copy(f, OUT / "img" / f.name)
    for f in tb.BASE_CSS.iterdir():
        shutil.copy(f, OUT / f.name)

    common = {**tb.COMMON, "IndexPageURL": "index.html", "ContactPageURL": "contact.html",
              "LawPageURL": "law.html", "PrivacyPageURL": "privacy.html", "PageTitle": "kukusini（サンプル）"}
    item_ctx = {
        **common, "ItemTitle": "淡路どり ささみジャーキー 60g", "ItemPrice": "990円",
        "ItemImage1URL-640": "img/sasami.jpg", "ItemImage1URL-origin": "img/sasami.jpg", "ItemImage1URL-146": "img/sasami.jpg",
        "ItemImage2URL-640": "img/break.jpg", "ItemImage2URL-origin": "img/break.jpg", "ItemImage2URL-146": "img/break.jpg",
        "ItemImage3URL-640": "img/handcut.jpg", "ItemImage3URL-origin": "img/handcut.jpg", "ItemImage3URL-146": "img/handcut.jpg",
        "ItemDetail": "手でさくっと割れるやわらかさと、鶏の香りの強さが特長。ベビーからシニアまで、どんな子にも使える定番です。",
        "ItemSelectTag": tb.PURCHASE, "PurchaseButton": "", "AdditionalItemDetail": tb.ADDITIONAL,
    }
    # 見本データの商品リンクをサンプルサイト内に
    for name, truthy in PAGES.items():
        ctx = item_ctx if name == "item.html" else {**common, "PageContents": PAGE_CONTENTS.get(name, "")}
        html = tb.render(text, truthy, ctx)
        html = html.replace('href="top.html"', 'href="index.html"')
        html = re.sub(r"(<body[^>]*>)", lambda m: m.group(1) + BAR, html, count=1)
        html = html.replace("<head>", '<head>\n<meta name="robots" content="noindex, nofollow">', 1)
        (OUT / name).write_text(html, encoding="utf-8")

    shutil.copy(HERE / "memo.html", OUT / "memo.html")
    shutil.copy(HERE / "pages.html", OUT / "pages.html")

    if ZIP.exists():
        ZIP.unlink()
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(OUT.rglob("*")):
            if f.is_file():
                z.write(f, str(f.relative_to(OUT)))
    print(f"wrote {OUT} and {ZIP} ({ZIP.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
