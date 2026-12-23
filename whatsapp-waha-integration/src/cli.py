import argparse
import json
import os
import sys

from src.waha_client import WahaApiError, WahaClient


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Exercise the local WAHA REST API.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("sessions", help="List WAHA sessions")

    start = commands.add_parser("start", help="Start a WAHA session")
    start.add_argument("--session", default="default")

    send = commands.add_parser("send", help="Send a text message")
    send.add_argument("--chat-id", required=True)
    send.add_argument("--text", required=True)
    send.add_argument("--session", default="default")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    api_key = os.environ.get("WAHA_API_KEY", "")
    if not api_key.strip():
        print("Set WAHA_API_KEY in the environment before running this command.", file=sys.stderr)
        return 2

    base_url = os.environ.get("WAHA_BASE_URL", "http://127.0.0.1:3000")
    try:
        client = WahaClient(base_url, api_key)
        if args.command == "sessions":
            result = client.get_sessions()
        elif args.command == "start":
            result = client.start_session(args.session)
        else:
            result = client.send_text(args.chat_id, args.text, args.session)
    except (WahaApiError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
