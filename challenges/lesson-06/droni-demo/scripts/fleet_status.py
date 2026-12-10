#!/usr/bin/env python3
"""Legge lo stato del drone simulato e lo stampa in una riga.

    python3 scripts/fleet_status.py
    python3 scripts/fleet_status.py --host 127.0.0.1 --port 5761
"""
import argparse

from mav_common import altitude, connect, mode_name

ARMED = 128


def main():
    ap = argparse.ArgumentParser(description="Stato del drone")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=5761)
    args = ap.parse_args()

    conn, hb = connect(args.host, args.port)
    armed = bool(hb.base_mode & ARMED)
    alt = altitude(conn)
    quota = f"{alt:.1f} m" if alt is not None else "?"
    print(f"sysid={conn.target_system} compid={conn.target_component} "
          f"modo={mode_name(conn, hb)} armato={'sì' if armed else 'no'} quota={quota}")


if __name__ == "__main__":
    main()
