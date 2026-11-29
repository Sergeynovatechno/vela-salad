import os
import json
import requests
from datetime import datetime, timezone, timedelta

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")
NODE_URL = "http://" + ".".join(["38", "9", "98", "58"]) + ":19735"
NODE_AUTH = ("salad", "VelaSalad2026")
HISTORY_FILE = "history.json"
MINSK_TZ = timezone(timedelta(hours=3))

def send_telegram_message(text):
    if not BOT_TOKEN or not CHAT_ID:
        return
    base = "https://api." + "telegram." + "org"
    url = f"{base}/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": text, "parse_mode": "Markdown"}
    requests.post(url, json=payload, timeout=10)

def rpc_call(method, params=None):
    payload = {"jsonrpc": "1.0", "id": "mon", "method": method, "params": params or []}
    r = requests.post(NODE_URL, auth=NODE_AUTH, json=payload, timeout=15)
    r.raise_for_status()
    return r.json().get("result")

def main():
    now_str = datetime.now(MINSK_TZ).strftime("%Y-%m-%d %H:%M:%S")
    try:
        info = rpc_call("getblockchaininfo")
        try:
            net_inf = rpc_call("getnetworkhashps") or 0
        except Exception:
            net_inf = 0

        blocks = info.get("blocks", 0)
        headers = info.get("headers", 0)
        ibd = info.get("initialblockdownload", True)
        diff = info.get("difficulty", 0)
        pct = (blocks / headers * 100) if headers > 0 else 0

        status_line = "🟢 *ГОТОВА К МАЙНИНГУ (100%)*" if not ibd and blocks >= headers else f"⏳ *Синхронизация: {pct:.1f}%*"

        msg = (
            f"📊 *VELA Solo Node ({now_str} MSK)*\n"
            f"{status_line}\n"
            f"🧱 Блоки: `{blocks} / {headers}`\n"
            f"⚙️ Сложность: `{diff:.6f}`\n"
            f"🌐 Сеть: `{net_inf:.1f} inf/s`\n"
            f"👛 Кошелёк: `...zzxmx042`"
        )
        send_telegram_message(msg)

        history = []
        if os.path.exists(HISTORY_FILE):
            try:
                with open(HISTORY_FILE, "r") as f:
                    history = json.load(f)
            except Exception:
                history = []
        history.append({"time": now_str, "blocks": blocks, "headers": headers, "diff": diff})
        with open(HISTORY_FILE, "w") as f:
            json.dump(history[-200:], f, indent=2)

    except Exception as e:
        send_telegram_message(f"🚨 *Ошибка связи с нодой VELA ({now_str}):*\n`{e}`")

if __name__ == "__main__":
    main()
