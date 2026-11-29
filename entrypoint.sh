#!/bin/bash

export PATH="/usr/local/bin:$PATH"
export VELA_RPC_PASSWORD="${RPC_PASS:-VelaSalad2026}"

echo "[$(date)] Starting Vela Miner 0.3.1 (Dual v2 + Fork-M v4)..."

vela-miner \
  --model-v2 /root/model-v2.poisd \
  --model /root/sd-turbo-int.vir \
  --rpcconnect "${RPC_HOST:-38.9.98.58}" \
  --rpcport "${RPC_PORT:-19735}" \
  --rpcuser "${RPC_USER:-salad}" \
  --address "${PAYOUT_ADDR:-vela1qhwm75w00j83qfyqvapgn84jv485gsyqtf4yw35}" \
  --poll-ms 150 \
  2>&1 | tee /root/miner.log &

MINER_PID=$!

echo "[$(date)] Waiting 90s for CUDA initialization..."
sleep 90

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
