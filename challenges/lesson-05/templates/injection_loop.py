#!/usr/bin/env python3
"""Esercizio 3 — martellare il PLC (da completare).

Obiettivo: impedire all'operatore di ripristinare l'impianto scrivendo più
spesso di lui.

Uso:
    python3 /app/injection_loop.py --host plc --port 502 --interval 0.1

Poi, mentre gira, prova a riportare le coil a posto (run state ON, override
OFF) e guarda chi vince.

Suggerimenti:
- EasyModbus: `from easymodbus.modbusClient import ModbusClient`;
- `write_single_coil(6, False)` ferma la pompa (run state);
- `write_single_coil(7, True)` forza il bruciatore (override);
- due scritture ogni `--interval` secondi, in un while True.
"""

import argparse
import time

from easymodbus.modbusClient import ModbusClient


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="plc")
    ap.add_argument("--port", type=int, default=502)
    ap.add_argument("--interval", type=float, default=0.1)
    args = ap.parse_args()

    # TODO:
    # 1. collega il client e verifica con una lettura
    # 2. in un while True: scrivi coil 6 = False, coil 7 = True
    # 3. ogni 50 cicli stampa un contatore
    # 4. gestisci Ctrl-C e chiudi il client
    raise NotImplementedError("completa i TODO")


if __name__ == "__main__":
    main()
