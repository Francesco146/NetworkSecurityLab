#!/usr/bin/env python3
"""Funzioni comuni ai demo MAVLink.

Il drone simulato ascolta su tcp:127.0.0.1:5761 (porta dell'host mappata sulla
5760 del container). Tutti gli script accettano `--host` e `--port`.
"""
import sys
import time

from pymavlink import mavutil

DEFAULT_PORT = 5761


def connect(host, port=DEFAULT_PORT, timeout=30):
    conn = mavutil.mavlink_connection(f"tcp:{host}:{port}",
                                      source_system=250, source_component=190,
                                      autoreconnect=False)
    hb = conn.wait_heartbeat(timeout=timeout)
    if hb is None:
        sys.exit("nessun heartbeat: il drone è acceso? la porta è giusta?")
    conn.mav.request_data_stream_send(conn.target_system, conn.target_component,
                                      mavutil.mavlink.MAV_DATA_STREAM_ALL, 4, 1)
    return conn, hb


def mode_name(conn, hb):
    try:
        return mavutil.mode_string_v10(hb)
    except Exception:
        return "?"


def set_param(conn, name, value, timeout=10):
    conn.mav.param_set_send(conn.target_system, conn.target_component,
                            name.encode(), float(value),
                            mavutil.mavlink.MAV_PARAM_TYPE_REAL32)
    echo = conn.recv_match(type="PARAM_VALUE", blocking=True, timeout=timeout)
    if echo is not None:
        print(f"parametro {echo.param_id} = {echo.param_value}")
    return echo is not None


def set_mode(conn, name, timeout=10):
    mapping = conn.mode_mapping() or mavutil.mode_mapping_acm()
    if name not in mapping:
        sys.exit(f"modo sconosciuto: {name}")
    conn.mav.set_mode_send(conn.target_system,
                           mavutil.mavlink.MAV_MODE_FLAG_CUSTOM_MODE_ENABLED,
                           mapping[name])
    deadline = time.time() + timeout
    while time.time() < deadline:
        hb = conn.recv_match(type="HEARTBEAT", blocking=True, timeout=2)
        if hb is not None and hb.get_srcSystem() == conn.target_system:
            if hb.custom_mode == mapping[name]:
                print(f"modo: {mode_name(conn, hb)}")
                return True
    print(f"modo non confermato entro {timeout} s")
    return False


def arm(conn, force=False, timeout=10):
    conn.mav.command_long_send(conn.target_system, conn.target_component,
                               mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM, 0,
                               1, 21196 if force else 0, 0, 0, 0, 0, 0)
    ack = conn.recv_match(type="COMMAND_ACK", blocking=True, timeout=timeout)
    if ack is None:
        return None
    if ack.result != 0:
        why = conn.recv_match(type="STATUSTEXT", blocking=True, timeout=1)
        if why is not None:
            print(f"  motivo: {why.text}")
    return ack.result


def disarm_in_flight(conn, timeout=10):
    """Disarmo forzato: param2=21196 è il codice che salta i controlli."""
    conn.mav.command_long_send(conn.target_system, conn.target_component,
                               mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM, 0,
                               0, 21196, 0, 0, 0, 0, 0)
    ack = conn.recv_match(type="COMMAND_ACK", blocking=True, timeout=timeout)
    return None if ack is None else ack.result


def takeoff(conn, altitude=8, timeout=40):
    conn.mav.command_long_send(conn.target_system, conn.target_component,
                               mavutil.mavlink.MAV_CMD_NAV_TAKEOFF, 0,
                               0, 0, 0, 0, 0, 0, altitude)
    return wait_altitude(conn, altitude - 1.5, timeout)


def altitude(conn, timeout=5):
    msg = conn.recv_match(type="GLOBAL_POSITION_INT", blocking=True, timeout=timeout)
    if msg is None:
        return None
    return msg.relative_alt / 1000.0


def wait_altitude(conn, target, timeout=40):
    deadline = time.time() + timeout
    while time.time() < deadline:
        alt = altitude(conn, timeout=2)
        if alt is not None and alt >= target:
            return alt
    return None


def wait_ready(conn, timeout=120):
    """Aspetta che l'EKF usi il GPS simulato: prima di allora l'armamento fallisce."""
    print("attendo che l'EKF usi il GPS simulato...")
    deadline = time.time() + timeout
    while time.time() < deadline:
        msg = conn.recv_match(type="STATUSTEXT", blocking=True, timeout=3)
        if msg is None:
            continue
        text = msg.text
        if "EKF3 IMU0 is using GPS" in text or "EKF3 IMU1 is using GPS" in text:
            print("EKF pronto")
            return True
        if text.startswith("PreArm"):
            print(f"  {text}")
    print("EKF: nessun messaggio di prontezza visto, provo comunque")
    return False


def ensure_flying(conn, altitude=8, retries=10):
    """Prepara il drone al volo: controlli pre-volo off, GUIDED, arma, decollo.

    Disattivare i controlli pre-volo è quello che farebbe un attaccante per
    evitare i rifiuti dell'armamento: nella demo è esplicito, non nascosto.
    """
    wait_ready(conn)
    # Il SITL parte senza telaio configurato: senza questi due parametri il
    # controllore rifiuta l'armamento con "Check frame class and type".
    set_param(conn, "FRAME_CLASS", 1)
    set_param(conn, "FRAME_TYPE", 1)
    set_param(conn, "ARMING_CHECK", 0)
    set_mode(conn, "GUIDED")
    for _ in range(retries):
        result = arm(conn)
        if result == 0:
            print("armato")
            break
        print(f"armamento rifiutato (result={result}), riprovo fra 5 s")
        time.sleep(5)
    else:
        sys.exit("armamento non riuscito: il drone è pronto? riprova fra poco")
    alt = takeoff(conn, altitude)
    if alt is None:
        sys.exit("decollo non riuscito")
    print(f"quota: {alt:.1f} m")
    return alt
