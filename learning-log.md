# Learning Log

Three lines a day: what I learned, one command or term, one question.

---

## Weekend project 1

- **Learned:** How to read a domain right to left (TLD, main domain, subdomain), and that a padlock only means the connection is encrypted, not that the site is safe.
- **Command / term:** `dig +short <domain>` / "defanging"
- **Question:** How do security teams block brand-new domains automatically?

## Weekend project 2

- **Learned:** Private vs public IPs (NAT), how to identify devices by MAC manufacturer prefix, and that unencrypted DNS shows every site you visit even when pages use https.
- **Command / term:** `sudo nmap -sV <ip>` / "locally administered MAC"
- **Question:** What's the best way to separate IoT devices from computers on a home network?

## Weekend project 3

- **Learned:** Modbus has no authentication, so OT security is about isolating the network, not adding a password. Alert on write commands only, to avoid alert fatigue.
- **Command / term:** Modbus function code 5 (Write Single Coil) / "purple team"
- **Question:** How do real plants segment OT networks from the internet (the Purdue model)?
