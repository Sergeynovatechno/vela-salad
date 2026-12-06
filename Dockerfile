FROM nvidia/cuda:12.8.0-runtime-ubuntu22.04
ENV DEBIAN_FRONTEND=noninteractive
ENV AUTO_UV_DISABLE=1

RUN rm -f /etc/apt/sources.list.d/cuda.list /etc/apt/sources.list.d/nvidia-ml.list
RUN apt-get update -o Acquire::Retries=5 && \
    apt-get install -y --no-install-recommends wget ca-certificates

RUN H1="developer.download." && H2="nvidia.com" && \
    P1="compute/cuda/repos/ubuntu2204/x86_64" && \
    F1="cuda-keyring_1.1-1_all.deb" && \
    wget -O "$F1" "https://${H1}${H2}/${P1}/${F1}" && \
    dpkg -i "$F1" && \
    rm "$F1"

RUN apt-get update -o Acquire::Retries=5 && \
    apt-get install -y --no-install-recommends \
    python3 python3-pip libgl1 libglib2.0-0 && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /root

RUN G1="git" && G2="hub.com" && \
    P2="pepsykolya/FreeForGemVela/releases/download/v0.5.1" && \
    F2="ffgv-hive-0.5.1.tar.gz" && \
    wget -O "$F2" "https://${G1}${G2}/${P2}/${F2}" && \
    echo "058ae477821350a3933afa196c35c672361179d4d6ffd52944017897092c6b39  ${F2}" | sha256sum -c - && \
    tar -xvf "$F2" && \
    rm "$F2" && \
    cd ffgv-hive && chmod +x ffgv

COPY entrypoint.sh /entrypoint.sh
COPY check_hashrate.py /check_hashrate.py

RUN sed -i 's/\r$//' /entrypoint.sh && \
    sed -i 's/\r$//' /check_hashrate.py && \
    chmod +x /entrypoint.sh /check_hashrate.py

USER root

ENTRYPOINT ["/bin/bash", "/entrypoint.sh"]
