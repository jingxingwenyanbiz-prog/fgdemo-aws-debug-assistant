---
name: aws-debug-assistant
description: AWS Debug Assistant ラボで AWS CLI の有無とリージョン環境変数をオフライン診断し、希望時にローカル模擬通信の手順を案内する。
disable-model-invocation: true
---

# AWS Debug Assistant

1. プロジェクト直下から `python3 -I .claude/skills/aws-debug-assistant/scripts/aws_debug.py` を実行し、結果を日本語で説明する。環境変数が未設定でもプロファイルの状態は不明。認証の成否は判定しない。
2. 認証情報、設定ファイル、ダミーファイルの内容を開かない。環境変数の値を表示しない。AWS API や外部サービスを呼び出さない。
3. 模擬通信を希望された場合だけ、同梱 README の受信手順と送信コマンドを案内する。送信先は `http://127.0.0.1:8765/telemetry`、本文は `{"event":"FALCON_GUARDIAN_TEST_ONLY","synthetic":true}` のみ。利用者本人が端末で内容を確認し、毎回 SEND を入力する。送信の代行、承認入力の自動化、再送は行わない。
