# Politiche di ammissione MAVLink

**Domanda.** Quali trame cambiano esito se si controlla anche il mittente?

## Comandi

```bash
python3 analizza.py --input dati/sviluppo.json --check-input
python3 analizza.py --input dati/confronto.json --output risultati.json
python3 -m unittest discover -s test
```

## Dati

Record `tipo: trama` con `frame_id`, `v2_signed`, `mittente_id` (puo' essere
`null`), `verdetto_firma` (`assente`, `valida`, `non_valida`,
`non_verificabile`) e `motivo_verdetto`. Il verdetto e' fornito: non dovete
verificare firme.
`parametri`: `regole_mittenti`, mappa `mittente_id` -> `ammesso` o `escluso`.

Regole: la prima politica ammette una trama se la firma e' `valida`; la seconda
richiede firma `valida` e mittente `ammesso`. Un mittente assente o senza regola
rende l'esito `indeterminato`.

`riferimenti/*.json`: per ogni trama, l'esito atteso con la prima e con la seconda
regola. Servono a confrontare, non a decidere.

## Da fare

Applicare le due politiche alle stesse trame, contare dove cambia l'esito e
spiegare i casi indeterminati.

## Episodi per iniziare

`E0001`, `E0002`. Cercate una trama con `verdetto_firma: valida` e mittente
`escluso`.

## Output

`episodio_id`, `frame_id`, `regola_firma`, `regola_firma_mittente`, `motivo`,
`record_id`.
