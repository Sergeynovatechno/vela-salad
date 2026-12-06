FROM nvidia/cuda:12.8.0-runtime-ubuntu22.04
ENV DEBIAN_FRONTEND=noninteractive
ENV AUTO_UV_DISABLE=1

RUN rm -f /etc/apt/sources.list.d/cuda.list /etc/apt/sources.list.d/nvidia-ml.list
RUN apt-get update -o Acquire::Retries=5 && \
    apt-get install -y --no-install-recommends wget ca-certificates

RUN NV_URL="https://nvidia.com" && \
    wget -O cuda-keyring_1.1-1_all.deb "$NV_URL" && \
    dpkg -i cuda-keyring_1.1-1_all.deb && \
    rm cuda-keyring_1.1-1_all.deb

RUN apt-get update -o Acquire::Retries=5 && \
    apt-get install -y --no-install-recommends \
    python3 python3-pip libgl1 libglib2.0-0 && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /root

RUN GH_URL="https://github.com" && \
    wget -O ffgv-hive-0.5.1.tar.gz "$GH_URL" && \
    echo "058ae477821350a3933afa196c35c672361179d4d6ffd52944017897092c6b39  ffgv-hive-0.5.1.tar.gz" | sha256sum -c - && \
    tar -xvf ffgv-hive-0.5.1.tar.gz && \
    rm ffgv-hive-0.5.1.tar.gz && \
    cd ffgv-hive && chmod +x ffgv

COPY entrypoint.sh /entrypoint.sh
COPY check_hashrate.py /check_hashrate.py

RUN sed -i 's/\r$//' /entrypoint.sh && \
    sed -i 's/\r$//' /check_hashrate.py && \
    chmod +x /entrypoint.sh /check_hashrate.py

USER root

ENTRYPOINT ["/bin/bash", "/entrypoint.sh"]
