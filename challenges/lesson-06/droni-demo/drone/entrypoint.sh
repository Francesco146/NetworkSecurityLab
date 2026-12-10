#!/bin/bash
# SITL ArduCopter con un solo link MAVLink, in ascolto su tcp:5760.
# --wipe azzera lo stato a ogni avvio: la demo parte sempre dallo stesso punto.
set -euo pipefail

SPEEDUP="${SPEEDUP:-1}"
HOME_POS="${HOME_POS:--35.363261,149.165230,584,353}"
SYSID="${SYSID:-1}"

mkdir -p /run/sitl
cd /run/sitl

echo "[drone] SYSID=${SYSID} speedup=${SPEEDUP} — MAVLink su tcp:5760" >&2
exec /arducopter \
    --model quad \
    --home "${HOME_POS}" \
    --sysid "${SYSID}" \
    --speedup "${SPEEDUP}" \
    --defaults /defaults.parm \
    --serial0=tcp:5760 \
    --wipe
