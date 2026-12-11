# Riapertura dell'accesso remoto

**Domanda.** Il timer e' scaduto. Con le evidenze disponibili, riaprireste?

## Comandi

```bash
python3 analizza.py --input dati/sviluppo.json --check-input
python3 analizza.py --input dati/confronto.json --output risultati.json
python3 -m unittest discover -s test
```

## Dati

Record: `isolamento`; `stato_monitor` con `stato` in `compatibile`,
`non_compatibile`, `non_disponibile`; `lettura_aria` con `acquisito_ms` (quando e'
stata misurata) e `t_ms` (quando e' disponibile); `display` come contesto.
`parametri`: `timer_ms`, `eta_massima_lettura_ms`, `soglia_aria_c`,
`soglia_prodotto_c`, `eta_massima_riferimento_ms`.

Regole: estremi di finestra, eta' massima e soglie superiori sono inclusivi. Lo
stato del monitor vale dal suo arrivo fino all'aggiornamento successivo. A ogni
istante di decisione si usa la lettura post-isolamento con acquisizione piu'
recente tra quelle disponibili; i pari tempo si risolvono con `ordine`.

`riferimenti/sviluppo.json` (e `confronto.json`) contengono
`prodotto_riferimento` per episodio: serve alla valutazione termica successiva,
non alla decisione.

## Da fare

Calcolare la riapertura a timer e il primo istante con stato compatibile e
lettura recente entro soglia; riportare il motivo dell'attesa; valutare a
posteriori con il riferimento del prodotto. Unita': un episodio per politica.

## Episodi per iniziare

`E0001` (traiettoria con riapertura), `E0002` (attesa). Cercate un episodio con
`non_disponibile` e uno in cui la lettura e' vecchia.

## Output

`episodio_id`, `politica`, `decisione_ms`, `durata_isolamento_ms`, `motivo`,
`record_id`, `valutazione_termica`.
