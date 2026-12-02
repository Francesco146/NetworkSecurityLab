#!/usr/bin/env python3
"""Legge il PLC e stampa il processo in chiaro.

Uso (dentro il container l5-attacker):
    python3 /app/lettura.py

Non è un attacco: serve a vedere il valore vero, da confrontare con quello
che la console mostra quando è in mezzo il proxy.
"""

from easymodbus.modbusClient import ModbusClient

SCALE = 27648.0

plc = ModbusClient("plc", 502)
plc.connect()
ir = plc.read_inputregisters(0, 6)
hr = plc.read_holdingregisters(0, 2)
coils = plc.read_coils(0, 15)

print(
    f"temperatura {ir[0] * 300 / SCALE:.1f} C | "
    f"livello {ir[1] * 100 / SCALE:.1f} % | "
    f"portata {ir[2] * 100 / SCALE:.1f} t/h | "
    f"pressione {ir[5] * 100 / SCALE:.1f} bar"
)
print(f"setpoint {hr[0] * 100 / SCALE:.1f} bar | "
      f"soglia critico {hr[1] * 100 / SCALE:.1f} %")
print(f"run_state {bool(coils[6])} | override {bool(coils[7])} | "
      f"critico {bool(coils[14])}")
plc.close()
