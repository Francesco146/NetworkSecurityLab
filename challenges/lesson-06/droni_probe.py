#!/usr/bin/env python3
"""Tre comandi MAVLink per il laboratorio Droni.

Serve `pymavlink`:  pip install pymavlink

    python3 droni_probe.py --ip 192.168.1.23 status
    python3 droni_probe.py --ip 192.168.1.23 param SIM_SPEEDUP 1
    python3 droni_probe.py --ip 192.168.1.23 arm
    python3 droni_probe.py --ip 192.168.1.23 disarm

Ogni comando stampa anche a che livello della scala A0–A3 corrisponde quello
che ha visto: tentativo, risposta, accettazione, stato.
"""
import argparse
import sys

try:
    from pymavlink import mavutil
except ImportError:
    sys.exit("manca pymavlink: pip install pymavlink")

RESULTS = {0: "accepted", 1: "temporarily rejected", 2: "denied",
           3: "unsupported", 4: "failed", 5: "in progress", 6: "cancelled"}


def connect(ip, port):
    conn = mavutil.mavlink_connection(f"tcp:{ip}:{port}",
                                      source_system=250, source_component=190,
                                      autoreconnect=False)
    hb = conn.wait_heartbeat(timeout=30)
    if hb is None:
        sys.exit("nessun heartbeat: controllate l'IP, la porta 5760 e che il drone sia acceso")
    conn.mav.request_data_stream_send(conn.target_system, conn.target_component,
                                      mavutil.mavlink.MAV_DATA_STREAM_ALL, 4, 1)
    return conn, hb


def armed(hb):
    return bool(hb.base_mode & mavutil.mavlink.MAV_MODE_FLAG_SAFETY_ARMED)


def mode(conn, hb):
    try:
        return mavutil.mode_string_v10(hb)
    except Exception:
        return "?"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Probe MAVLink del laboratorio")
    ap.add_argument("--ip", required=True, help="IP del portatile del docente")
    ap.add_argument("--port", type=int, default=5760)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status", help="heartbeat, modo, stato di armamento")
    p = sub.add_parser("param", help="scrive un parametro e aspetta l'eco")
    p.add_argument("name")
    p.add_argument("value", type=float)
    for action in ("arm", "disarm"):
        sub.add_parser(action)

    args = ap.parse_args(argv)
    conn, hb = connect(args.ip, args.port)

    if args.cmd == "status":
        print(f"heartbeat: sysid={conn.target_system} compid={conn.target_component} "
              f"modo={mode(conn, hb)} armato={'sì' if armed(hb) else 'no'}")
        return 0

    if args.cmd == "param":
        conn.mav.param_set_send(conn.target_system, conn.target_component,
                                args.name.encode(), float(args.value),
                                mavutil.mavlink.MAV_PARAM_TYPE_REAL32)
        print(f"A0 tentativo: PARAM_SET {args.name} = {args.value}")
        echo = conn.recv_match(type="PARAM_VALUE", blocking=True, timeout=10)
        if echo is None:
            print("A1: nessuna risposta entro 10 secondi")
            return 1
        print(f"A2 accettazione: {echo.param_id} = {echo.param_value}")
        return 0

    conn.mav.command_long_send(conn.target_system, conn.target_component,
                               mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM, 0,
                               1 if args.cmd == "arm" else 0, 0, 0, 0, 0, 0, 0)
    print(f"A0 tentativo: {args.cmd}")
    ack = conn.recv_match(type="COMMAND_ACK", blocking=True, timeout=10)
    if ack is None:
        print("A1: nessun COMMAND_ACK entro 10 secondi")
        return 1
    print(f"A1/A2 risposta: result={ack.result} ({RESULTS.get(ack.result, '?')})")
    for _ in range(10):
        msg = conn.recv_match(type="HEARTBEAT", blocking=True, timeout=2)
        if msg is not None and msg.get_srcSystem() == conn.target_system:
            print(f"A3 stato: armato={'sì' if armed(msg) else 'no'} modo={mode(conn, msg)}")
            return 0
    print("A3 stato: nessun cambio osservato")
    return 0


if __name__ == "__main__":
    sys.exit(main())
