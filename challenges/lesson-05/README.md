# Lezione 5 — kit per casa: ARP, MitM e attacchi Modbus

Laboratorio locale con **lo stesso impianto della lezione**: una caldaia
simulata (il PLC), una console che la legge ogni secondo, e un container
attaccante con gli strumenti.

Le soluzioni non sono in questo repository: le mostra il docente dopo
l'esercizio. I file da completare sono in `templates/`.

## Avvio

```bash
cd challenges/lesson-05/lab
docker compose up -d --build
docker compose ps
```

Container: **`l5-plc`**, **`l5-hmi`** (la console), **`l5-attacker`**.
PLC: `localhost:5022`. Console: `docker logs -f l5-hmi`.

## Dove scrivete il codice

`templates/` è montata come `/app` nel container: quello che modificate sul PC
è già dentro, non serve ricostruire.

```bash
docker exec -it l5-attacker bash
cd /app
python3 arp_spoof.py --victim hmi --spoof plc
```

Dentro il container `hmi` e `plc` sono i nomi dei servizi: si risolvono da
soli, non servono IP.

## La mappa dell'impianto (identica alla lezione)

| Tabella | Indirizzi | Significato |
| --- | --- | --- |
| IR | 0–5 | temperatura, livello, portata, SH, DSH, pressione (scala 27648) |
| HR | 0–1 | setpoint di pressione, soglia critica di livello |
| coil | 0–5 | pompa, valvola, bruciatore, valvola vapore, SH, DSH |
| coil | 6–7 | run state, override manutenzione |
| coil | 8–14 | allarmi |

La console stampa `temperatura=… livello=… … run_state=… override=…
critico=…` una volta al secondo: è la vostra "HMI".

## Esercizio 1 — ARP: congelare la console

Obiettivo: far credere alla console che il PLC sia al tuo MAC, e vederla
fermarsi.

1. in un terminale: `docker logs -f l5-hmi` (i valori cambiano ogni secondo);
2. in un altro: `docker exec l5-hmi cat /proc/net/arp` — prendete nota del MAC
   del PLC;
3. completate `templates/arp_spoof.py` (i TODO sono commentati);
4. eseguitelo: `docker exec l5-attacker python3 /app/arp_spoof.py --victim hmi --spoof plc`;
5. rileggete la cache: l'IP del PLC ora ha il MAC dell'attacker;
6. bloccate l'inoltro, altrimenti il kernel del container inoltra lui il
   traffico e la console continua a funzionare:

```bash
PLC_IP=$(getent hosts plc | awk '{print $1}')
iptables -A FORWARD -d "$PLC_IP" -p tcp --dport 502 -j DROP
```

7. la console smette di aggiornarsi (`docker logs -f l5-hmi` mostra "PLC non
   raggiungibile"). Ripristinate: `iptables -F FORWARD`, fermate lo script e
   rilanciatelo con `--restore`: la console riparte.

Criterio: la console si ferma e poi riparte.

## Esercizio 2 — MitM Modbus: far mentire la console

Obiettivo: la console legge un valore falso, mentre il PLC dice il vero.

Serve un passaggio in più rispetto all'esercizio 1, ed è quello che di solito
non si capisce. L'ARP fa arrivare i pacchetti al tuo MAC, ma il kernel del
container li inoltra al PLC: la console continua a leggere i valori veri e
sembra che l'attacco non abbia fatto niente. Per intercettare davvero, i
pacchetti destinati a `plc:502` vanno **consegnati al proxy** invece che
inoltrati, con una regola di **DNAT** che ne riscrive la destinazione in
`tuo-IP:15020`.

Due dettagli, visto che la regola scritta a mano è lunga e si sbaglia: deve
stare in `PREROUTING` (scatta prima che il kernel decida dove mandare il
pacchetto) e deve puntare all'**IP del container**, non a `127.0.0.1` —
un pacchetto che arriva dall'interfaccia con destinazione loopback viene
scartato come "marte".

L'ordine conta: prima il proxy, poi il DNAT, poi l'ARP. Tutto dentro
`l5-attacker`.

1. completate `templates/modbus_proxy.py`: accetta, collegati al PLC, inoltra,
   cambia i due byte del registro;
2. avviate il proxy sulla 15020 — la stessa porta che c'è nella regola:

```bash
python3 /app/modbus_proxy.py --listen 0.0.0.0:15020 \
    --target plc:502 --register 1 --value 45 --full 100
```

3. reindirizzate la 502 del PLC al proxy con lo script (i conti li fa lui):

```bash
sh /app/dnat.sh up
```

4. avviate l'ARP spoofing dell'esercizio 1: da qui la console passa dal proxy;
5. confrontate con il valore vero, letto direttamente dal PLC:

```bash
python3 /app/lettura.py
```

Due controlli, perché se qualcosa non è in piedi non te ne accorgi:

```bash
iptables -t nat -L PREROUTING -n     # deve comparire il DNAT verso <IP>:15020
ss -ltn | grep 15020                 # il proxy deve essere in ascolto
```

Criterio: la console mostra un livello diverso da quello reale, e il log del
proxy stampa la riscrittura. Per tornare indietro, nell'ordine inverso:
`sh /app/dnat.sh down`, poi fermate ARP e proxy.

## Esercizio 3 — Martellare: vincere il ripristino

Obiettivo: impedire a chi guarda l'impianto di rimetterlo a posto.

1. completate `templates/injection_loop.py`: coil 6 a False e coil 7 a True,
   ogni decimo di secondo;
2. avviatelo: `docker exec l5-attacker python3 /app/injection_loop.py`;
3. mentre gira, provate a ripristinare (coil 6 True, coil 7 False) e rileggete
   subito;
4. guardate chi vince, e perché.

Criterio: le coil tornano allo stato dell'attacco in meno di un secondo.

## Pulizia

```bash
docker compose down
```
