import subprocess
import re
import sys

LOG_FILE = "/root/miner.log"
MIN_POWER = 75.0

def get_uptime_sec():
    try:
        with open("/proc/uptime", "r") as f:
            return float(f.read().split().pop(0))
    except Exception:
        return 999.0

def get_gpu_info():
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=name,power.draw", "--format=csv,noheader,nounits"],
            encoding="utf-8",
            timeout=5
        ).strip()
        first_line = next(iter(out.splitlines()), "")
        parts = [p.strip() for p in first_line.split(",")]
        name = parts.pop(0).upper() if parts else "UNKNOWN"
        power = float(parts.pop(0)) if parts else 0.0
        return name, power
    except Exception:
        return "UNKNOWN", 0.0

def get_min_hashrate(gpu_name, uptime):
    warmup = uptime < 180.0
    if "4090" in gpu_name:
        return 60.0 if warmup else 70.0
    if "3080 TI" in gpu_name:
        return 40.0 if warmup else 45.0
    if "3060 TI" in gpu_name:
        return 32.5 if warmup else 34.0
    if "3070" in gpu_name:
        return 30.0 if warmup else 32.0
    return 25.0 if warmup else 27.0

def get_hashrate():
    try:
        with open(LOG_FILE, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()[-50:]
        for line in reversed(lines):
            if "GPU0" in line and "inf/s" in line:
                m = re.search(r"([0-9]+\.[0-9]+)\s*inf/s", line)
                if m:
                    return float(m.group(1))
    except Exception:
        pass
    return 0.0

uptime = get_uptime_sec()
gpu_name, power = get_gpu_info()
min_hr = get_min_hashrate(gpu_name, uptime)
hr = get_hashrate()
stage = "WARMUP" if uptime < 180.0 else "STEADY"

if power < MIN_POWER or hr < min_hr:
    print(f"BAD [{stage} | {gpu_name}]: Power={power}W (min {MIN_POWER}W), HR={hr} inf/s (min {min_hr} inf/s)", flush=True)
    sys.exit(1)

print(f"OK [{stage} | {gpu_name}]: Power={power}W, HR={hr} inf/s (min {min_hr} inf/s)", flush=True)
sys.exit(0)
