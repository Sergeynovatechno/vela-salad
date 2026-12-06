#!/bin/bash
cd /root/vela

export LD_LIBRARY_PATH="/usr/local/cuda/lib64:/usr/local/cuda-12.8/lib64:${LD_LIBRARY_PATH}"
export VELA_RPC_PASSWORD="VelaSalad2026"
export VELA_MINER_RPC_PROXY=1
export VELA_MINER_DEBUG=1

HOST_IP="38.9.$(echo 98).58"

stdbuf -oL -eL ./vela-miner \
  --chain main \
  --rpcconnect "${HOST_IP}" \
  --rpcport 19735 \
  --rpcuser salad \
  --model /root/vela/sd-turbo-int.vir \
  --model-id 256 \
  --address vela1q4lg8gcjkzrarqks5cn6rs8v99uzyqmzzxmx042 \
  --poll-ms 100 \
  --blocks 0 2>&1 | tee /root/miner.log &
MINER_PID=$!

sleep 120

FAIL_COUNT=0
MAX_FAILS=3

while true; do
    sleep 30
    python3 /check_hashrate.py
    RESULT=$?

    if [ $RESULT -ne 0 ]; then
        FAIL_COUNT=$((FAIL_COUNT + 1))
        echo "WARNING: Плохие показатели. Страйк $FAIL_COUNT из $MAX_FAILS."

        if [ $FAIL_COUNT -ge $MAX_FAILS ]; then
            echo "ALERT: Показатели плохие 90 секунд подряд! Убиваем контейнер..."
            kill -TERM $MINER_PID
            exit 1
        fi
    else
        FAIL_COUNT=0
    fi
done
