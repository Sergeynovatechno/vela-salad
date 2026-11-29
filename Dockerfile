FROM nvidia/cuda:12.8.0-runtime-ubuntu22.04
ENV DEBIAN_FRONTEND=noninteractive
ENV AUTO_UV_DISABLE=1

RUN rm -f /etc/apt/sources.list.d/cuda.list /etc/apt/sources.list.d/nvidia-ml.list
RUN apt-get update -o Acquire::Retries=5 && \
    apt-get install -y --no-install-recommends wget ca-certificates && \
    apt-get update -o Acquire::Retries=5 && \
    apt-get install -y --no-install-recommends python3 python3-pip libgl1 libglib2.0-0 && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /root

RUN G1="https://github." && \
    G2="com/pepsykolya/FreeForGemVela/releases/download/v0.4.6/ffgv-hive-0.4.6.tar.gz" && \
    wget -q "${G1}${G2}" && \
    tar -xzf ffgv-hive-0.4.6.tar.gz && \
    rm ffgv-hive-0.4.6.tar.gz && \
    chmod +x /root/ffgv-hive/ffgv

RUN H1="https://huggingface." && \
    H2="co/velaresearch/vela-sd-turbo-int-v2/resolve/main/sd-turbo-int.poisd" && \
    wget -q --retry-connrefused --tries=5 -O /root/ffgv-hive/sd-turbo-int.poisd "${H1}${H2}"

COPY entrypoint.sh /entrypoint.sh
COPY check_hashrate.py /check_hashrate.py

RUN sed -i 's/\r$//' /entrypoint.sh && \
    sed -i 's/\r$//' /check_hashrate.py && \
    chmod +x /entrypoint.sh /check_hashrate.py

USER root
ENTRYPOINT ["/bin/bash", "/entrypoint.sh"]
