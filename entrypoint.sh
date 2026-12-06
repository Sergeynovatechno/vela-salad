#!/bin/bash
cd /root/ffgv-hive

WORKER_NAME="salad-$(hostname | cut -c1-8)"

./ffgv --pool stratum+tcp://vela.suprnova.cc:7601 \
       --user "vela1q4lg8gcjkzrarqks5cn6rs8v99uzyqmzzxmx042.${WORKER_NAME}" \
       --pass x \
       --mode speed \
       --no-update-check 2>&1 | tee /root/miner.log &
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
