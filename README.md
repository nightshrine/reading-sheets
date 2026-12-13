# Reading Sheets

英語のニュース記事を、1 文ずつ日本語訳と単語・文法の解説つきで読むシートを、ブラウザで見るためのページです。Listening Sheets（https://nightshrine.github.io/listening-sheets/ ）と同じ作りです。

公開先: https://nightshrine.github.io/reading-sheets/

## できること

- シートを記事のサイトごとのフォルダに分けて一覧にする。タイトル・サイト名で探せる
- 最初は英文だけを出す。各文の「訳・解説を見る」で、その文の日本語訳と解説を開いて答え合わせができる。上の「訳」「解説」で、すべての文の表示をまとめて切り替えられる
- フォルダの名前・順番、どのシートをどのフォルダに入れるかを、見ている人が変えられる（「フォルダを編集」。ブラウザに保存され、「初期状態に戻す」でサイトごとに戻る）
- 読んだ位置を覚えていて、次に開いたとき「続きから」で戻れる。一覧には読んだ位置と読了が出る
- 元記事へのリンク。文字の大きさを 5 段階で変えられる。スマホの幅でも読める

記録（フォルダの並び・読んだ位置・表示の設定）はブラウザの localStorage にだけ保存されます（キーは `rsheets.*`）。

## 構成

| ファイル | 内容 |
|---|---|
| `site/index.html` | アプリ（1 ファイル。シートの md をその場で読んで表示する） |
| `site/sheets/<サイト名>/<スラッグ>.md` | シート。フォルダ名がそのままサイト名（アプリの初期のフォルダ名）になる |
| `site/sheets.json` | シートの一覧。`tools/build.py` が作る。コミットしない（公開のたびに Actions が作る） |
| `tools/build.py` | シートの形を確かめて `site/sheets.json` を作る。`--check` は確かめるだけ |
| `tools/add_sheet.sh` | シートを 1 枚足す（ブランチ → PR → main にマージ → 公開の完了を待つ） |
| `.github/workflows/deploy.yml` | main への push で `site/sheets.json` を作り、`site/` を GitHub Pages に公開する |
| `.github/workflows/check.yml` | PR のシートの形を確かめる |

## シートの形

シートは手元の Claude Code のスキル（reading-sheet-creater）で作ります。このページにはシートを作る機能はありません。

```
元記事: https://...

# タイトル

---

### 1. 英文

<details>
<summary>翻訳・解説</summary>

**日本語訳**

日本語訳

**単語**

- word : 意味・ニュアンス・使われ方

**文法**

- `該当箇所` : 文法の解説

</details>

---

### 2. 次の文
```

`<details>` の行はアプリでは使わず、代わりに「訳・解説を見る」で開きます。`tools/build.py` が確かめるのは、サイトのフォルダの中にあること、「元記事:」の行を除いた 1 行目がタイトルであること、`### 1. ...` の見出しがあること、ファイル名（スラッグ）が他と重ならないことです。

## シートを足す

```sh
tools/add_sheet.sh <シートの md> "<サイト名>"
```

main を最新にして `feature/sheet-<スラッグ>` を切り、`site/sheets/<サイト名>/` にコピーして形を確かめ、コミット・push・PR・main へのマージまで行い、公開が終わるのを待ってシートの URL を出します。既にあるサイトなら、`ls site/sheets/` に出ている名前と一字一句そろえます。

## 手元での見方

```sh
python3 tools/build.py
python3 -m http.server 8080 -d site
```

http://localhost:8080/ を開きます（`file://` では md を読めないので、サーバーを立てます）。

## デプロイ

main に入ると GitHub Actions が `site/sheets.json` を作り、`site/` を GitHub Pages に公開します（1 分ほど）。

## 権利について

各記事の内容の権利は、それぞれの発行元にあります。シートは個人の英語学習のために、記事の本文に日本語訳と解説を付けたものです。ページには検索エンジンに載せない指定（noindex）を入れています。
