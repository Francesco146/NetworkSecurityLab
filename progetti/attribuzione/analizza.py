#!/usr/bin/env python3
"""Legge un file di episodi, controlla il formato e prepara l'analisi.

    python3 analizza.py --input dati/sviluppo.json --check-input
    python3 analizza.py --input dati/confronto.json --output risultati.json
"""
import argparse
import json
import sys


def leggi(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def valida(doc, progetto):
    if doc.get("versione_schema") != 1:
        raise ValueError("versione_schema diversa da 1")
    if doc.get("progetto") != progetto:
        raise ValueError(f"progetto atteso {progetto}, trovato {doc.get('progetto')}")
    if not isinstance(doc.get("parametri"), dict):
        raise ValueError("parametri mancanti")
    visti = set()
    for ep in doc.get("episodi", []):
        eid = ep.get("id")
        if not eid or eid in visti:
            raise ValueError(f"id episodio mancante o duplicato: {eid}")
        visti.add(eid)
        fin = ep["finestra"]
        if fin["inizio_ms"] > fin["fine_ms"]:
            raise ValueError(f"{eid}: finestra invertita")
        ordine = []
        for r in ep.get("record", []):
            if r["t_ms"] < fin["inizio_ms"] or r["t_ms"] > fin["fine_ms"]:
                raise ValueError(f"{eid}/{r['id']}: t_ms fuori finestra")
            ordine.append((r["t_ms"], r["ordine"]))
        if ordine != sorted(ordine):
            raise ValueError(f"{eid}: record non ordinati per (t_ms, ordine)")
    return doc


def analizza(doc):
    """Punto di ingresso da completare: restituisce una lista di risultati."""
    raise NotImplementedError(
        "analizza() non e' ancora implementata: scrivete le regole del progetto "
        "e restituite una lista di risultati con episodio, unita', esito e record."
    )


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--check-input", action="store_true")
    ap.add_argument("--output")
    args = ap.parse_args(argv)

    doc = leggi(args.input)
    valida(doc, 'attribuzione')
    print(f"{len(doc['episodi'])} episodi, "
          f"{sum(len(e['record']) for e in doc['episodi'])} record: formato ok")
    if args.check_input:
        return 0
    risultati = analizza(doc)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            json.dump({"progetto": 'attribuzione', "risultati": risultati}, fh,
                      ensure_ascii=False, indent=1)
            fh.write("\n")
        print(f"scritti {len(risultati)} risultati in {args.output}")
    else:
        print(json.dumps(risultati[:5], ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
