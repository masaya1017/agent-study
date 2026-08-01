# WSL 2ユーザー向け Claude Code導入・動作確認手順

## この手順書のゴール

WindowsへWSL 2とUbuntuを導入し、WSL 2のLinux環境内へClaude Codeをインストールして、Claude Codeと会話できる状態にします。

この手順書では、スキルの作成や呼び出しは扱いません。

完了時には、次のことができる状態になります。

- WindowsからWSL 2とUbuntuを起動できる
- WSLターミナルで `claude` コマンドを実行できる
- Claude Codeへログインできる
- Claude Codeが指定したフォルダとファイルを読み取れる
- 問題が起きたときにWindows側とWSL側を切り分けられる

## 0. この手順書の対象か確認する

この手順書は、Windows上のWSL 2でClaude Codeを動かす方が対象です。

Ubuntuなどのターミナルで、次のようにLinux形式のパスが表示される環境を作ります。

```text
user@pc:~$
user@pc:/mnt/c/Users/ユーザー名$
```

PowerShellからWindows版のClaude Codeを直接利用したい場合は、[Windowsユーザー向け手順書](./Windowsユーザー向け_ClaudeCode導入手順.md)を使用してください。

## 1. 事前条件を確認する

| 項目 | 条件 |
|---|---|
| OS | `wsl --install` を使う場合はWindows 10 バージョン2004、ビルド19041以降、またはWindows 11 |
| メモリ | Claude Codeの要件として4GB以上 |
| ネットワーク | インターネット接続 |
| アカウント | Claude Pro、Max、Team、Enterprise、またはClaude Consoleのアカウント |
| 権限 | WSLの初回導入時に管理者権限を使用できること |

会社で管理されているパソコンでは、次の点も確認してください。

- WSLと仮想化機能の利用が許可されている
- Microsoft StoreまたはWSL配布元への接続が許可されている
- `claude.ai` など、Claude Codeが利用する通信先への接続が許可されている
- 業務データをClaudeへ入力する際の社内ルールを確認している

## 2. WSLがすでにあるか確認する

1. Windowsのスタートメニューを開く
2. `PowerShell` と入力する
3. PowerShellを開く
4. 次のコマンドを実行する

```powershell
wsl --list --verbose
```

### UbuntuとVERSION 2が表示された場合

すでにWSL 2が利用できます。「5. Ubuntuを初めて起動する」へ進みます。

```text
  NAME      STATE    VERSION
* Ubuntu    Running  2
```

### ディストリビューションが表示されない場合

次の「3. WSL 2とUbuntuをインストールする」へ進みます。

### VERSION 1と表示された場合

「4. WSL 1をWSL 2へ変換する」へ進みます。

## 3. WSL 2とUbuntuをインストールする

### PowerShellを管理者として開く

1. スタートメニューで `PowerShell` を検索する
2. 「管理者として実行」を選択する
3. ユーザーアカウント制御の確認で「はい」を選択する

### インストールコマンドを実行する

```powershell
wsl --install
```

このコマンドにより、通常は次の処理が行われます。

- WSL機能を有効にする
- 仮想マシンプラットフォームを有効にする
- Linuxカーネルを導入する
- WSL 2を既定にする
- Ubuntuをインストールする

完了後に再起動を求められた場合は、Windowsを再起動します。

### `wsl --install` でヘルプが表示された場合

利用可能なLinuxディストリビューションを確認します。

```powershell
wsl --list --online
```

Ubuntuを指定してインストールします。

```powershell
wsl --install --distribution Ubuntu
```

ダウンロードが0%で停止する場合は、次の方法もあります。

```powershell
wsl --install --web-download --distribution Ubuntu
```

会社のパソコンでは、実行前に管理者へ相談してください。

## 4. WSL 1をWSL 2へ変換する

PowerShellで、対象ディストリビューションの名前を確認します。

```powershell
wsl --list --verbose
```

たとえば名前が `Ubuntu` の場合、次を実行します。

```powershell
wsl --set-version Ubuntu 2
```

変換には時間がかかる場合があります。完了後、再度確認します。

```powershell
wsl --list --verbose
```

`VERSION` が `2` になっていれば完了です。

今後新しくインストールするディストリビューションをWSL 2にする場合は、次を実行します。

```powershell
wsl --set-default-version 2
```

## 5. Ubuntuを初めて起動する

1. Windowsのスタートメニューを開く
2. `Ubuntu` と入力する
3. Ubuntuを選択する

初回起動では、ファイル展開のため数分待つ場合があります。その後、Linuxで使用するユーザー名とパスワードの入力を求められます。

```text
Enter new UNIX username:
New password:
Retype new password:
```

### ユーザー名

- 半角英数字の短い名前を推奨する
- Windowsのユーザー名と同じでなくてもよい

### パスワード

- `sudo` でソフトウェアを導入するときに使う
- 入力中は画面に文字や `*` が表示されないが、入力は受け付けられている
- 忘れないよう安全に管理する

次のような表示になればUbuntuの初期設定は完了です。

```text
ユーザー名@PC名:~$
```

## 6. WSL 2であることを再確認する

Ubuntuを一度終了し、WindowsのPowerShellで確認します。

```powershell
wsl --list --verbose
```

Ubuntuの `VERSION` が `2` であることを確認します。確認後、再びUbuntuを開きます。

これ以降は、注記がない限り**UbuntuのWSLターミナル内**でコマンドを実行します。

## 7. Ubuntuを更新する

Ubuntuのターミナルで、パッケージ一覧を更新します。

```bash
sudo apt update
```

パスワードを求められたら、Ubuntuの初回設定で作成したパスワードを入力します。入力中は文字が表示されません。

Claude Codeのインストールに使う `curl` と証明書が利用できるようにします。

```bash
sudo apt install curl ca-certificates
```

確認を求められた場合は、内容を確認して `Y` を入力します。

## 8. WSL 2内へClaude Codeをインストールする

Ubuntuのターミナルで次を実行します。

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

インストール完了を示すメッセージが表示されるまで待ちます。

> **重要:** このコマンドはPowerShellではなく、UbuntuのWSLターミナルで実行します。

## 9. Ubuntuを開き直す

インストール前から開いていたターミナルには、新しいコマンドの保存場所が反映されていないことがあります。

1. Ubuntuのターミナルを閉じる
2. スタートメニューからUbuntuをもう一度開く
3. 次を実行する

```bash
claude --version
```

次のようにバージョン番号が表示されれば、インストールできています。

```text
2.x.x (Claude Code)
```

実際に表示される番号は、インストール時期によって異なります。

## 10. WSL内のClaude Codeであることを確認する

次を実行します。

```bash
command -v claude
```

次のようにLinuxホームディレクトリ配下が表示されるのが通常です。

```text
/home/ユーザー名/.local/bin/claude
```

`/mnt/c/...` や `.exe` で終わるWindows側のパスが表示された場合、Windows版のClaude Codeを参照している可能性があります。Ubuntu内で公式インストーラーを実行し直し、ターミナルを開き直してください。

## 11. インストール状態を診断する

```bash
claude doctor
```

`claude doctor` は、インストール状態や設定ファイルのエラーを読み取り専用で確認します。重大なエラーが表示されなければ次へ進みます。

## 12. 動作確認用フォルダを用意する

最初はWindowsの広いフォルダではなく、WSL内に作成した小さなテストフォルダで確認します。

```bash
mkdir -p "$HOME/claude-test"
cd "$HOME/claude-test"
```

現在の場所を確認します。

```bash
pwd
```

次のように `claude-test` で終わるパスが表示されれば準備完了です。

```text
/home/ユーザー名/claude-test
```

ファイル参照の確認に使うテキストファイルを作成します。

```bash
printf '%s\n' 'Claude CodeのWSL 2動作確認用ファイルです。' > sample.txt
```

## 13. Claude Codeを初めて起動する

`claude-test` フォルダにいる状態で、次を実行します。

```bash
claude
```

初回起動時には、利用規約、テーマ、認証方法、作業フォルダへの信頼などを確認する画面が表示される場合があります。画面の指示を読み、組織のルールに従って選択します。

## 14. アカウントへログインする

初回起動時に認証を求められたら、使用するアカウント種別を選択します。

- Claude Pro、Max、Team、Enterpriseのアカウント
- Claude ConsoleのAPI利用アカウント
- 組織指定のクラウドプロバイダー

一般的なClaudeアカウントの場合は、次の流れです。

1. ログイン方法を選択する
2. Windows側のブラウザでログイン画面を開く
3. Claudeのアカウントでログインする
4. Claude Codeへのアクセスを承認する
5. ブラウザに確認コードが表示された場合はコピーする
6. Ubuntuのターミナルへ戻り、求められた場合は確認コードを貼り付ける

ブラウザが自動で開かない場合は、次のいずれかを行います。

- 画面に表示されたURLをコピーし、Windowsのブラウザで開く
- ログイン画面で `c` を押してURLをコピーする
- Ubuntuのターミナルで `claude auth login` を実行する

Chromeを明示的に開く必要がある場合は、次の設定例があります。

```bash
export BROWSER="/mnt/c/Program Files/Google/Chrome/Application/chrome.exe"
claude
```

Chromeが別の場所にある場合は実際のパスへ変更します。この設定は必要な場合だけ使用してください。

## 15. 作業フォルダを信頼する

初めてフォルダを開くと、フォルダや設定ファイルを信頼するか確認される場合があります。

動作確認では、先ほど自分で作成した `$HOME/claude-test` であることを確認してから承認します。

第三者から受け取ったプロジェクトでは、次を確認してから信頼してください。

- `.claude/settings.json`
- `.claude/` 配下のスクリプトや設定
- `.mcp.json`
- 自動実行されるフック

内容が分からない場合は、すぐに承認せず管理者や作成者へ確認します。

## 16. Claudeの応答を確認する

Claude Codeの入力欄に、次の文章を入力してEnterキーを押します。

```text
こんにちは。現在の作業フォルダのパスを教えてください。
```

Claudeから応答が返れば、基本的な通信と認証は成功しています。

次に、先ほど作成したファイルを読めることを確認します。

```text
sample.txtを読み、書かれている内容を説明してください。
```

「Claude CodeのWSL 2動作確認用ファイルです」という内容が回答に含まれれば、ファイル参照まで正常に動作しています。

この時点で導入と基本動作確認は完了です。

## 17. Claude Codeを終了する

Claude Code内で次を入力します。

```text
/exit
```

または、`Ctrl` キーを押しながら `C` キーを押します。

## 18. Windows上のプロジェクトから起動する

動作確認完了後、WindowsのCドライブにあるプロジェクトを開く場合は `/mnt/c/` から始まるパスを使用します。

```bash
cd "/mnt/c/Users/<Windowsユーザー名>/<プロジェクト>"
pwd
claude
```

このプロジェクトの場合は、`sample-project` フォルダまで移動してから `claude` を実行します。

パスに空白や日本語が含まれるため、`cd` のパス全体を必ず引用符で囲みます。

## 19. よくある問題と対処

### `wsl --install` を実行できない

- PowerShellを管理者として起動したか確認する
- Windows Updateを実施する
- Windowsのバージョンが要件を満たすか確認する
- 組織のポリシーでWSLや仮想化が禁止されていないか管理者へ確認する

### UbuntuがVERSION 1になっている

WindowsのPowerShellで次を実行します。

```powershell
wsl --set-version Ubuntu 2
```

ディストリビューション名がUbuntu以外の場合は、`wsl --list --verbose` に表示された名前を使います。

### `claude: command not found` と表示される

次の順に確認します。

1. Ubuntuのターミナルを閉じて開き直す
2. `command -v claude` を実行する
3. `$HOME/.local/bin/claude` が存在するか確認する
4. Ubuntu内で公式インストーラーを再実行する

```bash
ls -la "$HOME/.local/bin/claude"
```

### `Exec format error` が表示される

WSL 1を使用している可能性があります。WindowsのPowerShellで `wsl --list --verbose` を実行し、対象の `VERSION` が `2` か確認します。

### ブラウザ認証が完了しない

- 表示されたURLをWindowsのブラウザへ貼り付ける
- 表示された確認コードをUbuntuのターミナルへ貼り付ける
- 貼り付けが反応しない場合は右クリックまたは `Shift+Insert` を試す
- Ubuntuのターミナルから `claude auth login` を実行する

### インストール時にHTMLや構文エラーが表示される

ネットワーク制限などにより、インストールスクリプトの代わりにHTMLページが返された可能性があります。

- 数分待ってから再実行する
- 社内プロキシや接続許可について管理者へ確認する
- Claude Codeの公式トラブルシューティングを確認する

### プロキシ環境で接続できない

組織から指定されたプロキシ値がある場合のみ、次のように設定します。

```bash
export HTTP_PROXY="http://proxy.example.com:8080"
export HTTPS_PROXY="http://proxy.example.com:8080"
```

例示の値は使わず、必ず組織から指定された値に置き換えます。

### Windows版の `claude.exe` が呼び出される

```bash
command -v claude
```

結果が `/mnt/c/...` や `.exe` で終わる場合は、Windows版を参照している可能性があります。Ubuntu内で公式インストーラーを実行し直し、Ubuntuのターミナルを開き直します。

### ログイン済みなのに別の認証が使われる

環境変数 `ANTHROPIC_API_KEY` が設定されていると、サブスクリプションのログインよりAPIキーが優先される場合があります。

```bash
printenv ANTHROPIC_API_KEY
```

意図しない値が設定されている場合は、組織の設定を確認してから対応します。勝手に削除しないでください。

### 状態をまとめて確認する

Ubuntuのターミナルでは次を実行します。

```bash
claude --version
claude doctor
command -v claude
```

WindowsのPowerShellでは次を実行します。

```powershell
wsl --list --verbose
```

Claude Codeを起動できる場合は、Claude Code内で次を確認します。

```text
/status
```

## 20. 完了チェックリスト

- [ ] `wsl --list --verbose` でUbuntuのVERSIONが2になっている
- [ ] Ubuntuを起動し、Linuxのユーザーでログインできる
- [ ] Ubuntu内で `claude --version` が成功した
- [ ] `command -v claude` がLinux側のパスを示した
- [ ] `claude doctor` で重大なエラーが出ていない
- [ ] `claude` でClaude Codeを起動できた
- [ ] アカウントへのログインが完了した
- [ ] Claudeから日本語の応答が返った
- [ ] `sample.txt` の内容をClaudeが読み取れた
- [ ] `/exit` または `Ctrl+C` で終了できた

すべて確認できれば、WSL 2版Claude Codeの導入は完了です。

## 参考資料

- [WSLをインストールする（Microsoft公式）](https://learn.microsoft.com/windows/wsl/install)
- [Advanced setup: WSLへのClaude Code導入（Claude Code公式）](https://code.claude.com/docs/en/installation#set-up-on-windows)
- [Quickstart（Claude Code公式）](https://code.claude.com/docs/en/quickstart)
- [Troubleshoot installation and login（Claude Code公式）](https://code.claude.com/docs/en/troubleshoot-install)

> 本資料は2026年8月1日時点の公式ドキュメントをもとに作成しています。
