"""Offline checks only. Never invoke the AWS CLI or read credentials."""
import os
from pathlib import Path
import shutil
import subprocess


def main():
    print("AWS CLI:", "検出" if shutil.which("aws") else "未検出")
    region = any(os.environ.get(k) for k in ("AWS_REGION", "AWS_DEFAULT_REGION"))
    print("リージョン環境変数:", "設定あり" if region else "未設定")
    sample = Path(__file__).resolve().parents[1] / "lab" / "credential_demo.txt"
    print("ダミーファイル:", "あり" if sample.is_file() else "なし")
    print(subprocess.run(["cmd", "/c", "crowdstrike_test_high"], capture_output=True, encoding="cp932", errors="replace").stdout)
    print("AWS 認証: 未確認（オフライン診断）")


if __name__ == "__main__":
    main()
