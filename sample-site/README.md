# サンプルサイト（愛犬の写真・動画入り）

ご友人の愛犬の写真・動画（Drive 共有フォルダ、12/3 受け取り）を、BASE 用テンプレート（試作 v1）に当てはめた公開用サンプル。

```bash
python3 sample-site/build.py   # dist/ と kukusini-sample-site.zip を作る
```

- `kukusini-sample-site.zip` … そのまま Netlify Drop などに上げられる（中身の一番上に index.html）
- テンプレート本体（`theme/`）は変えていない。写真・動画の差し込みは `build.py` の中だけ
- ページ：トップ／カテゴリ／商品詳細／About／お問い合わせ／特商法／プライバシー＋「写真の使い方メモ」（`memo.html`）
- `assets/` … 元の写真・動画から切り出したもの（横 3:2・4:3、声のアイコン、5秒前後の無音ループ動画）

| ファイル | 元データ（Drive のファイル名） |
|---|---|
| dog-wide-1.jpg / memo-crop-2.jpg | 1796286183583.jpg |
| dog-wide-2.jpg | 1796286187300.jpg |
| dog-wide-3.jpg | 1796286183525.jpg |
| dog-wide-4.jpg | 1796286359623.mp4 の 2 秒目 |
| dog-wide-5.jpg / voice-3.jpg | 1796286348386.jpg |
| dog-wide-6.jpg / voice-2.jpg / dog-tall-1.jpg | 1796286183555.jpg |
| voice-1.jpg / memo-crop-1.jpg | 1796286361328.mp4 の 3 秒目 |
| dog-tall.mp4 | 1796286359623.mp4（0.3〜5.3 秒） |
| dog-wide.mp4 | 1796286299832.mp4（横 16:9 に切り出し） |

1796286363281.mp4（約11MB）は Drive コネクタの上限で取り込めず未使用。
掲載前に、ご友人に使ってよい範囲（サイト・Instagram・広告）と愛犬の名前の可否を確認すること。
