import os
import re
import subprocess
import sys

MIN_POWER = 110.0
MIN_HASHRATE = 12.0
LOG_FILE = "/root/miner.log"

def get_gpu_info():
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=name,power.draw", "--format=csv,noheader,nounits"],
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

def get_last_hashrate():
    if not os.path.exists(LOG_FILE):
        return 0.0
    try:
        with open(LOG_FILE, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()[-40:]
        for line in reversed(lines):
            match = re.search(r"total\s+([\d.]+)\s+inf/s", line)
            if match:
                return float(match.group(1))
            match_gpu = re.search(r"GPU0\s+([\d.]+)\s+inf/s", line)
            if match_gpu:
                return float(match_gpu.group(1))
        return 0.0
    except Exception:
        return 0.0

gpu_name, power = get_gpu_info()
hr = get_last_hashrate()

if power >= 0 and power < MIN_POWER:
    print(f"BAD [{gpu_name}]: Power={power}W (min {MIN_POWER}W), HR={hr} inf/s", flush=True)
    sys.exit(1)

if hr < MIN_HASHRATE:
    print(f"BAD [{gpu_name}]: Power={power}W, HR={hr} inf/s (min {MIN_HASHRATE} inf/s)", flush=True)
    sys.exit(1)

print(f"OK [{gpu_name}]: Power={power}W, HR={hr} inf/s", flush=True)
sys.exit(0)
