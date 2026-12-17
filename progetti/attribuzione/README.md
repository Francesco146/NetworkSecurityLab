# Attribuzione dei flussi alle sessioni

**Domanda.** Quale sessione fareste esaminare per risalire all'origine di un flusso?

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
  "progetto": "attribuzione",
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
  "progetto": "attribuzione",
  "episodi": {
    "E0001": { "..." : "..." }
  }
}
```

Dicono l'esito corretto di ogni caso. **Non sono un input delle regole**: il
programma deve decidere leggendo solo `dati/*.json`. Servono dopo, per contare
quanti esiti sono giusti e quanti restano incerti.

## I dati di questo progetto

Utenti entrano da un portale (Guacamole); a valle del proxy due sessioni possono
avere lo stesso IP. Per risalire dal flusso di rete alla sessione servono una
catena di indizi fra sessioni, connessioni, processi e flussi osservati da Zeek.

| Tipo | Campi | Significato |
| --- | --- | --- |
| `sessione` | `sessione_id`, `host_id`, `inizio_ms`, `fine_ms`, `trasporto_id` | una sessione Guacamole sull'host |
| `connessione_interna` | `trasporto_id`, `host_id`, `processo_sessione_id` | la connessione interna del proxy che accetta la sessione |
| `processo` | `host_id`, `processo_id`, `padre_id` | un processo e il suo padre |
| `apertura_flusso` | `host_id`, `processo_id`, `tupla5` | un processo che apre un flusso |
| `flusso_zeek` | `host_id`, `flusso_id`, `tupla5` | un flusso visto da Zeek |

`tupla5` è `[src, sport, dst, dport, proto]`.

`parametri`: `finestra_baseline_ms` (2000), `finestra_apertura_ms` (1000).

Nei file di riferimento, per ogni episodio trovate `flussi`: per ogni `flusso_id`,
la `sessione_id` di riferimento e `origine` (`certa` o `incerta`).

## Le regole

**Baseline**: il flusso appartiene alla sessione sullo stesso host il cui intervallo
contiene `t_ms` del flusso, entro `finestra_baseline_ms`. **Catena**: sessione →
connessione interna → processo → processo padre → apertura_flusso; l'apertura si
abbina al flusso se la `tupla5` coincide e il tempo è entro `finestra_apertura_ms`.
I pari tempo si risolvono con `ordine`. Il risultato è una sessione, non una
persona: alla persona servirebbe un riscontro in più.

## Cosa fare

Confrontare la regola semplice con la catena; riportare copertura, casi incerti,
i candidati e l'anello mancante; contare gli errori solo dove l'attribuzione di
riferimento è nota.

## Episodi per iniziare

`E0001` (catena completa), `E0002` (anello mancante). Cercate un episodio con due
sessioni compatibili per lo stesso flusso.

## Output

`episodio_id`, `flusso_id`, `metodo`, `esito` (`attribuito`, `incerto`),
`candidati`, `motivo`, `record_id`.
