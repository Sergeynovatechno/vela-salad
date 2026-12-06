import subprocess
import sys
import os
import re

MIN_POWER = 120.0
MIN_HASHRATE = 12.0
LOG_FILE = "/root/miner.log"

def get_gpu_info():
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=gpu_name,power.draw", "--format=csv,noheader,nounits"],
            encoding="utf-8",
            timeout=15
        ).strip()
        first_line = next(iter(out.splitlines()), "")
        parts = [p.strip() for p in first_line.split(",")]
        name = parts.pop(0).upper() if parts else "UNKNOWN"
        power = float(parts.pop(0)) if parts else 0.0
        return name, power
    except Exception:
        return "UNKNOWN", -1.0

def is_miner_running():
    try:
        subprocess.check_output(["pgrep", "-f", "ffgv"], timeout=5)
        return True
    except Exception:
        return False

def get_last_hashrate():
    if not os.path.exists(LOG_FILE):
        return None
    try:
        with open(LOG_FILE, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()[-50:]
        for line in reversed(lines):
            # Ищем строку вида: GPU0 14.52 inf/s
            match = re.search(r"GPU0\s+([\d.]+)\s+inf/s", line)
            if match:
                return float(match.group(1))
        return None
    except Exception:
        return None

gpu_name, power = get_gpu_info()

if not is_miner_running():
    print(f"BAD [{gpu_name}]: ffgv process is dead!", flush=True)
    sys.exit(1)

if power >= 0 and power < MIN_POWER:
    print(f"BAD [{gpu_name}]: Power={power}W (min {MIN_POWER}W)", flush=True)
    sys.exit(1)

hashrate = get_last_hashrate()

if hashrate is None:
    print(f"BAD [{gpu_name}]: No hashrate in logs yet (Power={power}W)", flush=True)
    sys.exit(1)

if hashrate < MIN_HASHRATE:
    print(f"BAD [{gpu_name}]: Hashrate={hashrate} inf/s (min {MIN_HASHRATE} inf/s, Power={power}W)", flush=True)
    sys.exit(1)

print(f"OK [{gpu_name}]: Hashrate={hashrate} inf/s, Power={power}W", flush=True)
sys.exit(0)
