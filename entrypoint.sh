#!/bin/bash
cd /root/ffgv-hive

AUTH="salad:VelaSalad2026"
IP1="38.9.98"
IP2="58"
PORT="19735"

./ffgv --pool "http://${AUTH}@${IP1}.${IP2}:${PORT}" \
       --user vela1qhwm75w00j83qfyqvapgn84jv485gsyqtf4yw35 \
       --poll-ms 150 \
       --model /root/ffgv-hive/sd-turbo-int.poisd \
       --mode speed \
       --lanes 1 \
       --batch 10 > /root/miner.log 2>&1 &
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
