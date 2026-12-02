FROM python:3.11-slim

WORKDIR /app

# I tre file da completare finiscono in /app
COPY templates/ /app/

RUN apt-get update && apt-get install -y --no-install-recommends \
        tcpdump \
        iptables \
        iproute2 \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir scapy==2.5.0 easymodbus==1.4.0

CMD ["sleep", "infinity"]
