# 03 — Hack the Water Plant (ICS/OT Lab)

> A self-contained lab I built on my own computer. The "plant," the attacker, and the
> defender all run locally and only talk to `127.0.0.1` (my own machine). Nothing touches
> a real network or a real device. This is a **purple team** project: I built the attack
> (red) and the detection that catches it (blue).

## Goal

Industrial equipment — the pumps, valves and motors in water plants, oil fields and
factories — is run by small computers called **PLCs** that speak a protocol called
**Modbus**. Modbus was designed in 1979 for isolated factory floors and has **no
password and no encryption**. I wanted to prove, hands-on, how easily an exposed PLC can
be controlled by an attacker, and then build a detector that catches the attack.

## Tools Used

| Tool | What it does | What I used it for |
|---|---|---|
| **Python 3** (standard library) | Scripting | Wrote the PLC, the attacker, and read the Modbus bytes directly |
| **Modbus TCP** | Industrial protocol | The real protocol the attack abuses |
| **Wireshark** | Packet capture | Watched the attack on the wire and read the Modbus fields |
| **Scapy** (Python) | Packet sniffing | The detector sniffs loopback traffic and flags unauthorized writes |

## The Lab

```mermaid
flowchart LR
    ATK["attacker.py<br/>(red team)"] -- "Write Single Coil<br/>(no password)" --> PLC["plc_pump.py<br/>the PLC / pump<br/>Modbus :502"]
    PLC -. "watched by" .- DET["detector.py<br/>(blue team)<br/>sniffs loopback"]
    DET -- "unauthorized write!" --> ALERT["🚨 ALERT"]
```

Three small programs:

- **`plc_pump.py`** — a pretend water-plant controller. Coil 0 is the pump (ON/OFF). It speaks real Modbus TCP on port 502. No password.
- **`attacker.py`** — connects with no credentials and sends a Modbus "Write Single Coil" command to turn the pump ON.
- **`detector.py`** — the defender. It sniffs Modbus traffic and raises an alert whenever a **write** command reaches the PLC from any machine not on the authorized control-room list.

## Process

```mermaid
flowchart TD
    A["Build the PLC (pump on Modbus)"] --> B["Build the attacker"]
    B --> C["Run attack: pump flips ON, no login"]
    C --> D["Capture it in Wireshark"]
    D --> E["Read the Modbus fields: FC, coil, value"]
    E --> F["Build the detector (allowlist of writers)"]
    F --> G["Re-run attack: detector fires 🚨"]
    G --> H["Findings + fixes"]
```

## The Attack

Running the attacker against the PLC, with no username or password:

```
[attacker] connecting to PLC at 127.0.0.1:502 (no password needed)...
[attacker] pump is currently: OFF
[attacker] sending command: WRITE SINGLE COIL 0 = ON
[attacker] pump is now: ON
[attacker] done. I never logged in. Nothing stopped me.
```

And the PLC, from its side:

```
Water-plant PLC online. Modbus listening on 127.0.0.1:502
Pump starts OFF. Waiting for commands...
  >>> PUMP TURNED ON
```

### What the attack looks like in Wireshark

Filtering the capture for `modbus` shows the whole attack in 6 packets:

| # | Direction | Modbus message |
|---|---|---|
| 1 | Attacker → PLC | Read Coils (start 0, qty 1) |
| 2 | PLC → Attacker | Read Coils response |
| 3 | **Attacker → PLC** | **Write Single Coil — coil 0, value 0xFF00 (ON)** |
| 4 | PLC → Attacker | Write Single Coil (echo / confirm) |
| 5 | Attacker → PLC | Read Coils (confirming the change) |
| 6 | PLC → Attacker | Read Coils response (pump ON) |

Packet 3 is the attack. Its Modbus fields read, in plain text:

- **Function Code: 5** (Write Single Coil) — the command type
- **Reference Number: 0** — which coil (the pump)
- **Data: FF 00** — the new value (ON)

No authentication field exists anywhere in the packet, because the protocol has none.

## The Detection

The detector sniffs Modbus traffic and applies one rule:

> **Alert whenever a write command (function codes 5, 6, 15, 16) reaches the PLC from any
> computer that is not on the authorized control-room list.**

Reads are ignored (normal monitoring). Only writes change equipment. Re-running the
attack, the detector fires immediately:

```
Defender online. Watching Modbus traffic for unauthorized writes...
Interface: lo0   Authorized writers: {'192.168.1.10'}

============================================================
🚨 ALERT: UNAUTHORIZED WRITE TO PLC
          from 127.0.0.1  ->  Write Single Coil (fc 5)
          target coil/register: 0
          (source is NOT on the authorized control-room list)
============================================================
```

## Live Run

The lab in action across three terminals. Prompts and paths are sanitized.

**Terminal 1 — the PLC (the pump):**

```
$ sudo python3 plc_pump.py
[22:57:20] Water-plant PLC online. Modbus listening on 127.0.0.1:502
[22:57:20] Pump starts OFF. Waiting for commands...
[22:58:06]   >>> PUMP TURNED ON
```

**Terminal 2 — the attacker (red team):**

```
$ python3 attacker.py
[attacker] connecting to PLC at 127.0.0.1:502 (no password needed)...
[attacker] pump is currently: OFF
[attacker] sending command: WRITE SINGLE COIL 0 = ON
[attacker] pump is now: ON
[attacker] done. I never logged in. Nothing stopped me.
```

**Terminal 3 — the detector (blue team):**

```
$ sudo python3 detector.py
Defender online. Watching Modbus traffic for unauthorized writes...
Interface: lo0   Authorized writers: {'192.168.1.10'}

============================================================
[23:02:23] ALERT: UNAUTHORIZED WRITE TO PLC
          from 127.0.0.1  ->  Write Single Coil (fc 5)
          target coil/register: 0
          (source is NOT on the authorized control-room list)
============================================================
```

The pump flipped ON with no login (Terminal 1), and the detector caught the
unauthorized write the instant it happened (Terminal 3).

## Findings and Fixes

| # | Finding | Why it matters | Fix |
|---|---|---|---|
| 1 | Modbus has **no authentication** | Anyone who can reach port 502 controls the equipment. There is no password to add — the protocol doesn't support one | Never expose a PLC to the internet or the general network |
| 2 | A single packet can **change physical equipment** | Turning a pump on/off remotely can overflow a tank, run a pump dry (motor damage), or alter chemical dosing (unsafe water). This has happened — e.g. the 2021 Oldsmar, FL water plant intrusion | Network segmentation + a firewall between IT and the plant (OT) network; remote access only through a VPN |
| 3 | Writes are indistinguishable from reads to an untrained eye | Without monitoring, nobody sees the attack happen | Monitor for write function codes (5, 6, 15, 16) from unauthorized sources; alert on those only, to avoid alert fatigue |

## What I Learned

- **Why OT security is its own field:** you can't "just add a password" to Modbus. The defense is the network around the device, not the device.
- **Reading a protocol by its bytes:** a Modbus write is function code 5, a coil number, and `FF00`/`0000`. Seeing the raw fields made the protocol concrete.
- **Point the sniffer at the right interface:** the attack was on loopback (`lo0`), so a detector watching Wi-Fi saw nothing. Same lesson as capturing traffic in the network-audit project.
- **Alert on signal, not noise:** alerting on every packet causes alert fatigue and real attacks get missed. Alerting only on unauthorized *writes* is the signal.
- **Purple team in one loop:** building the attack taught me exactly what the detector needed to look for.

## Files

- [`plc_pump.py`](plc_pump.py) — the simulated PLC / pump (pure Python)
- [`attacker.py`](attacker.py) — the Modbus write attack (pure Python)
- [`detector.py`](detector.py) — the blue-team detector (Scapy); supports live sniffing and `--pcap` replay

## Résumé Bullet

> Built a self-contained ICS/OT security lab simulating a Modbus-controlled water pump;
> demonstrated an unauthenticated Write Single Coil attack, analyzed it in Wireshark, and
> wrote a Python detector that alerts on unauthorized write commands — an end-to-end
> red-and-blue (purple team) exercise.

*All code runs locally against a simulated device I built. No real network, device, or
third party was involved.*
