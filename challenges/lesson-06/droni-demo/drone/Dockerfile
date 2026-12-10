FROM debian:bookworm-slim

# ArduPilot SITL: un drone simulato che parla MAVLink su TCP.
# Il binario è x86_64: su Apple Silicon serve l'emulazione linux/amd64.
RUN apt-get update \
 && apt-get install -y --no-install-recommends curl ca-certificates \
 && rm -rf /var/lib/apt/lists/*

ARG ARDU_VER=stable-4.6.3
ADD --chmod=+x "https://firmware.ardupilot.org/Copter/${ARDU_VER}/SITL_x86_64_linux_gnu/arducopter" /arducopter

COPY defaults.parm /defaults.parm
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

EXPOSE 5760
ENTRYPOINT ["/entrypoint.sh"]
