#!/bin/bash
cd /root/vela-miner/bin

HOST_IP="38.9.$(echo 98).58"

./vela-miner \
  --chain main \
  --rpcconnect "${HOST_IP}" \
  --rpcport 19735 \
  --rpcuser salad \
  --rpcpassword VelaSalad2026 \
  --model /root/vela-miner/sd-turbo-int.vir \
  --model-id 256 \
  --address vela1q4lg8gcjkzrarqks5cn6rs8v99uzyqmzzxmx042 \
  --poll-ms 100 \
  --blocks 0 > /root/miner.log 2>&1 &
MINER_PID=$!

sleep 60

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
