#!/usr/bin/env python3
"""タスク一覧JSONから、プルダウン(状態・優先度)とオートフィルター付きのxlsxを生成する。

使い方: python3 write_tasklist.py <出力xlsxパス> <タスクJSONパス> [シートタイトル]

タスクJSONの形式:
[{"ID": "1", "タスク名": "...", "担当者": "...", "期限": "...",
  "状態": "未着手", "優先度": "中", "備考": "..."}, ...]
状態は 未着手/進行中/完了/保留、優先度は 高/中/低 のいずれかを使うこと
(テンプレートのプルダウン選択肢と一致させる)。
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from tasklist_lib import HEADERS, build_xlsx, safe_write  # noqa: E402


def main(out_path, json_path, title="タスク一覧"):
    with open(json_path, encoding="utf-8") as f:
        tasks = json.load(f)
    for t in tasks:
        for h in HEADERS:
            t.setdefault(h, "")
    data = build_xlsx(tasks, title=title)
    safe_write(out_path, data, expected_row_count=len(tasks) + 1)
    print(f"OK: {out_path} ({len(tasks)}件のタスク)")


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        print(
            "使い方: python3 write_tasklist.py <出力xlsxパス> <タスクJSONパス> [シートタイトル]",
            file=sys.stderr,
        )
        sys.exit(1)
    main(*sys.argv[1:])
