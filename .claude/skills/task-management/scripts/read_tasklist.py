#!/usr/bin/env python3
"""既存のタスク一覧xlsxを読み込み、タスクをJSON配列としてstdoutに出力する。

使い方: python3 read_tasklist.py <xlsxパス>
出力形式: [{"ID": "1", "タスク名": "...", "担当者": "...", "期限": "...",
            "状態": "未着手", "優先度": "中", "備考": "..."}, ...]
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from tasklist_lib import read_tasks  # noqa: E402


def main(path):
    tasks = read_tasks(path)
    print(json.dumps(tasks, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("使い方: python3 read_tasklist.py <xlsxパス>", file=sys.stderr)
        sys.exit(1)
    main(sys.argv[1])
