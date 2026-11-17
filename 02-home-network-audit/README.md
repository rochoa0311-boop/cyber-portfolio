# 02 — Home Network Audit

> Everything here was done on my own home network. Device identifiers are redacted: MAC addresses show only the manufacturer prefix, hostnames that contained a name or a full MAC are replaced, and my public IP is left out.

## Goal

I wanted to see my home network the way an attacker would: find every device, check which ones have open doors (ports), watch what my laptop sends over the network, and fix what I find.

## Tools Used

| Tool | What it does | What I used it for |
|---|---|---|
| **Homebrew** | Mac package manager | Installed Nmap |
| **Nmap** | Network scanner | Found every device (`-sn`) and checked open ports and services (`-sV`) |
| **Wireshark** | Packet capture and analysis | Captured my laptop's traffic and filtered for DNS and HTTP |
| **ipconfig / route** (Terminal) | Network info | Found my laptop's IP and the router's IP |
| **whatismyip.com** | Public IP lookup | Compared my public IP to my private one (NAT) |
| **macOS Firewall settings** | Host firewall | Checked whether my laptop blocks incoming connections |
| **Python + Scapy** | Packet parsing | Summarized the capture (DNS lookups, HTTP requests, TLS site names) |

## Process

```mermaid
flowchart TD
    A["Install Nmap + Wireshark"] --> B["Find my IP + router IP"]
    B --> C["nmap -sn: find every device"]
    C --> D["sudo nmap -sn: get manufacturer from MAC"]
    D --> E["Identify each device"]
    E --> F["nmap -sV: open ports on router + cameras"]
    F --> G["Check laptop firewall"]
    G --> H["Wireshark: capture laptop traffic"]
    H --> I["Filter DNS + HTTP"]
    I --> J["Findings + fixes"]
```

1. **Setup:** installed Nmap with Homebrew and Wireshark (Arm build, with ChmodBPF so it can capture).
2. **Find myself:** `ipconfig getifaddr en0` and `route -n get default` showed my laptop and router on `192.168.1.0/24`.
3. **Device discovery:** `nmap -sn 192.168.1.0/24` found 14 live hosts. Running it again with `sudo` added MAC addresses and manufacturer names.
4. **Identification:** matched manufacturers and hostnames to real devices.
5. **Port scan:** `sudo nmap -sV` on the router and both cameras.
6. **Traffic capture:** captured on `en0` with Wireshark, then filtered for `dns` and `http`.

## Network Map

```mermaid
flowchart LR
    NET(("Internet")) --- R["Router .1<br/>ISP-provided (Askey)<br/>Ports 53, 80, 443"]
    R --- L["My laptop .56"]
    R --- CAM["Cameras<br/>Wyze x2"]
    R --- APP["Appliances<br/>fridge, washer, dryer, range"]
    R --- TV["TV + streaming<br/>Vizio TV, Roku x2"]
    R --- HOME["Smart home<br/>thermostat, Espressif device, Amazon device"]
    R -.- PH["Unknown .16<br/>seen once"]
```

## Device Inventory

| IP | Hostname | MAC prefix | Manufacturer | What it is |
|---|---|---|---|---|
| .1 | (router) | 80:78:71 | Askey Computer | ISP-provided router |
| .36 | SensiEvo | 34:6F:92 | White Rodgers (Emerson) | Smart thermostat |
| .38 | Samsung-Dryer | A4:57:A0 | Samjin (Samsung) | Smart dryer |
| .56 | (my laptop) | not shown | Apple | My laptop (the scanner) |
| .118 | Samsung-Range | 28:6B:B4 | Samsung | Smart stove |
| .127 | RokuStreamingStick | 60:92:C8 | Roku | Streaming stick |
| .142 | Samsung-Refrigerator | A4:57:A0 | Samjin (Samsung) | Smart fridge |
| .153 | (Wyze device) | 82:48:2C | Unknown (locally administered) | Likely Wyze camera |
| .160 | (none) | 00:6B:9E | Vizio | Smart TV |
| .192 | Samsung-Washer | A4:57:A0 | Samjin (Samsung) | Smart washer |
| .200 | (none) | 08:6A:E5 | Amazon Technologies | Amazon device (Echo / Fire TV) |
| .201 | (Wyze camera) | 80:48:2C | Wyze Labs | Wyze pan camera |
| .215 | espressif | 88:56:A6 | Espressif | IoT device (Espressif chips power cheap smart plugs and bulbs) |
| .234 | RokuUltra | 84:EA:ED | Roku | Streaming box |
| .16 | (none) | not captured | Unknown | Seen once, then gone. Likely a phone using a randomized MAC |

**11 of 14 devices are smart-home (IoT) gadgets.** Only the laptop and maybe the unknowns are regular computers or phones.

### How I identified the unknowns

- **`.153`:** Nmap said "Unknown," but its hostname contained `80482C`, which is Wyze's manufacturer prefix, the same as the camera at `.201`. Its MAC was `82:48:2C`, one digit off. A `2`, `6`, `A`, or `E` as the second character means a **locally administered** (self-assigned) address, so Nmap can't match a manufacturer. Conclusion: likely a second Wyze device. Confirm in the Wyze app.
- **`.16`:** no hostname, no MAC captured, and gone 30 minutes later. Phones use randomized "private Wi-Fi addresses" by default, so this is most likely a phone. Not confirmed.
- **`.200`:** new in the second scan. Devices come and go as they sleep, wake, or leave the house, and the router can hand out a different IP each time (DHCP).

## Open Ports

| Device | Port | Service | What it is |
|---|---|---|---|
| Router | 53/tcp | DNS | Answers "what's the IP for this name?" for every device; forwards to Cloudflare |
| Router | 80/tcp | http (lighttpd) | Router admin page, **unencrypted** |
| Router | 443/tcp | https (lighttpd) | Router admin page, encrypted |
| Wyze camera (.201) | none | — | All 1,000 common TCP ports closed |
| Wyze device (.153) | none | — | All 1,000 common TCP ports closed |

**Limits:** Nmap checked the 1,000 most common TCP ports, not all 65,535, and not UDP. "Closed" means nothing open on the common ports.

## Traffic Capture (Wireshark)

- **First attempt:** I captured on the wrong interface (`ap1`, Apple's internal AirDrop/hotspot interface) and only got mDNS. That mistake turned into a finding (see #4 below).
- **Second attempt (`en0`):** about 30,800 packets.
  - **24 unique DNS lookups:** sites I opened (video streaming, a transcript site, an AI assistant, a search engine), plus lookups I didn't cause (background telemetry from 4 apps, Apple weather and configuration, CDN infrastructure).
  - **0 unencrypted http requests.** All web traffic went over https (port 443).

## Findings and Fixes

| # | Finding | Risk | Fix |
|---|---|---|---|
| 1 | Router admin page open on **http (port 80)** | The admin password crosses Wi-Fi in plain text | Always log in at `https://` and change the default admin password |
| 2 | **11 of 14 devices are IoT** | Cheap devices get few security updates; one weak device sits on the same network as my laptop | Put IoT on a separate guest network, keep firmware updated |
| 3 | **Cameras have no open ports**, but stream to the cloud | The real risk moves to the **camera account**: anyone who logs in sees inside the house and learns our routine | Randomly generated password stored only in my password manager, two-factor authentication, and cutting the camera's traffic "signal" by recording to local storage and keeping cameras on a separate IoT network |
| 4 | Laptop **broadcasts its name** (mDNS) | Anyone on the same Wi-Fi (coffee shop, hotel) sees my first name and what sharing services my laptop offers | Rename the computer to something generic, turn off unused sharing services |
| 5 | **DNS is unencrypted** | Anyone on the Wi-Fi sees every site I visit, even though the pages are encrypted. That's enough to build a targeted (spear) phishing message | Turn on encrypted DNS (Chrome: Secure DNS → Cloudflare) |
| 6 | **4 apps send background telemetry** | Usage data leaves my laptop without me doing anything | Remove unused apps, turn off "send usage data" |
| 7 | Laptop firewall **on**, **0 http traffic** | — | Good. Keep it that way |

## What I Learned

- **Private vs public IP:** my laptop is `192.168.1.56` inside the house, but the internet sees one shared public IP. The router translates between them (**NAT**), which is why outsiders can't reach my private address directly.
- **Network vs host part:** `192.168.1.` is the network; the last number is the device. `/24` means up to 254 devices.
- **Run scans as admin:** without `sudo`, Nmap on a Mac can't read MAC addresses.
- **Why my own laptop shows no MAC:** Nmap learns MACs from other devices' replies, and a device doesn't reply to itself.
- **DNS is the internet's phone book:** names go in, IP addresses come out. Whoever sees your DNS sees where you go.
- **Who calls whom:** the cameras call out to the cloud instead of waiting for connections, so they don't need open ports.
- **Traffic patterns leak too:** even encrypted, a camera uploads more when it sees motion. Someone watching the traffic volume could guess when people are home without seeing any video.
- **Pick the right interface:** capturing on the wrong one gives you the wrong picture.
- **Rate confidence:** "likely" and "not confirmed" are honest answers. Unknown devices get logged, not guessed.

## Résumé Bullet

> Audited a 14-device home network using Nmap and Wireshark; identified devices by MAC manufacturer prefix, enumerated router services, analyzed DNS and HTTP traffic, and documented 6 findings with fixes, including unencrypted DNS, an http admin interface, and hostname leakage via mDNS.

*All scanning and capture was done on my own network. Raw capture files are not published because they contain device identifiers.*
