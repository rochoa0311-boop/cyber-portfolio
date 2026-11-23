#!/usr/bin/env python3
"""
detector.py - The defender (blue team).

It quietly watches Modbus traffic. If any computer that is NOT on the
authorized control-room list sends a WRITE command to the PLC, it raises
an alert. This is how a real OT intrusion-detection system thinks.

Run it with sudo (sniffing needs root):   sudo python3 detector.py
Then run the attack in another window and watch this light up.
"""
from datetime import datetime
import sys
from scapy.all import sniff, rdpcap, TCP, Raw, IP

# Computers ALLOWED to send write commands to the PLC (the control room).
# In this lab nothing is authorized, so every write is an intrusion.
AUTHORIZED_WRITERS = {"192.168.1.10"}   # pretend control-room PC

# Modbus function codes that CHANGE equipment (writes). Reads are ignored.
WRITE_CODES = {5: "Write Single Coil", 6: "Write Single Register",
               15: "Write Multiple Coils", 16: "Write Multiple Registers"}

def inspect(pkt):
    if not (pkt.haslayer(TCP) and pkt.haslayer(Raw) and pkt.haslayer(IP)):
        return
    if pkt[TCP].dport != 502:      # only commands going TO the PLC
        return
    data = bytes(pkt[Raw].load)
    if len(data) < 8:
        return
    fc = data[7]
    src = pkt[IP].src
    ts = datetime.now().strftime("%H:%M:%S")
    if fc in WRITE_CODES:
        if src in AUTHORIZED_WRITERS:
            print(f"[{ts}] ok   write from control room {src} ({WRITE_CODES[fc]})")
        else:
            coil = int.from_bytes(data[8:10], "big") if len(data) >= 10 else "?"
            print("=" * 60)
            print(f"[{ts}] 🚨 ALERT: UNAUTHORIZED WRITE TO PLC")
            print(f"          from {src}  ->  {WRITE_CODES[fc]} (fc {fc})")
            print(f"          target coil/register: {coil}")
            print(f"          {src} is NOT on the authorized control-room list")
            print("=" * 60)

def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--pcap":
        print(f"Replaying capture file: {sys.argv[2]}\n")
        for pkt in rdpcap(sys.argv[2]):
            inspect(pkt)
        return
    # The attack is on loopback (127.0.0.1), so watch lo0 by default.
    # Override from the command line: sudo python3 detector.py en0
    iface = sys.argv[1] if len(sys.argv) > 1 else "lo0"
    print("Defender online. Watching Modbus traffic for unauthorized writes...")
    print(f"Interface: {iface}   Authorized writers: {AUTHORIZED_WRITERS or '(none)'}\n")
    sniff(iface=iface, prn=inspect, store=False)   # filtering done in inspect()

if __name__ == "__main__":
    main()
