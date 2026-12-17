# Limitazione dei login

**Domanda.** Quale politica adottereste quando più operatori condividono lo stesso IP?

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
  "progetto": "login",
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
  "progetto": "login",
  "episodi": {
    "E0001": { "..." : "..." }
  }
}
```

Dicono l'esito corretto di ogni caso. **Non sono un input delle regole**: il
programma deve decidere leggendo solo `dati/*.json`. Servono dopo, per contare
quanti esiti sono giusti e quanti restano incerti.

## I dati di questo progetto

Ogni record `tipo: tentativo` è un tentativo di accesso al supervisore
FridgePot. Gli operatori escono da un proxy condiviso, quindi più account possono
comparire con la stessa `origine_id` (l'IP sintetico del proxy).

| Campo | Significato |
| --- | --- |
| `origine_id` | IP sintetico da cui arriva il tentativo (può essere condiviso) |
| `account_id` | account usato |
| `credenziali_valide` | vero se le credenziali sono corrette nello scenario, falso altrimenti; è indipendente dalla decisione del filtro |

## Le regole

**Baseline per IP.** I fallimenti si contano per origine. Finché non si superano
`free_attempts`, un tentativo errato non blocca. Quando i fallimenti superano
`free_attempts`, l'origine viene bloccata per
`min(max_backoff_s, backoff_s * 2 ** (fallimenti - free_attempts - 1))` secondi.
Un tentativo con credenziali valide azzera il contatore dei fallimenti; un
tentativo durante il blocco fallisce sempre, anche con credenziali valide. Il
blocco scade quando `t_ms` raggiunge la scadenza; a parità di tempo vale `ordine`.

## Cosa fare

Riprodurre la baseline e una variante che distingua gli account sulla stessa
origine; passare gli stessi tentativi alle due politiche e confrontare tentativi
validi bloccati, tentativi errati arrivati alla verifica e primo tentativo dopo la
scadenza. Unità di risultato: un tentativo per politica.

## Episodi per iniziare

`E0001` e `E0002` (traffico misto); per un caso di blocco cercate un
tentativo con `credenziali_valide: true` dopo una raffica di errori della stessa
origine.

## Output

Per ogni tentativo e politica: `episodio_id`, `record_id`, `politica`,
`bloccato`, `credenziali_valide`, `motivo`, `scadenza_ms`. Riferimenti forniti: no,
la baseline è descritta qui sopra.
