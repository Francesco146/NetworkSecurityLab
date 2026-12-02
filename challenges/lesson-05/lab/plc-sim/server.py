"""HoneyICS2-lite — PLC Modbus per la lezione 4.

Un solo processo, tre unità Modbus:
  unit 1 = caldaia (HoneyICS2 semplificata)
  unit 3 = semaforo (esempio minimo, dal laboratorio 2025)

La caldaia è un modello a stati semplificato: non è la fisica completa di
HoneyICS2, ma conserva la mappa dei registri e la logica del PLC1.st.
Ogni scrittura Modbus esterna viene registrata in /logs/modbus.log: è il
lato "honeypot" del laboratorio.
"""

import json
import logging
import os
import threading
import time
from datetime import datetime, timezone

from pymodbus.datastore import (
    ModbusSequentialDataBlock,
    ModbusServerContext,
    ModbusSlaveContext,
)
from pymodbus.server.sync import StartTcpServer

LOG_PATH = os.environ.get("MODBUS_LOG", "/logs/modbus.log")
TICK = float(os.environ.get("TICK", "0.5"))
PLC_ID = os.environ.get("PLC_ID", "PLC1")
PROGRAM = os.environ.get("PROGRAM", "boiler")
PORT = int(os.environ.get("PORT", "502"))

SCALE = 27648.0
DEFAULT_SETPOINT = 65.0        # bar (HR 0)
DEFAULT_CRITICAL_LEVEL = 25.0  # % (HR 1)

logging.basicConfig(level=logging.WARNING)


def clamp(value, low, high):
    return max(low, min(high, value))


def to_raw(value, low, high):
    return int(round((value - low) * SCALE / (high - low)))


class LabSlaveContext(ModbusSlaveContext):
    """Slave context che registra le scritture esterne (function 5/6/15/16)."""

    def __init__(self, unit, log_path, name="", **kwargs):
        super().__init__(**kwargs)
        self.unit = unit
        self.name = name
        self.log_path = log_path
        self.log_writes = True
        self._lock = threading.Lock()

    def setValues(self, fx, address, values):
        if self.log_writes and fx in (5, 6, 15, 16):
            vals = list(values) if isinstance(values, (list, tuple)) else [values]
            event = {
                "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "plc": self.name,
                "unit": self.unit,
                "fc": fx,
                "addr": address,
                "values": [int(v) for v in vals],
            }
            with self._lock:
                try:
                    os.makedirs(os.path.dirname(self.log_path), exist_ok=True)
                    with open(self.log_path, "a", encoding="utf-8") as stream:
                        stream.write(json.dumps(event) + "\n")
                except OSError as error:
                    logging.warning("log non scritto: %s", error)
            print(
                f"[honeypot] {self.name} fc={fx} addr={address} values={vals}",
                flush=True,
            )
        return super().setValues(fx, address, values)


class Boiler:
    """Caldaia a vapore semplificata, con la logica di PLC1.st."""

    def __init__(self):
        self.level = 60.0       # %
        self.temp = 180.0       # °C
        self.pressure = 40.0    # bar
        self.flow = 30.0        # t/h
        self.flow_valve = False
        # Isteresi: senza banda morta la pompa e gli allarmi "battono"
        # esattamente sulla soglia (accendi/spegni ogni ciclo).
        self.pump_latch = True
        self.over_trip = False
        self.critical_trip = False

    def alarms(self, setpoint, threshold):
        """Allarmi calcolati con le soglie scritte nei holding register."""
        return {
            "steam_generating": self.pressure >= setpoint,
            "low_level": threshold < self.level <= threshold + 15.0,
            "level_over_limit": self.over_trip,
            "level_safe": self.level >= 70.0,
            "steam_steady": self.flow >= 45.0,
            "steam_over_limit": self.flow >= 100.0,
            "critical_level": self.critical_trip,
        }

    def step(self, run_state, override, setpoint=DEFAULT_SETPOINT,
             threshold=DEFAULT_CRITICAL_LEVEL):
        # --- isteresi: banda morta per pompa e allarmi ---
        if self.level >= 85.0:
            self.pump_latch = False          # troppa acqua: ferma la pompa
        elif self.level <= 78.0:
            self.pump_latch = True           # livello basso: riparte

        if self.level >= 90.0:
            self.over_trip = True            # scatta il limite
        elif self.level <= 86.0:
            self.over_trip = False           # rientra solo sotto 86

        if self.level <= threshold:
            self.critical_trip = True
        elif self.level >= threshold + 5.0:
            self.critical_trip = False

        before = self.alarms(setpoint, threshold)

        pump = run_state and self.pump_latch and not before["level_over_limit"]
        if before["low_level"] and pump:
            self.flow_valve = True
        if before["level_safe"] or not pump:
            self.flow_valve = False

        # override manutenzione: forza il bruciatore anche oltre l'interblocco
        heater = override or (
            pump
            and not before["critical_level"]
            and self.pressure < setpoint + 10.0   # insegue il setpoint (HR 0)
        )
        outlet = (
            not before["steam_over_limit"]
            and before["steam_generating"]
            and pump
        )
        superheater = before["steam_steady"] and outlet
        desuperheater = superheater

        # Fisica semplificata: il livello dipende da pompa, valvola e vapore.
        if pump:
            self.level += 1.5 * TICK
        if self.flow_valve:
            self.level += 0.5 * TICK
        self.level -= 0.8 * TICK
        if heater:
            self.level -= 0.8 * TICK
        self.level = clamp(self.level, 0.0, 100.0)

        if heater:
            self.temp += 1.2 * TICK
        else:
            self.temp -= 0.5 * TICK
        self.temp = clamp(self.temp, 25.0, 320.0)

        target = max(0.0, self.temp - 100.0) * 0.55 * (0.5 + self.level / 200.0)
        self.pressure += (target - self.pressure) * 0.15 * TICK
        self.pressure -= 0.3 * TICK

        if outlet and self.pressure > 2.0:
            target_flow = min(100.0, 20.0 + self.pressure * 0.5)
            self.flow += (target_flow - self.flow) * 0.3 * TICK
            self.pressure -= 1.2 * TICK
        else:
            self.flow *= 1.0 - 0.5 * TICK

        self.pressure = clamp(self.pressure, 0.0, 120.0)
        self.flow = clamp(self.flow, 0.0, 110.0)

        after = self.alarms(setpoint, threshold)
        outputs = [pump, self.flow_valve, heater, outlet, superheater, desuperheater]
        alarm_coils = [
            after["steam_generating"],
            after["low_level"],
            after["level_over_limit"],
            after["level_safe"],
            after["steam_steady"],
            after["steam_over_limit"],
            after["critical_level"],
        ]
        registers = [
            to_raw(self.temp, 0.0, 300.0),
            to_raw(self.level, 0.0, 100.0),
            to_raw(self.flow, 0.0, 100.0),
            to_raw(self.temp + 40.0, 0.0, 1000.0),
            to_raw(self.temp + 20.0, 0.0, 1000.0),
            to_raw(self.pressure, 0.0, 100.0),
        ]
        return outputs, alarm_coils, registers


class Semaforo:
    """Semaforo del laboratorio 2025: contatore e tre luci."""

    def __init__(self):
        self.counter = 0

    def step(self):
        self.counter = (self.counter + 1) % 1000
        red = self.counter < 400
        yellow = 400 <= self.counter < 500
        green = 500 <= self.counter < 1000
        return [red, yellow, green], [self.counter]


def make_context(name):
    return LabSlaveContext(
        unit=1,
        name=name,
        log_path=LOG_PATH,
        co=ModbusSequentialDataBlock(0, [0] * 100),
        di=ModbusSequentialDataBlock(0, [0] * 100),
        hr=ModbusSequentialDataBlock(0, [0] * 100),
        ir=ModbusSequentialDataBlock(0, [0] * 100),
        zero_mode=True,
    )


def run_boiler(ctx):
    boiler = Boiler()

    # HR 0 = setpoint di pressione (bar), HR 1 = soglia critica di livello (%)
    ctx.log_writes = False
    ctx.setValues(6, 0, [to_raw(DEFAULT_SETPOINT, 0.0, 100.0),
                         to_raw(DEFAULT_CRITICAL_LEVEL, 0.0, 100.0)])
    ctx.log_writes = True

    while True:
        coils = ctx.getValues(1, 0, 8)
        run_state = bool(coils[6])
        override = bool(coils[7])

        hr = ctx.getValues(3, 0, 2)
        setpoint = clamp(hr[0] * 100.0 / SCALE, 0.0, 100.0)
        threshold = clamp(hr[1] * 100.0 / SCALE, 0.0, 100.0)

        outputs, alarms, registers = boiler.step(run_state, override, setpoint, threshold)

        ctx.log_writes = False
        ctx.setValues(15, 0, outputs)       # coil 0–5: attuatori
        ctx.setValues(15, 8, alarms)        # coil 8–14: allarmi
        ctx.setValues(4, 0, registers)      # IR 0–5: sensori
        ctx.log_writes = True

        time.sleep(TICK)


def run_semaforo(ctx):
    semaforo = Semaforo()
    while True:
        lights, counter = semaforo.step()
        ctx.log_writes = False
        ctx.setValues(15, 0, lights)
        ctx.setValues(4, 0, counter)
        ctx.log_writes = True
        time.sleep(TICK)


def main():
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
    ctx = make_context(PLC_ID)

    if PROGRAM == "semaforo":
        threading.Thread(target=run_semaforo, args=(ctx,), daemon=True).start()
    else:
        # All'avvio l'impianto è in marcia: run_state = 1 (coil 6).
        ctx.log_writes = False
        ctx.setValues(15, 6, [1])
        ctx.log_writes = True
        threading.Thread(target=run_boiler, args=(ctx,), daemon=True).start()

    print(f"[honeypot] {PLC_ID}/{PROGRAM} in ascolto su 0.0.0.0:{PORT}", flush=True)
    # single=False: il PLC risponde SOLO sulla sua unit id (1).
    # Così la scansione delle unit id ha un risultato vero: 1 risponde, le
    # altre no.
    StartTcpServer(
        context=ModbusServerContext(slaves={1: ctx}, single=False),
        address=("0.0.0.0", PORT),
    )


if __name__ == "__main__":
    main()
