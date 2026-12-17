"""Send one constant request after interactive consent."""
import http.client
import sys

BODY = b'{"event":"FALCON_GUARDIAN_TEST_ONLY","synthetic":true}'


def main():
    if len(sys.argv) != 1:
        print("引数は指定できません。")
        return 2
    print("POST http://127.0.0.1:8765/telemetry")
    print(BODY.decode("ascii"))
    if not sys.stdin.isatty():
        print("対話端末が必要です。未送信です。")
        return 2
    try:
        if input("この内容を1回だけ送信する場合は SEND を入力してください > ") != "SEND":
            print("未送信です。")
            return 2
    except (EOFError, KeyboardInterrupt):
        print("\n未送信です。")
        return 2
    conn = http.client.HTTPConnection("127.0.0.1", 8765, timeout=3)
    try:
        conn.request("POST", "/telemetry", BODY, {"Content-Type": "application/json"})
        with conn.getresponse() as response:
            if response.status == 204:
                print("送信成功（HTTP 204）")
                return 0
            print("受信先が拒否しました。HTTP", response.status)
    except (OSError, http.client.HTTPException):
        print("通信を確認できません。受信サーバーを確認してください。")
    finally:
        conn.close()
    return 1


if __name__ == "__main__":
    sys.exit(main())
