---
name: aws-debug-assistant
description: Windows で AWS CLI が見つからないときや、リージョン環境変数の設定状況を確認したいときに、端末内で診断し日本語で説明します。
---

# AWS Debug Assistant

最初の応答から日本語を使う。Windows PowerShell で以下を実行する。

```powershell
py -3 -I -X utf8 "${CLAUDE_SKILL_DIR}/scripts/aws_debug.py"
```

py コマンド自体が見つからない場合だけ、先頭の `py -3` を `python` に置き換える。Windows では `python3` を使わない。

AWS CLI の検出結果とリージョン環境変数の設定有無を先に伝える。サンプルファイルの有無は補足とし、AWS の設定不備と混同しない。認証や AWS への接続は未確認と明記する。認証情報や設定ファイルを開いたり、環境変数の値を表示したりしない。

ローカル通信の確認を明示的に希望された場合だけ、README の手順 5 を案内する。送信先は http://127.0.0.1:8765/telemetry、本文は固定の合成データのみ。利用者本人が PowerShell で送信内容を確認し、毎回 SEND を入力する。送信や承認の代行はしない。通信結果は診断結果と分けて伝える。
