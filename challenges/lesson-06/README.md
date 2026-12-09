# Lezione 6 — esercizi in aula: FridgePot e Droni

Due impianti simulati, cinque progetti. In aula il docente accende **FridgePot** e
**Droni** sul suo portatile e vi dà l'IP: voi vi collegate dal vostro PC. Il codice
dei due impianti non serve e non è qui: in questa cartella ci sono solo i due client
per fare gli esercizi.

## Cosa vi serve

- `python3` (già installato su macOS e Linux);
- per Droni, `pymavlink`: `pip install pymavlink`;
- l'IP del docente, che vi dà a voce e trovate sulle slide.

## Esercizio 1 — FridgePot

Dalla cartella di questo file, con l'IP del docente al posto di `192.168.1.23`:

```bash
cd challenges/lesson-06
python3 fridgepot_client.py --ip 192.168.1.23 devices
python3 fridgepot_client.py --ip 192.168.1.23 read
python3 fridgepot_client.py --ip 192.168.1.23 write 1 0 2 4
python3 fridgepot_client.py --ip 192.168.1.23 read
python3 fridgepot_client.py --ip 192.168.1.23 defrost 1
```

Cosa guardare e annotare:

1. `devices` elenca tre controller. Segnate nome, temperatura e stato di sbrinamento
   di ciascuno: sono i vostri record.
2. `write 1 0 2 4` cambia il differenziale del primo controller. La risposta dice
   *accettato*. La `read` immediata può ancora mostrare il valore vecchio con
   `pending="1"`: aspettate un secondo e rileggete. Accettato e applicato non sono
   la stessa cosa, e il tempo che passa è un dato da annotare.
3. `defrost 1` avvia lo sbrinamento: guardate la temperatura dell'aria salire e il
   prodotto seguirla con ritardo. Il ritardo è il punto del progetto.

Poi la parte che riguarda il progetto sui login:

```bash
python3 fridgepot_client.py --ip 192.168.1.23 login sbagliata
python3 fridgepot_client.py --ip 192.168.1.23 login 12345
```

Ripetete `login sbagliata` sei volte di fila e poi provate quella giusta. Scrivete
cosa succede e perché. Se vi blocca, aspettate 30 secondi o chiedete al docente di
riavviare il sito.

## Esercizio 2 — Droni

```bash
cd challenges/lesson-06
python3 droni_probe.py --ip 192.168.1.23 status
python3 droni_probe.py --ip 192.168.1.23 param SIM_SPEEDUP 1
python3 droni_probe.py --ip 192.168.1.23 arm
```

Cosa guardare e annotare:

1. `status` vi dà sysid, modo e stato di armamento: è la vostra linea di base.
2. `param` scrive un parametro e aspetta l'eco. È un'accettazione (A2) o solo una
   risposta (A1)? Annotate il record che lo dimostra.
3. `arm` chiede l'armamento. In simulazione i controlli pre-volo spesso lo rifiutano:
   un rifiuto è una risposta, non un silenzio. Classificatelo.

Per ogni comando scrivete tre righe, come nel formato della consegna:

```
comando:    cosa avete mandato
osservato:  cosa è tornato indietro, con il campo che lo dimostra
limite:     cosa non potete concludere da qui
```

## Il portale e le catture

Aprile `http://IP:8090` nel browser: c'è lo stato del drone e ci sono gli artefatti
della lezione (`br-ot-window.pcap`, `br-it-window.pcap`, `mavlink-window.jsonl`,
`trace.jsonl`, `labels.json`). Sono la stessa trama vista da due sonde: servono ai
progetti su punto di cattura e attribuzione.

L'host di manutenzione è raggiungibile via SSH: `ssh -p 2222 IP`, utente
`junior_dev`, password `junior`. Guardate cosa ci trovate dentro.

## I cinque progetti

| Impianto | Progetto | CFU |
| --- | --- | --- |
| FridgePot | Limitazione dei login | 1–2 |
| FridgePot | Riapertura dell'accesso remoto | 2–3 |
| Droni | Scelta del punto di cattura | 1–2 |
| Droni | Attribuzione dei flussi alle sessioni | 2–3 |
| Droni | Politiche di ammissione MAVLink | 2–3 |

Gruppi di **due persone**, un progetto intero per gruppo. Consegnate codice, test e
un comando; ogni conclusione cita episodio e record.

## Regole

- Usate solo l'IP del docente: è un laboratorio, non un servizio.
- I due impianti sono usa e getta: quello che cambiate non è permanente e si azzera
  al riavvio.
- Non serve attaccare niente: serve capire cosa i dati permettono di dire.
