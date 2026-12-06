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

# Вшиваем обе модели PoI v4 прямо в образ (0 секунд скачивания на картах!)
RUN cd /root/ffgv-hive && \
    M1_H="hugging" && M1_D="face.co" && \
    M1_P="valereseach/vela-sd-turbo-int-v2/resolve/main/sd-turbo-int.poisd" && \
    wget -O sd-turbo-int.poisd "https://${M1_H}${M1_D}/${M1_P}" && \
    M2_H="vela.supr" && M2_D="nova.cc" && \
    wget -O sd-turbo-int.vir "https://${M2_H}${M2_D}/dl/sd-turbo-int.vir" && \
    echo "80c548386b613378cd6377319e28c38e8881487551ea6606611ed189381ddf17  sd-turbo-int.vir" | sha256sum -c -

COPY entrypoint.sh /entrypoint.sh
COPY check_hashrate.py /check_hashrate.py

RUN sed -i 's/\r$//' /entrypoint.sh && \
    sed -i 's/\r$//' /check_hashrate.py && \
    chmod +x /entrypoint.sh /check_hashrate.py

USER root

ENTRYPOINT ["/bin/bash", "/entrypoint.sh"]
