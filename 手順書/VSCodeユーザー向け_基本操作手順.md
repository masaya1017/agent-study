# VSCodeユーザー向け 基本操作・拡張機能導入手順

## この手順書のゴール

Visual Studio Code(以下VSCode)をインストールし、このプロジェクトを快適に閲覧・編集するために必要な拡張機能(Markdownプレビュー、CSV表示、Git連携など)を導入します。

この手順書では、Claude Code自体の導入・ログインは扱いません。未導入の場合は先に[Windowsユーザー向け手順書](./Windowsユーザー向け_ClaudeCode導入手順.md)または[WSL 2ユーザー向け手順書](./WSL2ユーザー向け_ClaudeCode導入手順.md)を実施してください。

完了時には、次のことができる状態になります。

- VSCodeでこのプロジェクトフォルダを開ける
- `README.md` などのMarkdownファイルをプレビュー表示できる
- HTMLファイルをプレビュー表示できる
- CSVファイルを表形式で見やすく表示できる
- 変更したファイルをGitの差分として確認できる
- VSCode内の統合ターミナルから `claude` コマンドを起動できる

## 1. 事前条件を確認する

| 項目 | 条件 |
|---|---|
| OS | Windows 10/11、macOS、Linuxのいずれか |
| メモリ | 4GB以上(快適に使うなら8GB以上を推奨) |
| ネットワーク | 拡張機能のダウンロードにインターネット接続が必要 |
| アカウント | 拡張機能のインストールに特別なアカウントは不要 |

会社で管理されているパソコンでは、次の点も確認してください。

- ソフトウェアのインストールが許可されている
- 拡張機能マーケットプレイス(`marketplace.visualstudio.com`)への接続が許可されている
- 社内で推奨・禁止されている拡張機能の一覧があるか

## 2. VSCode本体をインストールする

すでにインストール済みの場合はこの章を飛ばして構いません。

1. [VSCode公式サイト](https://code.visualstudio.com/)を開く
2. お使いのOS用のインストーラーをダウンロードする
3. インストーラーを実行し、画面の指示に従う(Windowsの場合、「PATHへの追加」のチェックボックスは入れたままにする)

インストール後、ターミナル(PowerShellやWSLのターミナルなど)で次を実行し、バージョンが表示されれば成功です。

```bash
code --version
```

## 3. プロジェクトフォルダを開く

1. VSCodeを起動する
2. メニューから「ファイル」→「フォルダーを開く」を選択する
3. このプロジェクトのフォルダ(`sample-project`)を選択する

ターミナルから直接開きたい場合は、プロジェクトフォルダに移動してから次を実行します。

```bash
code .
```

画面左側にエクスプローラーが表示され、`README.md`・`商談管理`・`企業分析`・`.claude` などのフォルダが見えていれば正しく開けています。

## 4. 拡張機能を導入する

拡張機能は、画面左側のアイコンバーにある四角が重なったアイコン(拡張機能ビュー)、またはキーボードショートカット `Ctrl+Shift+X`(macOSは `Cmd+Shift+X`)から開きます。検索欄に名前を入力し、表示された拡張機能の「インストール」ボタンを押します。

このプロジェクトを扱う上で導入をおすすめする拡張機能は次の通りです。

| 拡張機能 | 発行元 | 目的・役割 |
|---|---|---|
| Markdown Preview Enhanced | Yiyi Wang | `README.md` や `SKILL.md`、`商談サマリー_*.md` などのMarkdownファイルを、表や見出しを崩さずにプレビュー表示する。VSCode標準のプレビューより表現力が高く、目次や数式にも対応。 |
| Markdown All in One | Yu Zhang | 見出しの目次自動生成、箇条書きの自動継続、ショートカットでの太字/斜体切り替えなど、Markdown編集そのものを効率化する。 |
| Live Preview | Microsoft | 単体HTMLファイルを、VSCode内でブラウザ相当のプレビュー表示する。外部ブラウザを開かずにグラフ入りレポートを確認できる。 |
| Rainbow CSV | mechatroner | CSVファイルの列を色分け表示し、列区切りを見やすくする。列がずれていないかの確認にも便利。 |
| GitLens | GitKraken | 各行がいつ・誰によって・なぜ変更されたか(コミットメッセージ)をエディタ上に表示する。差分やコミット履歴の確認を、後述するGitコマンドを打たずにGUIで行える。 |
| Japanese Language Pack for VS Code | Microsoft | VSCode自体のメニューやメッセージを日本語表示にする。 |
| Claude Code | Anthropic | VSCode内蔵のターミナルとは別に、サイドパネルからClaude Codeを操作できるようにする拡張機能。ファイルの差分がエディタ上に表示されるなど、統合ターミナルより視覚的に確認しやすい。 |

すべて必須というわけではありません。最低限、**Markdownプレビュー系(Markdown Preview EnhancedまたはMarkdown All in One)**と**Live Preview**の2つがあると、このプロジェクトの成果物(Markdownレポート・HTMLダッシュボード)をそのまま確認できます。

## 5. Markdownファイルをプレビュー表示する

1. エクスプローラーで `README.md` を開く
2. 右上のプレビューアイコン、または `Ctrl+Shift+V`(macOSは `Cmd+Shift+V`)を押す
3. 編集画面とプレビューを並べて見たい場合は `Ctrl+K` の後に `V` を押す(サイドプレビュー)

Markdown Preview Enhancedを入れている場合は、コマンドパレット(`Ctrl+Shift+P`)から `Markdown Preview Enhanced: Open Preview to the Side` を選ぶと、表や日本語の見出しも崩れずに表示されます。

## 6. HTMLファイル(ダッシュボード)をプレビュー表示する

1. エクスプローラーでプレビューしたいHTMLファイルを開く
2. Live Preview導入済みなら、右上のプレビューアイコンを押すか、ファイルを右クリックして「Show Preview」を選ぶ
3. VSCode内にブラウザ相当の表示が開き、グラフやホバーの動作を確認できる

Live Preview未導入の場合は、エクスプローラーでファイルを右クリックし「Reveal in File Explorer」(またはmacOSの場合「Reveal in Finder」)からOS標準のファイルマネージャーを開き、ダブルクリックしてブラウザで表示することもできます。

## 7. CSVファイルを見やすく表示する

1. エクスプローラーで表示したいCSVファイルを開く
2. Rainbow CSV導入済みなら、列ごとに自動で色分け表示される
3. コマンドパレットから `Rainbow CSV: Align CSV columns` を実行すると、列幅を揃えて表形式に近い見た目にできる(ファイルは変更されず表示上だけ揃う)

## 8. 変更差分をGitLensで確認する

GitLens導入後、Gitで管理されたファイルを編集すると、行の右側や下部のステータスバーに変更概要が表示されます。

1. 画面左側のアイコンバーから「ソース管理」ビュー(分岐アイコン)を開く
2. 変更されたファイルの一覧と、追加・削除された行数が表示される
3. ファイル名をクリックすると、変更前後の差分が左右に並んで表示される

コミットやpush、cloneの具体的な操作・役割については、[GitHubユーザー向け手順書](./GitHubユーザー向け基本操作手順.md)を参照してください。

## 9. 統合ターミナルからClaude Codeを起動する

1. メニューから「ターミナル」→「新しいターミナル」を選択する(ショートカット: `` Ctrl+` ``)
2. 画面下部にターミナルが開く。このプロジェクトフォルダが起点になっていることを確認する
3. 次を実行する

```bash
claude
```

WSL 2を使っている場合は、VSCodeの左下に表示される接続先が「WSL: Ubuntu」などになっているか確認してください。Windows側のVSCodeからWSL側のファイルを直接開いて作業する場合は、「WSL」拡張機能(Microsoft製)の導入も必要です。

## 10. よくある問題と対処

### 拡張機能がインストールできない

- 社内プロキシやファイアウォールにより `marketplace.visualstudio.com` への接続がブロックされていないか確認する
- 会社支給のパソコンでは、拡張機能のインストールに管理者承認が必要な場合がある

### Markdownプレビューで日本語や表が崩れる

- VSCode標準プレビューではなく、Markdown Preview Enhancedのプレビューを使う
- フォント設定(`settings.json` の `markdown.preview.fontFamily` など)を確認する

### Live PreviewでHTMLが真っ白/エラーになる

- ファイルが単体で完結しているか確認する(このプロジェクトのダッシュボードは外部CDNに依存しない設計だが、一般のHTMLファイルは別途JavaScript/CSSファイルを参照している場合があり、その場合はフォルダごと開く必要がある)
- 一度VSCodeを再起動する

### WSL側のファイルがVSCodeで開けない

- 「WSL」拡張機能(Microsoft製)を導入する
- WSL側のターミナルで `code .` を実行し、VSCode側から自動接続させる

## 11. 完了チェックリスト

- [ ] VSCodeでこのプロジェクトフォルダを開けた
- [ ] Markdownプレビュー系の拡張機能を導入した
- [ ] `README.md` をプレビュー表示できた
- [ ] Live Previewを導入し、HTMLファイルを表示できた
- [ ] Rainbow CSVを導入し、CSVファイルを列分けして表示できた
- [ ] GitLensを導入し、変更差分を確認できた
- [ ] 統合ターミナルから `claude` を起動できた

すべて確認できれば、VSCodeでのこのプロジェクトの閲覧・編集環境は整っています。

## 参考資料

- [Visual Studio Code公式サイト](https://code.visualstudio.com/)
- [VS Code Marketplace](https://marketplace.visualstudio.com/vscode)
- [Claude Code overview（Claude Code公式）](https://code.claude.com/docs/en/overview)

> 本資料は2026年8月1日時点の情報をもとに作成しています。拡張機能の名称や機能は更新される場合があります。
