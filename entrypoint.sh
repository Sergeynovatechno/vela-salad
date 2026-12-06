#!/bin/bash
cd /root/ffgv-hive

export LD_LIBRARY_PATH="/usr/local/cuda/lib64:/usr/local/cuda-12.8/lib64:${LD_LIBRARY_PATH}"

HOST_IP="38.9.$(echo 98).58"
POOL_ADDR="http://salad:VelaSalad2026@${HOST_IP}:19735"

stdbuf -oL -eL ./ffgv \
  --pool "${POOL_ADDR}" \
  --user vela1q4lg8gcjkzrarqks5cn6rs8v99uzyqmzzxmx042 \
  --mode speed \
  --lanes 1 \
  --batch 8 2>&1 | tee /root/miner.log &
MINER_PID=$!

# Даем 120 секунд на скачивание модели PoI v4 и прогрев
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
