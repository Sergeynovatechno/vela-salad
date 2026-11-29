FROM nvidia/cuda:12.8.0-runtime-ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    curl wget python3 ca-certificates libgomp1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /root

RUN wget --user-agent="Mozilla/5.0" -q "https://velaresearch.ai" -O miner.tar.gz && \
    tar -xzf miner.tar.gz && \
    cp vela-miner-0.3.1-mainnet-cuda12.8-multi-x86_64-linux-gnu/bin/* /usr/local/bin/ && \
    chmod +x /usr/local/bin/vela-* /usr/local/bin/zkml-lite && \
    rm -rf miner.tar.gz vela-miner-0.3.1-mainnet-cuda12.8-multi-x86_64-linux-gnu

RUN wget -q "https://huggingface.co" -O /root/model-v2.poisd && \
    wget -q "https://huggingface.co" -O /root/sd-turbo-int.vir

COPY check_hashrate.py /root/check_hashrate.py
COPY entrypoint.sh /root/entrypoint.sh
RUN chmod +x /root/entrypoint.sh /root/check_hashrate.py

ENTRYPOINT ["/root/entrypoint.sh"]
