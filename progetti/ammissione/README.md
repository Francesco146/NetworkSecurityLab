# Politiche di ammissione MAVLink

**Domanda.** Quali trame cambiano esito se si controlla anche il mittente?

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
  "progetto": "ammissione",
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
  "progetto": "ammissione",
  "episodi": {
    "E0001": { "..." : "..." }
  }
}
```

Dicono l'esito corretto di ogni caso. **Non sono un input delle regole**: il
programma deve decidere leggendo solo `dati/*.json`. Servono dopo, per contare
quanti esiti sono giusti e quanti restano incerti.

## I dati di questo progetto

Trame MAVLink con il verdetto di verifica della firma già fornito e una politica
sui mittenti. Il progetto confronta due regole di ammissione: la prima guarda solo
la firma, la seconda guarda anche il mittente.

| Campo | Significato |
| --- | --- |
| `frame_id` | identificativo della trama |
| `v2_signed` | vero se la trama ha il blocco di firma MAVLink 2 |
| `mittente_id` | pseudonimo del mittente, oppure `null` se non osservato |
| `verdetto_firma` | `assente`, `valida`, `non_valida` o `non_verificabile` |
| `motivo_verdetto` | perché il verdetto è quello |

`parametri.regole_mittenti`: mappa `mittente_id` → `ammesso` o `escluso`.
I mittenti assenti o senza regola rendono l'esito `indeterminato`.

Nei file di riferimento, per ogni episodio trovate `trame`: per ogni `frame_id`,
l'esito delle due regole (`regola_firma`, `regola_firma_mittente`, ciascuno
`ammessa`, `esclusa` o `indeterminata`).

## Le regole

La prima regola ammette una trama se `verdetto_firma` è `valida`. La seconda
richiede firma `valida` **e** mittente `ammesso`. Firma non valida o assente
esclude; firma non verificabile o mittente ignoto rende indeterminato. La
presenza del blocco (`v2_signed`) non è la validità della firma.

## Cosa fare

Applicare le due politiche alle stesse trame; contare dove cambia l'esito e
spiegare i casi indeterminati; mostrare una trama con firma valida e mittente
escluso.

## Episodi per iniziare

`E0001`, `E0002`. Cercate una trama con `verdetto_firma: valida` e mittente
`escluso`.

## Output

`episodio_id`, `frame_id`, `regola_firma`, `regola_firma_mittente`, `motivo`,
`record_id`.
