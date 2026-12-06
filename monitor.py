import os
import json
import requests
from datetime import datetime, timezone, timedelta

# --- НАСТРОЙКИ ---
BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")
WALLET = "vela1q4lg8gcjkzrarqks5cn6rs8v99uzyqmzzxmx042"
POOL_URL = "https://" + "vela.suprnova" + ".cc"
EXP_URL = "https://" + "explorer.velaresearch" + ".ai"
TG_HOST = "https://api.tele" + "gram.org"
HISTORY_FILE = "history.json"

MINSK_TZ = timezone(timedelta(hours=3))

def send_telegram_message(text):
    if not BOT_TOKEN or not CHAT_ID:
        print("BOT_TOKEN или CHAT_ID не заданы.")
        return
    url = f"{TG_HOST}/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": text, "parse_mode": "Markdown"}
    requests.post(url, json=payload, timeout=10)

def safe_float(value, default=0.0):
    try:
        return float(value)
    except (ValueError, TypeError):
        return default

def get_explorer_balance():
    endpoints = [
        f"{EXP_URL}/api/address/{WALLET}",
        f"{EXP_URL}/api/v1/address/{WALLET}",
        f"{EXP_URL}/ext/getaddress/{WALLET}"
    ]
    for url in endpoints:
        try:
            r = requests.get(url, timeout=6)
            if r.status_code == 200:
                data = r.json()
                if isinstance(data, dict):
                    if "balance" in data:
                        val = safe_float(data["balance"])
                        return val / 1e8 if val > 1_000_000 else val
                    if "data" in data and isinstance(data["data"], dict) and "balance" in data["data"]:
                        val = safe_float(data["data"]["balance"])
                        return val / 1e8 if val > 1_000_000 else val
        except Exception:
            continue
    return None

def get_stats():
    try:
        pool_resp = requests.get(f"{POOL_URL}/api/pools/vela", timeout=10).json()
        pool_block = pool_resp.get("pool", {})
        pool_stats = pool_block.get("poolStats", {})
        network_stats = pool_block.get("networkStats", {})

        miner_resp = requests.get(f"{POOL_URL}/api/pools/vela/miners/{WALLET}", timeout=10).json()
        total_hashrate = 0
        workers_data = miner_resp.get("performance", {}).get("workers", {})
        if workers_data:
            total_hashrate = sum(safe_float(w.get("hashrate", 0)) for w in workers_data.values())

        payouts = []
        try:
            p_resp = requests.get(f"{POOL_URL}/api/pools/vela/miners/{WALLET}/payments", timeout=10).json()
            if isinstance(p_resp, list):
                payouts = p_resp
        except Exception:
            pass

        exp_balance = get_explorer_balance()

        return {
            "my_hashrate": safe_float(total_hashrate),
            "my_workers": len(workers_data),
            "my_balance": safe_float(miner_resp.get("totalBalance", 0)),
            "my_unconfirmed": safe_float(miner_resp.get("unconfirmedBalance", 0)),
            "my_paid": safe_float(miner_resp.get("totalPaid", 0)),
            "payouts_count": len(payouts),
            "last_payout_amount": safe_float(payouts[0].get("amount", 0)) if payouts else 0.0,
            "last_payout_tx": str(payouts[0].get("transactionConfirmationData", "")) if payouts else "",
            "exp_balance": exp_balance,
            "pool_hashrate": safe_float(pool_stats.get("poolHashrate", 0)),
            "pool_workers": int(safe_float(pool_stats.get("connectedWorkers", 0))),
            "network_diff": safe_float(network_stats.get("networkDifficulty", 0)) / 1_000_000,
            "network_hashrate": safe_float(network_stats.get("networkHashrate", 0)),
        }
    except Exception as e:
        print(f"Ошибка API: {e}")
        return None

def load_history():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r") as f:
                return json.load(f)
        except Exception:
            return []
    return []

def update_history(history, stats):
    now = datetime.now(MINSK_TZ)
    stats["timestamp"] = now.isoformat()
    stats["hour"] = now.hour
    stats["day"] = now.strftime("%A")
    history.append(stats)
    history = history[-1008:] # Храним 7 дней (каждые 10 мин)
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=4)
    return history

def check_new_solo_blocks(history, stats):
    if not history:
        return
    prev = history[-1]
    prev_total = safe_float(prev.get("my_paid", 0)) + safe_float(prev.get("my_balance", 0)) + safe_float(prev.get("my_unconfirmed", 0))
    curr_total = stats["my_paid"] + stats["my_balance"] + stats["my_unconfirmed"]
    delta = curr_total - prev_total

    prev_tx = str(prev.get("last_payout_tx", ""))
    curr_tx = stats["last_payout_tx"]

    if delta >= 10.0 or (curr_tx and curr_tx != prev_tx and stats["last_payout_amount"] >= 10.0):
        reward = delta if delta >= 10.0 else stats["last_payout_amount"]
        blocks_est = max(1, round(reward / 16.8))
        bal_line = f"🏦 Баланс кошелька в сети: *{stats['exp_balance']:.2f} VELA*\n" if stats["exp_balance"] is not None else ""
        alert = (
            f"🎉 *ПОЙМАН SOLO-БЛОК!* (+{blocks_est} шт.)\n\n"
            f"💎 Награда: *+{reward:.4f} VELA*\n"
            f"💰 Всего добыто на кошелёк: *{curr_total:.4f} VELA*\n"
            f"{bal_line}"
            f"⛏️ Текущий хешрейт: {stats['my_hashrate']:.1f} inf/s ({stats['my_workers']} ворк.)"
        )
        send_telegram_message(alert)

def analyze_best_hours(history):
    if len(history) < 144:
        return "📉 Пока недостаточно данных для анализа (нужно 24 часа)."
    hourly_stats = {}
    for record in history:
        h = record["hour"]
        if h not in hourly_stats:
            hourly_stats[h] = []
        hourly_stats[h].append(record["network_diff"])
    avg_hourly = {h: sum(diffs)/len(diffs) for h, diffs in hourly_stats.items()}
    best_hours = sorted(avg_hourly.items(), key=lambda x: x[1])[:3]
    text = "🕒 *Лучшие часы для соло (по Минску):*\n"
    for hour, diff in best_hours:
        text += f"▪️ {hour:02d}:00 — средняя сложность {diff:.2f} M\n"
    return text

def main():
    stats = get_stats()
    if not stats:
        send_telegram_message("❌ Ошибка получения данных с пула.")
        return

    old_history = load_history()
    check_new_solo_blocks(old_history, stats)
    history = update_history(old_history, stats)

    diff = stats["network_diff"]
    if diff < 1.3:
        status = "🟢 *ЗОЛОТОЕ ОКНО!* Сложность минимальная, гоним соло на полную."
    elif diff > 2.2:
        status = "🔴 *ПИК СЛОЖНОСТИ!* Сложность высокая, следи за окупаемостью."
    else:
        status = "🟡 *Средняя сложность.* Соло работает в штатном режиме."

    exp_line = f"🏦 Баланс в эксплорере: {stats['exp_balance']:.2f} VELA\n" if stats["exp_balance"] is not None else ""

    message = (
        f"{status}\n\n"
        f"👤 *Твой SOLO-риг:*\n"
        f"⛏️ Хешрейт: {stats['my_hashrate']:.1f} inf/s\n"
        f"🖥️ Воркеров: {stats['my_workers']}\n"
        f"💰 Выплачено всего: {stats['my_paid']:.4f} VELA\n"
        f"⏳ В подтверждении / к выплате: {(stats['my_balance'] + stats['my_unconfirmed']):.4f} VELA\n"
        f"{exp_line}\n"
        f"🌐 *Сеть VELA (PoI v4):*\n"
        f"Сложность сети: {stats['network_diff']:.2f} M\n"
        f"Хешрейт сети: {stats['network_hashrate']:.0f} inf/s\n"
        f"Хешрейт пула/соло: {stats['pool_hashrate']:.1f} inf/s\n\n"
    )
    
    now = datetime.now(MINSK_TZ)
    if now.hour == 0 and now.minute < 10:
        message += analyze_best_hours(history)

    send_telegram_message(message)
    print("Сообщение отправлено!")

if __name__ == "__main__":
    main()
