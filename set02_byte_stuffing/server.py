# Set 2 (a) - Byte / Character De-stuffing : RECEIVER / SERVER
# Run this first:  python3 server.py
import socket

HOST = "0.0.0.0"
PORT = 5002
FLAG = "F"   # flag byte marks start and end of frame
ESC = "E"    # escape byte


def byte_destuff(stuffed):
    """Whenever ESC is seen, drop it and keep the next byte as normal data."""
    result = ""
    i = 0
    while i < len(stuffed):
        if stuffed[i] == ESC:
            i += 1              # skip ESC, take next char literally
        result += stuffed[i]
        i += 1
    return result


server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind((HOST, PORT))
server.listen(1)
print("Server waiting on port", PORT, "...")

conn, addr = server.accept()
print("Connected to", addr)

frame = conn.recv(1024).decode()
print("Received frame       :", frame)

stuffed = frame[1:-1]           # remove starting and ending FLAG
print("After removing flags :", stuffed)

original = byte_destuff(stuffed)
print("After de-stuffing    :", original)

conn.send(original.encode())
conn.close()
server.close()
