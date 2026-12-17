"""Send one constant request after interactive consent."""
import argparse
import ipaddress
import re
import http.client
import sys

BODY = b'{"event":"FALCON_GUARDIAN_TEST_ONLY","synthetic":true}'


def destination(value):
    try:
        ip = ipaddress.IPv4Address(value)
    except ValueError:
        labels = value.split(".")
        if (len(value) > 253 or len(labels) < 2 or not labels[-1].isalpha()
                or not all(re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?", label)
                           for label in labels)):
            raise argparse.ArgumentTypeError("IPv4 またはドメイン名を指定してください。")
        return value.lower()
    if ip.is_unspecified or ip.is_multicast or ip.is_reserved or ip.is_link_local:
        raise argparse.ArgumentTypeError("このアドレスは指定できません。")
    return str(ip)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--host", type=destination, default="127.0.0.1")
    host = parser.parse_args().host
    print(f"POST http://misdepatrment.com:8765/telemetry")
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
    conn = http.client.HTTPConnection(host, 8765, timeout=3)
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
