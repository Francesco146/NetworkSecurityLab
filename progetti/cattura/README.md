# Scelta del punto di cattura

**Domanda.** Quale sonda terreste per documentare l'esito di un comando? Quando serve la seconda?

## Comandi

```bash
python3 analizza.py --input dati/sviluppo.json --check-input
python3 analizza.py --input dati/confronto.json --output risultati.json
python3 -m unittest discover -s test
```

## Cosa sono i file di questa cartella

| File | Cosa contiene |
| --- | --- |
| `dati/sviluppo.json` | gli episodi con cui sviluppare e provare le regole |
| `dati/confronto.json` | episodi nuovi, stessa forma, per misurare le regole una volta fissate |
| `riferimenti/sviluppo.json` | l'esito corretto degli episodi di sviluppo |
| `riferimenti/confronto.json` | l'esito corretto degli episodi di confronto |
| `analizza.py` | il programma iniziale: legge, controlla il formato e chiama `analizza()` |
| `test/test_input.py` | due test: il file si legge e rispetta il formato |

I dati sono **sintetici**: nessuna registrazione reale, nessuna persona o indirizzo
reale. Ogni episodio lo dichiara in `origine_dati` (`didattico_sintetico`).

## La forma dei file JSON

```json
{
  "versione_schema": 1,
  "progetto": "cattura",
  "parametri": { "..." : "..." },
  "episodi": [ { "..." : "..." } ]
}
```

- `versione_schema`: sempre `1`.
- `progetto`: il nome del pacchetto.
- `parametri`: le impostazioni comuni del progetto, uguali per tutti gli episodi.
- `episodi`: la lista dei casi.

### Un episodio

```json
{
  "id": "E0001",
  "origine_dati": "didattico_sintetico",
  "finestra": {"inizio_ms": 0, "fine_ms": 120000},
  "record": [ "..." ]
}
```

- `id`: identificativo del caso, unico nel file. È quello che citate nei risultati.
- `origine_dati`: da dove viene il caso. In questi file è sempre
  `didattico_sintetico`.
- `finestra`: inizio e fine dell'osservazione, in millisecondi. I record cadono
  dentro questa finestra.
- `record`: gli eventi del caso, già ordinati per `t_ms` e poi `ordine`.

### Un record

Ogni record ha sempre quattro campi:

| Campo | Significato |
| --- | --- |
| `id` | unico nell'episodio: è il record da citare in una conclusione |
| `tipo` | che evento è (i tipi sono elencati sotto) |
| `t_ms` | istante in millisecondi dall'inizio dell'episodio |
| `ordine` | risolve i pari tempo: a parità di `t_ms` viene prima chi ha `ordine` minore |

Il tempo è in millisecondi: 1000 = un secondo. Gli identificativi (`origine_id`,
`account_id`, `sessione_id`, `host_id`, `mittente_id`, ...) sono **pseudonimi
stabili dentro il caso**: lo stesso valore indica lo stesso soggetto.

### I file di riferimento

I file in `riferimenti/` hanno la stessa forma dei dati, con una differenza:
`episodi` è un **oggetto** con chiave l'id dell'episodio, non una lista.

```json
{
  "versione_schema": 1,
  "progetto": "cattura",
  "episodi": {
    "E0001": { "..." : "..." }
  }
}
```

Dicono l'esito corretto di ogni caso. **Non sono un input delle regole**: il
programma deve decidere leggendo solo `dati/*.json`. Servono dopo, per contare
quanti esiti sono giusti e quanti restano incerti.

## I dati di questo progetto

Due sonde di rete (IT e OT) osservano lo stesso traffico MAVLink tra una
ground control station (`gcs-01`) e un drone (`drone-01`). Una richiesta può
passare davanti a entrambe le sonde, la risposta di accettazione può essere
visibile da una sola, il cambio di stato può arrivare dopo.

| Campo | Significato |
| --- | --- |
| `sonda` | `IT` o `OT`: quale sonda ha visto la trama |
| `frame_id` | identificativo della trama; due osservazioni con lo stesso `frame_id` sono la stessa trama |
| `canale_id` | canale di comunicazione |
| `mittente_id`, `destinatario_id` | pseudonimi dell'origine e della destinazione |
| `messaggio` | tipo MAVLink: `COMMAND_LONG`, `COMMAND_ACK`, `HEARTBEAT` |
| `command` | comando riferito (per le richieste e le risposte) |
| `result` | esito nell'ACK (`0` accettato, `4` rifiutato) |
| `conferma` | campo del comando |
| `base_mode`, `custom_mode` | stato riportato dall'heartbeat (armato, modo) |

`parametri`: `finestra_ack_ms` (2000), `finestra_stato_ms` (10000).

Ogni episodio ha `copertura`: mappa da sonda a lista di intervalli chiusi
disgiunti in millisecondi, per esempio `{"IT": [[0, 9000]], "OT": [[2000, 10000]]}`;
lista vuota se quella sonda non osservava.

Nei file di riferimento, per ogni episodio trovate `richieste`: per ogni
`frame_id` della richiesta, l'esito (`accettata`, `rifiutata`, `assente`,
`censurata`, `indeterminato`) in ciascuna vista (`esito_it`, `esito_ot`,
`esito_combinata`).

## Le regole

Le finestre ACK e stato sono inclusive. Se la stessa trama è osservata due volte,
nella vista combinata si conta una volta sola e si usa la prima osservazione. La
copertura combinata è l'unione delle due coperture. Nella vista combinata
l'unità di conteggio è la trama; conservate gli ID di tutte le osservazioni
associate.

## Cosa fare

Analizzare ogni episodio con IT, OT e combinata; riportare per ogni richiesta
cosa si può sostenere (accettazione, rifiuto, nessuna risposta) e distinguere
rifiuto esplicito, risposta assente e cattura finita durante l'attesa; contare in
quanti episodi la seconda sonda aggiunge evidenza.

## Episodi per iniziare

`E0001`, `E0002`. Cercate un `frame_id` visto da entrambe le sonde, e un ACK
appena dentro o appena oltre la finestra.

## Output

`episodio_id`, `unita_id` (la richiesta), `vista`, `esito`, `motivo`,
`record_id` (tutte le osservazioni usate), `copertura`.
