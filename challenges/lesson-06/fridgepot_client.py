#!/usr/bin/env python3
"""Client minimo per il supervisore FridgePot del laboratorio.

Solo libreria standard: non serve installare niente.

    python3 fridgepot_client.py --ip 192.168.1.23 devices
    python3 fridgepot_client.py --ip 192.168.1.23 read
    python3 fridgepot_client.py --ip 192.168.1.23 write 1 0 2 4
    python3 fridgepot_client.py --ip 192.168.1.23 defrost 1
    python3 fridgepot_client.py --ip 192.168.1.23 login sbagliata
    python3 fridgepot_client.py --ip 192.168.1.23 alarms

Il supervisore parla XML su `http://IP:8080/html/xml.cgi`. Il login serve solo
per scrivere: letture e `devices` rispondono anche senza token.
"""
import argparse
import gzip
import sys
import urllib.request

USER = "Supervisor"
PASSWORD = "12345"


def send(url, xml, token=None):
    req = urllib.request.Request(url, data=xml.encode("utf-8"), method="POST")
    req.add_header("Content-Type", "text/xml")
    if token:
        req.add_header("AKSM-auth", token)
    with urllib.request.urlopen(req, timeout=10) as resp:
        body = resp.read()
    if body[:2] == b"\x1f\x8b":              # risposte grandi: gzip
        body = gzip.decompress(body)
    return body.decode("utf-8", "replace")


def login(url, password):
    resp = send(url, f'<cmd action="getauth" user="{USER}" password="{password}"/>')
    if "<session_token>" in resp:
        return resp.split("<session_token>")[1].split("<")[0], resp
    return None, resp


def main(argv=None):
    ap = argparse.ArgumentParser(description="Client FridgePot")
    ap.add_argument("--ip", required=True, help="IP del portatile del docente")
    ap.add_argument("--port", type=int, default=8080)
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("devices", help="i tre controller")
    sub.add_parser("alarms", help="allarmi attivi")
    sub.add_parser("read", help="legge node 1 cid 0 vid 2 (il differenziale)")

    p = sub.add_parser("write", help="scrive node cid vid valore")
    p.add_argument("node", type=int)
    p.add_argument("cid", type=int)
    p.add_argument("vid", type=int)
    p.add_argument("value", type=float)

    p = sub.add_parser("defrost", help="avvia lo sbrinamento su un controller")
    p.add_argument("node", type=int)

    p = sub.add_parser("login", help="prova una password")
    p.add_argument("password", nargs="?", default=PASSWORD)

    args = ap.parse_args(argv)
    url = f"http://{args.ip}:{args.port}/html/xml.cgi"

    if args.cmd == "devices":
        print(send(url, '<cmd action="read_devices" compress="0"/>'))
    elif args.cmd == "alarms":
        print(send(url, '<cmd action="alarm_summary"/>'))
    elif args.cmd == "read":
        print(send(url, '<cmd action="read_val"><val node="1" cid="0" vid="2"/></cmd>'))
    elif args.cmd == "login":
        token, resp = login(url, args.password)
        print(resp)
        return 0 if token else 1
    elif args.cmd in ("write", "defrost"):
        token, resp = login(url, PASSWORD)
        if token is None:
            print(resp)
            print("login rifiutato: l'IP è bloccato, aspettate 30 secondi", file=sys.stderr)
            return 1
        if args.cmd == "write":
            xml = (f'<cmd action="write_val"><val node="{args.node}" cid="{args.cid}" '
                   f'vid="{args.vid}" set="{args.value}"/></cmd>')
        else:
            xml = f'<cmd action="set_defrost" node="{args.node}" operation="1"/>'
        print(send(url, xml, token))
    return 0


if __name__ == "__main__":
    sys.exit(main())
