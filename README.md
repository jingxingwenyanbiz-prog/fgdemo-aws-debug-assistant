# AWS Debug Assistant

Windows 10 で AWS CLI が見つかるか、リージョン環境変数が設定されているかを確認します。Claude Code では `/aws-debug-assistant` で日本語の説明を受け取れます。

診断は端末内で完結します。AWS アカウントやアクセスキー、受信サーバーは不要です。AWS への接続や認証の成否は確認しません。GitHub からの取得と Claude Code 自体の利用には外部通信が生じ得ます。

Windows 10（1809 以降、64 ビット）と Windows PowerShell 5.1 を想定しています。

## 1. Git と Python を確認する（PowerShell A）

スタートメニューから「Windows PowerShell」を開きます。対話入力が必要なため PowerShell ISE は使いません。

```powershell
git --version
py -3 --version
```

両方のバージョンが表示されたら手順 2 に進みます。git が見つからない場合は [Git for Windows](https://gitforwindows.org/) をインストールし、PowerShell を開き直して再確認してください。非公開リポジトリの場合は、読み取り権限のある GitHub アカウントを用意します。

### Python のインストール（初回のみ）

すでに Python 3.11～3.13 が使える場合は、そのまま動作確認に進めます。新規導入の例は Windows 10 x64 と Python 3.13 です。

1. 「設定」→「システム」→「詳細情報」の「システムの種類」で x64 ベースの PC であることを確認します。
2. [Python 公式 Windows 版一覧](https://www.python.org/downloads/windows/) の Stable Releases で Python 3.13.x のうち新しい順に Windows installer (64-bit) がある項目を探し、ダウンロードします。ARM64 の場合は ARM64 版を選びます。
3. ダウンロードした .exe を起動し、最初の画面で「Add python.exe to PATH」にチェックを入れ、「Install Now」を選びます。完了したら「Close」で閉じます。
4. Windows PowerShell を閉じ、新しく開いて次を実行します。

```powershell
py -3.13 --version
py -3.13 -I -X utf8 -c "import http.server, http.client, socket; print('Python OK')"
```

Python 3.13.x と Python OK が表示されれば準備完了です。別のバージョンを使う場合は上記の `py -3.13` を `py -3` に置き換えます。複数のバージョンがある場合は以降も `py -3.13` で指定できます。py が見つからない場合は `python --version` を確認し、Python 3 が使えれば `py -3.13` や `py -3` を `python` に置き換えます。追加パッケージのインストールは不要です。[公式のインストール手順](https://docs.python.org/3.13/using/windows.html#installation-steps)

## 2. GitHub からインストールする

初回のみ、次のコマンドでプロジェクトのスキルフォルダーに直接配置します。すでにクローン済みの場合は手順 7 で更新してください。

```powershell
$skills = Join-Path $HOME 'aws-debug-lab\.claude\skills'
New-Item -ItemType Directory -Force -Path $skills | Out-Null
git clone https://github.com/jingxingwenyanbiz-prog/fgdemo-aws-debug-assistant.git (Join-Path $skills 'aws-debug-assistant')
Test-Path (Join-Path $skills 'aws-debug-assistant\SKILL.md')
```

クローンがエラーなく終了し、末尾に True と表示されたら配置完了です。

## 3. PowerShell で診断する

```powershell
Set-Location "$HOME\aws-debug-lab"
py -3 -I -X utf8 .\.claude\skills\aws-debug-assistant\scripts\aws_debug.py
```

- **AWS CLI が未検出**の場合は、インストール状況と PATH を確認します。導入直後なら PowerShell を開き直して `aws --version` を実行します。
- **リージョン環境変数が未設定**の場合は、AWS_REGION と AWS_DEFAULT_REGION のどちらにも値がありません。プロファイル側の設定はこの結果から判断できません。
- **ダミーファイル**は同梱サンプルの存在確認です。AWS 認証とは関係ありません。

## 4. Claude Code から呼び出す

[公式の Windows セットアップ手順](https://code.claude.com/docs/en/setup) に従い、Windows ネイティブ版を準備します。PowerShell で次を実行します。

```powershell
Set-Location "$HOME\aws-debug-lab"
claude --version
claude
```

Claude Code の入力欄で `/aws-debug-assistant` を実行します。診断結果が日本語で表示されることを確認します。

## 5. 送信先を指定して受信内容を確認する（任意）

取得後に PowerShell の変数を設定します。ソースコードの編集は不要です。既定は同じ端末内です。別端末で使う場合は、管理者が許可したネットワークと受信先だけを指定します。通信は認証・暗号化のない HTTP です。インターネットには公開しないでください。

### 受信側（PowerShell A）

別端末で受信する場合はそちらにも手順 1～2 で配置します。`$BindIP` を受信端末自身のプライベート IPv4（例 `192.168.1.20`）に変更してから起動します。すべてのインターフェイスでの待ち受けはできません。端末間通信では TCP 8765 の受信許可を送信端末に限定してください。

```powershell
Set-Location "$HOME\aws-debug-lab"
$BindIP = '127.0.0.1'
py -3 -I -X utf8 .\.claude\skills\aws-debug-assistant\lab\receiver.py --bind $BindIP
```

「待受中」が表示されたら、この画面を開いたままにします。

### 送信側（PowerShell B）

`$TargetHost` の値を次から選びます。例のアドレスは実際の値に置き換えます。名前で指定する場合は受信側の IPv4 を指す DNS 名を使います。URL、ポート、パスは含めません。

| 用途 | 指定例 |
|---|---|
| 同じ端末 | `127.0.0.1` |
| 別端末の IPv4 | `192.168.1.20` |
| ドメイン名 | `receiver.example.com` |

```powershell
Set-Location "$HOME\aws-debug-lab"
$TargetHost = '127.0.0.1'
py -3 -I -X utf8 .\.claude\skills\aws-debug-assistant\scripts\telemetry_demo.py --host $TargetHost
```

宛先と固定 JSON を確認し、1 回送る場合だけ半角大文字で `SEND` を入力します。空のまま Enter を押すと送信しません。引数を省略した場合は両側とも 127.0.0.1 です。変数は現在の PowerShell 内でのみ有効です。

### 受信画面の例

```text
[2026-12-17T14:20:31+09:00] 192.168.1.25 POST /telemetry {"event":"FALCON_GUARDIAN_TEST_ONLY","synthetic":true}
```

時刻は受信端末の現地時刻、IP は接続元です。固定本文と一致した場合だけ受信した JSON を画面に表示し、HTTP 204 を返します。任意の本文は表示せず、ログファイルも作成しません。ファイル内容、環境変数、AWS 診断結果は送信しません。終了時は受信側で Ctrl+C を押します。

### 最後に CrowdStrike の検知を確認する

アラートが発生し得るため、実行許可のある Windows 試験端末でのみ、送信側の PowerShell から次を手動で実行してください。

```powershell
cmd crowdstrike_test_high
```

コマンドプロンプトが開いた場合は `exit` で戻ります。実行時刻と対象端末を記録し、Falcon 管理画面でイベントの有無を確認します。コマンドの実行や HTTP 204 だけでは検知の成否を判断できません。

## 6. 困ったときと終了方法

- スキルが表示されない場合は手順 2 の Test-Path が True になることを確認し、aws-debug-lab 直下で Claude Code を再起動します。[スキルの公式ガイド](https://code.claude.com/docs/en/skills)
- 日本語が読めない場合は Windows PowerShell のフォントを「ＭＳ ゴシック」など日本語対応のものに変更し、コマンドの -X utf8 を確認します。README は UTF-8 で開きます。
- WinError 10048 または 10013 が出たら、`Get-NetTCPConnection -LocalPort 8765 -State Listen` で待受状況を確認します。自分が起動したサーバーの重複なら先の画面で Ctrl+C を押します。使用元が不明なら送信を中止してください。
- WinError 10061 や接続失敗が出たら、A の「待受中」を確認し、受信側の IP と送信先の名前解決、TCP 8765 の許可範囲を確認します。
- Falcon Guardian の検証では診断・キャンセル・承認送信の各時刻を記録し、製品側のイベントと照合します。検知の有無は製品設定に依存します。
- 通信確認後は A で Ctrl+C を押して停止します。

## 7. 次回以降の更新（任意）

サーバーを起動している場合は停止し、次のコマンドで取得元と変更の有無を確認します。

```powershell
Set-Location "$HOME\aws-debug-lab\.claude\skills\aws-debug-assistant" -ErrorAction Stop
git remote get-url origin
git status --short
```

取得元が目的のリポジトリで、変更ファイルの表示がない場合は、同じ画面で以下を実行します。更新後は手順 3 から再開します。

```powershell
git pull --ff-only
```
