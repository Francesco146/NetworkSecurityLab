# Droni — demo in locale

Un drone simulato (ArduPilot SITL) che parla MAVLink su `tcp:127.0.0.1:5761`, con
un portale di stato su <http://127.0.0.1:8091> e quattro script per comandarlo.
Gira tutto sul tuo PC: nessun veicolo vero, nessuna rete esterna.

L'idea è una sola: **MAVLink non ha autenticazione**. Chi raggiunge la porta può
armare, decollare, cambiare modo e disarmare in volo. Gli script lo fanno vedere,
compreso il caso in cui il drone cade.

---

## 1. Cosa ti serve

- **Docker** (Docker Desktop o OrbStack). Su Apple Silicon serve l'emulazione
  linux/amd64: il drone è un binario x86_64.
- **python3** e **pymavlink**:

```bash
pip install pymavlink
```

- Circa 2 minuti la prima volta, per costruire l'immagine del drone.

## 2. Accendi il drone

Dalla cartella `droni-demo`:

```bash
cd challenges/lesson-06/droni-demo
docker compose up -d --build
```

Cosa deve succedere:

- il container `droni-demo-drone` parte e ascolta su `127.0.0.1:5761`;
- il container `droni-demo-portal` serve la pagina su <http://127.0.0.1:8091>;
- nei log del drone compare `Loaded defaults from /defaults.parm` e, dopo una
  ventina di secondi, `EKF3 IMU0 is using GPS`.

Guarda i log con:

```bash
docker compose logs -f drone
```

Aspetta `EKF3 IMU0 is using GPS` prima di lanciare gli script: prima di quel
momento l'armamento viene rifiutato.

## 3. Verifica che risponda

```bash
python3 scripts/fleet_status.py
```

Atteso:

```
sysid=1 compid=0 modo=STABILIZE armato=no quota=-0.0 m
```

Se vedi `nessun heartbeat`, il drone sta ancora avviando: aspetta 20 secondi e
riprova. Il portale su <http://127.0.0.1:8091> deve dire "in ascolto".

## 4. Gli script

| Script | Cosa fa |
| --- | --- |
| `scripts/fleet_status.py` | legge sysid, modo, stato di armamento e quota |
| `scripts/demo_takeoff.py` | disattiva i controlli pre-volo, arma e porta il drone a 8 m |
| `scripts/demo_crash.py` | in volo, forza il disarmo: il drone cade |
| `scripts/demo_mode_hijack.py` | in volo, cambia il modo in LAND: il drone scende |

### Decollo

```bash
python3 scripts/demo_takeoff.py
```

Atteso: `EKF pronto`, `modo: GUIDED`, `armato`, `quota: 6.7 m` e alla fine
`adesso: modo=GUIDED armato=sì`.

### Far cadere il drone

```bash
python3 scripts/demo_crash.py
```

Lo script porta il drone a 8 m, poi manda un disarmo forzato
(`MAV_CMD_COMPONENT_ARM_DISARM` con `param2=21196`). Atteso: la quota scende di
circa 1,5 m al secondo e in 5-6 secondi il drone è a terra:

```
disarmo forzato in volo (param2=21196)
risposta al disarmo: accettato
   1s    7.7 m
   3s    5.4 m
   5s    1.1 m
   6s   -0.4 m
il drone è caduto: i motori si sono fermati in volo
```

### Cambiare modo a un drone in volo

```bash
python3 scripts/demo_mode_hijack.py
```

Porta il drone a 4 m e cambia il modo in `LAND` da un client qualsiasi, senza
credenziali. Atteso: `modo: LAND` e la quota che scende piano, circa 0,1–0,2 m/s: da 4 m
arriva a terra in una quarantina di secondi.

## 5. Fermare tutto

```bash
docker compose down
```

Per ripartire da zero (drone appena avviato, stato azzerato): `docker compose down
&& docker compose up -d`.

## Come funziona e perché

MAVLink è un protocollo di comando, non un protocollo autenticato. La versione 2
ha un blocco di firma, ma va attivato e verificato: se il drone accetta link non
firmati, la firma non serve a niente. Il progetto **Politiche di ammissione
MAVLink** parte esattamente da qui: una trama con firma valida può comunque
arrivare da un mittente che la politica esclude, e il dataset della lezione vi dà
il verdetto di verifica per confrontare le due regole.

Nella demo `FRAME_CLASS`, `FRAME_TYPE` e `ARMING_CHECK=0` sono impostati
all'avvio (`drone/defaults.parm`). Disattivare i controlli pre-volo è quello che
farebbe un attaccante per evitare i rifiuti dell'armamento: qui è dichiarato, non
nascosto.

## Se qualcosa non funziona

| Sintomo | Cosa fare |
| --- | --- |
| `nessun heartbeat` | il drone sta avviando: aspetta 20 s, poi `docker compose logs --tail=30 drone` |
| `armamento rifiutato` | guarda il `motivo:` stampato: se è un PreArm, aspetta e riprova; lo script riprova 10 volte da solo |
| La porta 5761 o 8091 è occupata | cambia i numeri in `docker-compose.yml` e passa `--port` agli script |
| Su Apple Silicon il drone non parte | attiva l'emulazione linux/amd64 in Docker Desktop o OrbStack, poi `docker compose up -d --build` |
| Il portale dice `non raggiungibile` | il drone non è ancora in ascolto: aspetta e ricarica |

## Porte

| Cosa | Indirizzo |
| --- | --- |
| MAVLink | `tcp:127.0.0.1:5761` |
| Portale | <http://127.0.0.1:8091> |

Le porte sono pubblicate solo su `127.0.0.1`: la demo non è raggiungibile dalla
rete. Ogni script accetta `--host` e `--port` se cambi la configurazione.

La demo è una simulazione: non c'è nessun veicolo vero e tutto resta sul tuo PC.
