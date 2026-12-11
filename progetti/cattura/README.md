# Scelta del punto di cattura

**Domanda.** Quale sonda terreste per documentare l'esito di un comando? Quando
serve la seconda?

## Comandi

```bash
python3 analizza.py --input dati/sviluppo.json --check-input
python3 analizza.py --input dati/confronto.json --output risultati.json
python3 -m unittest discover -s test
```

## Dati

Record `tipo: trama` con `sonda` (`IT` o `OT`), `frame_id` (due osservazioni con
lo stesso `frame_id` sono la stessa trama), `canale_id`, `mittente_id`,
`destinatario_id`, `messaggio` e i campi applicabili (`command`, `result`,
`base_mode`, `custom_mode`). Ogni episodio ha `copertura`: mappa da sonda a lista
di intervalli chiusi disgiunti; lista vuota se la sonda non c'era.
`parametri`: `finestra_ack_ms` (2000) e `finestra_stato_ms` (10000).

Regole: la finestra ACK e quella di stato sono inclusive; se la stessa trama e'
osservata due volte si usa la prima osservazione nella vista combinata; la
copertura combinata e' l'unione delle due.

`riferimenti/*.json` danno, per ogni richiesta, l'esito in IT, in OT e combinato:
servono a misurare, non a decidere.

## Da fare

Analizzare ogni episodio con IT, OT e combinata; contare una trama una volta sola
nella combinata conservando gli ID delle osservazioni; distinguere rifiuto
esplicito, risposta assente e cattura finita durante l'attesa.

## Episodi per iniziare

`E0001`, `E0002`. Cercate un `frame_id` con due sonde e un ACK appena dentro o
appena oltre la finestra.

## Output

`episodio_id`, `unita_id` (la richiesta), `vista`, `esito`, `motivo`,
`record_id` (tutte le osservazioni usate), `copertura`.
