#!/usr/bin/env python3
"""site/sheets/ のシートを調べて、アプリが読む一覧 site/sheets.json を作る。

  python3 tools/build.py           シートの形を確かめてから site/sheets.json を書く（GitHub Actions も公開前にこれを実行する）
  python3 tools/build.py --check   確かめるだけ（書かない）。シートを足す PR の前に通す

シートの置き場は site/sheets/<サイト名>/<スラッグ>.md。フォルダ名がそのままアプリのフォルダ名
（記事のサイト名）になる。sheets.json はコミットしない（Actions が毎回作る）。

確かめること（1 つでも外れたら終了コード 1）:
  - site/sheets/ の直下ではなく、サイトのフォルダの中にある
  - 1 行目（空行と「元記事: <URL>」の行を除く）がタイトル
  - `### 1. <英文>` の形の見出しが 1 つ以上ある
  - スラッグ（ファイル名）が他のシートと重ならない
"""
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
SHEETS = os.path.join(SITE, "sheets")
SENT = re.compile(r"^###\s+(\d+)\.\s*(.*)$")
SRC = re.compile(r"^\s*(?:元記事|出典|source)\s*[:：]\s*(\S+)", re.I)
HAN = re.compile(r"[一-鿿]")
KANA = re.compile(r"[぀-ヿ]")


def added_date(rel):
    """そのシートが初めてコミットされた日（YYYY-MM-DD）。まだコミットしていなければ空"""
    try:
        out = subprocess.run(["git", "log", "--diff-filter=A", "--format=%cs", "--", os.path.join("site", "sheets", rel)],
                             cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
    except (OSError, subprocess.CalledProcessError):
        return ""
    return out[-1] if out else ""


def read_sheet(path, rel):
    """(情報, エラーの一覧)"""
    errs = []
    parts = rel.split("/")
    if len(parts) != 2:
        errs.append("site/sheets/<サイト名>/<スラッグ>.md の形で置く（フォルダが無い・深すぎる）")
    text = open(path, encoding="utf-8").read().replace("\r\n", "\n")
    lines = text.split("\n")
    src = next((m.group(1) for m in (SRC.match(ln) for ln in lines) if m), "")
    title = next((ln.strip() for ln in lines if ln.strip() and not SRC.match(ln)), "")
    title = re.sub(r"^#+\s*", "", title)
    if not title or SENT.match(title) or title.startswith("---"):
        errs.append("1 行目にタイトルが無い")
    heads = [m.group(2) for m in (SENT.match(ln) for ln in lines) if m]
    if not heads:
        errs.append("`### 1. <英文>` の形の見出しが無い")
    first = heads[0] if heads else ""
    lang = "zh" if HAN.search(first) and not KANA.search(first) and not re.search(r"[A-Za-z]{4}", first) else "en"
    info = {"p": rel, "c": parts[0] if len(parts) == 2 else "", "s": os.path.splitext(parts[-1])[0],
            "t": title, "n": len(heads), "l": lang, "u": src}
    return info, errs


def main():
    check_only = "--check" in sys.argv[1:]
    sheets, bad = [], 0
    for dirpath, _dirs, files in os.walk(SHEETS):
        for name in files:
            if not name.endswith(".md"):
                continue
            path = os.path.join(dirpath, name)
            rel = os.path.relpath(path, SHEETS).replace(os.sep, "/")
            info, errs = read_sheet(path, rel)
            for e in errs:
                print(f"NG  {rel}: {e}")
            bad += bool(errs)
            sheets.append(info)
    seen = {}
    for s in sheets:
        if s["s"] in seen:
            print(f"NG  {s['p']}: スラッグが {seen[s['s']]} と重なっている")
            bad += 1
        seen[s["s"]] = s["p"]
    if bad:
        print(f"{bad} 件のシートに問題がある")
        sys.exit(1)
    sheets.sort(key=lambda s: (s["c"].lower(), s["t"].lower()))
    print(f"OK  {len(sheets)} シート / {len({s['c'] for s in sheets})} サイト")
    if check_only:
        return
    for s in sheets:
        s["d"] = added_date(s["p"])
    with open(os.path.join(SITE, "sheets.json"), "w", encoding="utf-8") as f:
        json.dump({"sheets": sheets}, f, ensure_ascii=False, separators=(",", ":"))
    print("wrote site/sheets.json")


if __name__ == "__main__":
    main()
