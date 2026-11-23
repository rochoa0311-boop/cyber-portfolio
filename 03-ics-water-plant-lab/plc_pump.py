#!/usr/bin/env python3
"""
plc_pump.py - A pretend water-plant controller (PLC).

It speaks real Modbus TCP, the protocol that runs actual pumps, valves and
motors in water plants, oil fields and factories. No libraries needed.

Coil 0 = the water pump.   0 = OFF, 1 = ON.
There is NO password. That is the point: the Modbus protocol has no login.
Anyone who can reach port 502 can control the pump.
"""
import socket
from datetime import datetime

HOST, PORT = "127.0.0.1", 502
coils = [0] * 16          # 16 coils; coil 0 is the pump
pump_was = 0

def log(msg):
    print(f"[{datetime.now():%H:%M:%S}] {msg}", flush=True)

def handle(req: bytes) -> bytes:
    """Take one Modbus request, update the pump, return the response."""
    global pump_was
    txn = req[0:2]            # transaction id (we echo it back)
    unit = req[6:7]           # unit id
    fc = req[7]               # function code

    if fc == 0x01:            # Read Coils
        addr = int.from_bytes(req[8:10], "big")
        qty = int.from_bytes(req[10:12], "big")
        bits = 0
        for i in range(qty):
            if coils[addr + i]:
                bits |= (1 << i)
        data = bytes([0x01, 1, bits])          # fc, byte-count, coil byte
    elif fc == 0x05:          # Write Single Coil
        addr = int.from_bytes(req[8:10], "big")
        val = int.from_bytes(req[10:12], "big")  # 0xFF00 = ON, 0x0000 = OFF
        coils[addr] = 1 if val == 0xFF00 else 0
        if addr == 0 and coils[0] != pump_was:
            pump_was = coils[0]
            log("  >>> PUMP TURNED ON" if coils[0] else "  >>> pump turned off")
        data = bytes([0x05]) + req[8:12]        # echo back addr + value
    else:
        data = bytes([fc | 0x80, 0x01])         # exception: unsupported

    length = (1 + len(data)).to_bytes(2, "big")  # unit id + data
    return txn + b"\x00\x00" + length + unit + data

def main():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((HOST, PORT))
    s.listen(5)
    log(f"Water-plant PLC online. Modbus listening on {HOST}:{PORT}")
    log("Pump starts OFF. Waiting for commands...")
    while True:
        conn, addr = s.accept()
        with conn:
            while True:
                req = conn.recv(1024)
                if not req:
                    break
                conn.sendall(handle(req))

if __name__ == "__main__":
    main()
