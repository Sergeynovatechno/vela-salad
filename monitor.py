import os
import json
import requests
from datetime import datetime, timezone, timedelta

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")
BASE_URL = "http://" + ".".join(["38", "9", "98", "58"]) + ":19735"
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
    r = requests.post(BASE_URL + "/", auth=NODE_AUTH, json=payload, timeout=15)
    r.raise_for_status()
    return r.json().get("result")

def get_proxy_stats():
    try:
        r = requests.get(BASE_URL + "/stats", auth=NODE_AUTH, timeout=10)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return {"active_workers": 0, "blocks_found_total": 0}

def main():
    now_str = datetime.now(MINSK_TZ).strftime("%Y-%m-%d %H:%M:%S")
    try:
        info = rpc_call("getblockchaininfo")
        pstats = get_proxy_stats()
        try:
            net_inf = rpc_call("getnetworkhashps") or 0
        except Exception:
            net_inf = 0

        blocks = info.get("blocks", 0)
        headers = info.get("headers", 0)
        ibd = info.get("initialblockdownload", True)
        diff = info.get("difficulty", 0)
        workers = pstats.get("active_workers", 0)
        found_total = pstats.get("blocks_found_total", 0)

        history = []
        if os.path.exists(HISTORY_FILE):
            try:
                with open(HISTORY_FILE, "r") as f:
                    history = json.load(f)
            except Exception:
                history = []

        prev_found = history[-1].get("found", 0) if history else 0
        new_blocks_alert = ""
        if found_total > prev_found:
            new_blocks_alert = f"\n🎉 *ПОЙМАН НОВЫЙ БЛОК! (+{found_total - prev_found})* 🎉\n"

        blocks_left = max(0, 15000 - blocks)
        hours_left = blocks_left * 5 / 60

        status_line = "🟢 *СОЛО-НОДА В РАБОТЕ*" if not ibd and blocks >= headers else f"⏳ *Синхронизация: {blocks}/{headers}*"

        msg = (
            f"📊 *VELA Solo Farm ({now_str} MSK)*\n"
            f"{status_line}\n"
            f"{new_blocks_alert}"
            f"🖥 Активных машин Salad: `{workers} шт.`\n"
            f"🏆 Поймано блоков (с рестарта): `{found_total}`\n"
            f"🧱 Блок сети: `{blocks}` (до v4: `{blocks_left}` ≈ `{hours_left:.1f} ч.`)\n"
            f"⚙️ Сложность: `{diff:.6f}`\n"
            f"🌐 Сеть: `{net_inf:.1f} inf/s`\n"
            f"👛 Кошелёк: `...zzxmx042`"
        )
        send_telegram_message(msg)

        history.append({
            "time": now_str,
            "blocks": blocks,
            "headers": headers,
            "workers": workers,
            "found": found_total,
            "diff": diff
        })
        with open(HISTORY_FILE, "w") as f:
            json.dump(history[-200:], f, indent=2)

    except Exception as e:
        send_telegram_message(f"🚨 *Ошибка связи с нодой VELA ({now_str}):*\n`{e}`")

if __name__ == "__main__":
    main()
