#!/usr/bin/env python3
"""Portale della demo Droni — solo standard library.

Serve una pagina con lo stato del drone e i comandi da lanciare sul proprio PC.
Non è il portale Guacamole del laboratorio: qui non c'è un desktop remoto, solo
una pagina di stato e le istruzioni.
"""
import html
import json
import os
import socket
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

DRONE_HOST = os.environ.get("DRONE_HOST", "drone")
MAVLINK_PORT = int(os.environ.get("MAVLINK_PORT", "5760"))
LOCAL_PORT = int(os.environ.get("LOCAL_PORT", "5761"))
PORT = int(os.environ.get("PORT", "8080"))

PAGE = """<!doctype html>
<html lang="it"><head><meta charset="utf-8">
<title>Droni — demo in locale</title>
<style>
  :root {{ --blue:#1d4ed8; --muted:#475569; --line:#cbd5e1; --panel:#f8fafc; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; font:16px/1.5 "Helvetica Neue", Arial, sans-serif; color:#0f172a; background:#fff; }}
  header {{ background:var(--blue); color:#fff; padding:18px 24px; }}
  header h1 {{ margin:0; font-size:22px; }}
  header p {{ margin:4px 0 0; font-size:14px; opacity:.85; }}
  main {{ padding:22px 24px; display:grid; grid-template-columns: 1fr 1fr; gap:24px; }}
  h2 {{ font-size:14px; letter-spacing:.08em; text-transform:uppercase; color:var(--muted); margin:0 0 8px; }}
  .card {{ border:1.5px solid var(--line); border-radius:12px; background:var(--panel); padding:14px; margin-bottom:18px; }}
  pre {{ background:#0f172a; color:#e2e8f0; padding:12px; border-radius:10px; overflow:auto;
        font-family:Menlo, monospace; font-size:13px; margin:8px 0 0; }}
  code {{ background:#eef2f7; padding:1px 5px; border-radius:5px; font-size:14px; }}
  .ok {{ color:#15803d; font-weight:700; }} .ko {{ color:#b91c1c; font-weight:700; }}
  table {{ width:100%; border-collapse:collapse; font-size:14px; }}
  td {{ padding:5px 6px; border-bottom:1px solid var(--line); vertical-align:top; }}
  td.cmd {{ font-family:Menlo, monospace; font-size:12.5px; white-space:nowrap; }}
</style></head><body>
<header>
  <h1>Droni — demo in locale</h1>
  <p>Un drone simulato che parla MAVLink. Gira sul tuo PC, su 127.0.0.1.</p>
</header>
<main>
  <section>
    <h2>Stato</h2>
    <div class="card">Sonda MAVLink: {state}<br>Indirizzo: <code>tcp:127.0.0.1:{port}</code></div>
    <h2>Come si usa</h2>
    <div class="card">
      <p>Dalla cartella <code>droni-demo</code>, con il drone acceso:</p>
<pre>pip install pymavlink
python3 scripts/fleet_status.py
python3 scripts/demo_takeoff.py
python3 scripts/demo_crash.py
python3 scripts/demo_mode_hijack.py</pre>
      <p>Il drone è una simulazione: non c'è nessun veicolo vero e tutto resta su
      questo computer.</p>
    </div>
  </section>
  <section>
    <h2>Cosa fanno gli script</h2>
    <div class="card"><table>
      <tr><td class="cmd">fleet_status.py</td><td>legge sysid, modo, stato di armamento e quota</td></tr>
      <tr><td class="cmd">demo_takeoff.py</td><td>disattiva i controlli pre-volo, arma e porta il drone a 8 m</td></tr>
      <tr><td class="cmd">demo_crash.py</td><td>in volo, forza il disarmo: il drone cade</td></tr>
      <tr><td class="cmd">demo_mode_hijack.py</td><td>in volo, cambia modo in LAND: chiunque comanda il drone</td></tr>
    </table></div>
    <h2>Perché funziona</h2>
    <div class="card">
      <p>MAVLink non ha autenticazione: chi raggiunge la porta 5760 può armare,
      cambiare modo e disarmare. La firma MAVLink esiste, ma va attivata e
      verificata: è il tema del progetto sulle politiche di ammissione.</p>
    </div>
  </section>
</main>
</body></html>
"""


def drone_up():
    try:
        with socket.create_connection((DRONE_HOST, MAVLINK_PORT), timeout=1.5):
            return True
    except OSError:
        return False


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="text/html; charset=utf-8"):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/status":
            self._send(200, json.dumps({"drone": "up" if drone_up() else "down",
                                        "mavlink": f"127.0.0.1:{LOCAL_PORT}"}),
                       "application/json")
            return
        state = "<span class='ok'>in ascolto</span>" if drone_up() else "<span class='ko'>non raggiungibile</span>"
        self._send(200, PAGE.format(state=state, port=LOCAL_PORT))

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    print(f"portale su :{PORT} — drone {DRONE_HOST}:{MAVLINK_PORT}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
