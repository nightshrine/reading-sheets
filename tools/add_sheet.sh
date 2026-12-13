#!/bin/sh
# シートを 1 枚、公開版に足す（同じ場所に同じスラッグのシートがあれば更新する）。
# main を最新にする → feature ブランチ → 形の確認 → コミット → push → PR → main にマージ → 公開の完了を待つ、まで行う。
#
#   tools/add_sheet.sh <シートの md> <サイト名>
#   例: tools/add_sheet.sh ~/study/english/reading/some-article.md "BBC"
#
# サイト名（記事の発行元）は site/sheets/ のフォルダ名になり、アプリではそのままフォルダ名として出る。
# 既にあるサイトなら ls site/sheets/ に出ている名前と一字一句そろえる。
# git push と gh は、Claude Code のサンドボックスの中からは TLS エラーで失敗するので、外で実行する。
set -eu

[ $# -eq 2 ] || { echo "使い方: tools/add_sheet.sh <シートの md> <サイト名>" >&2; exit 2; }
src=$1
ch=$2
[ -f "$src" ] || { echo "ファイルが無い: $src" >&2; exit 1; }
case "$ch" in
  "" | */* | .*) echo "サイト名が空・/ を含む・. で始まる: $ch" >&2; exit 1 ;;
esac
src=$(cd "$(dirname "$src")" && pwd)/$(basename "$src")
cd "$(dirname "$0")/.."

slug=$(basename "$src" .md)
dest="site/sheets/$ch/$slug.md"
title=$(grep -v '^[[:space:]]*$' "$src" | grep -v -i -m1 -E '^[[:space:]]*(元記事|出典|source)[[:space:]]*[:：]' | sed -e 's/^#* *//')
count=$(grep -c '^### [0-9][0-9]*\.' "$src" || true)

if [ -n "$(git status --porcelain)" ]; then
  echo "作業ツリーに未コミットの変更がある。片付けてから実行する" >&2
  git status --short >&2
  exit 1
fi
git checkout -q main
git pull -q --ff-only

other=$(find site/sheets -name "$slug.md" ! -path "$dest" | head -1)
if [ -n "$other" ]; then
  echo "同じスラッグのシートが別のサイトにある: ${other}（サイトを移すなら、git mv で動かす PR を別に出す）" >&2
  exit 1
fi

if [ -f "$dest" ]; then
  if cmp -s "$src" "$dest"; then echo "変更なし: $dest"; exit 0; fi
  verb=更新
else
  verb=追加
fi

branch="feature/sheet-$slug"
git checkout -q -b "$branch"
mkdir -p "site/sheets/$ch"
cp "$src" "$dest"
if ! python3 tools/build.py --check; then
  if [ "$verb" = 更新 ]; then git checkout -q -- "$dest"; else rm -f "$dest"; rmdir "site/sheets/$ch" 2>/dev/null || true; fi
  git checkout -q main
  git branch -q -D "$branch"
  echo "シートの形が決まりと合わない（上の NG）。元の md を直してからやり直す" >&2
  exit 1
fi

msg="シートを$verb: ${title}（${ch}）"
git add "$dest"
git commit -q -m "$msg"
git push -q -u origin "$branch"
gh pr create --base main --head "$branch" --title "$msg" \
  --body "\`$dest\` を${verb}する（${count} 文）。main に入ると GitHub Actions が一覧を作り直して公開する。"
gh pr merge "$branch" --merge --delete-branch
git checkout -q main
git pull -q --ff-only
git branch -q -D "$branch" 2>/dev/null || true

# 公開（deploy.yml）の完了を待つ
sha=$(git rev-parse HEAD)
id=""
for _ in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20; do
  id=$(gh run list --workflow deploy.yml --commit "$sha" --limit 1 --json databaseId --jq '.[0].databaseId // empty')
  [ -n "$id" ] && break
  sleep 3
done
if [ -n "$id" ]; then
  gh run watch "$id" --exit-status --interval 10 >/dev/null && echo "公開が終わった（Actions run $id）"
else
  echo "公開の Actions がまだ見つからない。gh run list --workflow deploy.yml で確かめる" >&2
fi
enc=$(python3 -c 'import sys, urllib.parse; print(urllib.parse.quote(sys.argv[1], safe=""))' "$ch/$slug.md")
echo "https://nightshrine.github.io/reading-sheets/#/s/$enc"
