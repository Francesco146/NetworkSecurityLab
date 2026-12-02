# Lezione 5 — kit per casa: ARP, MitM e attacchi Modbus

Laboratorio locale per rifare gli attacchi della lezione 5 senza il PC del
docente: è lo stesso impianto della lezione 4 (tre vasche) — un PLC simulato,
una HMI che lo interroga, e un container attaccante con gli strumenti.

**Le soluzioni non sono in questo repository.** I file da completare sono in
`templates/`; le versioni finite le mostra il docente dopo l'esercizio.

## Avvio

```bash
cd challenges/lesson-05/lab
docker compose up -d --build
docker compose ps
```

Container: **`l5-plc`**, **`l5-hmi`**, **`l5-attacker`**.
HMI: <http://localhost:8082> · Modbus: `localhost:5022`.

## Dove scrivete il codice

La cartella `templates/` è montata come `/app` nel container: quello che
modificate sul PC è già dentro, non serve ricostruire l'immagine.

```bash
docker exec -it l5-attacker bash
cd /app
nano arp_spoof.py          # oppure lo modificate sul PC in templates/
python3 arp_spoof.py --victim hmi --spoof plc
```

Dentro il container `hmi` e `plc` sono i nomi dei servizi: si risolvono da
soli, non servono IP.

## Cosa c'è nel container `l5-attacker`

- `python3` con `scapy` (ARP) e `easymodbus` (Modbus);
- `tcpdump`, `iptables`, `iproute2`, `nano`;
- la rete `ics`: `plc`, `hmi` e `attacker` sono sullo stesso livello 2 — è la
  condizione perché l'ARP spoofing funzioni.

## Esercizio 1 — ARP spoofing

Obiettivo: far credere alla HMI che il PLC sia al tuo MAC, e vedere la HMI
fermarsi.

1. leggi la cache ARP della HMI: `docker exec l5-hmi cat /proc/net/arp`;
2. completa `templates/arp_spoof.py` (i TODO sono commentati);
3. eseguilo: `docker exec l5-attacker python3 /app/arp_spoof.py --victim hmi --spoof plc`;
4. rileggi la cache: l'IP del PLC ora ha il tuo MAC;
5. ferma lo script e ripristina con `--restore`.

Criterio: la HMI smette di aggiornarsi, e dopo il ripristino riparte.

## Esercizio 2 — MitM Modbus

Obiettivo: far leggere alla HMI un valore falso, mentre il PLC dice il vero.

Serve un passaggio in più rispetto all'esercizio 1: l'ARP da solo manda il
traffico verso di te, ma il traffico va **anche reindirizzato** al proxy.
Lo si fa con una regola `iptables` dentro il container.

1. completa `templates/modbus_proxy.py`: accetta la connessione, collegati al
   PLC, inoltra i byte, cambia i due byte del registro che vuoi;
2. dentro `l5-attacker`, reindirizza la 502 del PLC al proxy:

```bash
PLC_IP=$(getent hosts plc | awk '{print $1}')
MY_IP=$(ip -4 addr show eth0 | awk '/inet /{print $2}' | cut -d/ -f1)
iptables -t nat -A PREROUTING -d "$PLC_IP" -p tcp --dport 502 \
    -j DNAT --to-destination "$MY_IP:15020"
echo "inoltro $PLC_IP:502 -> $MY_IP:15020"
```

3. avvia il proxy (in un'altra shell dello stesso container):
   `python3 /app/modbus_proxy.py --target plc:502 --register 1 --value 45 --full 100`;
4. avvia l'ARP spoofing dell'esercizio 1: da qui la HMI passa dal proxy;
5. confronta il valore della HMI con quello vero:

```bash
python3 -c "from easymodbus.modbusClient import ModbusClient as C; c=C('plc',502); c.connect(); print(c.read_inputregisters(0,6)); c.close()"
```

Criterio: la HMI mostra un livello diverso da quello reale, e il log del
proxy stampa la riscrittura. Per tornare indietro: `iptables -t nat -F
PREROUTING` e fermare ARP e proxy.

Suggerimento: la scala è `grezzo = valore × 27648 / fondo_scala`. Per il
livello il fondo scala è 100.

## Esercizio 3 — Martellare

Obiettivo: impedire all'operatore di ripristinare.

1. completa `templates/injection_loop.py`;
2. avvialo: `docker exec l5-attacker python3 /app/injection_loop.py`;
3. mentre gira, prova a riportare le coil a posto (run state ON, override
   OFF) e rileggi subito dopo;
4. guarda chi vince, e perché.

Criterio: le coil tornano allo stato dell'attacco in meno di un secondo.

## Pulizia

```bash
docker compose down
```
