# sample-project: Claude Codeの「スキル」「エージェント」デモ

本プロジェクトは、勉強会「AI-Native自己組織化」第4回のデモ用サンプルです。`.claude/skills/` に定義したスキルと `.claude/agents/` に定義したサブエージェントが、それぞれ何を入力とし、何を処理し、何を出力するのかをまとめています。

## フォルダ構成

```text
sample-project/
├── README.md
├── .claude/
│   ├── skills/
│   │   ├── sales-visualize/
│   │   ├── deal-call-summary/
│   │   ├── deepresearch/
│   │   └── competitive-analysis/
│   └── agents/
│       └── competitor-research.md
├── 手順書/
│   ├── Windowsユーザー向け_ClaudeCode導入手順.md
│   ├── WSL2ユーザー向け_ClaudeCode導入手順.md
│   ├── VSCodeユーザー向け_基本操作手順.md
│   ├── GitHubユーザー向け基本操作手順.md
│   └── 参考/
│       └── 標準ディレクトリ.md
├── 売上管理/
│   ├── input/売上データ.csv
│   └── output/.gitignore
├── 商談管理/
│   ├── input/文字起こし_20260710_株式会社アルファ商事_初回ヒアリング.txt
│   └── output/.gitignore
├── 競合分析/
│   └── output/.gitignore
└── sample/
    ├── 売上管理/売上ダッシュボード_20260801.html
    ├── 商談管理/商談サマリー_株式会社アルファ商事_20260710.md
    └── 競合分析/競合分析_コンサル業界_20260801.md
```

`input/` にデータを置き、`output/` にスキル実行時の成果物が出る、という形をすべてのドメインで統一しています。`output/` 配下は実行のたびに内容が変わるためGit管理の対象外(`.gitignore`でフォルダだけを維持)にしており、動作確認済みの完成イメージはリポジトリ上で参照できるよう `sample/` 配下に分野別へ格納しています。

## 一覧(Input / 処理 / Output)

| 種別 | 名前 | Input | 処理 | Output |
|---|---|---|---|---|
| Skill | `sales-visualize` | `売上管理/input/*.csv`(日付・顧客名・商品名・数量・単価・売上金額・担当者) | `scripts/aggregate_sales.py`で集計(月次推移・商品別/顧客別/担当者別ランキング)→`dataviz`スキルの配色・グラフ指針に沿ってHTML化 | `売上管理/output/売上ダッシュボード_<日付>.html`(単体で開けるダッシュボード) |
| Skill | `deal-call-summary` | `商談管理/input/*.txt`(話者名・タイムスタンプ付きの商談文字起こし) | 文字起こし全文を読み込み、①アクションアイテム②フォローアップメール下書き③社内サマリーを抽出・生成(スクリプトは使わずClaudeが直接読解) | `商談管理/output/商談サマリー_<顧客名>_<日付>.md` |
| Skill | `deepresearch` | 調査したいテーマ・企業名・製品名など | 切り口の異なる複数クエリでWeb検索→重要ページをWebFetchで精読→複数ソースで事実を裏取り | 出典付きの調査サマリー(チャット回答、または呼び出し元スキルへの入力として渡される) |
| Skill | `competitive-analysis` | 比較したい競合企業名(+比較基準となる自社/支援先の情報) | 競合ごとに`deepresearch`を実行(概要・強み・弱み・価格帯・直近の動きを共通観点で収集)→比較表と総合所感にまとめる | `output/競合分析_<対象>_<日付>.md`(比較表+各社詳細+総合所感+参考ソース) |
| Agent | `competitor-research` | 調査・競合比較の依頼一式 | `deepresearch`と`competitive-analysis`をSkillツールで呼び出して一連の作業を独立して実行 | 上記スキルと同じ成果物ファイル+要点(3〜5行)の報告 |

Output列のパスは実行時に各`output/`フォルダへ生成される想定のファイルです。`output/`自体はGit管理対象外のため、リポジトリ上で完成イメージを見たい場合は`sample/`配下の同名ファイルを参照してください。

## 呼び出し方

各スキルはファイルパスや出力形式を指定しなくても、以下のような自然な依頼文でClaudeが自動的に選んで使う。

### 売上管理(`sales-visualize`)

- 「売り上げ管理のCSVを可視化して」
- 「売上を可視化して」「売上グラフを作って」
- 「売上データをCSVから分析して」
- 「売上の傾向/トレンドを見せて」

対象CSVのパスを省略した場合は `売上管理/input/` 配下が自動的に使われる。

### 商談管理(`deal-call-summary`)

- 「商談メモを処理して」
- 「商談の文字起こしからアクションアイテムを出して」
- 「フォローアップメール作って」
- 「商談のサマリー作って」「議事録を整理して」

対象ファイルを省略した場合は `商談管理/input/` 配下の文字起こしが自動的に使われる。

### 競合分析(`deepresearch` / `competitive-analysis` / `competitor-research`)

- 「〜について詳しく調べて」「〜をリサーチして」「〜についてdeep researchして」→ `deepresearch` 単体が動く
- 「競合分析して」「〜と競合他社を比較して」「バトルカード作って」「競合の動向を調べて」→ `competitive-analysis`(内部で`deepresearch`を使用)が動く
- 「競合分析をこのエージェントに任せたい」「この企業についてdeep researchしてほしい」のように、調査・分析作業をメインの会話から切り離して独立実行させたい場合は、Agentツールで `competitor-research` を指定して呼び出す。

比較対象の競合名を省略した場合、`商談管理/` のメモ・文字起こしなど直近の文脈から候補を拾うが、特定できなければユーザーに確認が入る。
