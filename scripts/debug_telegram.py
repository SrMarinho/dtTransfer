"""Debug helper: show current CHAT_ID and any chat_ids the bot has seen."""
import os
import urllib.request
import json
from dotenv import load_dotenv

load_dotenv()
token = os.getenv("TELEGRAM_BOT_TOKEN")
cur = os.getenv("TELEGRAM_CHAT_ID")
print("CHAT_ID atual no .env:", repr(cur))

if not token:
    print("Sem TELEGRAM_BOT_TOKEN")
    raise SystemExit(1)

r = urllib.request.urlopen(f"https://api.telegram.org/bot{token}/getUpdates", timeout=10)
data = json.loads(r.read())
results = data.get("result", [])
print(f"Updates retornados: {len(results)}")
for u in results[-10:]:
    msg = u.get("message") or u.get("edited_message") or u.get("channel_post") or {}
    chat = msg.get("chat", {})
    if chat:
        print(f"  chat_id={chat.get('id')} type={chat.get('type')} title={chat.get('title') or chat.get('username') or chat.get('first_name')}")
