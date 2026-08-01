# GitHubユーザー向け コミットとPushの基本操作手順

## この手順書のゴール

GitHubの基本的な仕組みと、「コミット」「push」がそれぞれ何のためにある操作なのかを理解し、このプロジェクトの変更内容を記録・共有できる状態にします。

完了時には、次のことができる状態になります。

- Windows・WSL 2それぞれの環境でGitをインストールできる
- GitHub上のリポジトリを自分のPCへ複製(clone)できる
- コミットとpushがそれぞれ何のためにある操作か説明できる
- ローカルでの変更を確認し、コミットとして記録できる
- コミットをGitHub上のリポジトリへpushできる
- pushが失敗したときに、認証エラーなのか他の理由なのか切り分けられる

## 1. 事前条件を確認する

| 項目 | 条件 |
|---|---|
| GitHubアカウント | 未取得の場合は[GitHub公式サイト](https://github.com/)で作成する |
| Git | ローカル端末にインストール済み(未導入の場合は2章を参照) |
| 認証情報 | SSH鍵またはPersonal Access Token(PAT)のいずれかをGitHubに登録済み |
| リポジトリ | プロジェクトの変更を保存する先のGitHubリポジトリ(空でよい) |

会社で管理されているパソコンでは、次の点も確認してください。

- 業務データや顧客情報を含むファイルをGitHub(特に公開リポジトリ)にpushしてよいか、社内ルールを確認する
- 組織のGitHubアカウントを使う場合、SSO(シングルサインオン)の認証設定が必要な場合がある

## 2. Gitをインストールする

このプロジェクトのように、Windows本体とWSL 2(Ubuntuなど)を使い分ける環境では、**この2つは別々のOSであり、Gitも別々にインストールする必要があります。** どちらか一方に導入すれば済む、というものではない点に注意してください。すでに `git --version` でバージョンが表示される場合は、この章を飛ばして3章へ進んでください。

### 対象環境を確認する

ターミナルを開いたとき、次のように表示される場合はWindows側(PowerShellなど)です。

```text
PS C:\Users\ユーザー名>
```

次のように `/home/...` や `/mnt/c/...` を含むパスが表示される場合はWSL 2側です。

```text
user@pc:~$
```

Claude Codeや作業をどちらの環境で行っているかによって、Gitを導入する場所も変わります。両方で作業する場合は、両方に導入してください。

### 2-1. Windows(PowerShell)にGitを導入する

1. [Git for Windows公式サイト](https://git-scm.com/downloads/win)を開く
2. インストーラーをダウンロードして実行する
3. インストール中の選択肢に迷ったら、基本的に既定値のまま進めて構わない
   - 「Adjusting your PATH environment」の選択画面では、既定の「Git from the command line and also from 3rd-party software」を選ぶ(PowerShellから `git` コマンドを使うために必要)
   - 既定のブランチ名を聞かれた場合は `main` を選ぶ(GitHub側の既定と揃えておくと、後の `git push -u origin main` などで迷わない)
4. インストール完了後、開いていたPowerShellを一度閉じて開き直す(インストール直後のウィンドウにはコマンドの場所が反映されていないことがある)
5. 次のコマンドでバージョンが表示されれば導入完了

```powershell
git --version
```

### 2-2. WSL 2(Ubuntuなど)にGitを導入する

WSL 2のUbuntuには、あらかじめGitが入っている場合があります。まず確認します。

```bash
git --version
```

バージョン番号が表示されれば導入済みです。`command not found` と表示された場合、または最新版に更新したい場合は、次を実行します。

```bash
sudo apt update
sudo apt install git -y
```

完了後、再度 `git --version` を実行してバージョンを確認します。

**注意:** Windows側にインストールしたGit for Windowsと、WSL 2側のUbuntuにインストールしたGitは、別々のプログラムとして動作します。Claude CodeをWSL 2側のターミナルで使っている場合は、必ずWSL 2側のターミナル(Ubuntuなど)でこの節の手順を実行してください。PowerShell側で `git --version` が通っても、WSL 2側にGitが入っているとは限りません。

### 2-3. 名前とメールアドレスを設定する

Windows・WSL 2のどちらでGitを導入した場合も、初めて使うときに名前とメールアドレスを設定します。この情報は、コミットに「誰が変更したか」として記録されます。

```bash
git config --global user.name "自分の名前"
git config --global user.email "自分のメールアドレス"
```

設定内容は次で確認できます。

```bash
git config --global user.name
git config --global user.email
```

GitHubアカウントに登録しているメールアドレスと合わせておくと、GitHub上でコミットが自分のアカウント・アイコンと結びついて表示されます。合っていない場合、コミット自体は記録されますが、GitHub上では自分のアカウントに紐づかない「不明なユーザー」として表示されることがあります。

## 3. 基本用語と役割を理解する

Gitの操作を機械的に覚える前に、それぞれが「何のためにある操作か」を押さえておくと、迷ったときに判断しやすくなります。

| 用語 | 役割 |
|---|---|
| リポジトリ(repository) | プロジェクトの変更履歴をすべて保存しておく入れ物。「ローカルリポジトリ」(自分のPC上)と「リモートリポジトリ」(GitHub上)の2種類があり、両者は基本的に独立している。 |
| コミット(commit) | ある時点での変更内容を、「なぜ変更したか」というメッセージ付きでローカルリポジトリに記録するスナップショット。**あくまで自分のPC内の記録**であり、この時点ではまだGitHub側には反映されていない。 |
| push | ローカルリポジトリに溜まったコミットを、GitHub上のリモートリポジトリへ送り、反映させる操作。**チームメンバーや他の端末と変更を共有するための操作**。pushして初めて、他の人がGitHub上でその変更を見られるようになる。 |
| pull / fetch | リモートリポジトリにある最新の変更を、自分のローカルリポジトリへ取り込む操作。pushの逆方向にあたる。 |
| ブランチ(branch) | 本流(通常 `main`)とは別に、並行して作業を進めるための分岐。慣れないうちは `main` だけで作業しても問題ない。 |
| clone | GitHub上のリポジトリを、まるごと自分のPCへ複製してくること。初めてそのプロジェクトを手元に用意するときに使う。 |

一番混同しやすいのが「コミット」と「push」の違いです。コミットは**自分の作業記録**、pushは**その記録を外部(GitHub)へ送る**操作だと覚えておくと分かりやすくなります。コミットだけしてpushを忘れると、変更は自分のPCの中にしか残らず、他のメンバーや別の端末からは見えません。

## 4. プロジェクトを手元に用意する(clone)

まだこのプロジェクトを自分のPCに持っていない場合は、`git clone` でGitHub上のリポジトリを丸ごと複製します。**この手順書の5章以降は、すでに手元にプロジェクトがある(cloneまたは自分でinit済み)ことを前提にしています**ので、初めて参加するメンバーはまずここから始めてください。

### 4-1. clone用のURLを確認する

GitHub上のリポジトリページを開き、緑色の「Code」ボタンを押すと、URLが表示されます。

- SSH形式: `git@github.com:ユーザー名/リポジトリ名.git`
- HTTPS形式: `https://github.com/ユーザー名/リポジトリ名.git`

社内でSSH鍵の登録が済んでいる場合はSSH形式、そうでない場合はHTTPS形式(pushする際にPersonal Access Tokenでの認証が必要)を選びます。認証方式の詳細は7-3章を参照してください。

### 4-2. cloneする

プロジェクトを置きたい場所(フォルダ)に移動してから実行します。

```bash
git clone git@github.com:ユーザー名/リポジトリ名.git
```

実行すると、リポジトリ名と同じ名前のフォルダが新しく作られ、その中にプロジェクトの全ファイルと変更履歴(コミット履歴)がまとめてダウンロードされます。

```bash
cd リポジトリ名
```

フォルダ名を変えて複製したい場合は、末尾に任意の名前を指定します。

```bash
git clone git@github.com:ユーザー名/リポジトリ名.git 好きなフォルダ名
```

### 4-3. cloneできたか確認する

```bash
git remote -v
git log --oneline -5
```

`origin` にcloneしたURLが表示され、直近のコミット履歴が見えれば成功です。この時点で、リモートリポジトリ(GitHub上)との紐づけはすでに済んだ状態になっています(7-1章の `git remote add` は不要)。

### clone・init・forkの違い

似た言葉との違いも押さえておくと混乱しません。

| 操作 | 状況 |
|---|---|
| `git clone` | すでにGitHub上にあるリポジトリを、自分のPCへ丸ごと複製する(このプロジェクトに新しく参加するとき) |
| `git init` | 自分のPC上のフォルダを、新しくGit管理下に置く(GitHub側にまだ何もない、ゼロから始めるとき) |
| fork(GitHub上の操作) | 他人が所有するリポジトリを、自分のGitHubアカウント配下に複製する(自分に書き込み権限がないリポジトリへ変更を提案したいとき)。fork後、自分のアカウント側のURLを `git clone` する流れになる |

## 5. 現在の状態を確認する

作業を始める前に、まず今の状態を確認する習慣をつけます。プロジェクトフォルダで次を実行します。

```bash
git status
```

- 変更されたファイルや、新しく作られたがまだ記録されていないファイル(Untracked files)が一覧表示されます
- 何も変更がなければ `nothing to commit, working tree clean` と表示されます

過去の記録(コミット履歴)を確認したい場合は次を実行します。

```bash
git log --oneline
```

1行に1コミットずつ、短いハッシュ値とコミットメッセージが新しい順に表示されます。

## 6. 変更をコミットする

### 6-1. 変更内容を確認する

コミットする前に、何を変更したのかを確認します。

```bash
git diff
```

差分が表示されます(まだステージングしていない変更)。長すぎて確認しづらい場合は、VSCodeの「ソース管理」ビューやGitLens拡張機能(詳細は[VSCodeユーザー向け手順書](./VSCodeユーザー向け_基本操作手順.md)を参照)で見た方が分かりやすいことがあります。

### 6-2. コミット対象を選ぶ(ステージング)

コミットしたいファイルを指定します。`git add -A` や `git add .` はすべてのファイルをまとめて対象にしてしまい、意図しないファイル(認証情報や個人設定など)を誤って含める可能性があるため、基本はファイル名を指定します。

```bash
git add README.md
git add 商談管理/output/商談サマリー_株式会社アルファ商事_20260710.md
```

フォルダ単位で指定することもできます。

```bash
git add 競合分析
```

ステージングされた内容を確認します。

```bash
git status
```

「Changes to be committed」に、意図したファイルだけが並んでいるか必ず確認します。

### 6-3. コミットする

```bash
git commit -m "商談サマリーのフォーマットを修正"
```

コミットメッセージには、「何を」よりも「なぜ変更したか」を短く書くと、後から履歴を追うときに役立ちます。

コミットが成功すると、変更したファイル数や行数が表示されます。この時点では、まだ自分のPC内だけの記録です。

## 7. GitHubへpushする

### 7-1. リモートリポジトリを確認する

このプロジェクトにどのリモートリポジトリが紐づいているかを確認します。`git clone` で用意した場合は、通常すでに設定済みです。

```bash
git remote -v
```

`origin` という名前で、GitHubのURLが表示されれば設定済みです。まだ何も表示されない場合(`git init` から自分で始めた場合など)は、GitHub上でリポジトリを作成した上で、次のように追加します(URLは実際のリポジトリのものに置き換える)。

```bash
git remote add origin git@github.com:ユーザー名/リポジトリ名.git
```

### 7-2. pushする

```bash
git push
```

初めてそのブランチをpushする場合は、上流ブランチの指定が必要です。

```bash
git push -u origin main
```

`-u`(`--set-upstream`)を一度指定しておくと、次回以降は `git push` だけで済むようになります。

成功すると、ローカルのコミットがGitHub上のリポジトリに反映されます。GitHub上のリポジトリページを開き、コミットメッセージやファイルの更新日時が反映されていることを確認してください。

### 7-3. pushが失敗したとき

pushに失敗する主な原因は次の2つです。

1. **認証エラー**(`Username for 'https://github.com'` などが表示され止まる、または `Permission denied` と表示される)
   - HTTPSのURLを使っている場合は、GitHubアカウントのパスワードではなくPersonal Access Token(PAT)を使う必要がある(2021年以降、パスワードでの認証は廃止されている)
   - SSH形式のURL(`git@github.com:...`)に切り替え、事前にSSH鍵をGitHubへ登録しておく方法もある
   - SSH接続が通っているかは次で確認できる
     ```bash
     ssh -T git@github.com
     ```
     `Hi ユーザー名! You've successfully authenticated` と表示されれば認証は正常
2. **リモートに自分の知らない変更がある**(`Updates were rejected because the remote contains work that you do not have locally` などと表示される)
   - 他の人(または他の端末の自分)が先にpushしている状態
   - まず取り込む
     ```bash
     git pull
     ```
   - 競合(コンフリクト)が発生していないか `git status` で確認し、あれば該当ファイルを修正してから再度 `git add` → `git commit` → `git push` を行う

## 8. 一連の流れをまとめて確認する

日常的な作業は、次の順序の繰り返しになります。

```bash
git status          # 1. 今の状態を確認する
git add <ファイル名>  # 2. コミットしたい変更を選ぶ
git commit -m "..."  # 3. 変更を記録する(ローカルのみ)
git push             # 4. GitHubへ反映する(ここで初めて他の人に見える)
```

## 9. VSCodeのGUIから行う場合

コマンドを直接打たなくても、VSCodeの「ソース管理」ビューから同じ操作ができます。

1. 画面左側のアイコンバーから「ソース管理」ビュー(分岐アイコン)を開く
2. 変更されたファイルにマウスを重ね、`+` アイコンを押すとステージングされる(`git add` に相当)
3. 上部のメッセージ欄にコミットメッセージを入力し、チェックマークアイコンを押す(`git commit` に相当)
4. 下部の「Sync Changes」または「⋯」メニューから「Push」を選ぶ(`git push` に相当)

見た目は異なりますが、内部で行われていることはコマンドラインと同じです。GitLens拡張機能を入れておくと、どのファイルがどう変わったかをより見やすく確認できます。

## 10. よくある問題と対処

### `git`コマンドが認識されない(`command not found` / `'git' は、内部コマンドまたは外部コマンド...`)

- Windowsの場合、Git for Windowsのインストール直後は、開いていたPowerShellに反映されていないことがある。PowerShellを閉じて開き直す
- WSL 2の場合、`sudo apt install git -y` を実行したターミナルと、実際に作業しているターミナルが違うシェル(bashとzshなど)になっていないか確認する
- どちらの環境で作業しているか分からなくなった場合は、2章の「対象環境を確認する」でプロンプトの見た目を確認する

### cloneできない(`Permission denied` や `Repository not found`)

- リポジトリが非公開(private)で、自分のGitHubアカウントに閲覧権限が付与されていない可能性がある。リポジトリのオーナーに招待(Collaboratorへの追加)を依頼する
- SSH形式のURLでcloneしようとして認証が通っていない場合、次でSSH接続を確認する
  ```bash
  ssh -T git@github.com
  ```
- URLのタイプミス(ユーザー名やリポジトリ名の間違い)がないか、GitHub上の「Code」ボタンから再度URLをコピーして確認する

### コミットメッセージを間違えた(まだpushしていない)

```bash
git commit --amend -m "正しいメッセージ"
```

**すでにpush済みのコミットには使わない。** 他の人が取り込んだ履歴を書き換えると、以後の同期が混乱する原因になる。

### 意図しないファイルをコミットしてしまった(まだpushしていない)

```bash
git reset --soft HEAD~1
```

直前のコミットを取り消し、変更内容はステージング済みの状態に戻す。ここから `git add` をやり直して、必要なファイルだけを再度コミットする。

### 認証情報を何度も聞かれる

Git Credential ManagerやSSH鍵が正しく設定されていない可能性がある。組織のガイドラインに従い、SSH鍵の登録またはPATの資格情報保存を設定する。

### 大きなファイルや秘密情報を誤ってpushしてしまった

**あわてて削除・force pushする前に、必ず組織のセキュリティ担当や管理者に相談する。** 一度pushした内容はリモート側やキャッシュに残る可能性があり、単純なコミットの取り消しでは解決しないことがある。

## 11. 完了チェックリスト

- [ ] 自分が使う環境(Windows・WSL 2)でGitをインストールし、`git --version` でバージョンが表示された
- [ ] `git config --global user.name` / `user.email` を設定した
- [ ] `git clone` でGitHub上のリポジトリを自分のPCへ複製できた
- [ ] コミットとpushの役割の違いを説明できる
- [ ] `git status` で現在の変更状況を確認できた
- [ ] 特定のファイルだけを選んで `git add` できた
- [ ] `git commit -m "..."` でコミットできた
- [ ] `git push` でGitHub上のリポジトリに反映され、GitHub上で確認できた
- [ ] pushが失敗したとき、認証エラーか他の理由かを切り分けられる

すべて確認できれば、このプロジェクトでの基本的なGitHub操作は完了です。

## 参考資料

- [Git for Windows公式サイト](https://git-scm.com/downloads/win)
- [Pro Git: 1.5 はじめに - Gitのインストール](https://git-scm.com/book/ja/v2/%E3%81%AF%E3%81%98%E3%82%81%E3%81%AB-Git%E3%81%AE%E3%82%A4%E3%83%B3%E3%82%B9%E3%83%88%E3%83%BC%E3%83%AB)
- [GitHub Docs: Cloning a repository](https://docs.github.com/ja/repositories/creating-and-managing-repositories/cloning-a-repository)
- [GitHub Docs: About commits](https://docs.github.com/ja/pull-requests/committing-changes-to-your-project/committing-and-reviewing-changes-to-your-project/about-commits)
- [GitHub Docs: About remote repositories](https://docs.github.com/ja/get-started/getting-started-with-git/about-remote-repositories)
- [GitHub Docs: Managing remote repositories](https://docs.github.com/ja/get-started/getting-started-with-git/managing-remote-repositories)
- [GitHub Docs: Connecting to GitHub with SSH](https://docs.github.com/ja/authentication/connecting-to-github-with-ssh)

> 本資料は2026年8月1日時点の情報をもとに作成しています。
