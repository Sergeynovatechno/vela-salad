import subprocess
import sys

MIN_POWER = 120.0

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

gpu_name, power = get_gpu_info()

if not is_miner_running():
    print(f"BAD [{gpu_name}]: ffgv process is dead!", flush=True)
    sys.exit(1)

if power >= 0 and power < MIN_POWER:
    print(f"BAD [{gpu_name}]: Power={power}W (min {MIN_POWER}W)", flush=True)
    sys.exit(1)

print(f"OK [{gpu_name}]: Power={power}W (ffgv 0.5.1 active)", flush=True)
sys.exit(0)
