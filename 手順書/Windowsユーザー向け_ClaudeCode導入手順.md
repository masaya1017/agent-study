# Windowsユーザー向け Claude Code導入・動作確認手順

## この手順書のゴール

WindowsへClaude Codeを直接インストールし、ログインを完了して、PowerShellからClaude Codeと会話できる状態にします。

この手順書では、スキルの作成や呼び出しは扱いません。

完了時には、次のことができる状態になります。

- PowerShellで `claude` コマンドを実行できる
- Claude Codeへログインできる
- Claude Codeが指定したフォルダとファイルを読み取れる
- 問題が起きたときに基本的な診断ができる

## 0. この手順書の対象か確認する

この手順書は、WSLを使わず、Windows上でClaude Codeを動かす方が対象です。

PowerShellを開いたとき、左側が次のように表示される場合はこちらを使用します。

```text
PS C:\Users\ユーザー名>
```

Ubuntuなどの画面で `/home/...` や `/mnt/c/...` が表示される場合は、[WSL 2ユーザー向け手順書](./WSL2ユーザー向け_ClaudeCode導入手順.md)を使用してください。

## 1. 事前条件を確認する

| 項目 | 条件 |
|---|---|
| OS | Windows 10 バージョン1809以降、Windows Server 2019以降、またはWindows 11 |
| メモリ | 4GB以上 |
| ネットワーク | インターネット接続 |
| アカウント | Claude Pro、Max、Team、Enterprise、またはClaude Consoleのアカウント |
| ターミナル | Windows PowerShell、PowerShell 7、またはコマンドプロンプト |

会社で管理されているパソコンでは、次の点も確認してください。

- ソフトウェアのインストールが許可されている
- `claude.ai` など、Claude Codeが利用する通信先への接続が許可されている
- プロキシやセキュリティ製品による制限の有無が分かる
- 業務データをClaudeへ入力する際の社内ルールを確認している

## 2. PowerShellを開く

1. Windowsのスタートメニューを開く
2. `PowerShell` と入力する
3. 「Windows PowerShell」または「PowerShell」を選択する

通常は「管理者として実行」する必要はありません。

開いた画面が次のようになっていることを確認します。

```text
PS C:\Users\ユーザー名>
```

## 3. Claude Codeをインストールする

### 方法A: 公式インストーラーを使う（推奨）

PowerShellへ次のコマンドを貼り付け、Enterキーを押します。

```powershell
irm https://claude.ai/install.ps1 | iex
```

インストール完了を示すメッセージが表示されるまで待ちます。

### 方法B: WinGetを使う

方法Aが社内ネットワークなどで利用できない場合は、次のコマンドを試します。

```powershell
winget install Anthropic.ClaudeCode
```

方法Aか方法Bのどちらか一方だけを実施してください。

WinGet版は自動更新されないため、後日更新するときは次を実行します。

```powershell
winget upgrade Anthropic.ClaudeCode
```

## 4. PowerShellを開き直す

インストール前から開いていたPowerShellには、新しいコマンドの保存場所が反映されていないことがあります。

1. 現在のPowerShellを閉じる
2. スタートメニューからPowerShellをもう一度開く
3. 次のコマンドを実行する

```powershell
claude --version
```

次のようにバージョン番号が表示されれば、インストールできています。

```text
2.x.x (Claude Code)
```

実際に表示される番号は、インストール時期によって異なります。

## 5. インストール状態を診断する

次のコマンドを実行します。

```powershell
claude doctor
```

`claude doctor` は、インストール状態や設定ファイルのエラーを読み取り専用で確認します。重大なエラーが表示されなければ次へ進みます。

`claude` コマンドの実体を確認したい場合は、次を実行します。

```powershell
Get-Command claude | Select-Object Source
```

公式インストーラーを使った場合、通常はユーザーフォルダ配下の `.local\bin\claude.exe` が表示されます。

## 6. Git for Windowsを導入するか判断する

Claude CodeはGit for WindowsがなくてもPowerShellを使って動作します。そのため、まず会話を試すだけなら導入は必須ではありません。

次の場合はGit for Windowsの導入を推奨します。

- Gitで管理されたプロジェクトを扱う
- Claude CodeからBashコマンドを利用したい
- `.sh` 形式のスクリプトを使用する

必要な場合は[Git for Windows公式サイト](https://git-scm.com/downloads/win)からインストールします。インストール後はPowerShellを開き直し、次を確認します。

```powershell
git --version
bash --version
```

初回動作確認だけを行う場合、Git for Windowsの導入や追加設定は不要です。

## 7. 動作確認用フォルダを用意する

Claude Codeは、起動したフォルダを作業対象として扱います。ホームフォルダ全体ではなく、対象を限定したフォルダから起動することを推奨します。

PowerShellで次を実行します。

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\Documents\claude-test"
Set-Location "$env:USERPROFILE\Documents\claude-test"
```

現在の場所を確認します。

```powershell
Get-Location
```

次のように `claude-test` で終わるパスが表示されれば準備完了です。

```text
C:\Users\ユーザー名\Documents\claude-test
```

ファイル参照の確認に使うテキストファイルも作成します。

```powershell
Set-Content -Path ".\sample.txt" -Value "Claude CodeのWindows動作確認用ファイルです。" -Encoding UTF8
```

## 8. Claude Codeを初めて起動する

`claude-test` フォルダにいる状態で、次を実行します。

```powershell
claude
```

初回起動時には、利用規約、テーマ、認証方法、作業フォルダへの信頼などを確認する画面が表示される場合があります。画面の指示を読み、組織のルールに従って選択します。

## 9. アカウントへログインする

初回起動時に認証を求められたら、使用するアカウント種別を選択します。

- Claude Pro、Max、Team、Enterpriseのアカウント
- Claude ConsoleのAPI利用アカウント
- 組織指定のクラウドプロバイダー

一般的なClaudeアカウントの場合は、次の流れです。

1. ログイン方法を選択する
2. ブラウザが開く
3. Claudeのアカウントでログインする
4. Claude Codeへのアクセスを承認する
5. PowerShellのClaude Code画面へ戻る

ブラウザが自動で開かない場合は、画面に表示されたURLをコピーしてブラウザで開きます。

後からログインし直す場合は、Claude Code内で次を入力します。

```text
/login
```

## 10. 作業フォルダを信頼する

初めてフォルダを開くと、フォルダや設定ファイルを信頼するか確認される場合があります。

動作確認では、先ほど自分で作成した `claude-test` フォルダであることを確認してから承認します。

第三者から受け取ったプロジェクトでは、次を確認してから信頼してください。

- `.claude/settings.json`
- `.claude/` 配下のスクリプトや設定
- `.mcp.json`
- 自動実行されるフック

内容が分からない場合は、すぐに承認せず管理者や作成者へ確認します。

## 11. Claudeの応答を確認する

Claude Codeの入力欄に、次の文章を入力してEnterキーを押します。

```text
こんにちは。現在の作業フォルダのパスを教えてください。
```

Claudeから応答が返れば、基本的な通信と認証は成功しています。

次に、先ほど作成したファイルを読めることを確認します。

```text
sample.txtを読み、書かれている内容を説明してください。
```

「Claude CodeのWindows動作確認用ファイルです」という内容が回答に含まれれば、ファイル参照まで正常に動作しています。

この時点で導入と基本動作確認は完了です。

## 12. Claude Codeを終了する

Claude Code内で次を入力します。

```text
/exit
```

または、`Ctrl` キーを押しながら `C` キーを押します。

次回は、作業したいプロジェクトフォルダへ移動してから `claude` を実行します。

```powershell
Set-Location "C:\path\to\project"
claude
```

## 13. よくある問題と対処

### `claude` が認識されない

次の順に確認します。

1. PowerShellを閉じて開き直す
2. `Get-Command claude` を実行する
3. `%USERPROFILE%\.local\bin\claude.exe` が存在するか確認する
4. 公式インストーラーを再実行するか、WinGet版を試す

### インストール時にHTMLや構文エラーが表示される

ネットワーク制限などにより、インストールスクリプトの代わりにHTMLページが返された可能性があります。

- 数分待ってから再実行する
- WinGetを使う
- 社内プロキシや接続許可について管理者へ確認する

### ブラウザ認証が完了しない

- 画面のURLをコピーし、ブラウザへ貼り付ける
- Claude Code内で `/login` を実行し直す
- PowerShellから `claude auth login` を実行する
- 会社のブラウザや認証ポリシーを確認する

### プロキシ環境で接続できない

組織から指定されたプロキシ値がある場合のみ、次のように設定します。

```powershell
$env:HTTP_PROXY = "http://proxy.example.com:8080"
$env:HTTPS_PROXY = "http://proxy.example.com:8080"
```

例示の値は使わず、必ず組織から指定された値に置き換えます。

### ログイン済みなのに別の認証が使われる

環境変数 `ANTHROPIC_API_KEY` が設定されていると、サブスクリプションのログインよりAPIキーが優先される場合があります。

```powershell
Get-ChildItem Env:ANTHROPIC_API_KEY
```

意図しない値が設定されている場合は、組織の設定を確認してから対応します。勝手に削除しないでください。

### 状態をまとめて確認する

```powershell
claude --version
claude doctor
Get-Command claude | Select-Object Source
```

Claude Codeを起動できる場合は、Claude Code内で次を確認します。

```text
/status
```

## 14. 完了チェックリスト

- [ ] PowerShellで `claude --version` が成功した
- [ ] `claude doctor` で重大なエラーが出ていない
- [ ] `claude` でClaude Codeを起動できた
- [ ] アカウントへのログインが完了した
- [ ] Claudeから日本語の応答が返った
- [ ] `sample.txt` の内容をClaudeが読み取れた
- [ ] `/exit` または `Ctrl+C` で終了できた

すべて確認できれば、Windows版Claude Codeの導入は完了です。

## 参考資料

- [Advanced setup: Windowsへのインストール（Claude Code公式）](https://code.claude.com/docs/en/installation#set-up-on-windows)
- [Quickstart（Claude Code公式）](https://code.claude.com/docs/en/quickstart)
- [Troubleshoot installation and login（Claude Code公式）](https://code.claude.com/docs/en/troubleshoot-install)

> 本資料は2026年8月1日時点の公式ドキュメントをもとに作成しています。
