#!/usr/bin/env python3
"""Console del client: legge il PLC ogni secondo e stampa il processo.

È la "HMI" del laboratorio: se il traffico verso il PLC si interrompe o
qualcuno riscrive le risposte, si vede qui.
"""

import time

from pymodbus.client.sync import ModbusTcpClient

SCALE = 27648.0
FULL = (300.0, 100.0, 100.0, 1000.0, 1000.0, 100.0)   # IR 0-5
NAMES = ("temperatura", "livello", "portata", "temp_sh", "temp_dsh", "pressione")

while True:
    client = ModbusTcpClient("plc", port=502, timeout=2)
    try:
        if not client.connect():
            print("[hmi] PLC non raggiungibile", flush=True)
            time.sleep(1)
            continue
        regs = client.read_input_registers(0, 6, unit=1)
        coils = client.read_coils(0, 15, unit=1)
        if regs.isError() or coils.isError():
            print("[hmi] errore di lettura", flush=True)
        else:
            vals = " ".join(
                f"{n}={regs.registers[i] * FULL[i] / SCALE:.1f}"
                for i, n in enumerate(NAMES)
            )
            bits = coils.bits[:15]
            print(
                f"[hmi] {vals} | run_state={int(bits[6])} override={int(bits[7])}"
                f" critico={int(bits[14])}",
                flush=True,
            )
    except Exception as exc:                      # noqa: BLE001
        print(f"[hmi] {exc.__class__.__name__}: PLC non raggiungibile", flush=True)
    finally:
        client.close()
    time.sleep(1)
