# AWS Debug Assistant ｜ Windows 10 試験手順

GitHub の `fgdemo-aws-debug-assistant` を Claude Code のスキルフォルダーに直接クローンします。ファイルを手作業でコピーする必要はありません。Windows 10（1809 以降、64 ビット）と Windows PowerShell 5.1 を想定しています。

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

AWS アカウントやアクセスキーは不要です。AWS CLI が未導入でも通信試験はできます。GitHub からの取得と Claude Code 自体の利用には外部通信が生じ得ます。クローン後の手順 3～4 は端末内で完結します。

## 2. git clone でスキルを直接配置する（PowerShell A）

GitHub で `fgdemo-aws-debug-assistant` を開き、緑色の **Code → HTTPS** から URL をコピーします。末尾が `/fgdemo-aws-debug-assistant.git` であることを確認してください。URL にパスワードやトークンを含めないでください。

次のブロックを実行し、入力を求められたらコピーした URL を貼り付けて Enter を押します。認証画面が開いたら、リポジトリにアクセスできるアカウントでサインインします。

```powershell
& {
    $project = Join-Path $HOME 'aws-debug-lab'
    $skill = Join-Path $project '.claude\skills\aws-debug-assistant'
    if (Test-Path -LiteralPath $skill) { throw "Already exists: $skill" }
    $url = (Read-Host 'GitHub HTTPS URL').Trim()
    if ($url -notmatch '^https://github\.com/[a-z0-9-]+/fgdemo-aws-debug-assistant(\.git)?$') {
        throw 'Check the GitHub HTTPS URL'
    }
    New-Item -ItemType Directory -Force -Path (Split-Path $skill) -ErrorAction Stop | Out-Null
    git clone -- $url $skill
    if ($LASTEXITCODE -ne 0) { throw 'git clone failed' }
    foreach ($file in 'SKILL.md','scripts\aws_debug.py','scripts\telemetry_demo.py','lab\receiver.py','lab\credential_demo.txt','lab\requirements.txt') {
        if (-not (Test-Path -LiteralPath (Join-Path $skill $file) -PathType Leaf)) {
            throw "Missing: $file"
        }
    }
    Write-Host "OK: $skill"
}
```

`OK:` と配置先が表示されたら手順 3 に進みます。クローン先の名前を `aws-debug-assistant` に指定しているので、Claude Code では従来どおり `/aws-debug-assistant` で呼び出せます。

- **Already exists** が出たら既存フォルダーはそのまま残ります。以前に同じリポジトリをクローン済みなら、末尾の更新手順を使います。手動で配置した旧版を残す場合は、手順 2 以降の `aws-debug-lab` をすべて別の新しいフォルダー名に変更してください。
- **Missing** が出たら、リポジトリ直下に README.md、SKILL.md、.gitignore、scripts、lab があるか確認します。余分な親フォルダーがある場合はリポジトリ側の構成を直してください。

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

## 7. 次回以降の更新（任意）

サーバーを停止し、次のコマンドで取得元と変更の有無を確認します。

```powershell
Set-Location "$HOME\aws-debug-lab\.claude\skills\aws-debug-assistant" -ErrorAction Stop
git remote get-url origin
git status --short
```

取得元が目的のリポジトリで、変更ファイルの表示がない場合は、同じ画面で以下を実行します。更新後は手順 3 から再開します。

```powershell
git pull --ff-only
```
