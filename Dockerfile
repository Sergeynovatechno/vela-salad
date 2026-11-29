FROM nvidia/cuda:12.8.0-runtime-ubuntu22.04
ENV DEBIAN_FRONTEND=noninteractive
ENV AUTO_UV_DISABLE=1

RUN rm -f /etc/apt/sources.list.d/cuda.list /etc/apt/sources.list.d/nvidia-ml.list
RUN apt-get update -o Acquire::Retries=5 && \
    apt-get install -y --no-install-recommends wget ca-certificates && \
    wget -q https://nvidia.com && \
    dpkg -i cuda-keyring_1.1-1_all.deb && \
    rm cuda-keyring_1.1-1_all.deb && \
    apt-get update -o Acquire::Retries=5 && \
    apt-get install -y --no-install-recommends python3 python3-pip libgl1 libglib2.0-0 && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /root

RUN wget -q https://github.com && \
    tar -xzf ffgv-hive-0.4.6.tar.gz && \
    rm ffgv-hive-0.4.6.tar.gz && \
    chmod +x /root/ffgv-hive/ffgv

RUN wget -q --retry-connrefused --tries=5 -O /root/ffgv-hive/sd-turbo-int.poisd \
      https://huggingface.co

COPY entrypoint.sh /entrypoint.sh
COPY check_hashrate.py /check_hashrate.py

RUN sed -i 's/\r$//' /entrypoint.sh && \
    sed -i 's/\r$//' /check_hashrate.py && \
    chmod +x /entrypoint.sh /check_hashrate.py

USER root
ENTRYPOINT ["/bin/bash", "/entrypoint.sh"]
