# 01 — Delivery Scam Hunter: Investigating SMS Phishing Campaigns

> All malicious links in this report are **defanged** (`hxxps`, `[.]`) so they can't be clicked by accident. Everything was investigated passively with public lookup tools. I never visited a scam site directly.

## Goal

I wanted to learn how scammers get your info with just a text or a link, and how to spot them. I collected 7 real texts sent to phones I had access to, figured out which ones were scams, and traced the infrastructure behind them.

## Tools Used

| Tool | What it does | What I used it for |
|---|---|---|
| **iPhone screenshots** | Evidence capture | Collected 7 real texts (phone numbers blacked out) |
| **who.is** | WHOIS / RDAP lookup | Who registered each domain, when, and through which registrar |
| **lookup.icann.org** | Official registry (RDAP) lookup | Confirmed domain status (`clientHold` / `serverHold`) when who.is showed nothing |
| **icann.org/epp** | Domain status code reference | Learned what the "hold" statuses mean |
| **dig** (Mac Terminal) | DNS lookup | Checked whether each domain still points to an IP address |
| **ipinfo.io** | IP address lookup | Found who owns the IPs (Cloudflare) |
| **urlscan.io** | Sandbox that visits a site for you | Saw what the car insurance page looked like and what it connects to |
| **VirusTotal** | Checks a URL against ~90 security vendors | Compared detection rates between campaigns |
| **crt.sh / merklemap.com** | Certificate Transparency search | Found when the HTTPS certificates were issued |
| **Namecheap** | Domain pricing | Compared the cost of `.shop` vs `.com` |
| **freecarrierlookup.com** | Phone number lookup | Carrier and line type for the job-scam reply numbers |
| **Google / Reddit / 800notes** | Number reputation | Checked whether others had reported the same numbers |
| **amazon.jobs** | Official source | How Amazon actually recruits |
| **Google** | Research | Country codes, status codes, certificate issuers |

## Process

```mermaid
flowchart TD
    A["Collect 7 real texts"] --> B["Sort: real vs scam"]
    B --> C["Defang every link"]
    C --> D{"Has a link?"}
    D -- Yes --> E["WHOIS / RDAP: who registered it"]
    E --> F["dig: is it still alive?"]
    F --> G["ipinfo: who hosts it"]
    G --> H["urlscan: what the page does"]
    H --> I["VirusTotal: is it flagged?"]
    I --> J["Cert search: when the padlock was issued"]
    D -- No --> K["Carrier lookup on reply number"]
    K --> L["Search number + sender check"]
    L --> M["Compare to official source + public reports"]
    J --> N["Analysis + write-up"]
    M --> N
```

**Phase 1 — Setup**

- Created the project folder and an evidence folder

**Phase 2 — Evidence collection and first look**

- Collected 7 real texts
- Identified the emotional trigger in each message
- Compared each link's domain to the real company's domain
- Found the one legitimate message and used it as a control
- Defanged every malicious link

**Phase 3 — Infrastructure investigation**

1. **WHOIS / RDAP** → registrar, registration date, status, privacy service
2. **DNS (`dig`)** → is the domain still alive? (I ran a control test on `google.com` first)
3. **IP lookup (ipinfo.io)** → who hosts it
4. **urlscan.io** → what the page looks like and what it talks to
5. **VirusTotal** → how many security vendors detect it
6. **Certificate search** → when the HTTPS padlock was issued

**Phase 3b — Job scam investigation (no link, so I followed the phone numbers)**

1. **Never reply or call.** Replying confirms your number is active
2. **Phone number lookup** → country, carrier, and line type
3. **Searched the numbers** in quotes (Google, Reddit, 800notes)
4. **Sender check** → does the sender's name match the account it came from?
5. **Official source check** → how does the real company recruit?
6. **Compared the two texts** side by side
7. **Researched the end game** → what happens after a victim replies

**Phase 4 — Analysis and write-up** (this document)

## Evidence Collected

| # | Received | Sender | Pretends to be | What it wants you to do | Link (defanged) | Verdict |
|---|---|---|---|---|---|---|
| 1 | Sep 2026 | 46339 (5-digit short code) | FedEx | Track a real package | `fedex[.]com/...` | **Legitimate** (control) |
| 2 | Jul 6, 2026 | +63 (Philippines) | FedEx | "Redeliver" a held package | `hxxps://fedex[.]nshvylirk[.]shop/update` | Phishing |
| 3 | Jul 2, 2026 | +212 (Morocco) | FedEx | "Redeliver" a held package | `hxxps://fedex[.]llbjyrkty[.]shop/update` | Phishing |
| 4 | Jul 13, 2026 | iMessage from a Gmail address (no country code) | Amazon recruiter | Text +1 346-860-4352 (+1 = USA) about a job | none | Job scam |
| 5 | Nov 12, 2026 | +44 7398 428313 (+44 = United Kingdom) | Amazon recruiter | Text "More Info" to +1 646-232-2430 (+1 = USA) | none | Job scam |
| 6 | Dec 3, 2026 | +1 (833) | "Yarago Moto" car insurance | Check a policy page | `hxxps://si[.]yaragomoto[.]com/92m8o3s3` | Spam / lead harvesting |
| 7 | Nov 28 & 30, 2026 | +1 (833) | "Car Zon" car insurance | Check insurance deals | `hxxps://go[.]car-zon[.]com/o1y4j6d4` and `/d3d0m0a8` | Spam / lead harvesting |

**Screenshots** (phone numbers, personal names, tracking numbers, locations, and the sender's email are blacked out; status bar cropped off):

| Real FedEx (control) | Fake FedEx (Philippines) | Fake FedEx (Morocco) |
|---|---|---|
| ![Real FedEx](evidence/screenshots/01-real-fedex.png) | ![FedEx scam](evidence/screenshots/02-fedex-scam-philippines.png) | ![FedEx scam](evidence/screenshots/03-fedex-scam-morocco.png) |

| Amazon job scam (Gmail) | Amazon job scam (UK) | Yarago Moto | Car Zon |
|---|---|---|---|
| ![Job scam](evidence/screenshots/04-amazon-job-scam-gmail.png) | ![Job scam](evidence/screenshots/05-amazon-job-scam-uk.png) | ![Car insurance](evidence/screenshots/06-car-insurance-yarago.png) | ![Car insurance](evidence/screenshots/07-car-insurance-carzon.png) |

## Findings

### Domain investigation

| | `nshvylirk[.]shop` | `llbjyrkty[.]shop` | `yaragomoto[.]com` | `car-zon[.]com` |
|---|---|---|---|---|
| **Campaign** | Fake FedEx | Fake FedEx | Car insurance spam | Car insurance spam |
| **Full link** | `hxxps://fedex[.]nshvylirk[.]shop/update` | `hxxps://fedex[.]llbjyrkty[.]shop/update` | `hxxps://si[.]yaragomoto[.]com/92m8o3s3` | `hxxps://go[.]car-zon[.]com/o1y4j6d4`, `/d3d0m0a8` |
| **Text sent from** | +63 (Philippines) | +212 (Morocco) | +1 833 (US toll-free) | +1 833 (US toll-free) |
| **Text received** | Jul 6, 2026 | Jul 2, 2026 | Dec 3, 2026 | Nov 28 & 30, 2026 |
| **TLD / price** | `.shop` (~$0.98/yr) | `.shop` (~$0.98/yr) | `.com` (~$12.08/yr) | `.com` (~$12.08/yr) |
| **Registrar** | Dynadot | Dynadot | Name.com | Name.com |
| **Registrant shown** | Dynadot Privacy Service (San Mateo, CA) | Dynadot Privacy Service (San Mateo, CA) | "Dom admin" / "Domain Hosting," Hong Kong | "Dom admin" / "Domain Hosting," Hong Kong |
| **Registered** | Jul 6, 2026 | Jul 2, 2026 | Sep 6, 2025 | Sep 14, 2025 |
| **Last changed** | Jul 10, 2026 | Jul 3, 2026 | Oct 22, 2026 | Oct 26, 2026 |
| **Status** | serverHold + clientHold | clientHold | Active | Active |
| **Days alive** | ~4 | ~1 | 450+ (still up) | 440+ (still up) |
| **Nameservers** | None listed (on hold) | ns1/ns2.dyna-ns.net (Dynadot) | hayes + hera (Cloudflare) | hayes + hera (Cloudflare) |
| **DNS today (`dig`)** | No IP | Not checked | 104.21.51.105, 172.67.179.10 | 104.21.61.207, 172.67.214.140 |
| **IP owner (ipinfo)** | n/a | n/a | Cloudflare (AS13335) | Cloudflare (AS13335) |
| **VirusTotal** | **11/92** (Phishing) | Not checked | Not checked | **0/92** |
| **HTTPS cert issued** | Jul 6, 2026 (`fedex.nshvylirk.shop`) | Not checked | Not checked | Oct 26, 2026 (issuer YE2, 3-month cert) |
| **urlscan** | Offline | Offline | Not checked | Title "Start - Car Zon"; form asks for name, email, phone; sends data to an `ai-marketing-agents` Google Cloud backend |
| **Abuse contact** | abuse@dynadot.com | abuse@dynadot.com | abuse@name.com + abuse@cloudflare.com | abuse@name.com + abuse@cloudflare.com |

Raw registry record for `nshvylirk.shop`: [`evidence/rdap-nshvylirk-shop.json`](evidence/rdap-nshvylirk-shop.json)

### Indicators of Compromise (IOCs)

```
Domains:
  fedex[.]nshvylirk[.]shop
  fedex[.]llbjyrkty[.]shop
  si[.]yaragomoto[.]com
  go[.]car-zon[.]com
  europe-west1-ai-marketing-agents-406e0[.]cloudfunctions[.]net   (car-zon form backend)

IPs (shared Cloudflare proxy IPs, NOT the operator's real server):
  104.21.51[.]105, 172.67.179[.]10    (yaragomoto)
  104.21.61[.]207, 172.67.214[.]140   (car-zon)
```

### Job scam investigation

| | Text #4 | Text #5 |
|---|---|---|
| Sent from | `cem.g•••@gmail.com` via iMessage (redacted) | +44 7398 428313 |
| Sender country code | None (email, not a phone number) | **+44 = United Kingdom** |
| Name used | "Sophia," Amazon Recruiting | "Sloan," Amazon Remote Opportunities |
| Name matches sender? | No. Signed "Sophia," but the account has a different name | n/a (phone number) |
| Reply-to number | +1 346-860-4352 | +1 646-232-2430 |
| Reply-to country / area code | **+1 = USA**, 346 = Houston, TX area | **+1 = USA**, 646 = New York City area |
| Reply-to line type / carrier | Wireless, BellSouth (original carrier; the number may have been ported) | Not checked |
| Reported online by others? | Number: nothing found. The same "Sophia from Amazon" script is documented by Malwarebytes | The same "text More Info to a different number" script is documented by CyberGuy / Fox News |
| Hours / pay promised | 60–90 min/day, 4 days; $250–500/day | 60–90 min/day, 4 days; $100–600/day |
| "Limited spots" pressure | "accepting 20 applicants" | "filling 18 spots" |
| End game | Task scam: gamified app, fake earnings, then "pay to unlock" your money | Same |
| How the real company recruits | Only through amazon.jobs; never asks for upfront payment or sensitive info during the application | Same |

### Phone number lookup example

How I checked a reply-to number with freecarrierlookup.com:

```
Input:    Country code 1, number 3468604352
Result:   Phone Number: 13468604352
          Carrier:      BellSouth
          Is Wireless:  Yes
```

**How I read it:**

- **+1** = a US number, and **346** = the Houston, TX area code
- **Wireless** = a mobile line, not a landline
- **Data freshness:** BellSouth was absorbed into AT&T years ago. Lookups often show the *original* carrier, and numbers can be ported, so this result may be out of date
- **An area code doesn't prove location.** A UK number told me to text a US number, so the scammer could be anywhere

### Social engineering triggers

| Trigger | Example from my evidence |
|---|---|
| **Fear** | "The shipment could not be delivered because no authorized recipient was available" |
| **Urgency** | "within 24 hours" / "Free storage until July 8, 2026" |
| **Greed** | "$1,000 base for 4 days" for 60–90 minutes a day |

### Campaign comparison

```mermaid
flowchart LR
    subgraph C1["Campaign 1: Fake FedEx (smash-and-grab)"]
        T1["Text from +63 / +212"] --> D1["fedex.*.shop domains"]
        D1 --> R1["Dynadot, bought same day"]
        R1 --> X1["Killed in 1-4 days"]
    end
    subgraph C2["Campaign 2: Car insurance (long con)"]
        T2["Text from +1 833"] --> D2["yaragomoto / car-zon .com"]
        D2 --> CF["Cloudflare proxy"]
        CF --> B2["ai-marketing-agents backend"]
        B2 --> X2["Your info sold as leads"]
    end
    subgraph C3["Campaign 3: Fake Amazon jobs"]
        T3["Text from Gmail / +44"] --> N3["Text a US number"]
        N3 --> A3["Gamified task app"]
        A3 --> X3["Pay to unlock fake earnings"]
    end
```

| | Campaign 1: Fake FedEx | Campaign 2: Car insurance | Campaign 3: Fake Amazon jobs |
|---|---|---|---|
| Style | Smash-and-grab | Long con | Long con |
| Hook | Fear + urgency | "Deals" | Greed |
| Link | `.shop` domain ($0.98/yr) | `.com` domain ($12.08/yr) | No link, text another number |
| Registrar | Dynadot | Name.com | n/a |
| Domain age | Bought the same day as the attack | Over a year old | n/a |
| Lifespan | 1–4 days, then put on hold | Still active | Still being reported in 2026 |
| Hiding method | Privacy service | Privacy service + Cloudflare proxy | Hijacked or fake accounts, foreign numbers |
| Goal | Steal logins, passwords, and card info (people reuse passwords) | Collect your name, email, and phone to sell as leads | Collect personal info and trick you into paying to "unlock" fake earnings |
| VirusTotal | 11/92 | 0/92 | n/a |

## Analysis

**1. How to read a domain**

`fedex.nshvylirk.shop` is not owned by FedEx. You read a domain from right to left: `.shop` is the TLD, `nshvylirk` is the main domain, and `fedex.` is just a subdomain. Whoever owns `nshvylirk.shop` controls every subdomain and can name it anything they want. They named it "fedex" to trick people, and FedEx has no say in it.

**2. Why scammers use cheap TLDs**

Scammers go cheap because it's a hit and run. When I checked Namecheap, a `.shop` domain was $0.98 a year and a `.com` was $12.08, so `.shop` is about 12x cheaper. When a domain gets reported and shut down, they just buy another one. Cheap domains keep their costs down so they can buy in volume and keep the scam going.

**3. Same operator?**

The two FedEx domains look like one operation. They use the same registrar (Dynadot), the same `.shop` TLD, the same `fedex.` subdomain trick, the same `/update` path, and almost the same wording. Both were bought the same day the texts went out, which tells me they move fast and grab a new domain as soon as one dies. Analysts call this a **campaign** reusing the same **TTPs** (tactics, techniques, and procedures).

The two car domains also match on almost everything: same registrar (Name.com), same Hong Kong registrant, same area code on the texts, registered 8 days apart, and the same Cloudflare nameserver pair (hayes + hera). That *suggests* the same operator, but it doesn't prove it, because other Cloudflare customers can share the same pair.

**4. Two different business models**

The FedEx scam is smash-and-grab. It's about speed and volume: cheap domains that die in 1–4 days, so they grab what they can before getting shut down. The car insurance scam is a long con. It tries to look like a real business, keeps the same domains for over a year, and hides behind Cloudflare. It's gray area spam, so nobody reports it and it scores 0/92 on VirusTotal.

**5. The job scams**

The job texts don't have a link. They get you to text a different number, then move you to a website or app they control. They gamify it so it feels like you're earning money, then put up a pay wall so you send them money to get "your money" back. This is called a **task scam**. Moving you to another number also gets you out of the spam filter and makes it harder to trace.

Both texts follow the same script: 60–90 minutes a day, 4 days a week, 15–20 days of PTO, and "limited spots." Malwarebytes and CyberGuy have both documented nearly identical Amazon job texts, so my evidence matches a publicly reported campaign.

**6. How the real FedEx text was different**

The real FedEx text came from a 5-digit short code (46339), and its links went to `fedex.com`, where FedEx owns the main domain. Short codes have to be approved by the carriers, so scammers rarely get them. My rule: check the sender and the main domain. Even when it looks real, I'd open the FedEx app myself instead of tapping the link.

**7. What the padlock does and doesn't prove**

The padlock just means the connection is encrypted. It hides what you send from anyone in the middle, but it doesn't mean the site is safe. The FedEx scam got its certificate the same day it went live. If you type your password into a scam site with a padlock, it goes straight to the scammer, encrypted.

**8. Why one tool isn't enough**

You need multiple tools because each one catches different things. Only 11 out of 92 vendors flagged the FedEx domain, so about 88% missed it, and car-zon scored 0/92. "No detection" doesn't mean "safe."

## Analyst Traps I Avoided

- **Fake locations:** San Mateo (the privacy service), San Francisco and Ascension Island (Cloudflare). These are the addresses of the companies hiding the scammer, not where the scammer actually is.
- **"Similar Domains" lists:** who.is just lists domains that are spelled the same. That's not evidence they're connected. I only linked domains using real evidence like registrant, registrar, and nameservers.
- **Shared Cloudflare IPs:** the IP is just Cloudflare's front door, shared by 1,750+ sites. Sharing one proves nothing about who's behind it.

## What I Learned

- **Defanging** breaks a link on purpose (`hxxps`, `[.]`) so nobody clicks it by accident and apps don't load a preview of the scam site.
- **DNS holds:** a `clientHold` / `serverHold` status takes the domain out of DNS. The FedEx domains are still registered until 2027, but they can't load anywhere.
- **Reverse proxies:** Cloudflare sits in front of the real server and hides where the site actually lives. Finding Cloudflare is like finding a PO box, not the scammer's house.
- **OPSEC:** my urlscan scan was public, so anyone (including the operator) could see it. Next time I'll set scans to **Unlisted**.
- **Vetting tools:** before installing a random tool from GitHub, I check its stars, last update, and code, because I'm running a stranger's code on my machine.
- **Control tests:** before trusting an empty `dig` result, I ran `dig google.com` to make sure the tool worked.
- **Data freshness:** carrier lookups can show old carriers (BellSouth), so I don't treat every result as current.

## How to Protect Yourself

- If it sounds too good to be true, it probably is. Nobody pays $1,000 for 4 days of 90-minute shifts.
- Don't tap links in delivery texts. Open the FedEx, UPS, or USPS app yourself and enter the tracking number.
- Check the main domain right before the first `/`. In `fedex.nshvylirk.shop`, the real owner is `nshvylirk.shop`, not FedEx.
- Real US companies text from 5-digit short codes, not foreign numbers like +63, +44, or +212.
- A padlock doesn't mean a site is safe. It only means the connection is encrypted.
- Never reply to scam texts, not even "STOP." It confirms your number is active. Forward them to **7726** (SPAM) instead.

## Resume Bullet

> Investigated 7 real SMS messages across 3 scam campaigns (package-delivery phishing, fake job recruitment, and insurance lead harvesting); used WHOIS/RDAP, DNS, urlscan, VirusTotal, phone-number OSINT, and certificate transparency to map attacker infrastructure, link domains to shared operators, and document indicators of compromise.

## Sources

- Amazon, scam trends and job scam warning signs: https://trustworthyshopping.aboutamazon.com/en-uk/amazon-scam-trends
- Malwarebytes, "Watch out for 'high paying, low effort' Amazon job texts": https://www.malwarebytes.com/blog/scams/2026/06/watch-out-for-high-paying-low-effort-amazon-job-texts
- CyberGuy / Fox News, "Amazon job scam texts are spreading again with a new twist": https://www.foxnews.com/tech/amazon-job-scam-texts-spreading-new-twist
- ICANN domain status codes: https://icann.org/epp

*All research was done with public, passive lookup tools for educational purposes. I never interacted with the scammers.*
