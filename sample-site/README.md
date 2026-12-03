# サンプルサイト（トップのスライドを愛犬の写真に差し替え）

ご友人からいただいた愛犬の写真（Drive 共有フォルダ、12/3 受け取り）で、トップのメイン画像をスライドに差し替えた公開用サンプル。
あわせて「横向き・商品と一緒の写真をもう何枚か」のお願いページ（`memo.html`）を付けている。

```bash
python3 sample-site/build.py   # dist/ と kukusini-sample-site.zip を作る
```

- `kukusini-sample-site.zip` … そのまま Netlify Drop などに上げられる（中身の一番上に index.html）
- テンプレート本体（`theme/`）は変えていない。差し替えは `build.py` の中だけ
- スライドは PC 16:7（`slide-N.jpg`）／スマホ 4:3（`slide-N-sp.jpg`）を出し分け、5秒ごとに切り替え

| スライド | 元データ（Drive のファイル名） |
|---|---|
| 1 | 1796286183583.jpg |
| 2 | 1796286187300.jpg |
| 3 / memo-crop-1 | 1796286183555.jpg |
| 4 / memo-crop-2 | 1796286348386.jpg |

掲載前に、ご友人に使ってよい範囲（サイト・Instagram・広告）を確認すること。
