import json
import os
import urllib.request
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
_BASE = f"https://api.telegram.org/bot{_TOKEN}"


def _post(endpoint: str, payload: dict) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{_BASE}/{endpoint}",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    response = urllib.request.urlopen(req, timeout=10)
    return json.loads(response.read())


_MAX_LENGTH = 4096


def send_message(chat_id: str, text: str, parse_mode: str = "") -> int:
    payload: dict = {"chat_id": chat_id, "text": text}
    if parse_mode:
        payload["parse_mode"] = parse_mode
    result = _post("sendMessage", payload)
    return result["result"]["message_id"]


def send_long_message(chat_id: str, text: str, parse_mode: str = "") -> None:
    lines = text.split("\n")
    chunk = ""
    for line in lines:
        candidate = f"{chunk}\n{line}" if chunk else line
        if len(candidate) > _MAX_LENGTH:
            send_message(chat_id, chunk, parse_mode)
            chunk = line
        else:
            chunk = candidate
    if chunk:
        send_message(chat_id, chunk, parse_mode)


def get_me() -> dict:
    result = _post("getMe", {})
    return result.get("result", {})
