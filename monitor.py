import os
import json
import requests
from datetime import datetime, timezone, timedelta

# --- НАСТРОЙКИ ---
BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")
WALLET = "vela1q4lg8gcjkzrarqks5cn6rs8v99uzyqmzzxmx042"
POOL_URL = "https://" + "vela.suprnova" + ".cc"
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

        return {
            "my_hashrate": safe_float(total_hashrate),
            "my_workers": len(workers_data),
            "my_balance": safe_float(miner_resp.get("totalBalance", 0)),
            "my_unconfirmed": safe_float(miner_resp.get("unconfirmedBalance", 0)),
            "pool_hashrate": safe_float(pool_stats.get("poolHashrate", 0)),
            "pool_workers": int(safe_float(pool_stats.get("connectedWorkers", 0))),
            "network_diff": safe_float(network_stats.get("networkDifficulty", 0)) / 1_000_000,
            "network_hashrate": safe_float(network_stats.get("networkHashrate", 0)),
        }
    except Exception as e:
        print(f"Ошибка API: {e}")
        return None

def update_history(stats):
    history = []
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r") as f:
                history = json.load(f)
        except Exception:
            history = []
    now = datetime.now(MINSK_TZ)
    stats["timestamp"] = now.isoformat()
    stats["hour"] = now.hour
    stats["day"] = now.strftime("%A")
    history.append(stats)
    history = history[-336:] # Храним 7 дней (каждые 30 мин)
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=4)
    return history

def analyze_best_hours(history):
    if len(history) < 48:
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
    history = update_history(stats)
    diff = stats["network_diff"]

    if diff < 1.3:
        status = "🟢 *ЗОЛОТОЕ ОКНО!* Сложность минимальная, гоним соло на полную."
    elif diff > 2.2:
        status = "🔴 *ПИК СЛОЖНОСТИ!* Сложность высокая, следи за окупаемостью."
    else:
        status = "🟡 *Средняя сложность.* Соло работает в штатном режиме."

    message = (
        f"{status}\n\n"
        f"👤 *Твой SOLO-риг:*\n"
        f"⛏️ Хешрейт: {stats['my_hashrate']:.1f} inf/s\n"
        f"🖥️ Воркеров: {stats['my_workers']}\n"
        f"💰 Выплачено: {stats['my_balance']:.4f} VELA\n"
        f"⏳ В подтверждении: {stats['my_unconfirmed']:.4f} VELA\n\n"
        f"🌐 *Сеть VELA (PoI v4):*\n"
        f"Сложность сети: {stats['network_diff']:.2f} M\n"
        f"Хешрейт сети: {stats['network_hashrate']:.0f} inf/s\n"
        f"Хешрейт пула/соло: {stats['pool_hashrate']:.1f} inf/s\n\n"
    )
    
    now = datetime.now(MINSK_TZ)
    if now.hour == 0 and now.minute < 30:
        message += analyze_best_hours(history)

    send_telegram_message(message)
    print("Сообщение отправлено!")

if __name__ == "__main__":
    main()
