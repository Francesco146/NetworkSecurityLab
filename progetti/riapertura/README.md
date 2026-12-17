# Riapertura dell'accesso remoto

**Domanda.** Il timer è scaduto. Con le evidenze disponibili, riaprireste?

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
  "progetto": "riapertura",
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
  "progetto": "riapertura",
  "episodi": {
    "E0001": { "..." : "..." }
  }
}
```

Dicono l'esito corretto di ogni caso. **Non sono un input delle regole**: il
programma deve decidere leggendo solo `dati/*.json`. Servono dopo, per contare
quanti esiti sono giusti e quanti restano incerti.

## I dati di questo progetto

L'episodio racconta un isolamento dell'accesso remoto e i dati disponibili
per decidere quando riaprirlo. Un campione rassicurante può arrivare in ritardo,
e l'aria può rientrare in norma mentre il prodotto è ancora caldo.

| Tipo | Campi | Significato |
| --- | --- | --- |
| `isolamento` | — | istante in cui l'accesso remoto viene isolato |
| `stato_monitor` | `stato` | `compatibile`, `non_compatibile` o `non_disponibile`; vale dal suo arrivo fino all'aggiornamento successivo |
| `lettura_aria` | `acquisito_ms`, `valore_c` | la misura dell'aria: è stata presa a `acquisito_ms`, è disponibile a `t_ms` |
| `display` | `valore_c` | valore mostrato dal display, solo come contesto |

`parametri`: `timer_ms` (attesa massima del timer), `eta_massima_lettura_ms`,
`soglia_aria_c`, `soglia_prodotto_c`, `eta_massima_riferimento_ms`.

Nei file di riferimento, per ogni episodio trovate `prodotto_riferimento`: una
lista di campioni `{t_ms, valore_c}` della temperatura fisica del prodotto. È il
riferimento della valutazione termica a posteriori, non un dato per decidere.

## Le regole

Estremi di finestra, età massima e soglie superiori sono inclusivi. Lo stato del
monitor vale dal suo arrivo fino all'aggiornamento. A ogni istante di decisione si
usa la lettura post-isolamento con **acquisizione più recente** tra quelle
disponibili; a parità di tempo si usa `ordine`. La decisione si valuta dopo un
gruppo di eventi con lo stesso `t_ms`.

## Cosa fare

Calcolare la riapertura a timer e il primo istante con stato compatibile e
lettura recente entro soglia; riportare il motivo dell'attesa (misura mancante,
vecchia o fuori soglia, monitor non disponibile, fine traccia). Valutare poi la
decisione con `prodotto_riferimento`, quando disponibile. Unità: un episodio per
politica.

## Episodi per iniziare

`E0001` (traiettoria con riapertura), `E0002` (attesa). Cercate un episodio
con `non_disponibile` e uno con una lettura acquisita molto prima del suo arrivo.

## Output

`episodio_id`, `politica`, `decisione_ms`, `durata_isolamento_ms`, `motivo`,
`record_id`, `valutazione_termica`.
