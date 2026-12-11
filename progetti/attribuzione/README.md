# Attribuzione dei flussi alle sessioni

**Domanda.** Quale sessione fareste esaminare per risalire all'origine di un flusso?

## Comandi

```bash
python3 analizza.py --input dati/sviluppo.json --check-input
python3 analizza.py --input dati/confronto.json --output risultati.json
python3 -m unittest discover -s test
```

## Dati

Cinque tipi di record: `sessione` (`sessione_id`, `host_id`, `inizio_ms`, `fine_ms`,
`trasporto_id`), `connessione_interna` (`trasporto_id`, `host_id`,
`processo_sessione_id`), `processo` (`host_id`, `processo_id`, `padre_id`),
`apertura_flusso` (`host_id`, `processo_id`, `tupla5`), `flusso_zeek` (`host_id`,
`flusso_id`, `tupla5`). La 5-tupla e' `[src, sport, dst, dport, proto]`.
`parametri`: `finestra_baseline_ms` (2000) e `finestra_apertura_ms` (1000).

Regole: per la baseline si abbina il flusso alla sessione sullo stesso host entro
la finestra; per la catena si segue sessione -> connessione -> processo -> padre ->
apertura, e l'apertura si abbina al flusso se la 5-tupla coincide e il tempo e'
entro `finestra_apertura_ms`. I pari tempo si risolvono con `ordine`.

`riferimenti/*.json`: per ogni flusso, `sessione_id` e `origine` (`certa` o
`incerta`). Servono a contare copertura ed errori.

## Da fare

Confrontare la regola semplice con la catena; riportare copertura, casi incerti e
gli anelli mancanti. Il risultato e' una sessione, non una persona.

## Episodi per iniziare

`E0001` (catena completa), `E0002` (anello mancante).

## Output

`episodio_id`, `flusso_id`, `metodo`, `esito` (`attribuito`, `incerto`),
`candidati`, `motivo`, `record_id`.
