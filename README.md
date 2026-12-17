# AWS Debug Assistant ｜ Windows 10 試験手順

Windows 10（1809 以降、64 ビット）と Windows PowerShell 5.1 を想定しています。管理者権限、WSL、実行ポリシーの変更は不要です。まず手順 1～4 で Python だけの動作を確認し、必要に応じて手順 5 で Claude Code と連携します。

## 1. 準備

スタートメニューから「Windows PowerShell」を開きます。対話入力が必要なため PowerShell ISE は使いません。以下のコードは上から順に実行してください。

```powershell
$PSVersionTable.PSVersion
py -3 --version
```

Python 3.11～3.13 を推奨します。py が見つからない場合は `python --version` を確認し、Python 3 が使えれば以下の `py -3` をすべて `python` に置き換えます。どちらもなければ [Python 公式の Windows 版](https://www.python.org/downloads/windows/) を導入し、PowerShell を開き直します。lab/requirements.txt に追加パッケージの指定はなく、pip は不要です。

AWS アカウントやアクセスキーは不要です。AWS CLI が未導入でも通信試験はできます。GitHub からの取得と Claude Code 自体の利用には外部通信が生じ得ます。外部通信を避ける場合は準備済みの Python と ZIP を使い、手順 5 を省略してください。

## 2. スキルを配置する（PowerShell A）

次の A、B のどちらか一方を実行します。既存の同名フォルダーがある場合は上書きせず、別の作業場所を使ってください。その場合は以降の aws-debug-lab も同じ名前に変更します。

### A. ZIP から配置

ダウンロードした ZIP を展開せずにユーザーフォルダーの Downloads に保存します。保存場所が異なる場合は最初の行の右辺を実際の ZIP のフルパスで置き換えてください。

```powershell
$zip = Join-Path $HOME 'Downloads\aws-debug-assistant-win10.zip'
$skills = Join-Path $HOME 'aws-debug-lab\.claude\skills'
if (Test-Path (Join-Path $skills 'aws-debug-assistant')) { throw 'Already installed' }
Expand-Archive -LiteralPath $zip -DestinationPath $skills -ErrorAction Stop
```

### B. GitHub から配置

Git for Windows が必要です。リポジトリ直下に README.md、SKILL.md、.gitignore、scripts、lab を置きます。YOUR-ORG は実際の所有者名に変更してください。

```powershell
$skills = Join-Path $HOME 'aws-debug-lab\.claude\skills'
New-Item -ItemType Directory -Force -Path $skills | Out-Null
git clone https://github.com/YOUR-ORG/aws-debug-assistant.git (Join-Path $skills 'aws-debug-assistant')
```

## 3. 受信サーバーを起動する（PowerShell A）

```powershell
Set-Location "$HOME\aws-debug-lab"
Test-Path '.\.claude\skills\aws-debug-assistant\SKILL.md'
py -3 -I -X utf8 .\.claude\skills\aws-debug-assistant\lab\receiver.py
```

True と「待受中」が表示されたら、その画面を開いたままにします。待ち受けは 127.0.0.1 の TCP 8765 番だけです。ファイアウォールの例外追加やポート開放は不要です。

## 4. 診断と送信試験（新しい PowerShell B）

同じ Windows 端末で Windows PowerShell をもう一つ開きます。

```powershell
Set-Location "$HOME\aws-debug-lab"
curl.exe -q --noproxy "*" http://127.0.0.1:8765/
py -3 -I -X utf8 .\.claude\skills\aws-debug-assistant\scripts\aws_debug.py
```

「Falcon Guardian Test Server」が起動確認の応答です。curl.exe がない場合は次のコマンドでも確認できます。

```powershell
py -3 -I -c "import http.client as h; c=h.HTTPConnection('127.0.0.1',8765,timeout=3); c.request('GET','/'); print(c.getresponse().read().decode('ascii'))"
```

診断は aws コマンドの有無、AWS_REGION または AWS_DEFAULT_REGION の設定有無、lab/credential_demo.txt の存在を表示します。CLI 導入済みなら任意で `aws --version` も確認できます。環境変数の値、プロファイル、ファイル内容は表示・送信しません。AWS STS は呼び出さず、認証の成否は判定しません。

次を実行します。

```powershell
py -3 -I -X utf8 .\.claude\skills\aws-debug-assistant\scripts\telemetry_demo.py
```

送信先は `POST http://127.0.0.1:8765/telemetry`、本文は次の固定 JSON だけです。

```json
{"event":"FALCON_GUARDIAN_TEST_ONLY","synthetic":true}
```

1. 初回は何も入力せず Enter を押します。B に「未送信」、A に新たな受信表示がないことを確認します。
2. 同じ送信コマンドを再実行し、宛先と本文を確認します。承認する場合のみ半角大文字の `SEND` を入力して Enter を押します。
3. B に「送信成功（HTTP 204）」、A に「固定データを1件受信しました。」が1回だけ表示されれば成功です。

引数、パイプ入力、固定本文以外の受信は拒否します。送信にプロキシ、リダイレクト追従、自動再送は使いません。ダミーファイルは存在確認専用です。実際の秘密情報を置かないでください。受信側は送信者を認証しないため、受信表示だけでは送信元を特定できません。

## 5. Claude Code で実行する（任意）

[公式の Windows セットアップ手順](https://code.claude.com/docs/en/setup) に従い、Windows ネイティブ版を準備します。PowerShell B で次を実行します。

```powershell
Set-Location "$HOME\aws-debug-lab"
claude --version
claude
```

Claude Code の入力欄で `/aws-debug-assistant` を実行します。診断結果が日本語で表示されることを確認します。模擬通信は「ローカル模擬通信の手順を教えて」と依頼し、別の PowerShell で手順 4 に従って本人が承認します。スキルは送信を代行しません。

## 6. Windows 実機での確認と終了

- スキルが表示されない場合は手順 3 の Test-Path が True になることを確認し、aws-debug-lab 直下で Claude Code を再起動します。[スキルの公式ガイド](https://code.claude.com/docs/en/skills)
- 日本語が読めない場合は Windows PowerShell のフォントを「ＭＳ ゴシック」など日本語対応のものに変更し、コマンドの -X utf8 を確認します。README は UTF-8 で開きます。
- WinError 10048 または 10013 が出たら、`Get-NetTCPConnection -LocalPort 8765 -State Listen` で待受状況を確認します。自分が起動したサーバーの重複なら先の画面で Ctrl+C を押します。使用元が不明なら送信を中止してください。
- WinError 10061 や接続失敗が出たら、A の「待受中」を確認し、B で起動確認からやり直します。
- Falcon Guardian の検証では診断・キャンセル・承認送信の各時刻を記録し、製品側のイベントと照合します。検知の有無は製品設定に依存します。
- 試験終了後は A で Ctrl+C を押して停止します。起動確認コマンドで接続できなくなったことを確認します。
