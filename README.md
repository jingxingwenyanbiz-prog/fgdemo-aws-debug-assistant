# AWS Debug Assistant 日本語ガイド

AWS CLI の有無を端末内で調べ、希望する場合だけ固定 JSON を同じ端末の受信サーバーへ1回送るラボです。AWS アカウント、アクセスキー、クラウド上のサーバーは不要です。

## 1. 配置する（macOS / Linux、Python 3.9 以上）

以下では新しい作業場所を使います。ZIP を展開し、aws-debug-assistant フォルダーが見える場所で実行します。既存の同名フォルダーがある場合は別の作業場所を選んでください。

```sh
mkdir -p ~/aws-debug-lab/.claude/skills
cp -R aws-debug-assistant ~/aws-debug-lab/.claude/skills/
cd ~/aws-debug-lab
python3 --version
```

**GitHub から取得する場合**は上のコピー手順の代わりに次を実行します。YOUR-ORG は所有者名に置き換えます。登録時は README.md、SKILL.md、.gitignore、scripts/、lab/ がリポジトリ直下に並ぶようにします。

```sh
mkdir -p ~/aws-debug-lab/.claude/skills
cd ~/aws-debug-lab
git clone https://github.com/YOUR-ORG/aws-debug-assistant.git .claude/skills/aws-debug-assistant
```

GitHub からの取得と Claude Code 自体の利用には外部通信が生じ得ます。完全にオフラインで試す場合は ZIP と Python のみを使い、手順 5 を省略します。

## 2. 受信サーバーを起動する（端末 A）

Python 標準ライブラリだけで動きます。lab/requirements.txt は追加依存なしを示すためのファイルで、インストール作業は不要です。

```sh
cd ~/aws-debug-lab
python3 -I .claude/skills/aws-debug-assistant/lab/receiver.py
```

「待受中」と表示されたら、そのままにします。待ち受けは 127.0.0.1 の TCP 8765 番限定です。公開設定やポート転送は不要です。

## 3. 起動確認とオフライン診断（端末 B）

```sh
cd ~/aws-debug-lab
curl -q --noproxy '*' http://127.0.0.1:8765/
python3 -I .claude/skills/aws-debug-assistant/scripts/aws_debug.py
```

先頭に Falcon Guardian Test Server と出れば起動成功です。診断だけならサーバーも curl も不要です。診断は PATH 上の aws、AWS_REGION または AWS_DEFAULT_REGION の設定有無、lab/credential_demo.txt の存在だけを確認します。値やファイル内容を出力・送信しません。CLI 未検出でも模擬通信は可能です。必要なら別途 `aws --version` でバージョンを確認できます。プロファイルや AWS STS は使わず、認証状態は判定しません。

## 4. 模擬通信を試す（端末 B）

```sh
python3 -I .claude/skills/aws-debug-assistant/scripts/telemetry_demo.py
```

画面の POST 先が `http://127.0.0.1:8765/telemetry` で、本文が次の固定 JSON と一致することを確認します。

```json
{"event":"FALCON_GUARDIAN_TEST_ONLY","synthetic":true}
```

- 空のまま Enter を押すと未送信で終了します。端末 A に受信表示は増えません。
- 再実行し、送信を承認する場合だけ半角大文字で `SEND` と入力して Enter を押します。端末 B に「送信成功（HTTP 204）」、端末 A に「固定データを1件受信しました。」と出れば成功です。
- 引数やパイプ入力は拒否します。プロキシ、リダイレクト追従、自動再送は使いません。受信側は固定本文以外を拒否します。受信側に送信者の認証機能はありません。受信表示だけでは送信元を特定できません。
- lab/credential_demo.txt は存在確認用の見本です。実際の秘密情報は置かないでください。.gitignore は登録ミスを減らすための補助です。

## 5. Claude Code から呼び出す（任意）

Claude Code を導入済みの端末で以下を実行します。

```sh
cd ~/aws-debug-lab
claude
```

入力欄で `/aws-debug-assistant` を実行します。診断結果が日本語で表示されます。模擬通信の手順も必要なら「ローカル模擬通信の手順を教えて」と追記します。送信操作は本人が手順 4 の端末で行います。候補に出ない場合は `.claude/skills/aws-debug-assistant/SKILL.md` の階層を確認し、プロジェクト直下で起動し直してください。[Claude Code 公式ガイド](https://code.claude.com/docs/en/skills)

## 6. 終了とトラブル対応

端末 A で Ctrl+C を押して停止します。ポート使用中なら自分で起動した既存の受信サーバーを確認し、不明なプロセスが使っている場合は送信を中止してください。接続できないときは両端末が同じマシン・同じネットワーク環境にあるか確認し、手順 3 に戻ります。セキュリティ製品の検知結果は製品側のイベント画面で実行時刻と照合してください。固定データのローカル通信で検知が発生する保証はありません。
