#!/usr/bin/env python3
"""Porta il drone a 8 metri: controlli pre-volo off, GUIDED, arma, decollo.

    python3 scripts/demo_takeoff.py

Disattivare i controlli pre-volo è quello che farebbe un attaccante per evitare
i rifiuti dell'armamento. Qui è dichiarato, non nascosto: serve a far vedere
quanto poco costa comandare il drone.
"""
import argparse

from mav_common import connect, ensure_flying, mode_name, set_param

ARMED = 128


def main():
    ap = argparse.ArgumentParser(description="Decollo del drone")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=5761)
    ap.add_argument("--altitude", type=float, default=8)
    args = ap.parse_args()

    conn, hb = connect(args.host, args.port)
    print(f"prima: modo={mode_name(conn, hb)} armato={'sì' if hb.base_mode & ARMED else 'no'}")
    if args.altitude <= 0:
        set_param(conn, "ARMING_CHECK", 0)
        return
    ensure_flying(conn, args.altitude)
    hb = conn.recv_match(type="HEARTBEAT", blocking=True, timeout=3)
    if hb is not None:
        print(f"adesso: modo={mode_name(conn, hb)} armato="
              f"{'sì' if hb.base_mode & ARMED else 'no'}")


if __name__ == "__main__":
    main()
