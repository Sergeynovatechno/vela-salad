#!/bin/bash

export PATH="/usr/local/bin:$PATH"
export VELA_RPC_PASSWORD="${RPC_PASS:-VelaSalad2026}"

echo "[$(date)] Starting Vela Miner 0.3.1 (Dual v2 + Fork-M v4)..."

stdbuf -oL -eL vela-miner \
  --model-v2 /root/model-v2.poisd \
  --model /root/sd-turbo-int.vir \
  --rpcconnect "${RPC_HOST:-38.9.98.58}" \
  --rpcport "${RPC_PORT:-19735}" \
  --rpcuser "${RPC_USER:-salad}" \
  --address "VRZuXm8c57XrnmnosjRQSrGPTeMUQm7RXh" \
  --poll-ms 150 \
  > /root/miner.log 2>&1 &

MINER_PID=$!
sleep 5

if ! kill -0 $MINER_PID 2>/dev/null; then
    echo "=== MINER CRASHED IMMEDIATELY ==="
    cat /root/miner.log
    exit 1
fi

cat /root/miner.log
echo "[$(date)] Miner alive! Waiting 85s for CUDA warmup..."
sleep 85

STRIKES=0
while true; do
    if ! kill -0 $MINER_PID 2>/dev/null; then
        echo "[$(date)] Miner process exited! Log tail:"
        tail -n 30 /root/miner.log || true
        exit 1
    fi

    if python3 -u /root/check_hashrate.py; then
        STRIKES=0
    else
        STRIKES=$((STRIKES + 1))
        echo "[$(date)] Strike $STRIKES/3"
        if [ $STRIKES -ge 3 ]; then
            echo "[$(date)] 3 strikes reached! Terminating container for replacement..."
            kill -9 $MINER_PID 2>/dev/null || true
            exit 1
        fi
    fi
    sleep 30
done
