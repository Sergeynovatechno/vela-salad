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
        r = requests.get(BASE_URL + "/stats", auth=NODE_AUTH, timeout=25)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return {"active_workers": 0, "blocks_found_total": 0, "wallet_balance": None}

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
        bal = pstats.get("wallet_balance")

        # Оценка хешрейта фермы (~28.5 inf/s на каждую активную RTX 3060)
        est_hashrate = workers * 28.5
        share_pct = (est_hashrate / net_inf * 100) if net_inf > 0 else 0
        avg_block_min = (5.0 / (est_hashrate / net_inf)) if (net_inf > 0 and est_hashrate > 0) else 0
        avg_block_hours = avg_block_min / 60

        history = []
        if os.path.exists(HISTORY_FILE):
            try:
                with open(HISTORY_FILE, "r") as f:
                    history = json.load(f)
            except Exception:
                history = []

        prev_found = history[-1].get("found", 0) if history else 0
        prev_bal = history[-1].get("balance") if history else None

        bal_str = f"`{bal:,.2f} VELA`" if bal is not None else "`загрузка...`"
        delta_bal_str = ""
        if bal is not None and prev_bal is not None and bal > prev_bal:
            diff_bal = bal - prev_bal
            delta_bal_str = f" (*+{diff_bal:,.2f} VELA!*)"

        new_blocks_alert = ""
        if found_total > prev_found:
            new_blocks_alert = f"\n🎉 *ПОЙМАН НОВЫЙ БЛОК! (+{found_total - prev_found})* 🎉\n"

        blocks_left = max(0, 15000 - blocks)
        hours_left = blocks_left * 5 / 60

        status_line = "🟢 *СОЛО-ФЕРМА В РАБОТЕ*" if not ibd and blocks >= headers else f"⏳ *Синхронизация: {blocks}/{headers}*"

        msg = (
            f"📊 *VELA Solo Farm ({now_str} MSK)*\n"
            f"{status_line}\n"
            f"{new_blocks_alert}\n"
            f"💰 *Баланс:* {bal_str}{delta_bal_str}\n"
            f"🖥 *Карт в работе:* `{workers} шт.`\n"
            f"⚡ *Мой хешрейт:* `~{est_hashrate:,.0f} inf/s` (`{share_pct:.1f}%` сети)\n"
            f"⏱ *Ср. время до блока:* `~{avg_block_hours:.1f} ч.`\n"
            f"🏆 *Найдено блоков:* `{found_total}`\n\n"
            f"🌐 *Сеть VELA:* `{net_inf:,.1f} inf/s` (сложн. `{diff:.5f}`)\n"
            f"🧱 *Блок:* `{blocks}` (до v4: `{blocks_left}` ≈ `{hours_left:.1f} ч.`)\n"
            f"👛 *Кошелёк:* `...zzxmx042`"
        )
        send_telegram_message(msg)

        history.append({
            "time": now_str,
            "blocks": blocks,
            "headers": headers,
            "workers": workers,
            "found": found_total,
            "balance": bal,
            "diff": diff
        })
        with open(HISTORY_FILE, "w") as f:
            json.dump(history[-200:], f, indent=2)

    except Exception as e:
        send_telegram_message(f"🚨 *Ошибка связи с нодой VELA ({now_str}):*\n`{e}`")

if __name__ == "__main__":
    main()
