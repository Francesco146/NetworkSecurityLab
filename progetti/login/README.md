# Limitazione dei login

**Domanda.** Quale politica adottereste quando piu' operatori condividono lo stesso IP?

## Comandi

```bash
python3 analizza.py --input dati/sviluppo.json --check-input
python3 analizza.py --input dati/confronto.json --output risultati.json
python3 -m unittest discover -s test
```

## Dati

Ogni record `tipo: tentativo` ha `origine_id` (IP sintetico), `account_id`,
`credenziali_valide` (esito delle credenziali, indipendente dal filtro) e il tempo
`t_ms`. `parametri` contiene `free_attempts` (5), `backoff_s` (30) e
`max_backoff_s` (600).

Baseline per IP: i fallimenti si contano per origine; quando superano
`free_attempts`, l'origine resta bloccata per
`min(max_backoff_s, backoff_s * 2 ** (fallimenti - free_attempts - 1))` secondi.
Un login riuscito azzera il contatore. Durante il blocco ogni tentativo fallisce,
anche con credenziali valide. Confini: il blocco scade quando `t_ms` raggiunge la
scadenza; i pari tempo si risolvono con `ordine`.

## Da fare

Riprodurre la baseline e una variante che distingua gli account sullo stesso IP;
confrontare tentativi validi bloccati, tentativi errati arrivati alla verifica e
primo tentativo dopo la scadenza. Unita' di risultato: un tentativo per politica.

## Episodi per iniziare

`E0001` (traffico misto), `E0002`, e un episodio con blocco e tentativo valido
bloccato (cercate `credenziali_valide: true` dopo un blocco).

## Output

Una riga per tentativo e politica: `episodio_id`, `record_id`, `politica`,
`bloccato`, `credenziali_valide`, `motivo`, `scadenza_ms`. Riferimenti forniti: no,
la baseline e' descritta qui.
